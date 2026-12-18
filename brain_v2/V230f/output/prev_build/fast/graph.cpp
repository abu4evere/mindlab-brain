// graph: SHAPE-1's engine (brain_v2/SHAPE/questions.md, SHAPE1-frozen), 16 Dec 2026.
// Bob's world and body on any graph of places (lattices of 1-5 dimensions, an irregular graph), graph-Bob's brain
// (reward and passability maps from each place's 5 channels and their mean and maximum over its links; value
// iteration along the links; a move bias corrected by log k), and the childhood (BEST's recipe, as life.cpp's
// run_child: the scripted parent with its fading copy steps, the reflexes, A2C, bump lessons, Y and FR with the
// replay), the test life, and the two scripts ORACLE (V2-15's O-FED on the true world) and RANDOM.
// Actions at a place: 0..D-1 = the move along link slot s (only where a link exists), D = stay.
// Lands come from brain_v2/SHAPE/lands.py; the kept copies and snapshots are taken in Python between lives.
#include <algorithm>
#include <cmath>
#include <cstring>
#include <deque>
#include <memory>
#include <vector>
#include "rng.hpp"

namespace {

const double E0 = 150, EMAX = 200, E_SET = 150, MEAL = 30;
const double F_SHELTER = 10, F_TIRED = 100, F_CAP = 200;
const int LIFE = 3000, REL_FAR = 5, PATCH = 4;
const double TAU = 200.0;
const double F_LINE = 90.0, E_HUNGER = 40.0, H_LINE = 80.0;
const double LR = 0.01, ENT = 0.01, CLIP = 1.0, BUMP_LR = 0.05, GAMMA = 0.97, D_MAX = 2.0;
const int SEG = 64, BUMP_BATCH = 64, CH = 5, NF = 15, NLEV = 4;
// the brain's numbers, in this order: W0 br Ws Wf Wc Wp bp g lb bs bm wv bv (84)
enum { W0 = 0, BR = 15, WS = 16, WF = 31, WC = 46, WP = 61, BP = 76, G = 77, LB = 78, BS = 79, BM = 80, WV = 81,
       BV = 82, NPAR = 83 };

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

// ------------------------------------------------------------------------------------------------ the graph
struct Graph {                                    // one land's places and links (shared with the remembered moments)
    int P = 0, D = 0;
    std::vector<int> adj;
    int nb(int p, int s) const { return adj[(size_t)p * D + s]; }
};

// ------------------------------------------------------------------------------------------------ the world
struct World {
    int P = 0, D = 0;
    std::shared_ptr<const Graph> gr;
    std::vector<int> adj, clus;
    std::vector<short> dist;
    std::vector<unsigned char> walls, food_has, m_wall, m_seen, m_food, m_shelter;
    std::vector<long long> food_t;
    std::vector<int> m_last;
    int shelter = 0, patch[3] = {0, 0, 0}, pos = 0, t = 0, R = 200;
    double E = E0, F = 0;
    bool dead = false;
    std::vector<std::pair<int, int>> sched;
    size_t sched_at = 0;
    PCG64 reloc;
    int code[3] = {0, 0, 0};
    double tpos[8][3], tneg[8][3];

    int nb(int p, int s) const { return adj[(size_t)p * D + s]; }
    bool food_full(int c) const { return food_has[c] && food_t[c] <= t; }
    bool done() const { return dead || t >= LIFE; }
    double s_def() const { return std::max(0.0, E_SET - E) / E_SET; }
    double f_def() const { return std::min(F, F_CAP) / F_CAP; }
    double drive() const { double s = s_def(), f = f_def(); return s * s + f * f; }

