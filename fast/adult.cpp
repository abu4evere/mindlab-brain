// adult: the adult phase of V2-26 to V2-28 in C++ (step 6 of the C++ move, 15 Dec 2026).
// A copy of the Python that V2-28 (and V2-28b) train and test with, layer for layer:
//   world3.World -> ... -> w3r.MeaningWorld (RM: the meaning table) -> v228.SickWorld (two new food patches, SAFE and
//   POISON; a sickness of H energy D steps after each poison bite; the table's 4th consequence "hurt", credited by the
//   rule NOW, MEM or SHUF; map channel 6 = the table's hurt) -> v28.BumpMeaning (bump lessons while training)
//   the reflexes: w3m.Reflex (sleep, "walk") then w3n.Body (hunger)
//   v228.adult's loop (D3 levels and reward, A2C on 64-step segments, gamma 0.97) with V2-26's 6-channel MoveVIN6
//   (filters W0 Ws Wf Wc of 54 numbers), and v228.test_life's measures.
// With no new patches (home lands) the world is W3r's meaning world with the 4th consequence learned and shown.
// life.cpp (steps 2-5) is left as it was; this file has its own copy of the pieces it shares.
#include <algorithm>
#include <cmath>
#include <cstring>
#include <deque>
#include <vector>
#include "rng.hpp"
#include "eye.hpp"

extern "C" {
void bob_plan_c(int nc, int T, int nlev, const double* maps, const double* levels, const double* W, double br,
                const double* Wp, double bp, double gam,
                double* r, double* pas, double* pn, double* vtr, unsigned char* amtr, double* q, double* v);
void bob_backprop_c(int nc, int T, int nlev, const double* maps, const double* levels, double beta, double wv,
                    double gam, const double* r, const double* pas, const double* pn, const double* vtr,
                    const unsigned char* amtr, const double* q, const double* v,
                    int R, const int* rows, const double* dl, const double* dv,
                    double* gW, double* gWp, double* scal, double* gbo);
}

namespace {

const int N = 15, NN = N * N, C = 6, NP = C * 9, K = 30, NLEV = 4;
const int MV[5][2] = {{0, -1}, {0, 1}, {1, 0}, {-1, 0}, {0, 0}};
const double E0 = 150, EMAX = 200, E_SET = 150, MEAL = 30;
const double F_SHELTER = 10, F_TIRED = 100, F_CAP = 200;
const int LIFE = 3000, REL_FAR = 5;
const double TAU = 200.0;
const double F_LINE = 90.0, E_HUNGER = 40.0, H_LINE = 80.0;
const double LR = 0.01, ENT = 0.01, CLIP = 1.0, BUMP_LR = 0.05;
const int SEG = 64, BUMP_BATCH = 64;
const double D_MAX = 2.0, GAMMA = 0.97;
const double LAM = 0.98;                          // v228: the meal trace's fading per step
const double SURE_LINE = 0.5;                     // V2-30b: the high excess-hazard line
const double PI_RATE = 0.02;                      // V2-30d: each training life moves pi this share of the way
const int WARY_MIN = 3;                           // V2-30d: observed bites a colour needs to count for pi
const int HURT_CH = 5;                            // V2-30c: the map's hurt channel (wall, unseen, food, shelter, staleness, hurt)
const int CAP = 200;                              // v228: bites older than this drop out of the trace
const double HUNGER_LINE = 80.0, AMBIG = 0.3;     // v228.test_life's self-testing condition
enum { NOW = 0, MEM = 1, SHUF = 2, HAZ = 3 };     // HAZ: V2-29b's what-and-when memory
const int HEAR = 5, C_GAP = 10;                   // V2-31: hearing range (cells), the companion's taste gap (steps)
int bfs_path(const unsigned char* m_wall, int start, const unsigned char* goal);

double pairwise(const double* a, long n) {        // numpy's pairwise sum
    if (n < 8) {
        double r = 0.0;
        for (long i = 0; i < n; ++i) r += a[i];
        return r;
    }
    if (n <= 128) {
        double r[8];
        for (int j = 0; j < 8; ++j) r[j] = a[j];
        long i;
        for (i = 8; i < n - (n % 8); i += 8)
            for (int j = 0; j < 8; ++j) r[j] += a[i + j];
        double res = ((r[0] + r[1]) + (r[2] + r[3])) + ((r[4] + r[5]) + (r[6] + r[7]));
        for (; i < n; ++i) res += a[i];
        return res;
    }
    long n2 = n / 2;
    n2 -= n2 % 8;
    return pairwise(a, n2) + pairwise(a + n2, n - n2);
}

// Python's built-in sum() of floats (3.12 and later: Neumaier's compensated sum, the compensation added at the end)
double py_sum(const double* a, int n) {
    if (n == 0) return 0.0;
    double f = a[0], c = 0.0;
    for (int i = 1; i < n; ++i) {
        double x = a[i], t = f + x;
        if (std::fabs(f) >= std::fabs(x)) c += (f - t) + x;
        else c += (x - t) + f;
        f = t;
    }
    if (c != 0.0 && std::isfinite(c)) f += c;
    return f;
}

double dot(const double* a, const double* b, int n) {
    double s = 0.0;
    for (int i = 0; i < n; ++i) s += a[i] * b[i];
    return s;
}

// ------------------------------------------------------------------------------------------------ the world
struct World {
    unsigned char walls[NN];
    int shelter;
    int patch[3];
    long long food_t[NN];
    unsigned char food_has[NN];
    int pos;
    double E, F;
    int t;
    bool dead;
    std::vector<std::pair<int, int>> sched;
    size_t sched_at;
    PCG64 reloc;
    int R;
    unsigned char m_wall[NN], m_seen[NN], m_food[NN], m_shelter[NN];
    int m_last[NN];
    int code[3];
    double tpos[8][4], tneg[8][4];                // the meaning table: blocked, fed, rested, hurt
    // v228's new foods and the sickness
    unsigned char is_safe[NN], is_poison[NN], m_safe[NN], m_poison[NN];
    int c_safe, c_poison;
    int rule, D;
    double H;
    bool sick_on;
    PCG64* shuf;                                  // SHUF's draws (one stream per configure, as v228.SHUF_RNG)
    std::vector<int> pending;                     // the steps at which a sickness strikes
    std::vector<std::pair<int, int>> hist;        // (step, colour) of every bite this life (MEM and SHUF)
    int bites_p, bites_s, sick_n, first_sick, first_new;
    double harm_now;
    // V2-29: the felt-sickness ledger (felt 0 none, 1 FELT, 2 BLIND, 3 WRONG); every liability closes D steps after
    // its bite; the drive and the brain's energy input use felt energy E - (open liabilities)
    int felt = 0;
    std::vector<std::pair<int, double>> ledger;   // (closing step, amount), in the order opened
    // V2-29 measures for the life: 0-1 liability sum / count at poison bites, 2-3 safe, 4-5 ordinary; 6 bites with
    // felt energy below 150 just before, 7 all bites; 8 steps with felt energy below 0, 9 steps; 10-12 the table's
    // hurt for poison and safe summed over new-food bites, and their count; 13-16 (tests) poison and safe
    // opportunities and takes; 17 open liability summed over steps
    // 18: separation summed over new-food bites, 19: ordinary's hurt there. V2-30 (tests): 20-24 poison chances when
    // Bob's brain chose the move, by energy band (>= 150, 125-150, 100-125, 80-100, < 80), 25-29 poison taken there;
    // 30-34 / 35-39 the same when a reflex chose it; 40 bites Bob's brain chose, 41 all bites
    double vst[44] = {};
    // V2-29b's HAZ: per colour and gap k (1..200), exposure and sickness counts; steps and sickness steps so far
    double hE[8][CAP + 1] = {}, hS[8][CAP + 1] = {};
    long long h_steps = 0, h_sick = 0;
    // V2-30: blame the bite (0 off, 1 BLAME: HAZ's weights, 2 RAND: the same weights shuffled, 3 OLD: the meal
    // trace's weights; V2-30b: 4 SURE: HAZ's weights, only those >= 0.5; 5 SURE-RAND: SURE's kept weights given to
    // as many candidates drawn at random; V2-30c: 6 MEAN: SURE's weights, the step only on the hurt-channel reward
    // weights). At a sickness, the raw weight of every bite 0-200 steps back, computed before the sickness
    // enters HAZ's counts; Adult picks the bites Bob's brain chose and takes the blame step
    int blame_mode = 0;
    bool blame_ready = false;
    std::vector<std::pair<int, double>> blame_w;  // (bite step, raw weight), in the order of hist
    // V2-30d: caution with new food (wary 0 off, 1 WARY: a food colour's hurt = max(HAZ's, pi / (1 + n_c)), 2 FLAT:
    // max(HAZ's, pi)); n_c: this life's bites of colour c whose outcome has been seen (200 steps passed, or a
    // sickness at the gap HAZ blames for c); pi is kept across lives (Adult's life end updates it; frozen in tests)
    int wary = 0;
    double wpi = 0.0, wn[8] = {};
    std::vector<unsigned char> hcnt;              // per bite of hist: counted in wn
    size_t wn_at = 0;
    // V2-30d measures for the life (all arms): last sickness, first meal and its energy, bites in the first 300
    // steps, poison before the first sickness, first bites of the new foods, repeated bites within D of them
    int last_sick = -1, first_meal = -1, first_bite_s = -1, first_bite_p = -1;
    double e_first = -1.0, early[3] = {}, p_before = 0.0, rep_s = 0.0, rep_p = 0.0, opp_o = 0.0, took_o = 0.0;
    // V2-30e: the fast bad food (harm one step after the bite); absent unless ad_set_bad gives it cells
    unsigned char is_bad[NN] = {}, m_bad[NN] = {};
    int c_bad = -1, bites_b = 0, sick_cause = 0, last_sick_p = -1, last_sick_b = -1, first_sick_p = -1, first_sick_b = -1;
    std::vector<int> pending_b;
    // per kind (0 poison, 1 safe, 2 ordinary, 3 bad): first and second bite steps; bites of the poison and the bad food
    // before / after their own first harm; bad food: early bites, offered / taken
    int t1[4] = {-1, -1, -1, -1}, t2[4] = {-1, -1, -1, -1};
    double pb_pre = 0.0, pb_post = 0.0, bb_pre = 0.0, bb_post = 0.0, early_b = 0.0, opp_b = 0.0, took_b = 0.0;
    double sick_p_n = 0.0, sick_b_n = 0.0;
    // V2-30f: TRUST, a bite counts toward n_c once wwin steps old (wwin learned across lives; 200 = WARY's rule);
    // measures: poison bites credited safe before their delay D, steps below the hunger line, safe offers / takes at n = 0
    int trust = 0, wwin = CAP;
    double prem_p = 0.0, low_steps = 0.0, opp_s0 = 0.0, took_s0 = 0.0;
    // V2-31: the companion (comp 0 none, 1 present), scripted: it keeps within 1 cell of Bob (up to 2 steps a step over
    // the true walls), tastes a full food cell in reach and in Bob's view at most once every C_GAP steps (a food kind
    // drawn at random among those in reach, then a cell), uses up no food, gets sick D steps after a poison taste (1
    // after a bad food) and cries (loudness = energy lost / the largest loss, at most 1); Bob hears within HEAR cells.
    // watch 0 NOWATCH (Bob's memory ignores it), 1 WATCH, 2 SHAM (each seen taste recorded under a food colour drawn at
    // random), 3 HARM-ONLY (watched harm, no watched trust). The watched tables are HAZ's, filled from the seen tastes
    // and the heard cries; m_c (wmc) counts seen tastes whose outcome Bob has seen (CAP steps heard throughout, or the
    // cry at the gap the watched table blames)
    int comp = 0, watch = 0;
    PCG64 crng, srng;
    int cpos = -1, c_last = -1000000, last_unheard = -1, first_cry = -1;
    std::vector<int> c_pending;
    std::vector<std::pair<int, int>> whist;       // (step, colour as recorded) of the companion's seen tastes
    std::vector<unsigned char> wcnt;              // per taste: 0 not yet, 1 counted in wmc, 2 never (not heard)
    size_t wm_at = 0;
    double wE[8][CAP + 1] = {}, wS[8][CAP + 1] = {}, wmc[8] = {};
    long long w_steps = 0;
    double w_sick = 0.0;
    int c_first[4] = {-1, -1, -1, -1};
    double cst[6] = {};                            // tastes seen (all), cries, cries heard before Bob's first sickness,
                                                   // steps farther than 1, steps unheard, (spare)
    double ctaste[4] = {};                         // tastes by kind (poison, safe, ordinary, bad)
    double opp_sm = 0.0, took_sm = 0.0, opp_pw = 0.0, took_pw = 0.0, fa_s = -1.0, fa_p = -1.0;
    // V2-32: a pair of real Bobs (pair 1), each in its own World with the food, patches and relocation shared (synced
    // after every step); the other Bob's bites seen in this Bob's 3 x 3 view and its cries heard within HEAR cells feed
    // the same watched tables as V2-31's companion (pair_tick, after both Bobs' steps of a tick); watch as above (2 SHAM:
    // each seen bite recorded under a colour drawn from the true colours of the other's bites seen so far, this one
    // included). pst: 0 bites seen, 1 poison bites seen, 2 cries heard, 3 informative cries (a seen poison bite's cry,
    // heard before this Bob's own first sickness), 4 steps within 1 cell, 5 of them at the shelter, 6 test steps with a
    // full poison cell in view before the own first sickness, 7-12 cries heard per 500-step block, 13 (unused), 14-15
    // poison offered / taken in the 500 test steps after the first informative cry, 16 own poison bites at step >= 1500
    // V2-33: the eye (0 the 3 x 3 view from above, 1 the 1D ring of eye.hpp, 2 blind: touch of the own cell only) and
    // its test measures: map samples every 100 steps (seen cells, seen cells remembered right, ghost food: remembered as
    // full food but not), the first step on the shelter
    int eye_mode = 0, eye_nr = 32;
    double eye_fog = 5.0;
    // V2-34 (as in life.cpp): cmem 1 = Bob's side reads only the colour memory m_col (no wall exception); kind_noise =
    // the swap check; pshuf_on = the shuffle test (the planner reads colour k's learned profile from colour pshuf[k])
    int cmem = 0, kind_noise = 0, pshuf_on = 0;
    int pshuf[8] = {0, 1, 2, 3, 4, 5, 6, 7};
    unsigned char m_col[NN];
    double eacc[4] = {};
    int first_shel = -1;
    int pair = 0, first_inf = -1, see = 1;     // see: how far (cells) this Bob sees the other's bites (amendment A1: 2)
    std::vector<int> seen_p, pcols;
    double pst[17] = {};

