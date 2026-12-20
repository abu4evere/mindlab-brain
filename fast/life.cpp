// life: a whole Mind Lab training life in C++ (step 2 of the C++ move, 14 Dec 2026).
// A copy of the Python that V2-23 (and V2-17) train with, layer for layer:
//   world3.World  -> w3i.StaleWorld -> w3n.CheapWorld -> w3o.RawWorld -> w3r.MeaningWorld (RM: the meaning table)
//   -> v215.Seasons -> v28.BumpMeaning (bump lessons while training)
//   the reflexes: w3m.Reflex (sleep, "walk") then w3n.Body (hunger)
//   v217.Mem with V2-23's trace bank (v223.features), v217.life_train, brains3.update/apply, w3p.bump_update
// Counters that never feed back (StaleWorld's, relocation events, W3m/W3n tallies) are left out.
// numpy's sums are copied where they decide anything (pairwise sums, sequential small sums); dot products that numpy
// hands to BLAS may differ in the last bits, which check_life.py measures.
#include <algorithm>
#include <cmath>
#include <cstring>
#include <deque>
#include <vector>
#include "rng.hpp"
#include "eye.hpp"

extern "C" {
void bob_plan(int T, int nlev, const double* maps, const double* levels, const double* W, double br,
              const double* Wp, double bp, double gam,
              double* r, double* pas, double* pn, double* vtr, unsigned char* amtr, double* q, double* v);
void bob_backprop(int T, int nlev, const double* maps, const double* levels, double beta, double wv, double gam,
                  const double* r, const double* pas, const double* pn, const double* vtr,
                  const unsigned char* amtr, const double* q, const double* v,
                  int R, const int* rows, const double* dl, const double* dv,
                  double* gW, double* gWp, double* scal, double* gbo);
}

namespace {

const int N = 15, NN = N * N, C = 5, NP = 45, K = 30;
const int MV[5][2] = {{0, -1}, {0, 1}, {1, 0}, {-1, 0}, {0, 0}};
const double E0 = 150, EMAX = 200, E_SET = 150, MEAL = 30;
const double F_SHELTER = 10, F_TIRED = 100, F_CAP = 200;
const int LIFE = 3000, REL_FAR = 5;
const double TAU = 200.0;
const double F_LINE = 90.0, E_HUNGER = 40.0, H_LINE = 80.0;
const double LR = 0.01, ENT = 0.01, CLIP = 1.0, BUMP_LR = 0.05;
const int SEG = 64, BUMP_BATCH = 64;
const double G_SLOW = 0.995, ETA = 0.01, TAU_BAR = 5000.0, VMAX = 1.0 / (1.0 - 0.995), D_MAX = 2.0;

// numpy's pairwise sum (add.reduce on a contiguous float64 array)
double pairwise(const double* a, long n) {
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

double dot(const double* a, const double* b, int n) {
    double s = 0.0;
    for (int i = 0; i < n; ++i) s += a[i] * b[i];
    return s;
}

// ------------------------------------------------------------------------------------------------ the world
struct World {
    unsigned char walls[NN];
    int shelter;                                  // cell index y*N + x
    int patch[3];                                 // top-left corners
    long long food_t[NN];                         // the step at which a food cell is full again
    unsigned char food_has[NN];
    int pos;
    double E, F;
    int t;
    bool dead;
    std::vector<std::pair<int, int>> sched;       // (step, patch), sorted
    size_t sched_at;
    PCG64 reloc;
    int R;
    unsigned char m_wall[NN], m_seen[NN], m_food[NN], m_shelter[NN];
    int m_last[NN];
    int code[3];                                  // colour codes of wall, food, shelter
    double tpos[8][3], tneg[8][3];                // the meaning table
    int L, aut, nauts, nwins, auts[4], wins[4];      // aut: autumn length (v215.AUT; SHORT: 100)
    bool has_tr;                                  // V2-23's traces (the memory's slow inputs), kept on the world
    // V2-33: the eye. 0 the 3 x 3 view from above (as before), 1 the 1D ring (eye.hpp), 2 blind (touch of the own cell
    // only; a test probe)
    int eye_mode = 0, eye_nr = 32;
    double eye_fog = 5.0;
    // V2-34: the clean foundation (all off = as before, bit for bit). cmem 1: Bob's side reads only the colour memory
    // m_col (the colour a receptor or touch reported, 0 for "light passed" or unseen), staleness and curiosity over every
    // cell (no wall exception); the kind memory m_wall / m_food / m_shelter is kept only for the parent and the walking
    // reflexes of the ablation arms. nf: the nursery's factor on a step's energy cost and tiredness gain. rested: the
    // tiredness fell this step (the body rests). kind_noise: the swap check (the kind memory overwritten with noise).
    int cmem = 0, kind_noise = 0;
    double nf = 1.0;
    // V2-35: dark 1 = the light follows the world's calendar (fog 3 in winter; over each fade window [a, a + aut) in auts
    // it falls linearly from 5 to 3; otherwise 5); the eye's summary of its last look (share of receptors that hit
    // something; mean brightness, 1/distance or 0)
    int dark = 0;
    double eye_hit = 0.0, eye_bright = 0.0;
    double light_fog() const {
        if (in_winter()) return 3.0;
        for (int i = 0; i < nauts; ++i)
            if (auts[i] <= t && t < auts[i] + aut) return 5.0 - 2.0 * (double)(t - auts[i] + 1) / aut;
        return 5.0;
    }
    bool rested = false;
    unsigned char m_col[NN];
    int tr_t;
    double tr[4][6];

    static int cx(int c) { return c % N; }
    static int cy(int c) { return c / N; }

    bool in_winter() const {
        for (int i = 0; i < nwins; ++i)
            if (wins[i] <= t && t < wins[i] + L) return true;
        return false;
    }
    double season() const {
        for (int i = 0; i < nauts; ++i)
            if (auts[i] <= t && t < auts[i] + aut) return (double)(t - auts[i] + 1) / aut;
        return 0.0;
    }
    bool food_full(int c) const { return !in_winter() && food_has[c] && food_t[c] <= t; }

    // v217.phase: 0 calm, 1 other, 2 early, 3 late, 4 winter (late / early: the last / first 50 steps of an autumn)
    int phase() const {
        for (int i = 0; i < nauts; ++i)
            if (auts[i] <= t && t < auts[i] + aut) {
                if (t >= auts[i] + aut - 50) return 3;
                if (t < auts[i] + 50) return 2;
                return 1;
            }
        if (in_winter()) return 4;
        if (season() == 0) {
            bool soon = false;
            for (int i = 0; i < nwins; ++i) soon = soon || (t < wins[i] && wins[i] <= t + 300);
            if (!soon) return 0;
        }
        return 1;
    }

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
            }
    }