    void see(int c) {
        m_seen[c] = 1; m_wall[c] = walls[c]; m_food[c] = food_full(c); m_shelter[c] = c == shelter; m_last[c] = t;
    }
    void write_view() {                           // the agent's place, then its linked places in slot order
        see(pos);
        for (int s = 0; s < D; ++s) {
            int n = nb(pos, s);
            if (n >= 0) see(n);
        }
    }
    double u_of(int c) const {
        if (m_wall[c]) return 0.0;
        return m_seen[c] ? 1.0 - std::exp((double)(-(t - m_last[c])) / TAU) : 1.0;
    }
    double curiosity_level() const {
        std::vector<double> open;
        open.reserve(P);
        for (int c = 0; c < P; ++c)
            if (!m_wall[c]) open.push_back(u_of(c));
        return pairwise(open.data(), (long)open.size()) / open.size();
    }
    void pred(double p[8][3]) const {
        for (int k = 0; k < 8; ++k)
            for (int j = 0; j < 3; ++j) {
                double n = tpos[k][j] + tneg[k][j];
                p[k][j] = n > 0 ? tpos[k][j] / std::max(n, 1.0) : 0.0;
            }
    }
    int code_at(int c) const {
        int v = 0;
        if (m_wall[c]) v = code[0];
        if (m_food[c]) v = code[1];
        if (m_shelter[c]) v = code[2];
        return v;
    }
    // the five channels of every place: predicted wall, unseen, predicted food, predicted shelter, staleness
    void obs(double* f) const {
        double p[8][3];
        pred(p);
        for (int c = 0; c < P; ++c) {
            int k = code_at(c);
            double* o = f + (size_t)c * CH;
            o[0] = m_seen[c] ? p[k][0] : 0.0;
            o[1] = m_seen[c] ? 0.0 : 1.0;
            o[2] = m_seen[c] ? p[k][1] : 0.0;
            o[3] = m_seen[c] ? p[k][2] : 0.0;
            o[4] = u_of(c);
        }
    }
    bool in_cluster(int centre, int c) const {
        for (int i = 0; i < PATCH; ++i)
            if (clus[(size_t)centre * PATCH + i] == c) return true;
        return false;
    }
    void relocate(int i) {
        int old = patch[i];
        for (int j = 0; j < PATCH; ++j) food_has[clus[(size_t)old * PATCH + j]] = 0;
        std::vector<unsigned char> taken(P, 0);
        taken[shelter] = 1;
        for (int j = 0; j < 3; ++j)
            if (j != i)
                for (int k = 0; k < PATCH; ++k) taken[clus[(size_t)patch[j] * PATCH + k]] = 1;
        std::vector<int> cand;
        for (int c = 0; c < P; ++c) {
            if (clus[(size_t)c * PATCH] < 0) continue;
            bool ok = dist[(size_t)old * P + c] >= REL_FAR && !in_cluster(c, pos);
            for (int k = 0; k < PATCH && ok; ++k) ok = !taken[clus[(size_t)c * PATCH + k]];
            if (ok) cand.push_back(c);
        }
        int nw = cand[(size_t)reloc.integers((int64_t)cand.size())];
        patch[i] = nw;
        for (int k = 0; k < PATCH; ++k) {
            int c = clus[(size_t)nw * PATCH + k];
            food_has[c] = 1;
            food_t[c] = t;
        }
    }
    double base_step(int a, bool* ate) {
        bool moved = false;
        if (a < D) {
            int n = nb(pos, a);
            if (n >= 0 && !walls[n]) { pos = n; moved = true; }
        }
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
        double cur = u_of(pos);                   // curiosity of the view, before the view is written
        for (int s = 0; s < D; ++s) {
            int n = nb(pos, s);
            if (n >= 0) cur += u_of(n);
        }
        write_view();
        if (E <= 0) dead = true;
        return cur;
    }
    void add(int k, int j, bool y) { (y ? tpos : tneg)[k][j] += 1; }
    double step(int a, bool* ate) {               // w3r's meaning table on the graph
        int here = pos, tgt = (a < D) ? nb(pos, a) : pos;
        int cm_tgt = (tgt >= 0) ? code_at(tgt) : 0, cm_here = code_at(here);
        double F0 = F;
        double cur = base_step(a, ate);
        bool moved = pos != here;
        int cm_on = moved ? cm_tgt : cm_here;
        if (a < D) add(cm_tgt, 0, !moved);
        if (*ate) add(cm_on, 1, true);
        else if (E < EMAX) add(cm_on, 1, false);
        if (F < F0) add(cm_on, 2, true);
        else if (F0 > 0) add(cm_on, 2, false);
        return cur;
    }
    // breadth-first search on a wall map (unknown places open); the first action toward the nearest goal, D if the
    // agent stands on a goal, -1 if none is reachable
    int bfs(const unsigned char* wallmap, const unsigned char* goal) const {
        bool any = false;
        for (int c = 0; c < P; ++c) any = any || goal[c];
        if (!any) return -1;
        if (goal[pos]) return D;
        std::vector<int> prev(P, -2), q;
        q.reserve(P);
        prev[pos] = -1;
        q.push_back(pos);
        for (size_t h = 0; h < q.size(); ++h) {
            int c = q[h];
            if (goal[c]) {
                while (prev[c] != pos) c = prev[c];
                for (int s = 0; s < D; ++s)
                    if (nb(pos, s) == c) return s;
                return -1;
            }
            for (int s = 0; s < D; ++s) {
                int n = nb(c, s);
                if (n < 0 || prev[n] != -2 || wallmap[n]) continue;
                prev[n] = c;
                q.push_back(n);
            }
        }
        return -1;
    }
    int shelter_known() const {
        for (int c = 0; c < P; ++c)
            if (m_shelter[c]) return c;
        return -1;
    }
    int move_count() const {                      // k: the moves not known to be blocked (at least 1)
        int k = 0;
        for (int s = 0; s < D; ++s) {
            int n = nb(pos, s);
            if (n >= 0 && !m_wall[n]) ++k;
        }
        return std::max(1, k);
    }
};

// w3m.Reflex ("walk") then w3n.Body (hunger), on the graph
struct Reflex {
    bool on = false, hungry = false, has_lastE = false;
    double lastE = 0;
    bool forced = false;                          // did the reflex decide this step?
    int act(const World& w, int a) {
        int b = a;
        forced = false;
        if (on && (w.F <= 0 || w.E < E_HUNGER)) on = false;
        int sk = w.shelter_known();
        if (!on && w.F >= F_LINE && w.E >= E_HUNGER && sk >= 0) on = true;
        if (on) {
            if (w.pos == sk) { b = w.D; forced = true; }
            else {
                std::vector<unsigned char> goal(w.P, 0);
                goal[sk] = 1;
                int s = w.bfs(w.m_wall.data(), goal.data());
                if (s < 0) { on = false; b = a; }
                else { b = s; forced = true; }
            }
        }
        if (hungry && has_lastE && w.E > lastE) hungry = false;
        bool foods = false;
        for (int c = 0; c < w.P; ++c) foods = foods || w.m_food[c];
        if (!hungry && w.E <= H_LINE && foods) hungry = true;
        if (hungry) {
            int s = foods ? w.bfs(w.m_wall.data(), w.m_food.data()) : -1;
            if (s < 0) hungry = false;
            else {
                if (on) on = false;
                b = s;
                forced = true;
            }
        }
        lastE = w.E;
        has_lastE = true;
        return b;
    }
};

// V2-15's O-FED on the true world: its own rest rule, then food when E < 150
struct Oracle {
    bool resting = false;
    int act(const World& w) {
        if (resting && (w.F <= 0 || w.E < 50)) resting = false;
        if (!resting && w.F >= 80 && w.E >= 60) resting = true;
        if (resting) {
            if (w.pos == w.shelter) return w.D;
            std::vector<unsigned char> goal(w.P, 0);
            goal[w.shelter] = 1;
            int a = w.bfs(w.walls.data(), goal.data());
            if (a >= 0) return a;
            resting = false;
        }
        if (w.E >= E_SET) return w.D;
        std::vector<unsigned char> full(w.P, 0);
        bool any = false;
        for (int c = 0; c < w.P; ++c) { full[c] = w.food_full(c); any = any || full[c]; }
        int a = any ? w.bfs(w.walls.data(), full.data()) : -1;
        return a < 0 ? w.D : a;
    }
};

// ------------------------------------------------------------------------------------------------ the brain
// a remembered moment: its land's graph, the 5 channels of every place (the features are recomputed from them),
// the levels, the place, the action and k
struct Rec { std::shared_ptr<const Graph> gr; std::vector<double> f; double lev[3]; int cell, a, k; };

struct Brain {
    std::vector<double> p;                        // NPAR numbers
    int K = 30;
    double gam() const { return 1.0 / (1.0 + std::exp(-p[G])); }