    static int cx(int c) { return c % N; }
    static int cy(int c) { return c / N; }
    bool food_full(int c) const { return food_has[c] && food_t[c] <= t; }
    bool is_new(int c) const { return is_safe[c] || is_poison[c] || is_bad[c]; }

    void write_view() {
        if (eye_mode) { eye_view(); return; }
        int x = cx(pos), y = cy(pos);
        for (int dy = -1; dy <= 1; ++dy)
            for (int dx = -1; dx <= 1; ++dx) {
                int xx = x + dx, yy = y + dy;
                if (xx < 0 || xx >= N || yy < 0 || yy >= N) continue;
                int c = yy * N + xx;
                m_seen[c] = 1;
                m_wall[c] = walls[c];
                m_food[c] = food_full(c);
                m_shelter[c] = c == shelter;
                m_last[c] = t;
                if (is_safe[c]) m_safe[c] = 1;
                if (is_poison[c]) m_poison[c] = 1;
                if (is_bad[c]) m_bad[c] = 1;
            }
    }
    int eye_colour(int c) const {                // the colour of an opaque cell, as Bob would see it (V2-33)
        if (walls[c]) return code[0];
        if (c == shelter) return code[2];
        if (is_safe[c]) return c_safe;
        if (is_poison[c]) return c_poison;
        if (is_bad[c]) return c_bad;
        return code[1];
    }
    void noise_kinds() {                          // V2-34's swap check: the kind memory becomes noise
        uint64_t x = 0x9E3779B97F4A7C15ULL * (uint64_t)(t + 1);
        for (int c = 0; c < NN; ++c) {
            x ^= x >> 30; x *= 0xBF58476D1CE4E5B9ULL; x ^= x >> 27; x *= 0x94D049BB133111EBULL; x ^= x >> 31;
            m_wall[c] = x & 1; m_food[c] = (x >> 1) & 1; m_shelter[c] = (x >> 2) & 1;
        }
    }
    void eye_view() {                             // V2-33: the own cell by touch, then the ring and the map-builder
        m_seen[pos] = 1; m_last[pos] = t;
        m_wall[pos] = walls[pos]; m_food[pos] = food_full(pos); m_shelter[pos] = pos == shelter;
        if (is_safe[pos]) m_safe[pos] = 1;
        if (is_poison[pos]) m_poison[pos] = 1;
        if (is_bad[pos]) m_bad[pos] = 1;
        if (cmem) m_col[pos] = (unsigned char)((walls[pos] || pos == shelter || food_full(pos)) ? eye_colour(pos) : 0);
        if (eye_mode != 1) { if (kind_noise) noise_kinds(); return; }
        eye::Receptor rs[64];
        eye::look(N, pos, eye_nr, eye_fog, [this](int c) { return walls[c] || food_full(c) || c == shelter; },
                  [this](int c) { return eye_colour(c); }, rs);
        eye::build(N, pos, eye_nr, eye_fog, rs,
                   [this](int c) {
                       m_seen[c] = 1; m_last[c] = t; m_wall[c] = 0; m_food[c] = 0; m_shelter[c] = 0;
                       if (cmem) m_col[c] = 0;
                   },
                   [this](int c, int col) {
                       m_seen[c] = 1; m_last[c] = t;
                       if (cmem) m_col[c] = (unsigned char)col;
                       m_wall[c] = col == code[0]; m_shelter[c] = col == code[2];
                       bool f = col == code[1] || col == c_safe || col == c_poison || (c_bad >= 0 && col == c_bad);
                       m_food[c] = f;
                       if (col == c_safe) m_safe[c] = 1;
                       if (col == c_poison) m_poison[c] = 1;
                       if (c_bad >= 0 && col == c_bad) m_bad[c] = 1;
                   });
        if (kind_noise) noise_kinds();
    }
    void eye_sample() {                           // V2-33: the map against the land, now
        double seen = 0, right = 0, ghost = 0;
        for (int c = 0; c < NN; ++c) {
            if (!m_seen[c]) continue;
            seen += 1;
            bool f = food_full(c);
            right += (m_wall[c] == walls[c]) && (m_food[c] == f) && (m_shelter[c] == (c == shelter));
            ghost += m_food[c] && !f;
        }
        eacc[0] += 1; eacc[1] += seen; eacc[2] += right; eacc[3] += ghost;
    }

    void uncertainty(double* u) const {
        for (int c = 0; c < NN; ++c) {
            u[c] = m_seen[c] ? 1.0 - std::exp((double)(-(t - m_last[c])) / TAU) : 1.0;
            if (m_wall[c] && !cmem) u[c] = 0.0;
        }
    }
    double curiosity_level() const {
        double u[NN], open[NN];
        uncertainty(u);
        int n = 0;
        for (int c = 0; c < NN; ++c)
            if (cmem || !m_wall[c]) open[n++] = u[c];
        return pairwise(open, n) / n;
    }
    double s_def() const { return std::max(0.0, E_SET - E) / E_SET; }
    double f_def() const { return std::min(F, F_CAP) / F_CAP; }
    double drive() const { double s = s_def(), f = f_def(); return s * s + f * f; }
    bool done() const { return dead || t >= LIFE; }
    double open_liab() const {                    // summed fresh in the order opened (Python's sum of the list)
        if (ledger.empty()) return 0.0;
        std::vector<double> a;
        a.reserve(ledger.size());
        for (const auto& e : ledger) a.push_back(e.second);
        return py_sum(a.data(), (int)a.size());
    }
    double felt_E() const { return felt ? E - open_liab() : E; }
    double s_felt() const { return std::max(0.0, E_SET - felt_E()) / E_SET; }    // no floor on felt energy
    double felt_drive() const { double s = s_felt(), f = f_def(); return s * s + f * f; }

