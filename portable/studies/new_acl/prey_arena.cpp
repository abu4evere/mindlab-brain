// An animal that runs away: is there anything to learn in it? (design/portable_brain/hunting_sketch_v1.md)
// Two walkers written by us, one body, one animal, an empty land of 31 x 31; no Bob.   python prey_arena.py
// A chase: the body stands 4 to 6 cells from the animal and has 25 steps. He moves as a Bob does: turn left and step, step, turn right and step; he can neither stand still nor turn round.
//   dice    any move
//   runs    goes straight at where the animal is now (of his three moves the one that brings him nearest)
//   knows   knows the animal's law and thinks 6 steps ahead (all 729 ways he can go, each against 8 throws of the animal's dice): the most that practice could ever give
// THE AIM (29 Dec, 12:15, in the sketch, before this was written): runs catches in at most 1 chase of 10, knows in at least 4 of 10, dice hardly ever.
// First try (12:35): it hesitates now and then, else steps to the free cell farthest from the body. THERE IS NOTHING TO LEARN IN IT: thinking ahead catches no more than running straight at it, whatever the numbers;
//   without hesitating nobody ever catches it, with it whoever stays behind long enough does.
// So the animal gets what bodies have, one thing after the other and together (a scan; nothing chosen by hand):
//   see    a body within so many cells (steps to walk) frightens it;  slow  the chance that it hesitates when frightened
//   dash   once it runs it runs so many steps on in the same direction without looking (blocked: it looks again)
//   late   it answers to where the body was one step ago
//   dodge  with a body within 2 cells it goes where the body's next step cannot reach, if there is such a cell
//   habit  of cells that are as good to it takes the one most to its right, not one by dice
// SEEN (12:36): wherever running straight mostly fails and thinking ahead catches 40 or more, the animal is late; without that the best is far below. With late the dodge does nothing.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstdint>
#include <algorithm>
static const int N = 31, DR[5] = {-1, 0, 1, 0, 0}, DC[5] = {0, 1, 0, -1, 0};
struct Dice { uint64_t s; uint64_t next() { s += 0x9E3779B97F4A7C15ull; uint64_t z = s; z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull; z = (z ^ (z >> 27)) * 0x94D049BB133111EBull; return z ^ (z >> 31); }
              double u() { return (next() >> 11) * 0x1.0p-53; } int below(int n) { return int(next() % n); } };