    // the 15 features of every place: its 5 channels, their mean and their maximum over its links
    static void features(const Graph& w, const double* f, double* X) {
        for (int c = 0; c < w.P; ++c) {
            double* x = X + (size_t)c * NF;
            int k = 0;
            for (int j = 0; j < CH; ++j) { x[j] = f[(size_t)c * CH + j]; x[CH + j] = 0.0; x[2 * CH + j] = -1e300; }
            for (int s = 0; s < w.D; ++s) {
                int n = w.nb(c, s);
                if (n < 0) continue;
                ++k;
                for (int j = 0; j < CH; ++j) {
                    double v = f[(size_t)n * CH + j];
                    x[CH + j] += v;
                    x[2 * CH + j] = std::max(x[2 * CH + j], v);
                }
            }
            for (int j = 0; j < CH; ++j) {
                x[CH + j] = k ? x[CH + j] / k : 0.0;
                if (!k) x[2 * CH + j] = 0.0;
            }
        }
    }
    // the plan on one map: r, pas, the K rounds (values before each round and the chosen action), the last q, v
    struct Plan {
        std::vector<double> r, pas, q, v, vtr;
        std::vector<unsigned char> amtr;
    };
    void plan(const Graph& w, const double* X, const double* lev, Plan& f) const {
        const int P = w.P, D = w.D, A = D + 1;
        f.r.assign(P, 0.0); f.pas.assign(P, 0.0); f.q.assign((size_t)P * A, -1e300); f.v.assign(P, 0.0);
        f.vtr.assign((size_t)K * P, 0.0); f.amtr.assign((size_t)K * P, 0);
        const int keys[NLEV] = {W0, WS, WF, WC};
        double lv[NLEV] = {1.0, lev[0], lev[1], lev[2]};
        for (int c = 0; c < P; ++c) {
            const double* x = X + (size_t)c * NF;
            double tot = 0.0;
            for (int j = 0; j < NLEV; ++j) {
                double part = 0.0;
                for (int i = 0; i < NF; ++i) part += x[i] * p[keys[j] + i];
                tot += part * lv[j];
            }
            f.r[c] = tot + p[BR];
            double u = 0.0;
            for (int i = 0; i < NF; ++i) u += x[i] * p[WP + i];
            f.pas[c] = 1.0 / (1.0 + std::exp(-(u + p[BP])));
        }
        double gm = gam();
        if (K == 0) {                             // NO-PLAN: the actor reads r of each linked place (and its own)
            for (int c = 0; c < P; ++c) {
                for (int s = 0; s < D; ++s) {
                    int n = w.nb(c, s);
                    if (n >= 0) f.q[(size_t)c * A + s] = f.r[n];
                }
                f.q[(size_t)c * A + D] = f.r[c];
                f.v[c] = f.r[c];
            }
            return;
        }
        std::vector<double> v(f.r), nxt(P);
        for (int k = 0; k < K; ++k) {
            std::memcpy(&f.vtr[(size_t)k * P], v.data(), P * sizeof(double));
            for (int c = 0; c < P; ++c) {
                double* qc = &f.q[(size_t)c * A];
                double best = -1e300;
                int am = D;
                for (int s = 0; s < D; ++s) {
                    int n = w.nb(c, s);
                    if (n < 0) continue;
                    double a1 = f.pas[n] * v[n], a2 = (1.0 - f.pas[n]) * v[c];
                    double qv = gm * (a1 + a2) + f.r[c];
                    if (k == K - 1) qc[s] = qv;
                    if (qv > best) { best = qv; am = s; }
                }
                double qs = gm * v[c] + f.r[c];
                if (k == K - 1) qc[D] = qs;
                if (qs > best) { best = qs; am = D; }
                f.amtr[(size_t)k * P + c] = (unsigned char)am;
                nxt[c] = best;
            }
            v.swap(nxt);
        }
        f.v = v;
    }
    // the policy at the agent's place: logits over the D + 1 actions (invalid moves -inf)
    void logits(const Graph& w, const Plan& f, int cell, int k, double* z) const {
        const int D = w.D, A = D + 1;
        double beta = std::exp(p[LB]);
        for (int s = 0; s < D; ++s)
            z[s] = (w.nb(cell, s) >= 0) ? beta * f.q[(size_t)cell * A + s] + p[BM] - std::log((double)k) : -1e300;
        z[D] = beta * f.q[(size_t)cell * A + D] + p[BS];
    }
    static void softmax(const double* z, int n, double* pi) {
        double mx = -1e300;
        for (int a = 0; a < n; ++a) mx = std::max(mx, z[a]);
        std::vector<double> e(n);
        for (int a = 0; a < n; ++a) e[a] = z[a] <= -1e299 ? 0.0 : std::exp(z[a] - mx);
        double s = pairwise(e.data(), n);
        for (int a = 0; a < n; ++a) pi[a] = e[a] / s;
    }
    // gradients of a batch of (plan, cell, dlogits, dvalue): writes g (NPAR)
    void backprop(const std::vector<const Graph*>& grs, const std::vector<const double*>& Xs,
                  const std::vector<const double*>& levs, std::vector<Plan>& plans, const std::vector<int>& cells,
                  const std::vector<std::vector<double>>& dl, const std::vector<double>& dv,
                  std::vector<double>& g) const {
        g.assign(NPAR, 0.0);
        double beta = std::exp(p[LB]), gm = gam(), dgam = 0.0;
        const int keys[NLEV] = {W0, WS, WF, WC};
        std::vector<double> dq, dvn, dvp, dr, dpas, dm;
        for (size_t b = 0; b < plans.size(); ++b) {
            const Graph& w = *grs[b];
            const int P = w.P, D = w.D, A = D + 1;
            dq.assign((size_t)P * A, 0.0); dm.assign((size_t)P * A, 0.0);
            dvn.assign(P, 0.0); dvp.assign(P, 0.0); dr.assign(P, 0.0); dpas.assign(P, 0.0);
            const Plan& f = plans[b];
            int c = cells[b];
            for (int a = 0; a < A; ++a) {
                double d = dl[b][a];
                if (d == 0.0) continue;
                if (a < D) g[BM] += d; else g[BS] += d;
                g[LB] += d * beta * f.q[(size_t)c * A + a];
                dq[(size_t)c * A + a] += beta * d;
            }
            g[WV] += dv[b] * f.v[c];
            g[BV] += dv[b];
            dvn[c] += p[WV] * dv[b];
            if (K == 0) {
                for (int s = 0; s < D; ++s) {
                    int n = w.nb(c, s);
                    if (n >= 0) dr[n] += dq[(size_t)c * A + s];
                }
                dr[c] += dq[(size_t)c * A + D] + dvn[c];
            } else {
                for (int k = K - 1; k >= 0; --k) {
                    const double* vk = &f.vtr[(size_t)k * P];
                    const unsigned char* am = &f.amtr[(size_t)k * P];
                    const bool full = k == K - 1;
                    std::fill(dvp.begin(), dvp.end(), 0.0);
                    for (int x = 0; x < P; ++x) {
                        double* d = &dm[(size_t)x * A];
                        for (int a = 0; a < A; ++a) d[a] = full ? dq[(size_t)x * A + a] : 0.0;
                        d[am[x]] += dvn[x];
                        double sum = 0.0;
                        for (int a = 0; a < A; ++a) sum += d[a];
                        dr[x] += sum;
                        for (int a = 0; a < A; ++a) {
                            if (d[a] == 0.0) continue;
                            double m;
                            if (a < D) {
                                int n = w.nb(x, a);
                                m = f.pas[n] * vk[n] + (1.0 - f.pas[n]) * vk[x];
                            } else m = vk[x];
                            dgam += d[a] * m;
                            d[a] *= gm;               // now dm
                        }
                    }
                    for (int x = 0; x < P; ++x) {
                        const double* d = &dm[(size_t)x * A];
                        dvp[x] += d[D];
                        for (int s = 0; s < D; ++s) {
                            if (d[s] == 0.0) continue;
                            int n = w.nb(x, s);
                            dvp[x] += d[s] * (1.0 - f.pas[n]);
                            dvp[n] += d[s] * f.pas[n];
                            dpas[n] += d[s] * (vk[n] - vk[x]);
                        }
                    }
                    dvn.swap(dvp);
                }
                for (int x = 0; x < P; ++x) dr[x] += dvn[x];
            }
            const double* X = Xs[b];
            double lv[NLEV] = {1.0, levs[b][0], levs[b][1], levs[b][2]};
            for (int x = 0; x < P; ++x) {
                const double* xf = X + (size_t)x * NF;
                if (dr[x] != 0.0) {
                    g[BR] += dr[x];
                    for (int j = 0; j < NLEV; ++j)
                        for (int i = 0; i < NF; ++i) g[keys[j] + i] += dr[x] * lv[j] * xf[i];
                }
                double du = dpas[x] * f.pas[x] * (1.0 - f.pas[x]);
                if (du != 0.0) {
                    g[BP] += du;
                    for (int i = 0; i < NF; ++i) g[WP + i] += du * xf[i];
                }
            }
        }
        g[G] = dgam * gm * (1.0 - gm);
    }
    void apply(const std::vector<double>& g) {    // one SGD step, the gradient clipped by its norm
        double n2 = 0.0;
        for (double x : g) n2 += x * x;
        double n = std::sqrt(n2), s = n > 0 ? std::min(1.0, CLIP / n) : 1.0;
        for (int i = 0; i < NPAR; ++i) p[i] -= LR * s * g[i];
    }
};

// ------------------------------------------------------------------------------------------------ the trainer
struct Trainer {
    Brain brain;
    World w;
    Reflex rfx;
    PCG64 rng, rrng;
    long long total = 0, steps = 0, updates = 0, fade = 0, since_event = 0;
    bool bumps = true, script_resting = false;
    int partY = 1, partFR = 1, replays = 0, events = 0, deaths = 0;
    double wsum = 0.0, st_n[2] = {0, 0}, st_s1[2] = {0, 0}, st_s2[2] = {0, 0};
    long long upd_copy = 0, upd_y = 0, upd_replay = 0;
    std::vector<double> brows, bys;
    std::deque<Rec> records;
    std::deque<std::pair<std::vector<Rec>, std::vector<double>>> store;
    std::vector<Rec> seg;
    std::vector<double> sr, sr_ret;
    // reported by test lives
    long long reflex_steps = 0, reflex_meals = 0;