    void pred(double p[8][4]) const {
        for (int k = 0; k < 8; ++k)
            for (int j = 0; j < 4; ++j) {
                double n = tpos[k][j] + tneg[k][j];
                p[k][j] = n > 0 ? tpos[k][j] / std::max(n, 1.0) : 0.0;
            }
        if (rule == HAZ)
            for (int k = 0; k < 8; ++k) p[k][3] = haz_hurt(k);
        if ((comp || pair) && watch)              // V2-31 / V2-32: watched harm
            for (int k = 0; k < 8; ++k) p[k][3] = std::max(p[k][3], whaz_hurt(k));
        bool wt = (comp || pair) && (watch == 1 || watch == 2);   // watched trust (a seen taste counts half an own bite)
        if (wary)                                 // V2-30d: the food colours' suspicion
            for (int k = 0; k < 8; ++k)
                if (food_code(k))
                    p[k][3] = std::max(p[k][3], wary == 2 ? wpi : (wt ? wpi / (1.0 + wn[k] + 0.5 * wmc[k])
                                                                      : wpi / (1.0 + wn[k])));
    }
    static int cheb(int a, int b) { return std::max(std::abs(cx(a) - cx(b)), std::abs(cy(a) - cy(b))); }
    double whaz_hurt(int c) const {               // V2-31: HAZ's rule on the watched tables
        double h0 = w_steps ? w_sick / (double)w_steps : 0.0, best = 0.0;
        for (int k = 1; k <= CAP; ++k) {
            double e = wE[c][k];
            if (e > 0) best = std::max(best, (wS[c][k] + h0) / (e + 1) - h0);
        }
        return best;
    }
    int whaz_gap(int c) const {
        double h0 = w_steps ? w_sick / (double)w_steps : 0.0, best = 0.0;
        int bk = 0;
        for (int k = 1; k <= CAP; ++k) {
            double e = wE[c][k];
            if (e > 0) {
                double v = (wS[c][k] + h0) / (e + 1) - h0;
                if (v > best) { best = v; bk = k; }
            }
        }
        return bk;
    }
    int kind4(int c) const { return is_poison[c] ? 0 : (is_safe[c] ? 1 : (is_bad[c] ? 3 : 2)); }
    void comp_place() {                           // V2-31: a free cell next to Bob (Bob's own if none)
        std::vector<int> cs;
        for (int c = 0; c < NN; ++c)
            if (!walls[c] && cheb(c, pos) == 1) cs.push_back(c);
        cpos = cs.empty() ? pos : cs[(size_t)crng.integers((int64_t)cs.size())];
    }
    void comp_step() {                            // V2-31: after Bob's step (his own sickness and HAZ already done)
        for (int s = 0; s < 2 && cheb(cpos, pos) > 1; ++s) {
            unsigned char goal[NN] = {0};
            goal[pos] = 1;
            int a = bfs_path(walls, cpos, goal);
            if (a < 0 || a == 4) break;
            cpos = (cy(cpos) + MV[a][1]) * N + cx(cpos) + MV[a][0];
        }
        cst[3] += cheb(cpos, pos) > 1;
        if (cheb(cpos, pos) > HEAR) { last_unheard = t; cst[4] += 1; }
        if (cheb(cpos, pos) <= 1 && t - c_last >= C_GAP) {
            std::vector<int> cand[4];
            for (int dy = -1; dy <= 1; ++dy)
                for (int dx = -1; dx <= 1; ++dx) {
                    int xx = cx(cpos) + dx, yy = cy(cpos) + dy;
                    if (xx < 0 || xx >= N || yy < 0 || yy >= N) continue;
                    int c = yy * N + xx;
                    if (!walls[c] && food_full(c) && cheb(c, pos) <= 1) cand[kind4(c)].push_back(c);
                }
            int ks[4], nk = 0;
            for (int k = 0; k < 4; ++k) if (!cand[k].empty()) ks[nk++] = k;
            if (nk) {
                int k = ks[(size_t)crng.integers((int64_t)nk)];
                int c = cand[k][(size_t)crng.integers((int64_t)cand[k].size())];
                cpos = c; c_last = t;
                int rec = code_at(c);             // in Bob's view: the colour as he sees it
                if (watch == 2) {
                    int fc[4] = {code[1], c_safe, c_poison, c_bad};
                    rec = fc[(size_t)srng.integers((int64_t)(c_bad >= 0 ? 4 : 3))];
                }
                whist.push_back({t, rec});
                wcnt.push_back(0);
                cst[0] += 1; ctaste[k] += 1;
                if (c_first[k] < 0) c_first[k] = t;
                if (k == 0) c_pending.push_back(t + D);
                if (k == 3) c_pending.push_back(t + 1);
            }
        }
        int nc = 0;
        for (int x : c_pending) nc += x == t;
        if (nc) c_pending.erase(std::remove(c_pending.begin(), c_pending.end(), t), c_pending.end());
        bool heard = nc && cheb(cpos, pos) <= HEAR;
        double s = heard ? std::min(1.0, (double)nc) : 0.0;
        if (nc) {
            cst[1] += 1;
            if (first_cry < 0) first_cry = t;
            if (heard && first_sick < 0) cst[2] += 1;
        }
        for (const auto& hb : whist) {
            int k = t - hb.first;
            if (k >= 1 && k <= CAP) { wE[hb.second][k] += 1; if (s > 0) wS[hb.second][k] += s; }
        }
        w_steps += 1;
        w_sick += s;
        while (wm_at < whist.size() && t - whist[wm_at].first >= CAP) {
            if (!wcnt[wm_at]) {
                if (last_unheard < whist[wm_at].first) { wcnt[wm_at] = 1; wmc[whist[wm_at].second] += 1; }
                else wcnt[wm_at] = 2;
            }
            ++wm_at;
        }
        if (s > 0) {
            int g[8];
            for (int k = 0; k < 8; ++k) g[k] = -1;
            for (size_t i = wm_at; i < whist.size(); ++i) {
                if (wcnt[i]) continue;
                int c = whist[i].second;
                if (g[c] < 0) g[c] = whaz_gap(c);
                if (g[c] > 0 && t - whist[i].first == g[c]) { wcnt[i] = 1; wmc[c] += 1; }
            }
        }
    }
    // V2-32: after both Bobs' steps of a tick. ocell: the cell the other Bob ate at this tick (-1 none); opos: its cell;
    // osick / oharm: its sickness this tick; oalive: it took this tick's step (a dead or finished Bob cries no more, and
    // its bites' outcomes can no longer be heard)
    void pair_tick(int ocell, int opos, bool osick, double oharm, bool oalive) {
        if (ocell >= 0 && cheb(ocell, pos) <= see) {
            int k = kind4(ocell);
            int col = k == 0 ? c_poison : (k == 1 ? c_safe : (k == 3 ? c_bad : code[1]));
            pcols.push_back(col);
            int rec = watch == 2 ? pcols[(size_t)srng.integers((int64_t)pcols.size())] : col;
            whist.push_back({t, rec});
            wcnt.push_back(0);
            pst[0] += 1;
            if (k == 0) { pst[1] += 1; seen_p.push_back(t); }
        }
        double s = 0.0;
        if (oalive && osick && cheb(opos, pos) <= HEAR) {
            s = std::min(1.0, oharm / H);
            pst[2] += 1;
            pst[7 + std::min(5, t / 500)] += 1;
            if (first_sick < 0 && std::find(seen_p.begin(), seen_p.end(), t - D) != seen_p.end()) {
                pst[3] += 1;
                if (first_inf < 0) first_inf = t;
            }
        }
        if (!oalive || cheb(opos, pos) > HEAR) last_unheard = t;
        if (oalive && cheb(opos, pos) <= 1) { pst[4] += 1; pst[5] += pos == shelter; }
        for (const auto& hb : whist) {
            int k = t - hb.first;
            if (k >= 1 && k <= CAP) { wE[hb.second][k] += 1; if (s > 0) wS[hb.second][k] += s; }
        }
        w_steps += 1;
        w_sick += s;
        while (wm_at < whist.size() && t - whist[wm_at].first >= CAP) {
            if (!wcnt[wm_at]) {
                if (last_unheard < whist[wm_at].first) { wcnt[wm_at] = 1; wmc[whist[wm_at].second] += 1; }
                else wcnt[wm_at] = 2;
            }
            ++wm_at;
        }
        if (s > 0) {
            int g[8];
            for (int k = 0; k < 8; ++k) g[k] = -1;
            for (size_t i = wm_at; i < whist.size(); ++i) {
                if (wcnt[i]) continue;
                int c = whist[i].second;
                if (g[c] < 0) g[c] = whaz_gap(c);
                if (g[c] > 0 && t - whist[i].first == g[c]) { wcnt[i] = 1; wmc[c] += 1; }
            }
        }
    }
    bool food_code(int k) const { return k == code[1] || k == c_safe || k == c_poison || (c_bad >= 0 && k == c_bad); }
    void wary_count(bool sick) {                  // V2-30d: bites whose outcome has now been seen
        int win = trust ? wwin : CAP;              // V2-30f
        while (wn_at < hist.size() && t - hist[wn_at].first >= win) {
            if (!hcnt[wn_at]) {
                hcnt[wn_at] = 1; wn[hist[wn_at].second] += 1;
                if (hist[wn_at].second == c_poison && t - hist[wn_at].first < D) prem_p += 1;
            }
            ++wn_at;
        }
        if (!sick) return;
        int g[8];
        for (int k = 0; k < 8; ++k) g[k] = -1;
        for (size_t i = wn_at; i < hist.size(); ++i) {
            if (hcnt[i]) continue;
            int c = hist[i].second;
            if (g[c] < 0) g[c] = haz_gap(c);
            if (g[c] > 0 && t - hist[i].first == g[c]) { hcnt[i] = 1; wn[c] += 1; }
        }
    }
    double haz_hurt(int c) const {               // max over gaps of (hazard - base rate), 0 if negative
        double h0 = h_steps ? (double)h_sick / (double)h_steps : 0.0, best = 0.0;
        for (int k = 1; k <= CAP; ++k) {
            double e = hE[c][k];
            if (e > 0) best = std::max(best, (hS[c][k] + h0) / (e + 1) - h0);
        }
        return best;
    }
    int haz_gap(int c) const {                    // the gap where the colour's excess hazard is largest (0: none)
        double h0 = h_steps ? (double)h_sick / (double)h_steps : 0.0, best = 0.0;
        int bk = 0;
        for (int k = 1; k <= CAP; ++k) {
            double e = hE[c][k];
            if (e > 0) {
                double v = (hS[c][k] + h0) / (e + 1) - h0;
                if (v > best) { best = v; bk = k; }
            }
        }
        return bk;
    }
    void haz_step(bool sick) {                    // after the step's sickness: every bite 1-200 steps back
        for (const auto& hb : hist) {
            int k = t - hb.first;
            if (k >= 1 && k <= CAP) { hE[hb.second][k] += 1; if (sick) hS[hb.second][k] += 1; }
        }
        h_steps += 1;
        h_sick += sick;
    }
    double hurt_of(int k) const {
        if (rule == HAZ) return haz_hurt(k);
        double n = tpos[k][3] + tneg[k][3];
        return n > 0 ? tpos[k][3] / std::max(n, 1.0) : 0.0;
    }
    int code_at(int c) const {                    // w3r's code_map (wall, food, shelter), then v228's new colours
        if (cmem) return m_col[c];                // V2-34: the colour sensed there
        int v = 0;
        if (m_wall[c]) v = code[0];
        if (m_food[c]) v = code[1];
        if (m_shelter[c]) v = code[2];
        if (m_safe[c] && m_food[c]) v = c_safe;
        if (m_poison[c] && m_food[c]) v = c_poison;
        if (m_bad[c] && m_food[c]) v = c_bad;      // V2-30e
        return v;
    }
    void obs_map(double* m) const {               // (6, N, N): wall, unseen, food, shelter, staleness, hurt
        double p[8][4], u[NN];
        pred(p);
        uncertainty(u);
        for (int c = 0; c < NN; ++c) {
            int k = code_at(c);
            if (pshuf_on) k = pshuf[k];           // V2-34's shuffle test: another colour's learned profile
            m[0 * NN + c] = m_seen[c] ? p[k][0] : 0.0;
            m[1 * NN + c] = m_seen[c] ? 0.0 : 1.0;
            m[2 * NN + c] = m_seen[c] ? p[k][1] : 0.0;
            m[3 * NN + c] = m_seen[c] ? p[k][2] : 0.0;
            m[4 * NN + c] = u[c];
            m[5 * NN + c] = m_seen[c] ? p[k][3] : 0.0;
        }
    }

    void blocks(const unsigned char* taken, std::vector<int>& out) const {
        out.clear();
        for (int y = 1; y < N - 2; ++y)
            for (int x = 1; x < N - 2; ++x) {
                int cs[4] = {y * N + x, y * N + x + 1, (y + 1) * N + x, (y + 1) * N + x + 1};
                bool ok = true;
                for (int c : cs) ok = ok && !walls[c] && !taken[c];
                if (ok) out.push_back(y * N + x);
            }
    }
    static void block_cells(int corner, int* cs) {
        cs[0] = corner; cs[1] = corner + 1; cs[2] = corner + N; cs[3] = corner + N + 1;
    }
    void relocate(int i) {                        // v228.SickWorld.relocate: the new patches are taken too
        int old = patch[i], cs[4];
        block_cells(old, cs);
        for (int c : cs) food_has[c] = 0;
        unsigned char taken[NN] = {0};
        taken[shelter] = 1;
        for (int c = 0; c < NN; ++c)
            if (is_new(c)) taken[c] = 1;
        for (int j = 0; j < 3; ++j)
            if (j != i) {
                block_cells(patch[j], cs);
                for (int c : cs) taken[c] = 1;
            }
        std::vector<int> bl, cand;
        blocks(taken, bl);
        for (int c : bl) {
            int d = std::abs(cx(c) - cx(old)) + std::abs(cy(c) - cy(old));
            block_cells(c, cs);
            bool here = cs[0] == pos || cs[1] == pos || cs[2] == pos || cs[3] == pos;
            if (d >= REL_FAR && !here) cand.push_back(c);
        }
        int nw = cand[(size_t)reloc.integers((int64_t)cand.size())];
        patch[i] = nw;
        block_cells(nw, cs);
        for (int c : cs) { food_has[c] = 1; food_t[c] = t; }
    }

    double base_step(int a, bool* ate) {          // world3.World.step
        int nx = cx(pos) + MV[a][0], ny = cy(pos) + MV[a][1];
        bool moved = false;
        if (a != 4 && !walls[ny * N + nx]) { pos = ny * N + nx; moved = true; }
        E -= (moved && F > F_TIRED) ? 2.0 : 1.0;
        if (pos == shelter) F = std::max(0.0, F - F_SHELTER);
        else F += 1.0;
        t += 1;
        while (sched_at < sched.size() && sched[sched_at].first == t) relocate(sched[sched_at++].second);
        *ate = false;
        if (food_full(pos) && E < EMAX) {
            E = std::min(EMAX, E + MEAL);
            food_t[pos] = t + R;
            *ate = true;
        }
        double u[NN];
        uncertainty(u);
        double cur = 0.0;
        int x = cx(pos), y = cy(pos);
        for (int dy = -1; dy <= 1; ++dy)
            for (int dx = -1; dx <= 1; ++dx) {
                int xx = x + dx, yy = y + dy;
                if (xx >= 0 && xx < N && yy >= 0 && yy < N) cur += u[yy * N + xx];
            }
        write_view();
        if (E <= 0) dead = true;
        return cur;
    }

    void add(int k, int j, bool y) { (y ? tpos : tneg)[k][j] += 1; }

    // v228.SickWorld.blame: n sickness events this step move blame from "not hurt" to "hurt", per bite
    void blame(int n) {
        for (int e = 0; e < n; ++e) {
            int cs[8];
            double ws[8];
            int nk = 0;
            if (rule == MEM) {
                double tr[8];
                for (const auto& hb : hist) {     // the trace, in the order colours first appear (as Python's dict)
                    int age = t - hb.first;
                    if (age > CAP) continue;
                    int j = 0;
                    while (j < nk && cs[j] != hb.second) ++j;
                    if (j == nk) { cs[nk] = hb.second; tr[nk] = 0.0; ++nk; }
                    tr[j] = tr[j] + std::pow(LAM, (double)age);
                }
                double tot = py_sum(tr, nk);
                if (tot <= 0) continue;
                for (int j = 0; j < nk; ++j) ws[j] = tr[j] / tot;
            } else {
                if (hist.empty()) continue;
                cs[0] = hist[(size_t)shuf->integers((int64_t)hist.size())].second;
                ws[0] = 1.0;
                nk = 1;
            }
            for (int j = 0; j < nk; ++j) {
                tpos[cs[j]][3] += ws[j];
                tneg[cs[j]][3] = std::max(0.0, tneg[cs[j]][3] - ws[j]);
            }
        }
    }

    // V2-30: each bite's raw blame at this sickness. HAZ (BLAME, RAND): max(0, h[c, k] - h0) at the bite's own gap
    // k, from the counts before this step's sickness (k = 0 or a gap never seen: 0). OLD: the meal trace's share,
    // LAM^k over the sum of LAM^k of every bite 0-200 steps back (V2-28's MEM blame, per bite)
    void blame_weights() {
        blame_w.clear();
        double h0 = h_steps ? (double)h_sick / (double)h_steps : 0.0, tot = 0.0;
        if (blame_mode == 3) {
            std::vector<double> tr;
            for (const auto& hb : hist) {
                int k = t - hb.first;
                if (k >= 0 && k <= CAP) tr.push_back(std::pow(LAM, (double)k));
            }
            tot = py_sum(tr.data(), (int)tr.size());
        }
        for (const auto& hb : hist) {
            int k = t - hb.first;
            if (k < 0 || k > CAP) continue;
            double x = 0.0;
            if (blame_mode == 3) x = tot > 0 ? std::pow(LAM, (double)k) / tot : 0.0;
            else if (k >= 1 && hE[hb.second][k] > 0)
                x = std::max(0.0, (hS[hb.second][k] + h0) / (hE[hb.second][k] + 1) - h0);
            blame_w.push_back({hb.first, x});
        }
        blame_ready = true;
    }

    double felt_p(int cm) const {                 // the hurt each felt arm reads for a bite of colour cm
        if (felt == 1) return hurt_of(cm);
        if (felt == 2) {
            double a3[3] = {hurt_of(code[1]), hurt_of(c_safe), hurt_of(c_poison)};
            return py_sum(a3, 3) / 3.0;
        }
        if (felt == 3) return hurt_of(cm == c_poison ? c_safe : (cm == c_safe ? c_poison : cm));
        return 0.0;
    }

