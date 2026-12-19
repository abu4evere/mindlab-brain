// eye: Bob's 1D eye and the built-in map-builder (V2-33, brain_v2/V233/questions.md, V233-frozen).
// A ring of NR receptors around Bob (360 degrees, receptor k looks along angle 2*pi*k/NR, x to the right, y down the
// grid), each ray starting at the centre of Bob's cell and stopping at the first opaque cell (not Bob's own) within the
// fog; it reports the distance to where it enters that cell (brightness = 1 / distance) and that cell's colour.
// Rays walk the grid cell by cell (exact grid traversal). Corners: a ray that passes exactly through the point where
// four cells meet goes on diagonally, unless both side cells are opaque (the gap is closed): then it stops there and
// reports the side cell along x.
// The map-builder re-traces each ray from the receptor's outputs alone (its angle and distance, or "nothing within the
// fog"): the cells the ray entered before its hit are clear (light passed), the hit cell has the reported colour.
#pragma once
#include <cmath>

namespace eye {

const double TOL = 1e-9;

// Walk one ray from the centre of cell `pos` (grid N x N) along angle index k of nr. `stop(c, t)` is called for every
// cell entered (in order, with the entry distance t); it returns true to stop the ray there. Cells entered at t > fog
// are not visited. `corner(a, b, t)` decides at an exact corner crossing whether the ray stops (both side cells a, b);
// if it returns true the walk ends with `stop_at_corner(a, t)`.
template <class Stop, class Corner, class StopCorner>
inline void walk(int N, int pos, int k, int nr, double fog, Stop stop, Corner corner, StopCorner stop_at_corner) {
    const double PI = 3.14159265358979323846;
    double ang = 2.0 * PI * (double)k / (double)nr;
    double dx = std::cos(ang), dy = std::sin(ang);
    if (std::fabs(dx) < TOL) dx = 0.0;
    if (std::fabs(dy) < TOL) dy = 0.0;
    int ix = pos % N, iy = pos / N;
    double ox = ix + 0.5, oy = iy + 0.5;
    int sx = dx > 0 ? 1 : (dx < 0 ? -1 : 0), sy = dy > 0 ? 1 : (dy < 0 ? -1 : 0);
    const double INF = 1e300;
    double tmx = sx > 0 ? (ix + 1 - ox) / dx : (sx < 0 ? (ox - ix) / (-dx) : INF);
    double tmy = sy > 0 ? (iy + 1 - oy) / dy : (sy < 0 ? (oy - iy) / (-dy) : INF);
    double tdx = sx ? 1.0 / std::fabs(dx) : INF, tdy = sy ? 1.0 / std::fabs(dy) : INF;
    for (;;) {
        double t;
        if (sx && sy && std::fabs(tmx - tmy) < TOL) {        // an exact corner crossing
            t = tmx;
            if (t > fog) return;
            int ax = ix + sx, by = iy + sy;
            if (ax < 0 || ax >= N || by < 0 || by >= N) return;
            int a = iy * N + ax, b = by * N + ix;
            if (corner(a, b, t)) { stop_at_corner(a, t); return; }
            ix = ax; iy = by;
            tmx += tdx; tmy += tdy;
        } else if (tmx < tmy) {
            t = tmx;
            if (t > fog) return;
            ix += sx;
            tmx += tdx;
        } else {
            t = tmy;
            if (t > fog) return;
            iy += sy;
            tmy += tdy;
        }
        if (ix < 0 || ix >= N || iy < 0 || iy >= N) return;
        if (stop(iy * N + ix, t)) return;
    }
}

// hit 0: nothing opaque within the fog; corner 1: stopped at a closed corner gap (it saw the edge where two meet)
struct Receptor { int hit; double dist; int colour; int corner; };

// The eye: `opaque(c)` (physical opacity), `colour(c)` (the colour Bob would see there). Bob's own cell is never hit.
template <class Opaque, class Colour>
inline void look(int N, int pos, int nr, double fog, Opaque opaque, Colour colour, Receptor* out) {
    for (int k = 0; k < nr; ++k) {
        Receptor r{0, -1.0, 0, 0};
        walk(N, pos, k, nr, fog,
             [&](int c, double t) {
                 if (c != pos && opaque(c)) { r = Receptor{1, t, colour(c), 0}; return true; }
                 return false;
             },
             [&](int a, int b, double) { return a != pos && b != pos && opaque(a) && opaque(b); },
             [&](int a, double t) { r = Receptor{1, t, colour(a), 1}; });
        out[k] = r;
    }
}

// The map-builder: from the receptors' outputs alone. `clear(c)` for every cell light passed, `seen(c, colour)` for
// each hit cell.
template <class Clear, class Seen>
inline void build(int N, int pos, int nr, double fog, const Receptor* rs, Clear clear, Seen seen) {
    for (int k = 0; k < nr; ++k) {
        const Receptor& r = rs[k];
        double lim = r.hit ? r.dist : fog;
        walk(N, pos, k, nr, lim,
             [&](int c, double t) {
                 if (r.hit && !r.corner && std::fabs(t - r.dist) < TOL) { seen(c, r.colour); return true; }
                 clear(c);
                 return false;
             },
             [&](int, int, double t) { return r.hit && r.corner && std::fabs(t - r.dist) < TOL; },
             [&](int a, double) { seen(a, r.colour); });
    }
}

}  // namespace eye