    void levels(double* lv) const { lv[0] = w.s_def(); lv[1] = w.f_def(); lv[2] = w.curiosity_level(); }
    // the 5 channels of every place (f) and their 15 features (X)
    void observe(std::vector<double>& f, std::vector<double>& X) const {
        f.resize((size_t)w.P * CH);
        w.obs(f.data());
        X.resize((size_t)w.P * NF);
        Brain::features(*w.gr, f.data(), X.data());
    }
    int act(const std::vector<double>& X, const double* lv, int cell, int k, double* val) {
        Brain::Plan f;
        brain.plan(*w.gr, X.data(), lv, f);
        const int A = w.D + 1;
        std::vector<double> z(A), pi(A);
        brain.logits(*w.gr, f, cell, k, z.data());
        Brain::softmax(z.data(), A, pi.data());
        *val = brain.p[WV] * f.v[cell] + brain.p[BV];
        return rng.choice(A, pi.data());
    }
    // one supervised (imitation) step or one A2C step on a batch of records (each on its own land's graph)
    void learn(const std::vector<const Rec*>& recs, const std::vector<double>* rets, const std::vector<double>* wts) {
        const int T = (int)recs.size();
        std::vector<Brain::Plan> plans(T);
        std::vector<std::vector<double>> Xs(T), dl(T);
        std::vector<const double*> Xp(T), levs(T);
        std::vector<const Graph*> grs(T);
        std::vector<int> cells(T);
        std::vector<double> dv(T, 0.0);
        for (int t = 0; t < T; ++t) {
            const Rec& r = *recs[t];
            const Graph& gr = *r.gr;
            const int A = gr.D + 1;
            Xs[t].resize((size_t)gr.P * NF);
            Brain::features(gr, r.f.data(), Xs[t].data());
            brain.plan(gr, Xs[t].data(), r.lev, plans[t]);
            Xp[t] = Xs[t].data(); levs[t] = r.lev; cells[t] = r.cell; grs[t] = &gr;
            std::vector<double> z(A), pi(A);
            brain.logits(gr, plans[t], r.cell, r.k, z.data());
            Brain::softmax(z.data(), A, pi.data());
            dl[t].assign(A, 0.0);
            if (rets) {                           // A2C (brains3.update)
                double v = brain.p[WV] * plans[t].v[r.cell] + brain.p[BV];
                double adv = (*rets)[t] - v, m = 0.0;
                std::vector<double> lp1(A);
                for (int a = 0; a < A; ++a) { lp1[a] = std::log(pi[a] + 1e-12) + 1.0; m += pi[a] * lp1[a]; }
                for (int a = 0; a < A; ++a) {
                    double d = (pi[a] - (a == r.a ? 1.0 : 0.0)) * adv;
                    dl[t][a] = d + ENT * (pi[a] * lp1[a] - pi[a] * m);
                }
                dv[t] = v - (*rets)[t];
            } else {                              // imitation (w3b.imitate): toward the given action, dv = 0
                for (int a = 0; a < A; ++a) dl[t][a] = (pi[a] - (a == r.a ? 1.0 : 0.0)) * (*wts)[t];
            }
        }
        std::vector<double> g;
        brain.backprop(grs, Xp, levs, plans, cells, dl, dv, g);
        brain.apply(g);
    }
    void bump_update() {                          // w3p.bump_update (balanced) on the passability filter
        int n = (int)bys.size();
        std::vector<double> wt(n, 1.0 / n), g(n);
        double n1 = pairwise(bys.data(), n);
        if (0 < n1 && n1 < n)
            for (int i = 0; i < n; ++i) wt[i] = bys[i] > 0.5 ? 0.5 / n1 : 0.5 / (n - n1);
        for (int i = 0; i < n; ++i) {
            double u = brain.p[BP];
            for (int j = 0; j < NF; ++j) u += brows[(size_t)i * NF + j] * brain.p[WP + j];
            g[i] = (1.0 / (1.0 + std::exp(-u)) - bys[i]) * wt[i];
        }
        for (int j = 0; j < NF; ++j) {
            double s = 0.0;
            for (int i = 0; i < n; ++i) s += g[i] * brows[(size_t)i * NF + j];
            brain.p[WP + j] -= BUMP_LR * s;
        }
        brain.p[BP] -= BUMP_LR * pairwise(g.data(), n);
    }
    double world_step(int a, const std::vector<double>& X, bool* ate) {
        if (!bumps || a == w.D) return w.step(a, ate);
        int tgt = w.nb(w.pos, a), before = w.pos;
        double cur = w.step(a, ate);
        brows.insert(brows.end(), X.begin() + (size_t)tgt * NF, X.begin() + (size_t)(tgt + 1) * NF);
        bys.push_back(w.pos != before ? 1.0 : 0.0);
        if ((int)bys.size() >= BUMP_BATCH) { bump_update(); brows.clear(); bys.clear(); }
        return cur;
    }
    // world3's Script on the agent's map memory (the parent)
    int script() {
        const int P = w.P;
        std::vector<unsigned char> rc(P, 0), goal(P, 0);
        {                                         // reachable on the map memory (unknown open)
            std::vector<int> q{w.pos};
            rc[w.pos] = 1;
            for (size_t h = 0; h < q.size(); ++h)
                for (int s = 0; s < w.D; ++s) {
                    int n = w.nb(q[h], s);
                    if (n < 0 || rc[n] || w.m_wall[n]) continue;
                    rc[n] = 1;
                    q.push_back(n);
                }
        }
        int sk = w.shelter_known();
        std::vector<double> u(P);
        for (int c = 0; c < P; ++c) u[c] = w.u_of(c);
        if (w.F == 0) script_resting = false;
        if (script_resting && w.pos == sk) return w.D;
        if (w.E < 120) {
            int a = w.bfs(w.m_wall.data(), w.m_food.data());
            if (a >= 0) return a;
            double best = -1.0;
            bool any = false;
            for (int c = 0; c < P; ++c)
                if (rc[c] && c != w.pos && u[c] > 0) { best = any ? std::max(best, u[c]) : u[c]; any = true; }
            if (any) {
                for (int c = 0; c < P; ++c) goal[c] = rc[c] && c != w.pos && u[c] > 0 && u[c] >= best - 1e-9;
                a = w.bfs(w.m_wall.data(), goal.data());
                if (a >= 0) return a;
            }
        }
        if (w.F > 80 && sk >= 0) {
            script_resting = true;
            std::fill(goal.begin(), goal.end(), 0);
            goal[sk] = 1;
            int a = w.bfs(w.m_wall.data(), goal.data());
            if (a >= 0) return a;
        }
        for (int c = 0; c < P; ++c) goal[c] = !w.m_seen[c] && rc[c];
        int a = w.bfs(w.m_wall.data(), goal.data());
        if (a >= 0 && a != w.D) return a;
        double best = -1.0;
        bool any = false;
        for (int c = 0; c < P; ++c)
            if (u[c] >= 0.5 && c != w.pos && rc[c]) { best = any ? std::max(best, u[c]) : u[c]; any = true; }
        if (any) {
            for (int c = 0; c < P; ++c) goal[c] = u[c] >= 0.5 && c != w.pos && rc[c] && u[c] >= best - 1e-9;
            a = w.bfs(w.m_wall.data(), goal.data());
            if (a >= 0) return a;
        }
        return w.D;
    }
    void stats_mean_sd(int c, double* m, double* sd) const {
        if (st_n[c] == 0) { *m = 0.0; *sd = 0.0; return; }
        *m = st_s1[c] / st_n[c];
        *sd = std::sqrt(std::max(0.0, st_s2[c] / st_n[c] - *m * *m));
    }
    void update_segment(bool end_of_life) {
        int T = (int)seg.size();
        double G = 0.0;
        if (!end_of_life) {
            std::vector<double> f, X;
            observe(f, X);
            double lv[3];
            levels(lv);
            act(X, lv, w.pos, w.move_count(), &G);
        }
        sr_ret.assign(T, 0.0);
        for (int t = T - 1; t >= 0; --t) { G = sr[t] + GAMMA * G; sr_ret[t] = G; }
        std::vector<const Rec*> rp(T);
        for (int t = 0; t < T; ++t) rp[t] = &seg[t];
        learn(rp, &sr_ret, nullptr);
        updates++;
        seg.clear(); sr.clear();
    }
    // one childhood life (life.cpp's run_child on the graph)
    void run_child() {
        const double HIGH[2] = {0.2, 0.4};
        while (!w.done() && total < steps) {
            std::vector<double> f, X;
            observe(f, X);
            double lv[3], val;
            levels(lv);
            int cell = w.pos, k = w.move_count();
            int a = rfx.act(w, act(X, lv, cell, k, &val));
            if (total < fade) {                   // the parent is present
                int pa = script();
                double wc = 0.5 * (1.0 - (double)total / (double)fade);
                if (total % 4 == 0 && wc > 0) {
                    Rec r{w.gr, f, {lv[0], lv[1], lv[2]}, cell, pa, k};
                    std::vector<double> wts{wc};
                    learn({&r}, nullptr, &wts);
                    upd_copy++;
                }
            }
            double d0 = w.drive(), nb0[2] = {w.s_def(), w.f_def()};
            bool ate;
            double cur = world_step(a, X, &ate);
            double na[2] = {w.s_def(), w.f_def()};
            double d1 = w.dead ? D_MAX : w.drive();
            double r = 10.0 * (d0 - d1) + 0.05 * cur;
            Rec rec{w.gr, f, {lv[0], lv[1], lv[2]}, cell, a, k};
            seg.push_back(rec);
            sr.push_back(r);
            total++;
            records.push_back(rec);
            if (records.size() > 15) records.pop_front();
            since_event++;
            if ((int)seg.size() == SEG || w.done() || total >= steps) update_segment(w.dead || w.t >= LIFE);
            if (partY || partFR) {                // w3b: relief, event, Stats
                double rel[2] = {std::max(0.0, nb0[0] - na[0]), std::max(0.0, nb0[1] - na[1])};
                double best = 0.0;
                int which = -1;
                if (total >= 1000)
                    for (int c = 0; c < 2; ++c)
                        if (nb0[c] >= HIGH[c] && rel[c] >= 0.05) {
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
                        learn(rp, nullptr, &wts);
                        upd_y++;
                    }
                    if (partFR) {
                        store.emplace_back(std::move(recs), std::move(wts));
                        if (store.size() > 256) store.pop_front();
                    }
                }
            }
            if (partFR && w.pos == w.shelter && replays < 64 && !store.empty()) {
                auto& s = store[(size_t)rrng.integers((int64_t)store.size())];
                std::vector<const Rec*> rp(s.first.size());
                for (size_t i = 0; i < rp.size(); ++i) rp[i] = &s.first[i];
                learn(rp, nullptr, &s.second);
                upd_replay++;
                replays++;
            }
        }
        deaths += w.dead;
    }
    // a test life: mode 0 the brain, 1 ORACLE, 2 RANDOM, 3 the parent script (all with the reflexes); nothing learns.
    // out: survived, t, meals, mean energy, reflex steps, reflex meals
    void test_life(int mode, double* out) {
        Oracle orc;
        int meals = 0;
        long long rs = 0, rm = 0;
        std::vector<double> Es;
        while (!w.done()) {
            int a0;
            if (mode == 0) {
                std::vector<double> f, X;
                observe(f, X);
                double lv[3], val;
                levels(lv);
                a0 = act(X, lv, w.pos, w.move_count(), &val);
            } else if (mode == 1) {
                a0 = orc.act(w);
            } else if (mode == 3) {
                a0 = script();
            } else {
                std::vector<int> valid;
                for (int s = 0; s < w.D; ++s)
                    if (w.nb(w.pos, s) >= 0) valid.push_back(s);
                valid.push_back(w.D);
                a0 = valid[(size_t)rng.integers((int64_t)valid.size())];
            }
            int a = rfx.act(w, a0);
            bool ate;
            w.step(a, &ate);
            meals += ate;
            rs += rfx.forced;
            rm += rfx.forced && ate;
            Es.push_back(w.E);
        }
        out[0] = (w.t >= LIFE && !w.dead) ? 1.0 : 0.0;
        out[1] = w.t;
        out[2] = meals;
        out[3] = Es.empty() ? 0.0 : pairwise(Es.data(), (long)Es.size()) / Es.size();
        out[4] = (double)rs;
        out[5] = (double)rm;
    }
};

}  // namespace