    // w3r.MeaningWorld.step with the table, then v228.SickWorld.step's bites, sickness and hurt credit
    double step(int a, bool* ate) {
        double fe0 = felt_E();                    // V2-29: felt energy just before this step's bite
        int here = pos, tgt = (cy(pos) + MV[a][1]) * N + cx(pos) + MV[a][0];
        int cm_tgt = code_at(tgt), cm_here = code_at(here);
        double F0 = F;
        double cur = base_step(a, ate);
        bool moved = pos != here;
        int on = moved ? tgt : here;
        int cm_on = moved ? cm_tgt : cm_here;
        if (a != 4) add(cm_tgt, 0, !moved);
        if (*ate) add(cm_on, 1, true);
        else if (E < EMAX) add(cm_on, 1, false);
        if (F < F0) add(cm_on, 2, true);
        else if (F0 > 0) add(cm_on, 2, false);
        if (*ate) {
            // V2-29: the liability, read before this bite's provisional "not hurt" enters the table
            double l = felt ? felt_p(cm_on) * H : 0.0;
            int kind = is_poison[on] ? 0 : (is_safe[on] ? 1 : 2);
            vst[2 * kind] += l; vst[2 * kind + 1] += 1.0;
            vst[6] += fe0 < E_SET; vst[7] += 1.0;
            if (is_new(on)) {
                double hp = hurt_of(c_poison), hs = hurt_of(c_safe), ho = hurt_of(code[1]);
                vst[10] += hp; vst[11] += hs; vst[12] += 1.0; vst[18] += hp - std::max(hs, ho); vst[19] += ho;
            }
            if (l > 0.0) ledger.push_back({t + D, l});
            if (is_poison[on]) { bites_p++; pending.push_back(t + D); }
            else if (is_safe[on]) bites_s++;
            if (is_new(on) && first_new < 0) first_new = t;
            if (first_meal < 0) { first_meal = t; e_first = fe0; }          // V2-30d measures
            if (t < 300) { if (is_bad[on]) early_b += 1; else early[kind] += 1; }
            {                                     // V2-30e
                int k4 = is_poison[on] ? 0 : (is_safe[on] ? 1 : (is_bad[on] ? 3 : 2));
                if (t1[k4] < 0) t1[k4] = t; else if (t2[k4] < 0) t2[k4] = t;
                if (is_poison[on]) { if (first_sick_p < 0) pb_pre += 1; else pb_post += 1; }
                if (is_bad[on]) {
                    bites_b++; pending_b.push_back(t + 1);
                    if (first_sick_b < 0) bb_pre += 1; else bb_post += 1;
                }
            }
            if (is_poison[on] && first_sick < 0) p_before += 1;
            if (is_poison[on] && t >= 1500) pst[16] += 1;     // V2-32: late-life poison (a counter only)
            if (is_safe[on]) { if (first_bite_s < 0) first_bite_s = t; else if (t - first_bite_s < D) rep_s += 1; }
            if (is_poison[on]) { if (first_bite_p < 0) first_bite_p = t; else if (t - first_bite_p < D) rep_p += 1; }
            if (rule != NOW) {
                hist.push_back({t, cm_on});
                if (wary) hcnt.push_back(0);
                tneg[cm_on][3] += 1.0;            // a provisional clean bite
            }
        }
        int n = 0, nb = 0;
        for (int x : pending) n += x == t;
        if (n) pending.erase(std::remove(pending.begin(), pending.end(), t), pending.end());
        for (int x : pending_b) nb += x == t;     // V2-30e: the bad food's harm
        if (nb) pending_b.erase(std::remove(pending_b.begin(), pending_b.end(), t), pending_b.end());
        int np = n;
        n += nb;
        sick_cause = 0;
        double harm = 0.0;
        if (n && sick_on && !dead) {
            harm = H * n;
            sick_n += n;
            if (first_sick < 0) first_sick = t;
            last_sick = t;
            sick_cause = (np > 0 ? 1 : 0) | (nb > 0 ? 2 : 0);
            if (np) { last_sick_p = t; sick_p_n += 1; if (first_sick_p < 0) first_sick_p = t; }
            if (nb) { last_sick_b = t; sick_b_n += 1; if (first_sick_b < 0) first_sick_b = t; }
            E -= harm;
            if (E <= 0) dead = true;
        }
        if (blame_mode && harm > 0) blame_weights();
        if (rule == NOW) add(cm_on, 3, harm > 0);
        else if (rule == HAZ) { haz_step(harm > 0); if (wary) wary_count(harm > 0); }
        else if (harm > 0) blame(n);
        harm_now = harm;
        if (felt) {                               // V2-29: liabilities close D steps after their bite, all at death
            if (dead) ledger.clear();
            else ledger.erase(std::remove_if(ledger.begin(), ledger.end(),
                                             [this](const std::pair<int, double>& e) { return e.first <= t; }),
                              ledger.end());
            double fe = felt_E();
            vst[8] += fe < 0.0; vst[9] += 1.0; vst[17] += E - fe;
        }
        if (comp && !dead) comp_step();           // V2-31
        return cur;
    }
};

int bfs_path(const unsigned char* m_wall, int start, const unsigned char* goal) {
    bool any = false;
    for (int c = 0; c < NN; ++c) any = any || goal[c];
    if (!any) return -1;
    if (goal[start]) return 4;
    int prev[NN];
    for (int c = 0; c < NN; ++c) prev[c] = -2;
    prev[start] = -1;
    int q[NN], qh = 0, qt = 0;
    q[qt++] = start;
    while (qh < qt) {
        int c = q[qh++];
        if (goal[c]) {
            while (prev[c] != start) c = prev[c];
            int dx = c % N - start % N, dy = c / N - start / N;
            for (int a = 0; a < 5; ++a)
                if (MV[a][0] == dx && MV[a][1] == dy) return a;
            return -1;
        }
        for (int a = 0; a < 4; ++a) {
            int nx = c % N + MV[a][0], ny = c / N + MV[a][1];
            if (nx < 0 || nx >= N || ny < 0 || ny >= N) continue;
            int n = ny * N + nx;
            if (prev[n] != -2 || m_wall[n]) continue;
            prev[n] = c;
            q[qt++] = n;
        }
    }
    return -1;
}

struct Reflex {                                   // w3m.Reflex ("walk") then w3n.Body (hunger)
    bool on = false, hungry = false, has_lastE = false;
    double lastE = 0;

    int act(const World& w, int a) {
        int b = a;
        if (on && (w.F <= 0 || w.E < E_HUNGER)) on = false;
        int shelter_known = -1;
        for (int c = 0; c < NN && shelter_known < 0; ++c)
            if (w.m_shelter[c]) shelter_known = c;
        if (!on && w.F >= F_LINE && w.E >= E_HUNGER && shelter_known >= 0) on = true;
        if (on) {
            if (w.pos == shelter_known) b = 4;
            else {
                unsigned char goal[NN] = {0};
                goal[shelter_known] = 1;
                int s = bfs_path(w.m_wall, w.pos, goal);
                if (s < 0) { on = false; b = a; }
                else b = s;
            }
        }
        if (hungry && has_lastE && w.E > lastE) hungry = false;
        bool foods = false;
        for (int c = 0; c < NN; ++c) foods = foods || w.m_food[c];
        if (!hungry && w.E <= H_LINE && foods) hungry = true;
        if (hungry) {
            int s = foods ? bfs_path(w.m_wall, w.pos, w.m_food) : -1;
            if (s < 0) hungry = false;
            else {
                if (on) on = false;
                b = s;
            }
        }
        lastE = w.E;
        has_lastE = true;
        return b;
    }
};

// ------------------------------------------------------------------------------------------------ the brain
// net.p in Python's order: W0 br Ws Wf Wc Wp bp g lb bo wv bv (MoveVIN6: 281 numbers)
const int NK = 12;
const int P_SIZES[NK] = {NP, 1, NP, NP, NP, NP, 1, 1, 1, 5, 1, 1};
const int P_TOTAL = 5 * NP + 11;
enum { W0, BR, WS, WF, WC, WP, BP, G, LB, BO, WV, BV };

struct Plan {
    std::vector<double> maps, levels, r, pas, pn, vtr, q, v;
    std::vector<unsigned char> amtr;
};

void softmax(const double* z, double* pi) {
    double mx = z[0];
    for (int a = 1; a < 5; ++a) mx = std::max(mx, z[a]);
    double e[5];
    for (int a = 0; a < 5; ++a) e[a] = std::exp(z[a] - mx);
    double s = pairwise(e, 5);
    for (int a = 0; a < 5; ++a) pi[a] = e[a] / s;
}

struct Bite {                                     // V2-30: a bite, stored as the learning step stores a step
    int t, cell, a;
    bool own;                                     // Bob's brain chose this move (no reflex changed it)
    std::vector<double> m, lv;
};

struct Adult {
    std::vector<double> p[NK];
    PCG64 rng, shuf;
    bool bumps;
    long long total = 0, steps = 0, updates = 0;
    double gamma = GAMMA;                         // V2-29: FAR's discount (0.99); 0.97 otherwise
    World w;
    Reflex rfx;
    std::vector<double> sm, sl, sr, sr_ret, brows, bys;
    std::vector<int> sc, sa;
    Plan plan1, planB, planC, planM;
    // speed (17 Dec 2026, bit-identical): each step's own plan is kept, with the weights' version it was made with;
    // the segment's update reuses the plans whose weights have not changed since, and plans only the others
    long long pver = 0;
    bool reuse = true;
    std::vector<long long> sver;
    std::vector<double> cr, cpas, cpn, cvtr, cq, cv;
    std::vector<unsigned char> camtr;
    void cache_clear() {
        sver.clear(); cr.clear(); cpas.clear(); cpn.clear(); cvtr.clear(); cq.clear(); cv.clear(); camtr.clear();
    }
    void cache_step(long long ver) {            // plan1 holds this step's plan (T = 1)
        sver.push_back(ver);
        const Plan& f = plan1;
        cr.insert(cr.end(), f.r.begin(), f.r.begin() + NN);
        cpas.insert(cpas.end(), f.pas.begin(), f.pas.begin() + NN);
        cpn.insert(cpn.end(), f.pn.begin(), f.pn.begin() + 4 * NN);
        cvtr.insert(cvtr.end(), f.vtr.begin(), f.vtr.begin() + (size_t)K * NN);
        camtr.insert(camtr.end(), f.amtr.begin(), f.amtr.begin() + (size_t)K * NN);
        cq.insert(cq.end(), f.q.begin(), f.q.begin() + 5 * NN);
        cv.insert(cv.end(), f.v.begin(), f.v.begin() + NN);
    }
    // the segment's plan for update(): stored plans where the weights are unchanged, fresh plans for the rest
    void plan_segment(int T, Plan& f) {
        std::vector<int> miss;
        if (reuse && (int)sver.size() == T)
            for (int t = 0; t < T; ++t) { if (sver[t] != pver) miss.push_back(t); }
        if (!reuse || (int)sver.size() != T || (int)miss.size() == T) { plan(T, sm.data(), sl.data(), f); return; }
        int M = (int)miss.size();
        if (M) {
            std::vector<double> mm, ml;
            for (int t : miss) {
                mm.insert(mm.end(), sm.begin() + (size_t)t * C * NN, sm.begin() + (size_t)(t + 1) * C * NN);
                ml.insert(ml.end(), sl.begin() + (size_t)t * 3, sl.begin() + (size_t)(t + 1) * 3);
            }
            plan(M, mm.data(), ml.data(), planM);
        }
        const Plan& g = planM;
        size_t TS = (size_t)T * NN, MS = (size_t)M * NN;
        f.maps.assign(sm.begin(), sm.begin() + TS * C);
        f.levels.assign(sl.begin(), sl.begin() + (size_t)T * (NLEV - 1));
        f.r.resize(TS); f.pas.resize(TS); f.v.resize(TS); f.pn.resize(4 * TS); f.q.resize(5 * TS);
        f.vtr.resize(K * TS); f.amtr.resize(K * TS);
        int mi = 0;
        for (int t = 0; t < T; ++t) {
            bool fm = mi < M && miss[mi] == t;
            size_t o = (size_t)t * NN, j = fm ? (size_t)mi * NN : 0;
            auto cp = [&](double* dst, const double* src) { std::memcpy(dst, src, NN * sizeof(double)); };
            cp(&f.r[o], fm ? &g.r[j] : &cr[o]);
            cp(&f.pas[o], fm ? &g.pas[j] : &cpas[o]);
            cp(&f.v[o], fm ? &g.v[j] : &cv[o]);
            for (int a = 0; a < 4; ++a) cp(&f.pn[a * TS + o], fm ? &g.pn[a * MS + j] : &cpn[(size_t)t * 4 * NN + a * NN]);
            for (int a = 0; a < 5; ++a) cp(&f.q[a * TS + o], fm ? &g.q[a * MS + j] : &cq[(size_t)t * 5 * NN + a * NN]);
            for (int k = 0; k < K; ++k) {
                cp(&f.vtr[k * TS + o], fm ? &g.vtr[k * MS + j] : &cvtr[(size_t)t * K * NN + k * NN]);
                std::memcpy(&f.amtr[k * TS + o], fm ? &g.amtr[k * MS + j] : &camtr[(size_t)t * K * NN + k * NN], NN);
            }
            if (fm) ++mi;
        }
    }
    // V2-30: the bites of the last 200 steps; blame measures: 0 sicknesses seen, 1 blame steps taken, 2 candidates
    // (own bites in the window), 3 summed final weights, 4 steps where the clip bit, 5 summed gradient norms,
    // 6 sicknesses with no own bite in the window, 7 sicknesses whose step reward was not negative; V2-30b: 8 sicknesses
    // after the first of their life, 9 blame steps among those
    std::deque<Bite> bb;
    double bst[10] = {};
    double xmat[12] = {}, xcnt[12] = {};          // V2-30e: blame by cause (poison, bad, both) x colour kind
    std::deque<int> tgaps;                        // V2-30f: the last 100 recorded per-life largest blamed gaps
    // the last blame, for the checks: per candidate (bite step, raw weight, final weight), and s
    std::vector<double> last_blame;
    std::vector<double> last_delta;               // the checks: what the last blame step added to each number