struct Law { int see; double slow; int dash; bool late, dodge, habit, open; };   // open: a frightened animal may run out of the land over its edge, and is gone (12:41: in a closed land every animal is caught in the end, by anybody who stays behind it)
struct P { int r, c; };
struct Beast { int r, c, dir, left; };
static bool in(int r, int c) { return r >= 0 && r < N && c >= 0 && c < N; }
static void go(P& b, int& h, int m) { h = (h + m + 3) % 4; int r = b.r + DR[h], c = b.c + DC[h]; if (in(r, c)) b = {r, c}; }
static bool reach(P b, int h, int r, int c) { for (int m = 0; m < 3; m++) { P B = b; int H = h; go(B, H, m); if (B.r == r && B.c == c) return true; } return false; }
// b, h: where the body is now and which way it looks; o, oh: the same one step ago
static void flee(Beast& a, P b, int h, P o, int oh, const Law& L, Dice& g) {
    auto free = [&](int k) { int r = a.r + DR[k], c = a.c + DC[k]; return (in(r, c) || L.open) && !(r == b.r && c == b.c); };
    P e = L.late ? o : b; int eh = L.late ? oh : h;                          // late: all it knows of the body is one step old, also for the dodge (until 12:36 the dodge knew the present: a mistake of mine, all numbers were made anew)
    int far = abs(a.r - e.r) + abs(a.c - e.c);
    if (a.left > 0 && free(a.dir)) { a.r += DR[a.dir], a.c += DC[a.dir], a.left--; return; }
    a.left = 0;
    if (far > L.see) { int k = g.below(16); if (k < 4 && free(k) && in(a.r + DR[k], a.c + DC[k])) a.r += DR[k], a.c += DC[k], a.dir = k; return; }
    if (g.u() < L.slow) return;
    double top = -1e9; int to = 4;
    for (int k = 0; k < 5; k++) {
        if (!free(k)) continue;
        int r = a.r + DR[k], c = a.c + DC[k];
        double d = abs(r - e.r) + abs(c - e.c) + (L.habit ? 1e-3 * (k == 4 ? 0 : 4 - (k - a.dir - 1 + 8) % 4) : 1e-3 * g.u());
        if (L.dodge && far <= 2 && !reach(e, eh, r, c)) d += 10;
        if (d > top) top = d, to = k;
    }
    if (to < 4) a.r += DR[to], a.c += DC[to], a.dir = to, a.left = L.dash - 1;
}
static int knows(const Beast& a, P b, int h, const Law& L, Dice& g, int AHEAD) {
    const int DRAWS = 8; double best = -1e9; int first = 1, all = 1;
    for (int i = 0; i < AHEAD; i++) all *= 3;
    for (int w = 0; w < all; w++) {
        double sum = 0;
        for (int d = 0; d < DRAWS; d++) {
            Beast A = a; P B = b, O; int H = h, OH, v = w; double near = 0, worth = 0; bool done = false;
            for (int t = 0; t < AHEAD; t++, v /= 3) {
                O = B, OH = H; go(B, H, v % 3);
                if (A.r == B.r && A.c == B.c) { worth = 1 - .02 * t; done = true; break; }
                flee(A, B, H, O, OH, L, g); if (!in(A.r, A.c)) { near += 1; break; } near += .001 * (abs(A.r - B.r) + abs(A.c - B.c));
            }
            sum += done ? worth : -near;
        }
        sum += 1e-6 * g.u();                                                // so that equal ways are taken by dice
        if (sum > best) best = sum, first = w % 3;
    }
    return first;
}
static double chase(int who, const Law& L, int n, uint64_t seed, int ahead = 6) {
    Dice g{seed}; int got = 0;
    for (int i = 0; i < n; i++) {
        Beast a{g.below(N), g.below(N), g.below(4), 0}; P b, o; int far;
        do { b = {g.below(N), g.below(N)}; far = abs(a.r - b.r) + abs(a.c - b.c); } while (far < 4 || far > 6);
        int h = g.below(4), oh;
        for (int t = 0; t < 25; t++) {
            int m = g.below(3);
            if (who == 1) { double top = 1e9; for (int k = 0; k < 3; k++) { P B = b; int H = h; go(B, H, k); double d = abs(B.r - a.r) + abs(B.c - a.c) + .01 * g.u(); if (d < top) top = d, m = k; } }
            if (who == 2) m = knows(a, b, h, L, g, ahead);
            o = b, oh = h; go(b, h, m);
            if (a.r == b.r && a.c == b.c) { got++; break; }
            flee(a, b, h, o, oh, L, g); if (!in(a.r, a.c)) break;
        }
    }
    return 100. * got / n;
}
// for prey.py: his next move, if he knows the law (never hesitates, one step late, a habit, the edge is open); dir: where the animal went last
extern "C" int next_move(int ar, int ac, int dir, int br, int bc, int h, int see, int ahead, uint64_t seed) {
    Dice g{seed}; Law L{see, 0., 1, true, false, true, true}; return knows(Beast{ar, ac, dir, 0}, P{br, bc}, h, L, g, ahead);
}
int main(int argc, char** argv) {                                          // which part of how many, chases;   or: again see slow dash late dodge habit chases: one law with new dice, by how many steps he thinks ahead
    if (argv[1][0] == 'a') {
        Law L{atoi(argv[2]), atof(argv[3]), atoi(argv[4]), argv[5][0] == '1', argv[6][0] == '1', argv[7][0] == '1', argc > 9}; int n = atoi(argv[8]);
        printf("sees %s slow %s dash %s late %s dodge %s habit %s:  dice %.1f  runs %.1f  knows, steps ahead", argv[2], argv[3], argv[4], argv[5], argv[6], argv[7], chase(0, L, n * 10, 11), chase(1, L, n * 10, 12));
        for (int k : {1, 2, 3, 4, 6, 8}) printf("  %d: %.1f", k, chase(2, L, k == 8 ? n / 4 : n, 13 + k, k));
        printf("\n"); return 0;
    }
    int part = atoi(argv[1]), parts = atoi(argv[2]), n = atoi(argv[3]), i = 0;
    for (int see : {2, 3, 4}) for (double slow : {0., .05, .1, .2}) for (int dash : {1, 2, 3, 5}) for (int f = 0; f < 8; f++) {
        if (i++ % parts != part) continue;
        Law L{see, slow, dash, bool(f & 1), bool(f & 2), bool(f & 4), argc > 4};
        double runs = chase(1, L, 400, 2);
        if (runs > 15) continue;                                            // running straight must mostly fail; only then is it worth asking what thinking ahead gives
        printf("%5.1f  knows   %5.1f runs   %5.1f dice   sees %d  slow %.2f  dash %d  %s%s%s\n", chase(2, L, n, 3), runs, chase(0, L, 400, 1), see, slow, dash, L.late ? "late " : "", L.dodge ? "dodge " : "", L.habit ? "habit" : ""); fflush(stdout);
    }
}