extern "C" {

void* gr_new(const double* params, int K, long long steps, long long fade, int bumps, const uint64_t* rng_state,
             const uint64_t* rrng_state) {
    Trainer* T = new Trainer();
    T->brain.p.assign(params, params + NPAR);
    T->brain.K = K;
    T->steps = steps; T->fade = fade; T->bumps = bumps;
    T->rng.set(rng_state);
    T->rrng.set(rrng_state);
    return T;
}
void gr_free(void* h) { delete (Trainer*)h; }
int gr_npar() { return NPAR; }

void gr_start_life(void* h, int P, int D, const int* adj, const unsigned char* walls, const int* clus,
                   const short* dist, int shelter, const int* patches, int start, int nsched, const int* sched,
                   const uint64_t* reloc_state, int R, const int* code) {
    Trainer* T = (Trainer*)h;
    World& w = T->w;
    w = World();
    w.P = P; w.D = D;
    w.adj.assign(adj, adj + (size_t)P * D);
    auto gr = std::make_shared<Graph>();
    gr->P = P; gr->D = D; gr->adj = w.adj;
    w.gr = gr;
    w.walls.assign(walls, walls + P);
    w.clus.assign(clus, clus + (size_t)P * PATCH);
    w.dist.assign(dist, dist + (size_t)P * P);
    w.food_has.assign(P, 0); w.food_t.assign(P, 0);
    w.m_wall.assign(P, 0); w.m_seen.assign(P, 0); w.m_food.assign(P, 0); w.m_shelter.assign(P, 0);
    w.m_last.assign(P, -1);
    w.shelter = shelter;
    for (int i = 0; i < 3; ++i) {
        w.patch[i] = patches[i];
        for (int k = 0; k < PATCH; ++k) w.food_has[clus[(size_t)patches[i] * PATCH + k]] = 1;
    }
    w.pos = start; w.E = E0; w.F = 0.0; w.t = 0; w.dead = false;
    for (int i = 0; i < nsched; ++i) w.sched.push_back({sched[2 * i], sched[2 * i + 1]});
    w.sched_at = 0;
    w.reloc.set(reloc_state);
    w.R = R;
    for (int i = 0; i < 3; ++i) w.code[i] = code[i];
    std::memset(w.tpos, 0, sizeof(w.tpos)); std::memset(w.tneg, 0, sizeof(w.tneg));
    w.write_view();
    T->rfx = Reflex();
    T->seg.clear(); T->sr.clear();
    T->records.clear(); T->since_event = 0; T->replays = 0; T->events = 0; T->wsum = 0.0; T->script_resting = false;
}

void gr_run_child(void* h) { ((Trainer*)h)->run_child(); }
void gr_set_rng(void* h, const uint64_t* st) { ((Trainer*)h)->rng.set(st); }
void gr_test_life(void* h, int mode, double* out) { ((Trainer*)h)->test_life(mode, out); }

// read back: params, info [total, updates, t, E, F, pos, dead, copy, y, replay, events, replays], the two streams
void gr_get(void* h, double* params, double* info, uint64_t* rng_state, uint64_t* rrng_state) {
    Trainer* T = (Trainer*)h;
    std::memcpy(params, T->brain.p.data(), NPAR * sizeof(double));
    info[0] = (double)T->total; info[1] = (double)T->updates; info[2] = T->w.t; info[3] = T->w.E; info[4] = T->w.F;
    info[5] = T->w.pos; info[6] = T->w.dead; info[7] = (double)T->upd_copy; info[8] = (double)T->upd_y;
    info[9] = (double)T->upd_replay; info[10] = T->events; info[11] = T->replays;
    T->rng.get(rng_state);
    T->rrng.get(rrng_state);
}
void gr_set_params(void* h, const double* params) {
    std::memcpy(((Trainer*)h)->brain.p.data(), params, NPAR * sizeof(double));
}

// checks: the world alone (obs, one step, the reflex, the oracle, the script, the state, the table)
void gr_world_obs(void* h, double* f) { ((Trainer*)h)->w.obs(f); }
double gr_world_step(void* h, int a, int* ate) {
    bool b;
    double cur = ((Trainer*)h)->w.step(a, &b);
    *ate = b;
    return cur;
}
int gr_reflex(void* h, int a) { Trainer* T = (Trainer*)h; return T->rfx.act(T->w, a); }
int gr_script(void* h) { return ((Trainer*)h)->script(); }
int gr_oracle(void* h) { static thread_local Oracle o; static thread_local void* last = nullptr;
    if (last != h) { o = Oracle(); last = h; }
    return o.act(((Trainer*)h)->w); }
void gr_oracle_reset() {}
void gr_world_state(void* h, double* s) {
    World& w = ((Trainer*)h)->w;
    s[0] = w.t; s[1] = w.E; s[2] = w.F; s[3] = w.pos; s[4] = w.dead; s[5] = w.curiosity_level();
    s[6] = w.patch[0]; s[7] = w.patch[1]; s[8] = w.patch[2];
}
void gr_table(void* h, double* pos, double* neg) {
    World& w = ((Trainer*)h)->w;
    std::memcpy(pos, w.tpos, sizeof(w.tpos));
    std::memcpy(neg, w.tneg, sizeof(w.tneg));
}
// the plan alone, on the current world and a given feature array: r, pas, v and the last q (P x (D+1))
void gr_plan(void* h, const double* X, const double* lev, double* r, double* pas, double* v, double* q) {
    Trainer* T = (Trainer*)h;
    Brain::Plan f;
    T->brain.plan(*T->w.gr, X, lev, f);
    std::memcpy(r, f.r.data(), T->w.P * sizeof(double));
    std::memcpy(pas, f.pas.data(), T->w.P * sizeof(double));
    std::memcpy(v, f.v.data(), T->w.P * sizeof(double));
    std::memcpy(q, f.q.data(), (size_t)T->w.P * (T->w.D + 1) * sizeof(double));
}
// value iteration alone on given r and pas (the check against the grid planner)
void gr_vi(void* h, const double* r, const double* pas, double gam, int K, double* v, double* q) {
    Trainer* T = (Trainer*)h;
    World& w = T->w;
    const int P = w.P, D = w.D, A = D + 1;
    std::vector<double> vv(r, r + P), nxt(P);
    for (int k = 0; k < K; ++k) {
        for (int c = 0; c < P; ++c) {
            double best = -1e300;
            for (int s = 0; s < D; ++s) {
                int n = w.nb(c, s);
                if (n < 0) continue;
                double qv = gam * (pas[n] * vv[n] + (1.0 - pas[n]) * vv[c]) + r[c];
                if (k == K - 1) q[(size_t)c * A + s] = qv;
                if (qv > best) best = qv;
            }
            double qs = gam * vv[c] + r[c];
            if (k == K - 1) q[(size_t)c * A + D] = qs;
            nxt[c] = std::max(best, qs);
        }
        vv.swap(nxt);
    }
    std::memcpy(v, vv.data(), P * sizeof(double));
}
// the loss for the gradient check: for given features, levels, cell, k, dlogits and dvalue, returns
// sum(dl * z) + dv * value, and writes the backprop gradient into g
double gr_loss_grad(void* h, const double* X, const double* lev, int cell, int k, const double* dl, double dv,
                    double* g) {
    Trainer* T = (Trainer*)h;
    World& w = T->w;
    const int A = w.D + 1;
    std::vector<Brain::Plan> plans(1);
    T->brain.plan(*w.gr, X, lev, plans[0]);
    std::vector<double> z(A);
    T->brain.logits(*w.gr, plans[0], cell, k, z.data());
    double loss = dv * (T->brain.p[WV] * plans[0].v[cell] + T->brain.p[BV]);
    for (int a = 0; a < A; ++a)
        if (z[a] > -1e299) loss += dl[a] * z[a];
    std::vector<double> gg, dvs{dv};
    std::vector<std::vector<double>> dls{std::vector<double>(dl, dl + A)};
    T->brain.backprop({w.gr.get()}, {X}, {lev}, plans, {cell}, dls, dvs, gg);
    std::memcpy(g, gg.data(), NPAR * sizeof(double));
    return loss;
}

}  // extern "C"