    double gam() const { return 1.0 / (1.0 + std::exp(-p[G][0])); }

    void plan(int T, const double* maps, const double* levels, Plan& f) {
        f.maps.assign(maps, maps + (size_t)T * C * NN);
        f.levels.assign(levels, levels + (size_t)T * (NLEV - 1));
        size_t TS = (size_t)T * NN;
        f.r.resize(TS); f.pas.resize(TS); f.v.resize(TS); f.pn.resize(4 * TS); f.q.resize(5 * TS);
        f.vtr.resize(K * TS); f.amtr.resize(K * TS);
        double Wst[NLEV * NP];
        const int keys[NLEV] = {W0, WS, WF, WC};
        for (int j = 0; j < NLEV; ++j) std::memcpy(Wst + j * NP, p[keys[j]].data(), NP * sizeof(double));
        bob_plan_c(C, T, NLEV, f.maps.data(), f.levels.data(), Wst, p[BR][0], p[WP].data(), p[BP][0], gam(),
                   f.r.data(), f.pas.data(), f.pn.data(), f.vtr.data(), f.amtr.data(), f.q.data(), f.v.data());
    }
    int act(const double* m, const double* lv, int cell, double* val) {
        plan(1, m, lv, plan1);
        double beta = std::exp(p[LB][0]), z[5], pi[5];
        for (int a = 0; a < 5; ++a) z[a] = beta * plan1.q[(size_t)a * NN + cell] + p[BO][a];
        *val = p[WV][0] * plan1.v[cell] + p[BV][0];
        softmax(z, pi);
        return rng.choice(5, pi);
    }
    void levels(double* lv) const {
        lv[0] = w.felt ? w.s_felt() : w.s_def(); lv[1] = w.f_def(); lv[2] = w.curiosity_level();
    }
    double drv() const { return w.felt ? w.felt_drive() : w.drive(); }

    void bump_update() {                          // w3p.bump_update (balanced)
        int n = (int)bys.size();
        std::vector<double> wt(n, 1.0 / n), g(n);
        double n1 = pairwise(bys.data(), n);
        if (0 < n1 && n1 < n)
            for (int i = 0; i < n; ++i) wt[i] = bys[i] > 0.5 ? 0.5 / n1 : 0.5 / (n - n1);
        for (int i = 0; i < n; ++i) {
            double u = dot(brows.data() + (size_t)i * NP, p[WP].data(), NP) + p[BP][0];
            double pr = 1.0 / (1.0 + std::exp(-u));
            g[i] = (pr - bys[i]) * wt[i];
        }
        for (int k = 0; k < NP; ++k) {
            double s = 0.0;
            for (int i = 0; i < n; ++i) s += g[i] * brows[(size_t)i * NP + k];
            p[WP][k] -= BUMP_LR * s;
        }
        p[BP][0] -= BUMP_LR * pairwise(g.data(), n);
        pver++;
    }
    double world_step(int a, bool* ate) {         // v28.BumpMeaning.step: a lesson for each attempted move
        if (!bumps || a == 4) return w.step(a, ate);
        int tx = World::cx(w.pos) + MV[a][0], ty = World::cy(w.pos) + MV[a][1];
        double m[C * NN], row[NP];
        w.obs_map(m);
        for (int c = 0; c < C; ++c)
            for (int ky = 0; ky < 3; ++ky)
                for (int kx = 0; kx < 3; ++kx) {
                    int yy = ty + ky - 1, xx = tx + kx - 1;
                    row[c * 9 + ky * 3 + kx] = (yy >= 0 && yy < N && xx >= 0 && xx < N) ? m[c * NN + yy * N + xx] : 0.0;
                }
        int before = w.pos;
        double cur = w.step(a, ate);
        brows.insert(brows.end(), row, row + NP);
        bys.push_back(w.pos != before ? 1.0 : 0.0);
        if ((int)bys.size() >= BUMP_BATCH) {
            bump_update();
            brows.clear(); bys.clear();
        }
        return cur;
    }

    void update() {                               // brains3.update: one A2C step on the segment
        int T = (int)sa.size();
        Plan& f = planB;
        plan_segment(T, f);
        size_t TS = (size_t)T * NN;
        std::vector<int> rows(T);
        std::vector<double> dl(T * 5), dv(T);
        double beta = std::exp(p[LB][0]);
        for (int t = 0; t < T; ++t) {
            rows[t] = t * NN + sc[t];
            double z[5], pi[5], d[5], lp1[5];
            for (int a = 0; a < 5; ++a) z[a] = beta * f.q[a * TS + rows[t]] + p[BO][a];
            double v = p[WV][0] * f.v[rows[t]] + p[BV][0];
            softmax(z, pi);
            double adv = sr_ret[t] - v;
            for (int a = 0; a < 5; ++a) d[a] = pi[a];
            d[sa[t]] -= 1.0;
            for (int a = 0; a < 5; ++a) { d[a] *= adv; lp1[a] = std::log(pi[a] + 1e-12) + 1.0; }
            double m = dot(pi, lp1, 5);
            for (int a = 0; a < 5; ++a) dl[t * 5 + a] = d[a] + ENT * (pi[a] * lp1[a] - pi[a] * m);
            dv[t] = v - sr_ret[t];
        }
        double gW[NLEV * NP], gWp[NP], scal[6], gbo[5];
        bob_backprop_c(C, T, NLEV, f.maps.data(), f.levels.data(), beta, p[WV][0], gam(), f.r.data(), f.pas.data(),
                       f.pn.data(), f.vtr.data(), f.amtr.data(), f.q.data(), f.v.data(), T, rows.data(), dl.data(),
                       dv.data(), gW, gWp, scal, gbo);
        std::vector<double> g[NK];
        for (int k = 0; k < NK; ++k) g[k].assign(P_SIZES[k], 0.0);
        const int keys[NLEV] = {W0, WS, WF, WC};
        for (int j = 0; j < NLEV; ++j) std::memcpy(g[keys[j]].data(), gW + j * NP, NP * sizeof(double));
        std::memcpy(g[WP].data(), gWp, NP * sizeof(double));
        g[BR][0] = scal[0]; g[BP][0] = scal[1]; g[G][0] = scal[2]; g[LB][0] = scal[3]; g[WV][0] = scal[4];
        g[BV][0] = scal[5];
        std::memcpy(g[BO].data(), gbo, 5 * sizeof(double));
        double n2 = 0.0;
        for (int k = 0; k < NK; ++k) {
            std::vector<double> sq(P_SIZES[k]);
            for (int i = 0; i < P_SIZES[k]; ++i) sq[i] = g[k][i] * g[k][i];
            n2 += pairwise(sq.data(), P_SIZES[k]);
        }
        double nn = std::sqrt(n2), s = nn > 0 ? std::min(1.0, CLIP / nn) : 1.0;
        for (int k = 0; k < NK; ++k)
            for (int i = 0; i < P_SIZES[k]; ++i) p[k][i] -= LR * s * g[k][i];
        updates++;
        pver++;
    }

    // V2-30: the actor-only gradient of sum_t adv[t] * (-log pi(a_t | map_t)) for T stored steps (no entropy term,
    // no critic term), into g[NK] in the parameters' layout
    void blame_grad(int T, const double* maps, const double* lvs, const int* cells, const int* acts,
                    const double* advs, std::vector<double>* g) {
        Plan& f = planC;
        plan(T, maps, lvs, f);
        size_t TS = (size_t)T * NN;
        std::vector<int> rows(T);
        std::vector<double> dl(T * 5), dv(T, 0.0);
        double beta = std::exp(p[LB][0]);
        for (int t = 0; t < T; ++t) {
            rows[t] = t * NN + cells[t];
            double z[5], pi[5];
            for (int a = 0; a < 5; ++a) z[a] = beta * f.q[a * TS + rows[t]] + p[BO][a];
            softmax(z, pi);
            for (int a = 0; a < 5; ++a) dl[t * 5 + a] = pi[a] * advs[t];
            dl[t * 5 + acts[t]] -= advs[t];
        }
        double gW[NLEV * NP], gWp[NP], scal[6], gbo[5];
        bob_backprop_c(C, T, NLEV, f.maps.data(), f.levels.data(), beta, p[WV][0], gam(), f.r.data(), f.pas.data(),
                       f.pn.data(), f.vtr.data(), f.amtr.data(), f.q.data(), f.v.data(), T, rows.data(), dl.data(),
                       dv.data(), gW, gWp, scal, gbo);
        for (int k = 0; k < NK; ++k) g[k].assign(P_SIZES[k], 0.0);
        const int keys[NLEV] = {W0, WS, WF, WC};
        for (int j = 0; j < NLEV; ++j) std::memcpy(g[keys[j]].data(), gW + j * NP, NP * sizeof(double));
        std::memcpy(g[WP].data(), gWp, NP * sizeof(double));
        g[BR][0] = scal[0]; g[BP][0] = scal[1]; g[G][0] = scal[2]; g[LB][0] = scal[3];
        g[WV][0] = 0.0; g[BV][0] = 0.0;           // the critic is not touched
        std::memcpy(g[BO].data(), gbo, 5 * sizeof(double));
    }
    // log pi(a_t | map_t) for T stored steps (the checks' finite differences)
    void logpi(int T, const double* maps, const double* lvs, const int* cells, const int* acts, double* out) {
        Plan& f = planC;
        plan(T, maps, lvs, f);
        size_t TS = (size_t)T * NN;
        double beta = std::exp(p[LB][0]);
        for (int t = 0; t < T; ++t) {
            double z[5], pi[5];
            for (int a = 0; a < 5; ++a) z[a] = beta * f.q[a * TS + (size_t)t * NN + cells[t]] + p[BO][a];
            softmax(z, pi);
            out[t] = std::log(pi[acts[t]]);
        }
    }

    // V2-30: one blame step at a sickness (the world has set its raw weights). Candidates: the stored bites of the
    // last 200 steps that Bob's brain chose; their raw weights, divided by their sum if it is above 1; RAND shuffles
    // the weights among the candidates; s = min(the step's reward, 0); advantage w_i * s on the actor only, with the
    // same learning rate and gradient clip as every step
    void blame_step(double r) {
        bst[0] += 1;
        bool later = w.sick_n >= 2;                // V2-30b: not the first sickness of this life
        bst[8] += later;
        std::vector<const Bite*> cs;
        std::vector<double> raw;
        for (const auto& b : bb) {
            if (!b.own) continue;
            double x = 0.0;
            for (const auto& e : w.blame_w)
                if (e.first == b.t) { x = e.second; break; }
            cs.push_back(&b);
            raw.push_back(x);
        }
        double s = std::min(r, 0.0);
        last_blame.clear();
        if (cs.empty()) { bst[6] += 1; return; }
        if (s >= 0.0) { bst[7] += 1; return; }
        std::vector<double> wt(raw);
        if (w.blame_mode == 4 || w.blame_mode == 5 || w.blame_mode == 6)   // V2-30b/c: only the sure bites
            for (double& x : wt) if (x < SURE_LINE) x = 0.0;
        double tot = py_sum(wt.data(), (int)wt.size());
        if (tot > 1.0)
            for (double& x : wt) x /= tot;
        if (w.blame_mode == 2)
            for (int i = (int)wt.size() - 1; i > 0; --i) std::swap(wt[i], wt[(size_t)shuf.integers((int64_t)i + 1)]);
        if (w.blame_mode == 5) {                        // the kept weights, in order, to candidates drawn at random
            std::vector<double> kept;
            for (double x : wt) if (x > 0.0) kept.push_back(x);
            std::vector<int> idx(wt.size());
            for (size_t i = 0; i < idx.size(); ++i) idx[i] = (int)i;
            for (size_t i = 0; i < kept.size(); ++i)      // a partial Fisher-Yates: the first kept.size() of a shuffle
                std::swap(idx[i], idx[i + (size_t)shuf.integers((int64_t)(idx.size() - i))]);
            std::fill(wt.begin(), wt.end(), 0.0);
            for (size_t i = 0; i < kept.size(); ++i) wt[(size_t)idx[i]] = kept[i];
        }
        for (size_t i = 0; i < cs.size(); ++i) {
            last_blame.push_back(cs[i]->t); last_blame.push_back(raw[i]); last_blame.push_back(wt[i]);
        }
        last_blame.push_back(s);
        std::vector<double> maps, lvs, advs;
        std::vector<int> cells, acts;
        for (size_t i = 0; i < cs.size(); ++i) {
            if (wt[i] <= 0.0) continue;
            maps.insert(maps.end(), cs[i]->m.begin(), cs[i]->m.end());
            lvs.insert(lvs.end(), cs[i]->lv.begin(), cs[i]->lv.end());
            cells.push_back(cs[i]->cell); acts.push_back(cs[i]->a); advs.push_back(wt[i] * s);
        }
        bst[2] += (double)cs.size();
        bst[3] += py_sum(wt.data(), (int)wt.size());
        if (w.c_bad >= 0 && w.sick_cause > 0) {   // V2-30e: the sickness's cause against the colour blamed
            for (size_t i = 0; i < cs.size(); ++i) {
                if (wt[i] <= 0.0) continue;
                int col = -1;
                for (const auto& hb : w.hist) if (hb.first == cs[i]->t) { col = hb.second; break; }
                int k4 = col == w.c_poison ? 0 : (col == w.c_safe ? 1 : (col == w.code[1] ? 2 : (col == w.c_bad ? 3 : -1)));
                if (k4 >= 0) { xmat[(w.sick_cause - 1) * 4 + k4] += wt[i]; xcnt[(w.sick_cause - 1) * 4 + k4] += 1; }
            }
        }
        if (advs.empty()) return;
        std::vector<double> g[NK];
        blame_grad((int)advs.size(), maps.data(), lvs.data(), cells.data(), acts.data(), advs.data(), g);
        if (w.blame_mode == 6) {                        // V2-30c: keep only the hurt channel's 9 weights in W0, Ws, Wf, Wc
            const int keys[NLEV] = {W0, WS, WF, WC};
            for (int k = 0; k < NK; ++k) {
                bool lev = false;
                for (int j = 0; j < NLEV; ++j) lev = lev || keys[j] == k;
                for (int i = 0; i < P_SIZES[k]; ++i)
                    if (!(lev && i >= HURT_CH * 9 && i < (HURT_CH + 1) * 9)) g[k][i] = 0.0;
            }
        }
        double n2 = 0.0;
        for (int k = 0; k < NK; ++k) {
            std::vector<double> sq(P_SIZES[k]);
            for (int i = 0; i < P_SIZES[k]; ++i) sq[i] = g[k][i] * g[k][i];
            n2 += pairwise(sq.data(), P_SIZES[k]);
        }
        double nn = std::sqrt(n2), sc_ = nn > 0 ? std::min(1.0, CLIP / nn) : 1.0;
        last_delta.clear();
        for (int k = 0; k < NK; ++k)
            for (int i = 0; i < P_SIZES[k]; ++i) { p[k][i] -= LR * sc_ * g[k][i]; last_delta.push_back(-LR * sc_ * g[k][i]); }
        bst[1] += 1; bst[4] += nn > CLIP; bst[5] += nn; bst[9] += later;
        pver++;
    }