    // V2-33: the own cell by touch; then (mode 1) the ring of receptors and the map-builder fed only by their outputs
    int touch_colour(int c) const {               // V2-34: the colour felt under Bob (0: bare floor)
        return walls[c] ? code[0] : (c == shelter ? code[2] : (food_full(c) ? code[1] : 0));
    }
    void noise_kinds() {                          // V2-34's swap check: the kind memory becomes noise
        uint64_t x = 0x9E3779B97F4A7C15ULL * (uint64_t)(t + 1);
        for (int c = 0; c < NN; ++c) {
            x ^= x >> 30; x *= 0xBF58476D1CE4E5B9ULL; x ^= x >> 27; x *= 0x94D049BB133111EBULL; x ^= x >> 31;
            m_wall[c] = x & 1; m_food[c] = (x >> 1) & 1; m_shelter[c] = (x >> 2) & 1;
        }
    }
    void eye_view() {
        m_seen[pos] = 1; m_last[pos] = t;
        m_wall[pos] = walls[pos]; m_food[pos] = food_full(pos); m_shelter[pos] = pos == shelter;
        if (cmem) m_col[pos] = (unsigned char)touch_colour(pos);
        if (eye_mode != 1) { if (kind_noise) noise_kinds(); return; }
        if (dark) eye_fog = light_fog();
        eye::Receptor rs[64];
        eye::look(N, pos, eye_nr, eye_fog,
                  [this](int c) { return walls[c] || food_full(c) || c == shelter; },
                  [this](int c) { return walls[c] ? code[0] : (c == shelter ? code[2] : code[1]); }, rs);
        eye::build(N, pos, eye_nr, eye_fog, rs,
                   [this](int c) {
                       m_seen[c] = 1; m_last[c] = t; m_wall[c] = 0; m_food[c] = 0; m_shelter[c] = 0;
                       if (cmem) m_col[c] = 0;
                   },
                   [this](int c, int col) {
                       m_seen[c] = 1; m_last[c] = t;
                       m_wall[c] = col == code[0]; m_food[c] = col == code[1]; m_shelter[c] = col == code[2];
                       if (cmem) m_col[c] = (unsigned char)col;
                   });
        if (dark) {
            double hs = 0.0, bs = 0.0;
            for (int k = 0; k < eye_nr; ++k) {
                hs += rs[k].hit;
                bs += rs[k].hit ? 1.0 / rs[k].dist : 0.0;
            }
            eye_hit = hs / eye_nr; eye_bright = bs / eye_nr;
        }
        if (kind_noise) noise_kinds();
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

    void pred(double p[8][3]) const {
        for (int k = 0; k < 8; ++k)
            for (int j = 0; j < 3; ++j) {
                double n = tpos[k][j] + tneg[k][j];
                p[k][j] = n > 0 ? tpos[k][j] / std::max(n, 1.0) : 0.0;
            }
    }
    int code_at(int c) const {                    // code_map: later layers win (wall, then food, then shelter)
        if (cmem) return m_col[c];                // V2-34: the colour sensed there
        int v = 0;
        if (m_wall[c]) v = code[0];
        if (m_food[c]) v = code[1];
        if (m_shelter[c]) v = code[2];
        return v;
    }
    void obs_map(double* m) const {               // (C, N, N): wall, unseen, food, shelter (the table's), staleness
        double p[8][3], u[NN];
        pred(p);
        uncertainty(u);
        for (int c = 0; c < NN; ++c) {
            int k = code_at(c);
            m[0 * NN + c] = m_seen[c] ? p[k][0] : 0.0;
            m[1 * NN + c] = m_seen[c] ? 0.0 : 1.0;
            m[2 * NN + c] = m_seen[c] ? p[k][1] : 0.0;
            m[3 * NN + c] = m_seen[c] ? p[k][2] : 0.0;
            m[4 * NN + c] = u[c];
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
    void relocate(int i) {
        int old = patch[i], cs[4];
        block_cells(old, cs);
        for (int c : cs) food_has[c] = 0;
        unsigned char taken[NN] = {0};
        taken[shelter] = 1;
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

    // world3.World.step (StaleWorld's and CheapWorld's additions do not change anything here)
    double base_step(int a, bool* ate) {
        int nx = cx(pos) + MV[a][0], ny = cy(pos) + MV[a][1];
        bool moved = false;
        if (a != 4 && !walls[ny * N + nx]) { pos = ny * N + nx; moved = true; }
        double Fb = F;
        E -= ((moved && F > F_TIRED) ? 2.0 : 1.0) * nf;          // nf = 1 outside the nursery (exact)
        if (pos == shelter) F = std::max(0.0, F - F_SHELTER);
        else F += 1.0 * nf;
        rested = F < Fb;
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

    void add(int code, int j, bool y) { (y ? tpos : tneg)[code][j] += 1; }

    // w3r.MeaningWorld.step with the table
    double step(int a, bool* ate) {
        int here = pos, tgt = (cy(pos) + MV[a][1]) * N + cx(pos) + MV[a][0];
        int cm_tgt = code_at(tgt), cm_here = code_at(here);
        double F0 = F;
        double cur = base_step(a, ate);
        bool moved = pos != here;
        int cm_on = moved ? cm_tgt : cm_here;
        if (a != 4) add(cm_tgt, 0, !moved);
        if (*ate) add(cm_on, 1, true);
        else if (E < EMAX) add(cm_on, 1, false);
        if (F < F0) add(cm_on, 2, true);
        else if (F0 > 0) add(cm_on, 2, false);
        return cur;
    }
};

// shortest path on the map memory (unknown cells open); the first action, or -1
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

// w3m.Reflex ("walk") then w3n.Body (hunger)
struct Reflex {
    bool on = false, hungry = false, has_lastE = false;
    double lastE = 0;

    int act(const World& w, int a) {
        int b = a;
        if (on && (w.F <= 0 || w.E < E_HUNGER)) on = false;            // the sleep reflex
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
        if (hungry && has_lastE && w.E > lastE) hungry = false;        // the hunger reflex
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

// ------------------------------------------------------------------------------------------------ the brain's numbers
// net.p in Python's order: W0 br Ws Wf Wc Wp bp g lb bo wv bv Wa (281 numbers)
const int P_SIZES[13] = {45, 1, 45, 45, 45, 45, 1, 1, 1, 5, 1, 1, 45};
enum { W0, BR, WS, WF, WC, WP, BP, G, LB, BO, WV, BV, WA };

struct Net {
    std::vector<double> p[13];
    void lev_stack(double* W) const {             // W0 Ws Wf Wc Wa
        const int keys[5] = {W0, WS, WF, WC, WA};
        for (int j = 0; j < 5; ++j) std::memcpy(W + j * NP, p[keys[j]].data(), NP * sizeof(double));
    }
    double gam() const { return 1.0 / (1.0 + std::exp(-p[G][0])); }
};

struct Plan {
    std::vector<double> maps, levels, r, pas, pn, vtr, q, v;
    std::vector<unsigned char> amtr;
};

void plan(const Net& net, int T, const double* maps, const double* levels, Plan& f) {
    f.maps.assign(maps, maps + (size_t)T * C * NN);
    f.levels.assign(levels, levels + (size_t)T * 4);
    size_t TS = (size_t)T * NN;
    f.r.resize(TS); f.pas.resize(TS); f.v.resize(TS); f.pn.resize(4 * TS); f.q.resize(5 * TS);
    f.vtr.resize(K * TS); f.amtr.resize(K * TS);
    double W[5 * NP];
    net.lev_stack(W);
    bob_plan(T, 5, f.maps.data(), f.levels.data(), W, net.p[BR][0], net.p[WP].data(), net.p[BP][0], net.gam(),
             f.r.data(), f.pas.data(), f.pn.data(), f.vtr.data(), f.amtr.data(), f.q.data(), f.v.data());
}

void softmax(const double* z, double* pi) {
    double mx = z[0];
    for (int a = 1; a < 5; ++a) mx = std::max(mx, z[a]);
    double e[5];
    for (int a = 0; a < 5; ++a) e[a] = std::exp(z[a] - mx);
    double s = pairwise(e, 5);
    for (int a = 0; a < 5; ++a) pi[a] = e[a] / s;
}

// ------------------------------------------------------------------------------------------------ the trainer
struct Trainer {
    Net net;
    int eye_mode = 0, eye_nr = 32;                // V2-33: the eye, copied into each life's World
    double eye_fog = 5.0;
    // V2-34 (the world's two copied into each life's World): the colour memory, the swap check's noise, the walking
    // reflexes (0 off: the brain's own action), replay on rest (FR when the body rests, not on the true shelter cell),
    // the nursery (the first `nursery` childhood steps: cost and tiredness x (0.5 + 0.5 total / nursery))
    int cmem = 0, kind_noise = 0, reflexes = 1, fr_rest = 0;
    long long nursery = 0;
    // V2-35: v235 1 = the forecast's body inputs are (hunger, tiredness, curiosity, stored energy, eye hit share, eye
    // brightness) and the brain's fourth level is 0 (no season sense); eye_in 0 = the eye summary is fed as 0
    // (FELT-BODY); predict 1 = the forecast goes to the brain as its fourth level, not felt; dark = the world's light
    // (copied into each life's World); gamma_l = the learner's discount
    int v235 = 0, eye_in = 1, predict = 0, dark = 0;
    double gamma_l = 0.97;
    int ntau;                                     // the memory (v217.Mem with V2-23's features)
    double taus[4], scale;
    int swap_from = -1;                           // V2-23's swap clamp: the fastest trace reads this one
    std::vector<double> mw;
    double vbar;
    bool mem_learn, has_prev;
    std::vector<double> prev_x;
    double prev_s;
    bool hurts, bumps;
    std::vector<double> brows, bys;               // bump lessons (they travel across lives, as w3p.LEARN does)
    PCG64 rng;
    long long total, steps, updates;
    int deaths, deaths_out;
    std::vector<long long> snaps;
    std::vector<double> onsetE;
    World w;                                      // the life in progress
    Reflex rfx;
    std::vector<double> sm, sl, sr, sr_ret;       // segment: maps, levels, rewards, returns
    std::vector<int> sc, sa;                      // cells, actions

    int nb() const { return v235 ? 6 : 5; }
    int nx() const { return 1 + nb() + nb() * ntau; }

    void body(double* b) const {
        if (v235) {                               // V2-35: no season sense; the eye's summary instead
            b[0] = w.s_def(); b[1] = w.f_def(); b[2] = w.curiosity_level();
            b[3] = std::max(0.0, w.E - E_SET) / (EMAX - E_SET);
            b[4] = eye_in ? w.eye_hit : 0.0; b[5] = eye_in ? w.eye_bright : 0.0;
            return;
        }
        b[0] = w.s_def(); b[1] = w.f_def(); b[2] = w.curiosity_level(); b[3] = w.season();
        b[4] = std::max(0.0, w.E - E_SET) / (EMAX - E_SET);
    }
    void features(bool peek, double* x) {
        const int B = nb();
        double b[6], tr[4][6];
        body(b);
        if (!w.has_tr) {
            for (int i = 0; i < ntau; ++i) for (int j = 0; j < B; ++j) tr[i][j] = b[j];
        } else if (w.tr_t != w.t) {
            for (int i = 0; i < ntau; ++i) for (int j = 0; j < B; ++j) tr[i][j] = w.tr[i][j] + (b[j] - w.tr[i][j]) / taus[i];
        } else {
            for (int i = 0; i < ntau; ++i) for (int j = 0; j < B; ++j) tr[i][j] = w.tr[i][j];
        }
        if (!peek) {
            w.has_tr = true; w.tr_t = w.t;
            for (int i = 0; i < ntau; ++i) for (int j = 0; j < B; ++j) w.tr[i][j] = tr[i][j];
        }
        x[0] = 1.0;
        for (int j = 0; j < B; ++j) x[1 + j] = b[j];
        for (int i = 0; i < ntau; ++i) {
            int src = (i == 0 && swap_from >= 0) ? swap_from : i;
            for (int j = 0; j < B; ++j) x[1 + B + B * i + j] = scale * tr[src][j];
        }
    }
    double peek_h() {                             // V2-35 (PREDICT): the forecast for this step's x, not stored
        double x[32];
        features(true, x);
        return h(x);
    }
    double level4() { return v235 ? (predict ? peek_h() : 0.0) : w.season(); }
    double h(const double* x) const {
        double den = VMAX - vbar;
        if (!(den > 1e-9)) return 0.0;
        return std::min(1.0, std::max(0.0, (dot(mw.data(), x, nx()) - vbar) / den));
    }
    void observe(double* s, double* s_eff) {
        double x[32];
        features(false, x);
        double v = dot(mw.data(), x, nx());
        if (mem_learn && has_prev) {
            double d = ETA * (prev_s + G_SLOW * v - dot(mw.data(), prev_x.data(), nx()));
            for (int i = 0; i < nx(); ++i) mw[i] += d * prev_x[i];
        }
        if (mem_learn) vbar += (v - vbar) / TAU_BAR;
        *s = x[1];
        prev_x.assign(x, x + nx());
        prev_s = *s;
        has_prev = true;
        *s_eff = std::min(1.0, std::max(*s, h(x)));
    }
    void end_life(bool died) {
        if (mem_learn && has_prev && died) {
            double d = ETA * (prev_s + G_SLOW * VMAX - dot(mw.data(), prev_x.data(), nx()));
            for (int i = 0; i < nx(); ++i) mw[i] += d * prev_x[i];
        }
        has_prev = false;
    }
    double s_peek() {                             // min(1, max(x[1], h(x))) for this step's x, not stored
        double x[32];
        features(true, x);
        return std::min(1.0, std::max(x[1], h(x)));
    }

    Plan plan1, planB;                            // reused buffers (no fresh memory every step)

    int act(const double* m, const double* lv, int cell, double* val) {     // brains3.act
        Plan& f = plan1;
        plan(net, 1, m, lv, f);
        double beta = std::exp(net.p[LB][0]), z[5], pi[5];
        for (int a = 0; a < 5; ++a) z[a] = beta * f.q[(size_t)a * NN + cell] + net.p[BO][a];
        *val = net.p[WV][0] * f.v[cell] + net.p[BV][0];
        softmax(z, pi);
        return rng.choice(5, pi);
    }

    void bump_update() {                          // w3p.bump_update (balanced)
        int n = (int)bys.size();
        std::vector<double> wt(n, 1.0 / n), g(n);
        double n1 = pairwise(bys.data(), n);
        if (0 < n1 && n1 < n)
            for (int i = 0; i < n; ++i) wt[i] = bys[i] > 0.5 ? 0.5 / n1 : 0.5 / (n - n1);
        for (int i = 0; i < n; ++i) {
            double u = dot(brows.data() + (size_t)i * NP, net.p[WP].data(), NP) + net.p[BP][0];
            double pr = 1.0 / (1.0 + std::exp(-u));
            g[i] = (pr - bys[i]) * wt[i];
        }
        for (int k = 0; k < NP; ++k) {
            double s = 0.0;
            for (int i = 0; i < n; ++i) s += g[i] * brows[(size_t)i * NP + k];
            net.p[WP][k] -= BUMP_LR * s;
        }
        net.p[BP][0] -= BUMP_LR * pairwise(g.data(), n);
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

    void update() {                               // brains3.update (one A2C step on the segment)
        int T = (int)sa.size();
        Plan& f = planB;
        plan(net, T, sm.data(), sl.data(), f);
        size_t TS = (size_t)T * NN;
        std::vector<int> rows(T);
        std::vector<double> dl(T * 5), dv(T);
        double beta = std::exp(net.p[LB][0]);
        for (int t = 0; t < T; ++t) {
            rows[t] = t * NN + sc[t];
            double z[5], pi[5], d[5], lp1[5];
            for (int a = 0; a < 5; ++a) z[a] = beta * f.q[a * TS + rows[t]] + net.p[BO][a];
            double v = net.p[WV][0] * f.v[rows[t]] + net.p[BV][0];
            softmax(z, pi);
            double adv = sr_ret[t] - v;
            for (int a = 0; a < 5; ++a) d[a] = pi[a];
            d[sa[t]] -= 1.0;
            for (int a = 0; a < 5; ++a) { d[a] *= adv; lp1[a] = std::log(pi[a] + 1e-12) + 1.0; }
            double m = dot(pi, lp1, 5);
            for (int a = 0; a < 5; ++a) dl[t * 5 + a] = d[a] + ENT * (pi[a] * lp1[a] - pi[a] * m);
            dv[t] = v - sr_ret[t];
        }
        learn(f, T, rows, dl, dv);
        updates++;
    }

    // brains3.DriveVIN.backprop + apply: the gradients of a planned batch, clipped by their norm, one SGD step
    void learn(Plan& f, int T, std::vector<int>& rows, std::vector<double>& dl, std::vector<double>& dv) {
        double beta = std::exp(net.p[LB][0]);
        double gW[5 * NP], gWp[NP], scal[6], gbo[5];
        bob_backprop(T, 5, f.maps.data(), f.levels.data(), beta, net.p[WV][0], net.gam(), f.r.data(), f.pas.data(),
                     f.pn.data(), f.vtr.data(), f.amtr.data(), f.q.data(), f.v.data(), T, rows.data(), dl.data(),
                     dv.data(), gW, gWp, scal, gbo);
        std::vector<double> g[13];
        for (int k = 0; k < 13; ++k) g[k].assign(P_SIZES[k], 0.0);
        const int keys[5] = {W0, WS, WF, WC, WA};
        for (int j = 0; j < 5; ++j) std::memcpy(g[keys[j]].data(), gW + j * NP, NP * sizeof(double));
        std::memcpy(g[WP].data(), gWp, NP * sizeof(double));
        g[BR][0] = scal[0]; g[BP][0] = scal[1]; g[G][0] = scal[2]; g[LB][0] = scal[3]; g[WV][0] = scal[4];
        g[BV][0] = scal[5];
        std::memcpy(g[BO].data(), gbo, 5 * sizeof(double));
        double n2 = 0.0;
        for (int k = 0; k < 13; ++k) {
            std::vector<double> sq(P_SIZES[k]);
            for (int i = 0; i < P_SIZES[k]; ++i) sq[i] = g[k][i] * g[k][i];
            n2 += pairwise(sq.data(), P_SIZES[k]);
        }
        double n = std::sqrt(n2), s = n > 0 ? std::min(1.0, CLIP / n) : 1.0;
        for (int k = 0; k < 13; ++k)
            for (int i = 0; i < P_SIZES[k]; ++i) net.p[k][i] -= LR * s * g[k][i];
    }

    // ------------------------------------------------------------------------- the childhood (C++ step 5)
    // W3k's run as BEST grows up (v28 BEST = W3r's RM: w3b.train_net with W3d's parent, W3k's hooks, W3m/W3n's body):
    // per step: the brain's draw, the body's reflexes, the parent (W3's Script on the child's own map memory; while
    // present, every 4th step one copy step at weight 0.5 (1 - total / fade)), the world step (with bump lessons), the
    // segment update, Y (an event of strong relief: imitate the recent window) and FR (store the window; replay one
    // stored window on each step at the shelter, at most 64 per life). The kept copies are taken in Python between lives.
    struct Rec { std::vector<double> m; double lev[4]; int cell, a; };
    bool child = false, script_resting = false;
    long long fade = 0, since_event = 0;
    int partY = 0, partFR = 0, replays = 0, events = 0;
    double wsum = 0.0;
    double st_n[2] = {0, 0}, st_s1[2] = {0, 0}, st_s2[2] = {0, 0};
    std::deque<Rec> records;
    std::deque<std::pair<std::vector<Rec>, std::vector<double>>> store;
    PCG64 rrng;
    long long upd_copy = 0, upd_y = 0, upd_replay = 0;

    int shelter_known() const {
        for (int c = 0; c < NN; ++c)
            if (w.m_shelter[c]) return c;
        return -1;
    }
    void reach(unsigned char* seen) const {         // world3.reachable on the map memory (unknown cells open)
        std::memset(seen, 0, NN);
        int q[NN], qh = 0, qt = 0;
        seen[w.pos] = 1;
        q[qt++] = w.pos;
        while (qh < qt) {
            int c = q[qh++];
            for (int a = 0; a < 4; ++a) {
                int nx = c % N + MV[a][0], ny = c / N + MV[a][1];
                if (nx < 0 || nx >= N || ny < 0 || ny >= N) continue;
                int n = ny * N + nx;
                if (seen[n] || w.m_wall[n]) continue;
                seen[n] = 1;
                q[qt++] = n;
            }
        }
    }
    // world3.Script.act on the child's MapView
    int script() {
        unsigned char rc[NN], goal[NN];
        reach(rc);
        int pos = w.pos, sk = shelter_known();
        double u[NN];
        w.uncertainty(u);
        if (w.F == 0) script_resting = false;
        if (script_resting && pos == sk) return 4;
        if (w.E < 120) {
            for (int c = 0; c < NN; ++c) goal[c] = w.m_food[c];
            int a = bfs_path(w.m_wall, pos, goal);
            if (a >= 0) return a;
            double best = -1.0;
            bool any = false;
            for (int c = 0; c < NN; ++c)
                if (rc[c] && c != pos && u[c] > 0) { best = any ? std::max(best, u[c]) : u[c]; any = true; }
            if (any) {
                for (int c = 0; c < NN; ++c) goal[c] = rc[c] && c != pos && u[c] > 0 && u[c] >= best - 1e-9;
                a = bfs_path(w.m_wall, pos, goal);
                if (a >= 0) return a;
            }
        }
        if (w.F > 80 && sk >= 0) {
            script_resting = true;
            std::memset(goal, 0, NN);
            goal[sk] = 1;
            int a = bfs_path(w.m_wall, pos, goal);
            if (a >= 0) return a;
        }
        for (int c = 0; c < NN; ++c) goal[c] = !w.m_seen[c] && rc[c];
        int a = bfs_path(w.m_wall, pos, goal);
        if (a >= 0 && a != 4) return a;
        double best = -1.0;
        bool any = false;
        for (int c = 0; c < NN; ++c)
            if (u[c] >= 0.5 && c != pos && rc[c]) { best = any ? std::max(best, u[c]) : u[c]; any = true; }
        if (any) {
            for (int c = 0; c < NN; ++c) goal[c] = u[c] >= 0.5 && c != pos && rc[c] && u[c] >= best - 1e-9;
            a = bfs_path(w.m_wall, pos, goal);
            if (a >= 0) return a;
        }
        return 4;
    }
    // w3b.imitate: one supervised step toward the given actions (dv = 0: the critic's weights get no direct pull)
    void imitate(const std::vector<const Rec*>& recs, const std::vector<double>& wts) {
        int T = (int)recs.size();
        std::vector<double> maps((size_t)T * C * NN), lev((size_t)T * 4);
        for (int t = 0; t < T; ++t) {
            std::memcpy(&maps[(size_t)t * C * NN], recs[t]->m.data(), C * NN * sizeof(double));
            std::memcpy(&lev[(size_t)t * 4], recs[t]->lev, 4 * sizeof(double));
        }
        Plan& f = planB;
        plan(net, T, maps.data(), lev.data(), f);
        size_t TS = (size_t)T * NN;
        std::vector<int> rows(T);
        std::vector<double> dl(T * 5), dv(T, 0.0);
        double beta = std::exp(net.p[LB][0]);
        for (int t = 0; t < T; ++t) {
            rows[t] = t * NN + recs[t]->cell;
            double z[5], pi[5];
            for (int a = 0; a < 5; ++a) z[a] = beta * f.q[a * TS + rows[t]] + net.p[BO][a];
            softmax(z, pi);
            pi[recs[t]->a] -= 1.0;
            for (int a = 0; a < 5; ++a) dl[t * 5 + a] = pi[a] * wts[t];
        }
        learn(f, T, rows, dl, dv);
    }
    void stats_mean_sd(int c, double* m, double* sd) const {
        if (st_n[c] == 0) { *m = 0.0; *sd = 0.0; return; }
        *m = st_s1[c] / st_n[c];
        double v = std::max(0.0, st_s2[c] / st_n[c] - *m * *m);
        *sd = std::sqrt(v);
    }

    int run_child() {
        const double HIGH[2] = {0.2, 0.4};
        while (!w.done() && total < steps) {
            double m[C * NN];
            w.obs_map(m);
            double lv[4] = {w.s_def(), w.f_def(), w.curiosity_level(), w.season()};
            int cell = w.pos;
            double val;
            int ab = act(m, lv, cell, &val);
            int a = reflexes ? rfx.act(w, ab) : ab;
            if (total < fade) {                                     // the parent is present
                int pa = script();
                double wc = 0.5 * (1.0 - (double)total / (double)fade);
                if (total % 4 == 0 && wc > 0) {
                    Rec r{std::vector<double>(m, m + C * NN), {lv[0], lv[1], lv[2], lv[3]}, cell, pa};
                    imitate({&r}, {wc});
                    upd_copy++;
                }
            }
            double d0 = w.drive(), nb[2] = {w.s_def(), w.f_def()};
            bool ate;
            w.nf = (nursery > 0 && total < nursery) ? 0.5 + 0.5 * (double)total / (double)nursery : 1.0;
            double cur = world_step(a, &ate);
            w.nf = 1.0;
            double na[2] = {w.s_def(), w.f_def()};
            double d1 = w.dead ? D_MAX : w.drive();
            double r = 1.0 * 10.0 * (d0 - d1) + 1.0 * 0.05 * cur;
            sm.insert(sm.end(), m, m + C * NN);
            sl.insert(sl.end(), lv, lv + 4);
            sc.push_back(cell); sa.push_back(a); sr.push_back(r);
            total++;
            records.push_back(Rec{std::vector<double>(m, m + C * NN), {lv[0], lv[1], lv[2], lv[3]}, cell, a});
            if (records.size() > 15) records.pop_front();
            since_event++;
            if ((int)sa.size() == SEG || w.done() || total >= steps) {
                double G = 0.0;
                if (!(w.dead || w.t >= LIFE)) {
                    double m2[C * NN];
                    w.obs_map(m2);
                    double lv2[4] = {w.s_def(), w.f_def(), w.curiosity_level(), w.season()};
                    act(m2, lv2, w.pos, &G);
                }
                int T = (int)sa.size();
                sr_ret.assign(T, 0.0);
                for (int t = T - 1; t >= 0; --t) { G = sr[t] + 0.97 * G; sr_ret[t] = G; }
                update();
                sm.clear(); sl.clear(); sc.clear(); sa.clear(); sr.clear();
            }
            if (partY || partFR) {                                  // w3b: relief, event, Stats
                double rel[2] = {std::max(0.0, nb[0] - na[0]), std::max(0.0, nb[1] - na[1])};
                double best = 0.0;
                int which = -1;
                if (total >= 1000)
                    for (int c = 0; c < 2; ++c)
                        if (nb[c] >= HIGH[c] && rel[c] >= 0.05) {
                            double mm, sd;
                            stats_mean_sd(c, &mm, &sd);
                            if (rel[c] >= mm + 2.0 * sd) {
                                double wv = std::min(3.0, (rel[c] - mm) / (sd + 1e-6));
                                if (wv > best) { best = wv; which = c; }
                            }
                        }
                for (int c = 0; c < 2; ++c) { st_n[c] += 1; st_s1[c] += rel[c]; st_s2[c] += rel[c] * rel[c]; }
                if (which >= 0) {
                    int n = (int)std::min<long long>(std::min<long long>(15, since_event), (long long)records.size());
                    std::vector<Rec> recs(records.end() - n, records.end());
                    std::vector<double> wts(n);
                    for (int i = 0; i < n; ++i) wts[i] = best * std::pow(0.9, (double)(n - 1 - i));
                    events++;
                    wsum += pairwise(wts.data(), n) / n;
                    since_event = 0;
                    if (partY) {
                        std::vector<const Rec*> rp(n);
                        for (int i = 0; i < n; ++i) rp[i] = &recs[i];
                        imitate(rp, wts);
                        upd_y++;
                    }
                    if (partFR) {
                        store.emplace_back(std::move(recs), std::move(wts));
                        if (store.size() > 256) store.pop_front();
                    }
                }
            }
            if (partFR && (fr_rest ? w.rested : w.pos == w.shelter) && replays < 64 && !store.empty()) {
                auto& s = store[(size_t)rrng.integers((int64_t)store.size())];
                std::vector<const Rec*> rp(s.first.size());
                for (size_t i = 0; i < rp.size(); ++i) rp[i] = &s.first[i];
                imitate(rp, s.second);
                upd_replay++;
                replays++;
            }
        }
        deaths += w.dead;
        return 0;
    }

    // v217.life_train's loop; returns 0 when the life is over, 1 when paused at a snapshot step
    int run() {
        while (!w.done() && total < steps) {
            for (int i = 0; i < w.nwins; ++i)
                if (w.t + 1 == w.wins[i]) onsetE.push_back(w.E);
            double s, s_eff;
            observe(&s, &s_eff);
            double m[C * NN];
            w.obs_map(m);
            double lv[4] = {predict ? s : s_eff, w.f_def(), w.curiosity_level(), level4()};
            int cell = w.pos;
            double val;
            int ab = act(m, lv, cell, &val);
            int a = reflexes ? rfx.act(w, ab) : ab;
            double d0;
            if (hurts) { double f = w.f_def(); d0 = s_eff * s_eff + f * f; }
            else d0 = w.drive();
            bool ate;
            double cur = world_step(a, &ate);
            double d1;
            if (hurts) { double se = s_peek(), f = w.f_def(); d1 = se * se + f * f; }
            else d1 = w.drive();
            if (w.dead) d1 = D_MAX;
            double r = 1.0 * 10.0 * (d0 - d1) + 1.0 * 0.05 * cur;
            sm.insert(sm.end(), m, m + C * NN);
            sl.insert(sl.end(), lv, lv + 4);
            sc.push_back(cell); sa.push_back(a); sr.push_back(r);
            total++;
            bool snap = false;
            for (long long sp : snaps) snap = snap || total == sp;
            if ((int)sa.size() == SEG || w.done() || total >= steps || snap) {
                double G = 0.0;
                if (!(w.dead || w.t >= LIFE)) {
                    double se = predict ? w.s_def() : s_peek(), m2[C * NN];
                    w.obs_map(m2);
                    double lv2[4] = {se, w.f_def(), w.curiosity_level(), level4()};
                    act(m2, lv2, w.pos, &G);
                }
                int T = (int)sa.size();
                sr_ret.assign(T, 0.0);
                for (int t = T - 1; t >= 0; --t) { G = sr[t] + gamma_l * G; sr_ret[t] = G; }
                update();
                sm.clear(); sl.clear(); sc.clear(); sa.clear(); sr.clear();
            }
            if (snap && total < steps) return 1;
        }
        end_life(w.dead);
        deaths += w.dead;
        deaths_out += (w.dead && !w.in_winter());
        return 0;
    }

    // v220.life with v215.life_measures: a test life, nothing learns (call with mem_learn and bumps off).
    // info: survived, lifespan, n_onset, winters_survived, past_last_winter, n_autend, meals_in[2], meals_out[2],
    //       n_calm, calm mean, n_warn, warn mean, died_outside_winter, n_phases
    // hmean[phase] and horder (phases in the order they first came, as Python's dict keeps them)
    void test_life(bool has_mem, double* info, double* onset, double* autend, double* hmean, int* horder) {
        std::vector<double> on, ae, calm, warn, hs[5];
        int order[5], nph = 0, wint_alive = 0;
        double meals[2][2] = {{0, 0}, {0, 0}};
        while (!w.done()) {
            for (int i = 0; i < w.nwins; ++i)
                if (w.t + 1 == w.wins[i]) on.push_back(w.E);
            double a_now = w.season(), E0 = w.E;
            double lv[4];
            if (has_mem) {
                double s, s_eff;
                observe(&s, &s_eff);
                int ph = w.phase();
                double x[32];
                features(true, x);
                if (hs[ph].empty()) order[nph++] = ph;
                hs[ph].push_back(h(x));
                lv[0] = predict ? s : s_eff;
            } else lv[0] = w.s_def();
            lv[1] = w.f_def(); lv[2] = w.curiosity_level(); lv[3] = level4();
            if (w.phase() == 0) calm.push_back(w.E);
            if (w.season() > 0) warn.push_back(w.E);
            double m[C * NN], val;
            w.obs_map(m);
            int ab = act(m, lv, w.pos, &val);
            int a = reflexes ? rfx.act(w, ab) : ab;
            bool ate;
            w.step(a, &ate);
            if (ate) {
                int k = a_now > 0 ? 0 : 1;
                meals[k][0] += E0 >= E_SET;
                meals[k][1] += 1;
            }
            bool end_aut = false, end_win = false;
            for (int i = 0; i < w.nauts; ++i) end_aut = end_aut || w.t == w.auts[i] + w.aut;
            for (int i = 0; i < w.nwins; ++i) end_win = end_win || w.t == w.wins[i] + w.L;
            if (end_aut && !w.dead) ae.push_back(w.E);
            if (end_win && !w.dead) wint_alive++;
        }
        has_prev = false;
        int last_end = -1;
        for (int i = 0; i < w.nwins; ++i) last_end = std::max(last_end, w.wins[i] + w.L);
        info[0] = (w.t >= LIFE && !w.dead) ? 1.0 : 0.0;
        info[1] = w.t;
        info[2] = (double)on.size();
        info[3] = wint_alive;
        info[4] = (last_end >= 0 && (w.t > last_end || (w.t == last_end && !w.dead))) ? 1.0 : 0.0;
        info[5] = (double)ae.size();
        info[6] = meals[0][0]; info[7] = meals[0][1]; info[8] = meals[1][0]; info[9] = meals[1][1];
        info[10] = (double)calm.size(); info[11] = calm.empty() ? 0.0 : pairwise(calm.data(), (long)calm.size()) / calm.size();
        info[12] = (double)warn.size(); info[13] = warn.empty() ? 0.0 : pairwise(warn.data(), (long)warn.size()) / warn.size();
        info[14] = (w.dead && !w.in_winter()) ? 1.0 : 0.0;
        info[15] = nph;
        for (size_t i = 0; i < on.size(); ++i) onset[i] = on[i];
        for (size_t i = 0; i < ae.size(); ++i) autend[i] = ae[i];
        for (int k = 0; k < 5; ++k) hmean[k] = hs[k].empty() ? 0.0 : pairwise(hs[k].data(), (long)hs[k].size()) / hs[k].size();
        for (int i = 0; i < nph; ++i) horder[i] = order[i];
    }
};

}  // namespace

extern "C" {

// kind 0: random(); 1: choice(n, p); 2: integers(0, n). count draws into out; the state is updated in place.
void rng_draw(uint64_t* st, int kind, int n, const double* p, int count, double* out) {
    PCG64 g;
    g.set(st);
    for (int i = 0; i < count; ++i)
        out[i] = kind == 0 ? g.random() : kind == 1 ? (double)g.choice(n, p) : (double)g.integers(n);
    g.get(st);
}

void* tr_new(int ntau, const double* taus, double scale, int mem_learn, int hurts, int bumps,
             const double* params, const double* mem_w, double vbar, const uint64_t* rng_state,
             long long steps, int nsnaps, const long long* snaps) {
    Trainer* T = new Trainer();
    T->ntau = ntau;
    for (int i = 0; i < ntau; ++i) T->taus[i] = taus[i];
    T->scale = scale;
    T->mem_learn = mem_learn; T->hurts = hurts; T->bumps = bumps;
    int o = 0;
    for (int k = 0; k < 13; ++k) { T->net.p[k].assign(params + o, params + o + P_SIZES[k]); o += P_SIZES[k]; }
    T->mw.assign(mem_w, mem_w + T->nx());
    T->vbar = vbar;
    T->has_prev = false;
    T->rng.set(rng_state);
    T->total = 0; T->steps = steps; T->updates = 0; T->deaths = 0; T->deaths_out = 0;
    T->snaps.assign(snaps, snaps + nsnaps);
    return T;
}

void tr_free(void* h) { delete (Trainer*)h; }
// V2-33: the eye (kept across lives; 0 the 3 x 3 view, 1 the ring, 2 blind), receptors, fog
void tr_set_eye(void* h, int mode, int nr, double fog) {
    Trainer* T = (Trainer*)h;
    T->eye_mode = mode; T->eye_nr = nr; T->eye_fog = fog;
    T->w.eye_mode = mode; T->w.eye_nr = nr; T->w.eye_fog = fog;
}
// V2-35: the forecast's inputs, PREDICT, the world's light, the learner's discount
void tr_set_v235(void* h, int v235, int eye_in, int predict, int dark, double gamma_l) {
    Trainer* T = (Trainer*)h;
    T->v235 = v235; T->eye_in = eye_in; T->predict = predict; T->dark = dark; T->gamma_l = gamma_l;
    T->w.dark = dark;
    T->mw.assign(T->nx(), 0.0); T->vbar = 0.0; T->has_prev = false;   // the forecast starts from zeros at its new size
}
// V2-35's detectability gate: one test-like life (nothing learns), recording each step's forecast inputs x (nx numbers),
// the calendar's season level and whether it is winter; returns the number of steps recorded (<= maxT)
int tr_trace_life(void* h, double* X, double* season, int* winter, int maxT) {
    Trainer* T = (Trainer*)h;
    World& w = T->w;
    int n = 0;
    while (!w.done() && n < maxT) {
        double x[32];
        T->features(false, x);
        for (int i = 0; i < T->nx(); ++i) X[(size_t)n * T->nx() + i] = x[i];
        season[n] = w.season(); winter[n] = w.in_winter() ? 1 : 0;
        n++;
        double lv[4] = {w.s_def(), w.f_def(), w.curiosity_level(), T->level4()};
        double m[C * NN], val;
        w.obs_map(m);
        int ab = T->act(m, lv, w.pos, &val);
        int a = T->reflexes ? T->rfx.act(w, ab) : ab;
        bool ate;
        w.step(a, &ate);
    }
    return n;
}
// V2-35's checks: [fog now, eye hit share, eye brightness, season level the brain would get]
void tr_light(void* h, double* out) {
    Trainer* T = (Trainer*)h;
    out[0] = T->w.eye_fog; out[1] = T->w.eye_hit; out[2] = T->w.eye_bright; out[3] = T->level4();
}
// V2-35's gates: the eye-matched scripts (CC2's oracle on its own eye-built memory instead of the true world).
// fill 0: eat when E < 150 (hungry-only); fill 1: also when E < 175 while the calendar says autumn (told the season).
// Rest: CC2's rule on the remembered shelter. With no remembered target, explore: the nearest unseen open cell, else the
// stalest seen one. resting is kept by the caller between steps.
// V2-35 diagnosis only (not a gate): mode 1 = in winter, with no remembered full food, stay still (CC2's oracle stays when
// no food is full anywhere) instead of exploring; otherwise exactly tr_script_act
int tr_script_act(void* h, int fill, int* resting);
static double g_fill_line = 175.0;                  // the informed script's autumn line (diagnosis mode 2: 195)
int tr_script_diag(void* h, int fill, int* resting, int mode) {
    Trainer* T = (Trainer*)h;
    World& w = T->w;
    g_fill_line = (mode & 2) ? 195.0 : 175.0;
    if ((mode & 1) && w.in_winter()) {
        bool any = false;
        for (int c = 0; c < NN; ++c) any = any || w.m_food[c];
        if (!any && !*resting && !(w.F >= 80 && w.E >= 60)) return 4;
    }
    int r = tr_script_act(h, fill, resting);
    g_fill_line = 175.0;
    return r;
}
int tr_script_act(void* h, int fill, int* resting) {
    Trainer* T = (Trainer*)h;
    World& w = T->w;
    int sk = -1;
    for (int c = 0; c < NN && sk < 0; ++c)
        if (w.m_shelter[c]) sk = c;
    if (*resting && (w.F <= 0 || w.E < 50)) *resting = 0;
    if (!*resting && w.F >= 80 && w.E >= 60 && sk >= 0) *resting = 1;
    unsigned char goal[NN];
    if (*resting) {
        if (w.pos == sk) return 4;
        std::memset(goal, 0, NN); goal[sk] = 1;
        int a = bfs_path(w.m_wall, w.pos, goal);
        if (a >= 0) return a;
        *resting = 0;
    }
    double line = (fill && w.season() > 0) ? g_fill_line : E_SET;
    if (w.E >= line) return 4;
    bool any = false;
    for (int c = 0; c < NN; ++c) { goal[c] = w.m_food[c]; any = any || goal[c]; }
    if (any) {
        int a = bfs_path(w.m_wall, w.pos, goal);
        if (a >= 0) return a;
    }
    any = false;
    for (int c = 0; c < NN; ++c) { goal[c] = !w.m_seen[c]; any = any || goal[c]; }
    if (!any) {
        int best = -1;
        for (int c = 0; c < NN; ++c)
            if (!w.m_wall[c] && c != w.pos && (best < 0 || w.m_last[c] < w.m_last[best])) best = c;
        std::memset(goal, 0, NN);
        if (best >= 0) goal[best] = 1;
    }
    int a = bfs_path(w.m_wall, w.pos, goal);
    return a >= 0 ? a : 4;
}
// V2-34: the clean foundation's switches (cmem 1 needs the eye, mode 1)
void tr_set_clean(void* h, int cmem, int reflexes, int fr_rest, long long nursery, int kind_noise) {
    Trainer* T = (Trainer*)h;
    T->cmem = cmem; T->reflexes = reflexes; T->fr_rest = fr_rest; T->nursery = nursery; T->kind_noise = kind_noise;
    T->w.cmem = cmem; T->w.kind_noise = kind_noise;
}

// one life's land and calendar, from Python (make_land, schedule, codes_for, default_rng(reloc_seed))
void tr_start_life(void* h, const unsigned char* walls, int shelter, const int* patches, int start,
                   int nsched, const int* sched, const uint64_t* reloc_state, int R, const int* code,
                   int L, int aut, int nauts, const int* auts, int nwins, const int* wins) {
    Trainer* T = (Trainer*)h;
    World& w = T->w;
    w = World();
    w.eye_mode = T->eye_mode; w.eye_nr = T->eye_nr; w.eye_fog = T->eye_fog;   // V2-33
    w.cmem = T->cmem; w.kind_noise = T->kind_noise;                           // V2-34
    w.dark = T->dark;                                                         // V2-35
    std::memset(w.m_col, 0, NN);
    std::memcpy(w.walls, walls, NN);
    w.shelter = shelter;
    std::memset(w.food_has, 0, NN);
    for (int i = 0; i < 3; ++i) {
        w.patch[i] = patches[i];
        int cs[4];
        World::block_cells(patches[i], cs);
        for (int c : cs) { w.food_has[c] = 1; w.food_t[c] = 0; }
    }
    w.pos = start; w.E = E0; w.F = 0.0; w.t = 0; w.dead = false;
    w.sched.clear();
    for (int i = 0; i < nsched; ++i) w.sched.push_back({sched[2 * i], sched[2 * i + 1]});
    w.sched_at = 0;
    w.reloc.set(reloc_state);
    w.R = R;
    for (int i = 0; i < 3; ++i) w.code[i] = code[i];
    std::memset(w.tpos, 0, sizeof(w.tpos)); std::memset(w.tneg, 0, sizeof(w.tneg));
    w.L = L; w.aut = aut; w.nauts = nauts; w.nwins = nwins;
    for (int i = 0; i < nauts; ++i) w.auts[i] = auts[i];
    for (int i = 0; i < nwins; ++i) w.wins[i] = wins[i];
    w.has_tr = false; w.tr_t = -1;
    std::memset(w.m_wall, 0, NN); std::memset(w.m_seen, 0, NN); std::memset(w.m_food, 0, NN);
    std::memset(w.m_shelter, 0, NN);
    for (int c = 0; c < NN; ++c) w.m_last[c] = -1;
    w.write_view();
    T->rfx = Reflex();
    T->sm.clear(); T->sl.clear(); T->sc.clear(); T->sa.clear(); T->sr.clear();
}

int tr_run(void* h) { return ((Trainer*)h)->run(); }

void tr_set_rng(void* h, const uint64_t* st) { ((Trainer*)h)->rng.set(st); }
void tr_set_mem(void* h, const double* mem_w, double vbar, int swap_from) {
    Trainer* T = (Trainer*)h;
    T->mw.assign(mem_w, mem_w + T->nx());
    T->vbar = vbar;
    T->swap_from = swap_from;
}
void tr_test_life(void* h, int has_mem, double* info, double* onset, double* autend, double* hmean, int* horder) {
    ((Trainer*)h)->test_life(has_mem, info, onset, autend, hmean, horder);
}

// read back: params (281), mem_w, info [vbar, total, updates, deaths, deaths_out, n_onset, t, E, F, pos, dead],
// the action rng's state, onsetE (n_onset values)
void tr_get(void* h, double* params, double* mem_w, double* info, uint64_t* rng_state, double* onset) {
    Trainer* T = (Trainer*)h;
    int o = 0;
    for (int k = 0; k < 13; ++k) {
        std::memcpy(params + o, T->net.p[k].data(), P_SIZES[k] * sizeof(double));
        o += P_SIZES[k];
    }
    std::memcpy(mem_w, T->mw.data(), T->nx() * sizeof(double));
    info[0] = T->vbar; info[1] = (double)T->total; info[2] = (double)T->updates; info[3] = T->deaths;
    info[4] = T->deaths_out; info[5] = (double)T->onsetE.size(); info[6] = T->w.t; info[7] = T->w.E;
    info[8] = T->w.F; info[9] = T->w.pos; info[10] = T->w.dead;
    T->rng.get(rng_state);
    if (onset && !T->onsetE.empty()) std::memcpy(onset, T->onsetE.data(), T->onsetE.size() * sizeof(double));
}

int tr_onset_count(void* h) { return (int)((Trainer*)h)->onsetE.size(); }

// world-only checks: the obs map, one world step with a given action (no brain, no lessons), the reflexes, the state
void tr_world_obs(void* h, double* m) { ((Trainer*)h)->w.obs_map(m); }
double tr_world_step(void* h, int a, int* ate) {
    bool b;
    double cur = ((Trainer*)h)->w.step(a, &b);
    *ate = b;
    return cur;
}
int tr_reflex(void* h, int a) { Trainer* T = (Trainer*)h; return T->rfx.act(T->w, a); }
void tr_set_nf(void* h, double nf) { ((Trainer*)h)->w.nf = nf; }      // V2-34's checks: the nursery factor now
void tr_check_cmem(void* h, int* out) {             // V2-34's checks: cells sensed this step, wrong colours, bad values
    World& w = ((Trainer*)h)->w;
    int sensed = 0, wrong = 0, bad = 0;
    for (int c = 0; c < NN; ++c) {
        int v = w.m_col[c];
        if (v != 0 && v != w.code[0] && v != w.code[1] && v != w.code[2]) bad++;
        if (w.m_last[c] == w.t) { sensed++; wrong += v != w.touch_colour(c); }
    }
    out[0] = sensed; out[1] = wrong; out[2] = bad;
}
void tr_world_mem(void* h, unsigned char* out) {     // V2-34's checks: per cell seen, colour memory, wall, food, shelter
    World& w = ((Trainer*)h)->w;
    for (int c = 0; c < NN; ++c) {
        out[5 * c] = w.m_seen[c]; out[5 * c + 1] = w.m_col[c]; out[5 * c + 2] = w.m_wall[c];
        out[5 * c + 3] = w.m_food[c]; out[5 * c + 4] = w.m_shelter[c];
    }
}
void tr_world_state(void* h, double* s) {            // t, E, F, pos, dead, curiosity, season, in_winter
    World& w = ((Trainer*)h)->w;
    s[0] = w.t; s[1] = w.E; s[2] = w.F; s[3] = w.pos; s[4] = w.dead; s[5] = w.curiosity_level(); s[6] = w.season();
    s[7] = w.in_winter();
}


// the childhood (C++ step 5): fade (the parent present while total < fade), parts Y and FR, the replay generator
void tr_child_setup(void* h, long long fade, int partY, int partFR, const uint64_t* rrng_state) {
    Trainer* T = (Trainer*)h;
    T->child = true; T->fade = fade; T->partY = partY; T->partFR = partFR;
    T->rrng.set(rrng_state);
}
// one training life of the childhood (call tr_start_life first); the per-life state reset as w3b's loop does
int tr_run_child(void* h) {
    Trainer* T = (Trainer*)h;
    T->records.clear(); T->since_event = 0; T->replays = 0; T->events = 0; T->wsum = 0.0; T->script_resting = false;
    return T->run_child();
}
// [copy, y, replay updates; the last life's events, replays and summed mean window weight; the store's size]
void tr_child_info(void* h, double* out, uint64_t* rrng_state) {
    Trainer* T = (Trainer*)h;
    out[0] = (double)T->upd_copy; out[1] = (double)T->upd_y; out[2] = (double)T->upd_replay;
    out[3] = T->events; out[4] = T->replays; out[5] = T->wsum; out[6] = (double)T->store.size();
    T->rrng.get(rrng_state);
}

}  // extern "C"