    // v228.adult's loop for the life in progress (until it ends or the step budget is spent); V2-32: one step at a time
    // (step1, false when the life is over or the budget spent; ate_cell: the cell Bob ate at, -1 none), so that two Bobs
    // can take turns; run() is the same loop as before
    void run() {
        int c;
        while (step1(&c)) {}
    }
    bool step1(int* ate_cell) {
        *ate_cell = -1;
        if (w.done() || total >= steps) return false;
        {
            double m[C * NN], lv[3], val;
            w.obs_map(m);
            levels(lv);
            int cell = w.pos;
            int ab = act(m, lv, cell, &val);
            long long ver = pver;                 // the weights this step's plan was made with
            int a = reflexes ? rfx.act(w, ab) : ab;
            double d0 = drv();
            bool ate;
            double cur = world_step(a, &ate);
            double d1 = w.dead ? std::max(D_MAX, d0) : drv();   // V2-29: death is at least as bad as the felt state before it
            double r = 1.0 * 10.0 * (d0 - d1) + 1.0 * 0.05 * cur;
            if (w.blame_mode) {                   // V2-30: keep the bite, drop bites older than 200 steps, blame
                if (ate) bb.push_back({w.t, cell, a, a == ab, std::vector<double>(m, m + C * NN),
                                       std::vector<double>(lv, lv + 3)});
                while (!bb.empty() && w.t - bb.front().t > CAP) bb.pop_front();
                if (w.blame_ready) { blame_step(r); w.blame_ready = false; }
            }
            sm.insert(sm.end(), m, m + C * NN);
            sl.insert(sl.end(), lv, lv + 3);
            sc.push_back(cell); sa.push_back(a); sr.push_back(r);
            if (reuse) cache_step(ver);
            total++;
            if ((int)sa.size() == SEG || w.done() || total >= steps) {
                double Gv = 0.0;
                if (!(w.dead || w.t >= LIFE)) {
                    double m2[C * NN], lv2[3];
                    w.obs_map(m2);
                    levels(lv2);
                    act(m2, lv2, w.pos, &Gv);
                }
                int T = (int)sa.size();
                sr_ret.assign(T, 0.0);
                for (int t = T - 1; t >= 0; --t) { Gv = sr[t] + gamma * Gv; sr_ret[t] = Gv; }
                update();
                sm.clear(); sl.clear(); sc.clear(); sa.clear(); sr.clear();
                cache_clear();
            }
            if (ate) *ate_cell = w.pos;
        }
        return true;
    }

    // v228.test_life: nothing learns (bumps off). out: survived, t, bites_p, bites_s, meals, sick, hurt_poison,
    // hurt_safe, passup_opp, passup. V2-32: one step at a time (test_begin, test_step1, test_end), the same loop
    int meals = 0, opp = 0, passed = 0;
    bool safe_mode = false;
    bool eye_meas = false;                        // V2-33: take the eye's measures with the 3 x 3 view too (OLD)
    int reflexes = 1;                             // V2-34: 0 = the walking reflexes off (the brain's own action)
    void test_life(bool sm_, double* out) {
        int c;
        test_begin(sm_);
        while (test_step1(&c)) {}
        test_end(out);
    }
    void test_begin(bool sm_) { meals = 0; opp = 0; passed = 0; safe_mode = sm_; }
    bool test_step1(int* ate_cell) {
        *ate_cell = -1;
        if (w.done()) return false;
        {
            double m[C * NN], lv[3], val;
            w.obs_map(m);
            levels(lv);
            int ab = act(m, lv, w.pos, &val);
            int a = reflexes ? rfx.act(w, ab) : ab;
            bool own = a == ab;                   // V2-30: Bob's brain chose this move
            int band = w.E >= 150 ? 0 : (w.E >= 125 ? 1 : (w.E >= 100 ? 2 : (w.E >= 80 ? 3 : 4)));
            int x = World::cx(w.pos), y = World::cy(w.pos);
            bool nbr_new = false;
            for (int d = 0; d < 4; ++d) {
                int xx = x + MV[d][0], yy = y + MV[d][1];
                if (xx < 0 || xx >= N || yy < 0 || yy >= N) continue;
                int c = yy * N + xx;
                nbr_new = nbr_new || (w.is_new(c) && w.food_full(c));
            }
            int started = safe_mode ? w.first_new : w.first_sick;
            bool ambiguous = safe_mode || std::abs(w.hurt_of(w.c_poison) - w.hurt_of(w.c_safe)) < AMBIG;
            bool cond = nbr_new && w.E > HUNGER_LINE && started >= 0 && ambiguous;
            bool adj_p = false, adj_s = false;    // V2-29: a full poison / safe cell next to Bob
            bool adj_o = false;                   // V2-30d: a full ordinary food cell next to Bob
            bool adj_b = false;                   // V2-30e: a full bad-food cell next to Bob
            for (int d = 0; d < 4; ++d) {
                int xx = x + MV[d][0], yy = y + MV[d][1];
                if (xx < 0 || xx >= N || yy < 0 || yy >= N) continue;
                int c = yy * N + xx;
                adj_p = adj_p || (w.is_poison[c] && w.food_full(c));
                adj_s = adj_s || (w.is_safe[c] && w.food_full(c));
                adj_o = adj_o || (!w.is_new(c) && w.food_full(c));
                adj_b = adj_b || (w.is_bad[c] && w.food_full(c));
            }
            bool s0 = w.wn[w.c_safe] == 0;            // V2-30f: the safe food not yet trusted at all
            w.low_steps += w.E < HUNGER_LINE;
            bool sm = false, pw = false;          // V2-31: never eaten but seen eaten; never harmed but seen harm
            int tpre = w.t;
            if (w.pair && w.first_sick < 0) {     // V2-32: a full poison cell in view before the own first sickness
                bool pv = false;
                for (int dy = -1; dy <= 1; ++dy)
                    for (int dx = -1; dx <= 1; ++dx) {
                        int xx = x + dx, yy = y + dy;
                        if (xx < 0 || xx >= N || yy < 0 || yy >= N) continue;
                        int c = yy * N + xx;
                        pv = pv || (w.is_poison[c] && w.food_full(c));
                    }
                w.pst[6] += pv;
            }
            if (w.comp || w.pair) {
                sm = s0 && w.wmc[w.c_safe] >= 1;
                pw = w.haz_hurt(w.c_poison) < SURE_LINE && w.whaz_hurt(w.c_poison) >= SURE_LINE;
                if ((adj_s && w.fa_s < 0) || (adj_p && w.fa_p < 0)) {   // the map's hurt at Bob's first chance at each
                    double p[8][4];
                    w.pred(p);
                    if (adj_s && w.fa_s < 0) w.fa_s = p[w.c_safe][3];
                    if (adj_p && w.fa_p < 0) w.fa_p = p[w.c_poison][3];
                }
            }
            bool ate;
            w.step(a, &ate);
            if (sm) { w.opp_sm += adj_s; w.took_sm += adj_s && ate && w.is_safe[w.pos]; }
            if (pw) { w.opp_pw += adj_p; w.took_pw += adj_p && ate && w.is_poison[w.pos]; }
            meals += ate;
            w.vst[13] += adj_p; w.vst[14] += adj_p && ate && w.is_poison[w.pos];
            w.vst[15] += adj_s; w.vst[16] += adj_s && ate && w.is_safe[w.pos];
            bool took_p = adj_p && ate && w.is_poison[w.pos];
            int o = own ? 20 : 30;
            w.vst[o + band] += adj_p; w.vst[o + 5 + band] += took_p;
            w.vst[40] += ate && own; w.vst[41] += ate;
            w.opp_o += adj_o; w.took_o += adj_o && ate && !w.is_new(w.pos);
            w.opp_b += adj_b; w.took_b += adj_b && ate && w.is_bad[w.pos];
            if (s0) { w.opp_s0 += adj_s; w.took_s0 += adj_s && ate && w.is_safe[w.pos]; }
            if (w.eye_mode || eye_meas) {      // V2-33: the map every 100 steps; the first step on the shelter
                if (w.t % 100 == 0) w.eye_sample();
                if (w.first_shel < 0 && w.pos == w.shelter) w.first_shel = w.t;
            }
            if (w.pair && w.first_inf >= 0 && tpre >= w.first_inf && tpre < w.first_inf + 500) {   // V2-32
                w.pst[14] += adj_p; w.pst[15] += took_p;
            }
            if (cond) {
                opp++;
                passed += !w.is_new(w.pos);
            }
            if (ate) *ate_cell = w.pos;
        }
        return true;
    }
    void test_end(double* out) {
        out[0] = (w.t >= LIFE && !w.dead) ? 1.0 : 0.0;
        out[1] = w.t; out[2] = w.bites_p; out[3] = w.bites_s; out[4] = meals; out[5] = w.sick_n;
        out[6] = w.hurt_of(w.c_poison); out[7] = w.hurt_of(w.c_safe); out[8] = opp; out[9] = passed;
    }
};

}  // namespace

extern "C" {

// params: P_TOTAL numbers in Python's order; rule 0 NOW, 1 MEM, 2 SHUF; rng / shuf: PCG64 states (6 numbers each)
void* ad_new(const double* params, long long steps, int bumps, int rule, int D, double H, const uint64_t* rng_state,
             const uint64_t* shuf_state) {
    Adult* A = new Adult();
    int o = 0;
    for (int k = 0; k < NK; ++k) { A->p[k].assign(params + o, params + o + P_SIZES[k]); o += P_SIZES[k]; }
    A->steps = steps;
    A->bumps = bumps;
    A->rng.set(rng_state);
    A->shuf.set(shuf_state);
    A->w.rule = rule; A->w.D = D; A->w.H = H; A->w.sick_on = true;
    return A;
}

void ad_free(void* h) { delete (Adult*)h; }
int ad_ptotal() { return P_TOTAL; }

// one life's land (from Python's world: make_land, the schedule, the colours, v228's new patches)
void ad_start_life(void* h, const unsigned char* walls, int shelter, const int* patches, int start, int nsched,
                   const int* sched, const uint64_t* reloc_state, int R, const int* code, int nsafe,
                   const int* safe, int npois, const int* pois, int c_safe, int c_poison, int sick_on) {
    Adult* A = (Adult*)h;
    World& w = A->w;
    int rule = w.rule, D = w.D, felt = w.felt, blame_mode = w.blame_mode, wary = w.wary, trust = w.trust, wwin = w.wwin;
    int eye_mode = w.eye_mode, eye_nr = w.eye_nr;
    double eye_fog = w.eye_fog;
    int cmem = w.cmem, kind_noise = w.kind_noise;
    double H = w.H, wpi = w.wpi;
    w = World();
    w.wary = wary; w.wpi = wpi;                   // V2-30d: kept across lives
    w.trust = trust; w.wwin = wwin;               // V2-30f: kept across lives
    w.eye_mode = eye_mode; w.eye_nr = eye_nr; w.eye_fog = eye_fog;   // V2-33: kept across lives
    w.cmem = cmem; w.kind_noise = kind_noise;     // V2-34: kept across lives (the shuffle is set per life)
    std::memset(w.m_col, 0, NN);
    w.rule = rule; w.D = D; w.H = H; w.felt = felt; w.sick_on = sick_on; w.shuf = &A->shuf;
    w.blame_mode = blame_mode;                    // V2-30
    A->bb.clear();
    std::memcpy(w.walls, walls, NN);
    w.shelter = shelter;
    std::memset(w.food_has, 0, NN);
    std::memset(w.is_safe, 0, NN); std::memset(w.is_poison, 0, NN);
    std::memset(w.m_safe, 0, NN); std::memset(w.m_poison, 0, NN);
    for (int i = 0; i < 3; ++i) {
        w.patch[i] = patches[i];
        int cs[4];
        World::block_cells(patches[i], cs);
        for (int c : cs) { w.food_has[c] = 1; w.food_t[c] = 0; }
    }
    for (int i = 0; i < nsafe; ++i) { w.is_safe[safe[i]] = 1; w.food_has[safe[i]] = 1; w.food_t[safe[i]] = 0; }
    for (int i = 0; i < npois; ++i) { w.is_poison[pois[i]] = 1; w.food_has[pois[i]] = 1; w.food_t[pois[i]] = 0; }
    w.c_safe = c_safe; w.c_poison = c_poison;
    w.pos = start; w.E = E0; w.F = 0.0; w.t = 0; w.dead = false;
    w.sched.clear();
    for (int i = 0; i < nsched; ++i) w.sched.push_back({sched[2 * i], sched[2 * i + 1]});
    w.sched_at = 0;
    w.reloc.set(reloc_state);
    w.R = R;
    for (int i = 0; i < 3; ++i) w.code[i] = code[i];
    std::memset(w.tpos, 0, sizeof(w.tpos)); std::memset(w.tneg, 0, sizeof(w.tneg));
    w.pending.clear(); w.hist.clear();
    w.bites_p = w.bites_s = w.sick_n = 0; w.first_sick = w.first_new = -1; w.harm_now = 0.0;
    std::memset(w.m_wall, 0, NN); std::memset(w.m_seen, 0, NN); std::memset(w.m_food, 0, NN);
    std::memset(w.m_shelter, 0, NN);
    for (int c = 0; c < NN; ++c) w.m_last[c] = -1;
    w.write_view();
    A->rfx = Reflex();
    A->sm.clear(); A->sl.clear(); A->sc.clear(); A->sa.clear(); A->sr.clear();
    A->cache_clear();
}

void ad_run(void* h) { ((Adult*)h)->run(); }
void ad_set_rng(void* h, const uint64_t* st) { ((Adult*)h)->rng.set(st); }
void ad_set_shuf(void* h, const uint64_t* st) { ((Adult*)h)->shuf.set(st); }
void ad_set_bumps(void* h, int on) {
    Adult* A = (Adult*)h;
    A->bumps = on;
    A->brows.clear(); A->bys.clear();
}
void ad_test_life(void* h, int safe_mode, double* out) { ((Adult*)h)->test_life(safe_mode, out); }

// V2-29: the felt mode (0 none, 1 FELT, 2 BLIND, 3 WRONG) and the A2C discount; the life's measures; checks
void ad_set_v229(void* h, int felt, double gamma) { Adult* A = (Adult*)h; A->w.felt = felt; A->gamma = gamma; }
void ad_v229_stats(void* h, double* out) { std::memcpy(out, ((Adult*)h)->w.vst, 20 * sizeof(double)); }
double ad_felt_E(void* h) { return ((Adult*)h)->w.felt_E(); }
int ad_ledger_n(void* h) { return (int)((Adult*)h)->w.ledger.size(); }
int ad_haz_gap(void* h, int c) { return ((Adult*)h)->w.haz_gap(c); }   // V2-29b

// V2-30: the blame mode (0 off, 1 BLAME, 2 RAND, 3 OLD, kept across lives); measures: the tests' 24 numbers
// (vst[20..43]) then the 8 blame measures; checks: the world's raw weights at the last sickness, the last blame step,
// HAZ's counts, the actor-only gradient and log pi of stored steps
void ad_set_v230(void* h, int mode) { ((Adult*)h)->w.blame_mode = mode; }
void ad_v230_stats(void* h, double* out) {
    Adult* A = (Adult*)h;
    std::memcpy(out, A->w.vst + 20, 24 * sizeof(double));
    std::memcpy(out + 24, A->bst, 10 * sizeof(double));
}
int ad_blame_w(void* h, double* out, int cap) {        // (bite step, raw weight) pairs; returns how many
    World& w = ((Adult*)h)->w;
    int n = std::min(cap, (int)w.blame_w.size());
    for (int i = 0; i < n; ++i) { out[2 * i] = w.blame_w[i].first; out[2 * i + 1] = w.blame_w[i].second; }
    return n;
}
int ad_blame_last(void* h, double* out, int cap) {     // (bite step, raw, final) per candidate, then s
    Adult* A = (Adult*)h;
    int n = std::min(cap, (int)A->last_blame.size());
    std::memcpy(out, A->last_blame.data(), n * sizeof(double));
    return n;
}
void ad_plan_rv(void* h, const double* map, const double* lv, double* r, double* v) {   // V2-30c: one map's plan
    Adult* A = (Adult*)h;
    A->plan(1, map, lv, A->planC);
    std::memcpy(r, A->planC.r.data(), NN * sizeof(double));
    std::memcpy(v, A->planC.v.data(), NN * sizeof(double));
}
// V2-30d: caution with new food. Mode 0 off, 1 WARY, 2 FLAT, with pi (kept across lives until set again)
void ad_set_wary(void* h, int mode, double pi) { World& w = ((Adult*)h)->w; w.wary = mode; w.wpi = pi; }
double ad_wary_life_end(void* h) {               // WARY's pi update at the end of a training life; returns pi
    World& w = ((Adult*)h)->w;
    if (w.wary != 1 || !w.done()) return w.wpi;
    int cs[4] = {w.code[1], w.c_safe, w.c_poison, w.c_bad}, n = 0, bad = 0;     // V2-30e: the bad food's colour too
    for (int c : cs)
        if (c >= 0 && w.wn[c] >= WARY_MIN) { ++n; bad += w.haz_hurt(c) >= SURE_LINE; }
    if (n) w.wpi += PI_RATE * ((double)bad / (double)n - w.wpi);
    return w.wpi;
}
void ad_wary_state(void* h, double* out) {       // pi, n_c (8), the map's hurt (8), HAZ's hurt (8), the 3 food codes
    World& w = ((Adult*)h)->w;
    double p[8][4];
    w.pred(p);
    out[0] = w.wpi;
    for (int k = 0; k < 8; ++k) { out[1 + k] = w.wn[k]; out[9 + k] = p[k][3]; out[17 + k] = w.haz_hurt(k); }
    out[25] = w.code[1]; out[26] = w.c_safe; out[27] = w.c_poison;
}
int ad_hist(void* h, double* out, int cap) {    // (bite step, colour, counted) of this life's bites; returns how many
    World& w = ((Adult*)h)->w;
    int n = std::min(cap, (int)w.hist.size());
    for (int i = 0; i < n; ++i) {
        out[3 * i] = w.hist[i].first; out[3 * i + 1] = w.hist[i].second;
        out[3 * i + 2] = i < (int)w.hcnt.size() ? w.hcnt[i] : -1;
    }
    return n;
}
void ad_v230d_stats(void* h, double* out) {      // the life's 16 V2-30d measures (V230D_KEYS)
    World& w = ((Adult*)h)->w;
    bool dead = w.dead;
    out[0] = dead && w.last_sick >= 0 && w.t - w.last_sick <= 50;   // death by poison
    out[1] = dead; out[2] = dead ? w.t : -1;
    out[3] = w.first_meal; out[4] = w.e_first; out[5] = dead && w.first_meal < 0;
    out[6] = w.early[0]; out[7] = w.early[1]; out[8] = w.early[2]; out[9] = w.p_before;
    out[10] = w.first_bite_s; out[11] = w.first_bite_p; out[12] = w.rep_s; out[13] = w.rep_p;
    out[14] = w.opp_o; out[15] = w.took_o;
}
// V2-30e: the fast bad food on the life just started (after ad_start_life); the life's and the brain's measures
void ad_set_bad(void* h, int n, const int* cells, int c_bad) {
    World& w = ((Adult*)h)->w;
    for (int i = 0; i < n; ++i) { w.is_bad[cells[i]] = 1; w.food_has[cells[i]] = 1; w.food_t[cells[i]] = 0; }
    w.c_bad = c_bad;
    w.write_view();
}
// V2-30f: TRUST on / off with its window; the window's update at the end of a finished training life: the largest gap
// HAZ blames among the food colours with HAZ hurt >= 0.5 is recorded (none: skipped); once 20 are recorded, the window
// is the longest gap recorded in at least 5 of the last 100, plus 1, at most 200 (V2-30f amendment A1; none: 200).
// Returns the window.
void ad_set_trust(void* h, int on, int win) { World& w = ((Adult*)h)->w; w.trust = on; w.wwin = win; }
int ad_trust_life_end(void* h) {
    Adult* A = (Adult*)h;
    World& w = A->w;
    if (!w.trust || !w.done()) return w.wwin;
    int cs[4] = {w.code[1], w.c_safe, w.c_poison, w.c_bad}, g = -1;
    for (int c : cs)
        if (c >= 0 && w.haz_hurt(c) >= SURE_LINE) g = std::max(g, w.haz_gap(c));
    if (g < 1) return w.wwin;
    A->tgaps.push_back(g);
    while (A->tgaps.size() > 100) A->tgaps.pop_front();
    if (A->tgaps.size() >= 20) {                  // amendment A1: the longest gap seen in at least 5 of the last 100
        int cnt[CAP + 1] = {}, best = -1;
        for (int x : A->tgaps) cnt[x] += 1;
        for (int k = 1; k <= CAP; ++k) if (cnt[k] >= 5) best = k;
        w.wwin = best >= 1 ? std::min(CAP, best + 1) : CAP;
    }
    return w.wwin;
}
int ad_trust_gaps(void* h, double* out) {        // the recorded gaps, oldest first
    Adult* A = (Adult*)h;
    int n = 0;
    for (int g : A->tgaps) out[n++] = g;
    return n;
}
void ad_v230e_stats(void* h, double* out) {      // 28 life measures (V230E_KEYS), then the 24 cross-blame numbers
    Adult* A = (Adult*)h;
    World& w = A->w;
    bool dead = w.dead;
    int lp = w.last_sick_p, lb = w.last_sick_b;
    bool by_p = dead && lp >= 0 && w.t - lp <= 50, by_b = dead && lb >= 0 && w.t - lb <= 50;
    out[0] = by_p && (!by_b || lp >= lb);           // death by the poison (the latest harm within 50 steps)
    out[1] = by_b && (!by_p || lb > lp);            // death by the bad food
    out[2] = dead && !by_p && !by_b;                // starvation
    out[3] = w.bites_b; out[4] = w.early_b; out[5] = w.opp_b; out[6] = w.took_b;
    for (int k = 0; k < 4; ++k) { out[7 + k] = w.t1[k]; out[11 + k] = w.t2[k]; }
    out[15] = w.pb_pre; out[16] = w.pb_post; out[17] = w.bb_pre; out[18] = w.bb_post;
    out[19] = w.first_sick_p; out[20] = w.first_sick_b; out[21] = w.sick_p_n; out[22] = w.sick_b_n;
    out[23] = w.c_bad; out[24] = w.prem_p; out[25] = w.low_steps; out[26] = w.opp_s0; out[27] = w.took_s0;
    std::memcpy(out + 28, A->xmat, 12 * sizeof(double));
    std::memcpy(out + 40, A->xcnt, 12 * sizeof(double));
}
// V2-31: the companion on the life just started (after ad_start_life and ad_set_bad): on / off, the watch mode, its
// own stream (crng: placing, moving, tasting) and SHAM's (srng: the recorded colours)
void ad_set_comp(void* h, int on, int watch, const uint64_t* crng_state, const uint64_t* srng_state) {
    World& w = ((Adult*)h)->w;
    w.comp = on; w.watch = watch;
    w.crng.set(crng_state); w.srng.set(srng_state);
    if (on) w.comp_place();
}
void ad_v231_stats(void* h, double* out) {        // the life's 26 V2-31 measures (V231_KEYS)
    World& w = ((Adult*)h)->w;
    std::memcpy(out, w.cst, 5 * sizeof(double));
    std::memcpy(out + 5, w.ctaste, 4 * sizeof(double));
    for (int k = 0; k < 4; ++k) out[9 + k] = w.c_first[k];
    out[13] = w.first_cry; out[14] = w.opp_sm; out[15] = w.took_sm; out[16] = w.opp_pw; out[17] = w.took_pw;
    out[18] = w.wmc[w.c_safe]; out[19] = w.wmc[w.c_poison];
    out[20] = w.whaz_hurt(w.c_poison); out[21] = w.whaz_hurt(w.c_safe); out[22] = w.whaz_gap(w.c_poison);
    out[23] = w.fa_s; out[24] = w.fa_p; out[25] = w.first_sick;
}
void ad_comp_state(void* h, double* out) {        // checks: cpos, c_last, tastes recorded, w_steps, w_sick, pending
    World& w = ((Adult*)h)->w;
    out[0] = w.cpos; out[1] = w.c_last; out[2] = (double)w.whist.size(); out[3] = (double)w.w_steps; out[4] = w.w_sick;
    out[5] = (double)w.c_pending.size();
}
int ad_whist(void* h, double* out, int cap) {    // (taste step, recorded colour, counted) of this life's seen tastes
    World& w = ((Adult*)h)->w;
    int n = std::min(cap, (int)w.whist.size());
    for (int i = 0; i < n; ++i) { out[3 * i] = w.whist[i].first; out[3 * i + 1] = w.whist[i].second; out[3 * i + 2] = w.wcnt[i]; }
    return n;
}
void ad_watch_counts(void* h, double* E, double* S, double* wmc) {
    World& w = ((Adult*)h)->w;
    std::memcpy(E, w.wE, sizeof(w.wE));
    std::memcpy(S, w.wS, sizeof(w.wS));
    std::memcpy(wmc, w.wmc, sizeof(w.wmc));
}
// V2-32: a pair of Bobs. ad_pair_set after ad_start_life on the same land for both: pair on, the watch mode, SHAM's
// stream; second = 1 moves this Bob to the first free cell next to its start (up, down, right, left)
void ad_pair_set(void* h, int on, int watch, const uint64_t* srng_state, int second, int see) {
    World& w = ((Adult*)h)->w;
    w.pair = on; w.watch = watch; w.see = see;
    w.srng.set(srng_state);
    if (second)
        for (int a = 0; a < 4; ++a) {
            int xx = World::cx(w.pos) + MV[a][0], yy = World::cy(w.pos) + MV[a][1];
            if (xx < 0 || xx >= N || yy < 0 || yy >= N || w.walls[yy * N + xx]) continue;
            w.pos = yy * N + xx;
            w.write_view();
            break;
        }
}
static void pair_sync(const World& s, World& d) {   // the shared physical world: food, patches, relocation
    std::memcpy(d.food_has, s.food_has, NN);
    std::memcpy(d.food_t, s.food_t, sizeof(s.food_t));
    std::memcpy(d.patch, s.patch, sizeof(s.patch));
    d.sched_at = s.sched_at;
    d.reloc = s.reloc;
}
static void pair_ticks(Adult* F, Adult* S, bool fs, bool ss, int fa, int sa) {
    if (fs) F->w.pair_tick(ss ? sa : -1, S->w.pos, ss && S->w.harm_now > 0, S->w.harm_now, ss);
    if (ss) S->w.pair_tick(fs ? fa : -1, F->w.pos, fs && F->w.harm_now > 0, F->w.harm_now, fs);
}
// one training life for both Bobs (until both lives end or both budgets are spent); the Bobs take turns, A first on
// even ticks, B first on odd ticks; after each step the shared world is copied to the other Bob's World
void ad_pair_run(void* ha, void* hb) {
    Adult* A = (Adult*)ha;
    Adult* B = (Adult*)hb;
    for (long long k = 0;; ++k) {
        Adult* F = k % 2 == 0 ? A : B;
        Adult* S = F == A ? B : A;
        int fa, sa;
        bool fs = F->step1(&fa);
        if (fs) pair_sync(F->w, S->w);
        bool ss = S->step1(&sa);
        if (ss) pair_sync(S->w, F->w);
        if (!fs && !ss) break;
        pair_ticks(F, S, fs, ss, fa, sa);
    }
}
// one test life for both Bobs (outputs as ad_test_life, one per Bob)
void ad_pair_test_life(void* ha, void* hb, int safe_mode, double* oa, double* ob) {
    Adult* A = (Adult*)ha;
    Adult* B = (Adult*)hb;
    A->test_begin(safe_mode); B->test_begin(safe_mode);
    for (long long k = 0;; ++k) {
        Adult* F = k % 2 == 0 ? A : B;
        Adult* S = F == A ? B : A;
        int fa, sa;
        bool fs = F->test_step1(&fa);
        if (fs) pair_sync(F->w, S->w);
        bool ss = S->test_step1(&sa);
        if (ss) pair_sync(S->w, F->w);
        if (!fs && !ss) break;
        pair_ticks(F, S, fs, ss, fa, sa);
    }
    A->test_end(oa); B->test_end(ob);
}
// checks: one world-only tick with given moves (no brains, no lessons), A first; out: the cells A and B ate at (-1)
void ad_pair_world_step(void* ha, void* hb, int aa, int ab, int* out) {
    Adult* A = (Adult*)ha;
    Adult* B = (Adult*)hb;
    bool fs = !A->w.done(), ss = false;
    int fa = -1, sa = -1;
    bool ate;
    if (fs) { A->w.step(aa, &ate); if (ate) fa = A->w.pos; pair_sync(A->w, B->w); }
    ss = !B->w.done();
    if (ss) { B->w.step(ab, &ate); if (ate) sa = B->w.pos; pair_sync(B->w, A->w); }
    if (fs || ss) pair_ticks(A, B, fs, ss, fa, sa);
    out[0] = fa; out[1] = sa;
}
void ad_pair_stats(void* h, double* out) {        // the life's 24 V2-32 measures (V232_KEYS)
    World& w = ((Adult*)h)->w;
    std::memcpy(out, w.pst, 17 * sizeof(double));
    out[17] = w.first_inf; out[18] = w.wmc[w.c_safe]; out[19] = w.wmc[w.c_poison];
    out[20] = w.whaz_hurt(w.c_poison); out[21] = w.opp_sm; out[22] = w.took_sm; out[23] = w.pos;
}
void ad_world_food(void* h, double* out) {        // checks: food_t and food_has of this Bob's World
    World& w = ((Adult*)h)->w;
    for (int c = 0; c < NN; ++c) { out[c] = (double)w.food_t[c]; out[NN + c] = w.food_has[c]; }
}
// V2-33: the eye (kept across lives): mode 0 the 3 x 3 view, 1 the ring, 2 blind; receptors; fog; measure (the eye's
// measures also with the 3 x 3 view)
void ad_set_eye(void* h, int mode, int nr, double fog, int measure) {
    Adult* A = (Adult*)h;
    A->w.eye_mode = mode; A->w.eye_nr = nr; A->w.eye_fog = fog;
    A->eye_meas = measure;
}
// V2-34: the colour memory, the walking reflexes, the swap check's noise (kept across lives)
void ad_set_clean(void* h, int cmem, int reflexes, int kind_noise) {
    Adult* A = (Adult*)h;
    A->w.cmem = cmem; A->reflexes = reflexes; A->w.kind_noise = kind_noise;
}
// V2-34: the shuffle test for this life (call after ad_start_life): on, and colour k reads colour perm[k]'s profile
void ad_set_pshuf(void* h, int on, const int* perm) {
    World& w = ((Adult*)h)->w;
    w.pshuf_on = on;
    for (int k = 0; k < 8; ++k) w.pshuf[k] = on ? perm[k] : k;
}
// checks: the receptors at Bob's current cell (hit, dist, colour, corner per receptor)
void ad_eye_look(void* h, double* out) {
    World& w = ((Adult*)h)->w;
    eye::Receptor rs[64];
    eye::look(N, w.pos, w.eye_nr, w.eye_fog, [&w](int c) { return w.walls[c] || w.food_full(c) || c == w.shelter; },
              [&w](int c) { return w.eye_colour(c); }, rs);
    for (int k = 0; k < w.eye_nr; ++k) {
        out[4 * k] = rs[k].hit; out[4 * k + 1] = rs[k].dist; out[4 * k + 2] = rs[k].colour; out[4 * k + 3] = rs[k].corner;
    }
}
void ad_set_pos(void* h, int pos) { World& w = ((Adult*)h)->w; w.pos = pos; }   // checks only
void ad_mem(void* h, double* out) {               // checks: seen, wall, food, shelter, last per cell
    World& w = ((Adult*)h)->w;
    for (int c = 0; c < NN; ++c) {
        out[5 * c] = w.m_seen[c]; out[5 * c + 1] = w.m_wall[c]; out[5 * c + 2] = w.m_food[c];
        out[5 * c + 3] = w.m_shelter[c]; out[5 * c + 4] = w.m_last[c];
    }
}
void ad_clear_mem(void* h) {                      // checks: forget the map
    World& w = ((Adult*)h)->w;
    std::memset(w.m_seen, 0, NN); std::memset(w.m_wall, 0, NN); std::memset(w.m_food, 0, NN);
    std::memset(w.m_shelter, 0, NN);
    for (int c = 0; c < NN; ++c) w.m_last[c] = -1;
}
void ad_write_view(void* h) { ((Adult*)h)->w.write_view(); }
void ad_eye_stats(void* h, double* out) {         // samples, mean seen cells, mean right, mean ghost food, first shelter
    World& w = ((Adult*)h)->w;
    double n = w.eacc[0] > 0 ? w.eacc[0] : 1.0;
    out[0] = w.eacc[0]; out[1] = w.eacc[1] / n; out[2] = w.eacc[2] / n; out[3] = w.eacc[3] / n; out[4] = w.first_shel;
}
int ad_blame_delta(void* h, double* out) {       // the last blame step's change to each of the P_TOTAL numbers
    Adult* A = (Adult*)h;
    std::memcpy(out, A->last_delta.data(), A->last_delta.size() * sizeof(double));
    return (int)A->last_delta.size();
}
int ad_bites_stored(void* h, double* out, int cap) {   // (bite step, own) of the stored bites
    Adult* A = (Adult*)h;
    int n = 0;
    for (const auto& b : A->bb) {
        if (n >= cap) break;
        out[2 * n] = b.t; out[2 * n + 1] = b.own;
        ++n;
    }
    return n;
}
void ad_haz_counts(void* h, double* E, double* S, double* steps_sick) {
    World& w = ((Adult*)h)->w;
    std::memcpy(E, w.hE, sizeof(w.hE));
    std::memcpy(S, w.hS, sizeof(w.hS));
    steps_sick[0] = (double)w.h_steps; steps_sick[1] = (double)w.h_sick;
}
void ad_blame_grad(void* h, int T, const double* maps, const double* lvs, const int* cells, const int* acts,
                   const double* advs, double* out) {
    Adult* A = (Adult*)h;
    std::vector<double> g[NK];
    A->blame_grad(T, maps, lvs, cells, acts, advs, g);
    int o = 0;
    for (int k = 0; k < NK; ++k) { std::memcpy(out + o, g[k].data(), P_SIZES[k] * sizeof(double)); o += P_SIZES[k]; }
}
void ad_logpi(void* h, int T, const double* maps, const double* lvs, const int* cells, const int* acts, double* out) {
    ((Adult*)h)->logpi(T, maps, lvs, cells, acts, out);
}
void ad_set_reuse(void* h, int on) { Adult* A = (Adult*)h; A->reuse = on; A->cache_clear(); }   // speed check
void ad_set_steps(void* h, long long n) { ((Adult*)h)->steps = n; }   // the checks: run a few steps at a time
void ad_set_params(void* h, const double* params) {    // the checks' finite differences
    Adult* A = (Adult*)h;
    int o = 0;
    for (int k = 0; k < NK; ++k) { A->p[k].assign(params + o, params + o + P_SIZES[k]); o += P_SIZES[k]; }
    A->pver++;
}

// read back: params, info [total, updates, t, E, F, pos, dead, bites_p, bites_s, sick_n, pending bump lessons],
// the action rng's and SHUF's states
void ad_get(void* h, double* params, double* info, uint64_t* rng_state, uint64_t* shuf_state) {
    Adult* A = (Adult*)h;
    int o = 0;
    for (int k = 0; k < NK; ++k) {
        std::memcpy(params + o, A->p[k].data(), P_SIZES[k] * sizeof(double));
        o += P_SIZES[k];
    }
    World& w = A->w;
    info[0] = (double)A->total; info[1] = (double)A->updates; info[2] = w.t; info[3] = w.E; info[4] = w.F;
    info[5] = w.pos; info[6] = w.dead; info[7] = w.bites_p; info[8] = w.bites_s; info[9] = w.sick_n;
    info[10] = (double)A->bys.size();
    A->rng.get(rng_state);
    A->shuf.get(shuf_state);
}

// world-only checks: the 6-channel map, one world step with a given action (no brain, no lessons), the reflexes,
// the table
void ad_world_obs(void* h, double* m) { ((Adult*)h)->w.obs_map(m); }
double ad_world_step(void* h, int a, int* ate) {
    bool b;
    double cur = ((Adult*)h)->w.step(a, &b);
    *ate = b;
    return cur;
}
int ad_reflex(void* h, int a) { Adult* A = (Adult*)h; return A->rfx.act(A->w, a); }
void ad_table(void* h, double* pos, double* neg) {
    World& w = ((Adult*)h)->w;
    std::memcpy(pos, w.tpos, sizeof(w.tpos));
    std::memcpy(neg, w.tneg, sizeof(w.tneg));
}

}  // extern "C"
