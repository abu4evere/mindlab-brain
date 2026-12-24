// "The photo" (design/portable_brain/study_photo_frozen.md): the engine of step 1, word for word, and four small calls beside it. Nothing in Bob is changed.
#include "../forgetting_cure/core.cpp"

template <class F> static void knowhow(Body &b, F f) {                                                        // predictor, scorer, need head: the weights and the two running averages of their learning
    for (auto *l : {&b.model->ps, &b.value->ps, &b.hp}) for (P *q : *l) { f(q->p, q->n); f(q->m, q->n); f(q->v, q->n); } }
API int64_t pb_knowhow(Core *c, int body, double *x, int put) {                                               // copy his know-how out (put 0) or back in (put 1), bit by bit; without x: only its length
    Body &b = *c->bodies[body]; int64_t at = 0; long long *t[3] = {&b.model->step, &b.value->step, &b.hstep};
    knowhow(b, [&](double *w, int n) { if (x) { if (put) std::copy(x + at, x + at + n, w); else std::copy(w, w + n, x + at); } at += n; });
    for (long long *k : t) { if (x) { if (put) *k = (long long)x[at]; else x[at] = (double)*k; } at++; }
    for (int a = 0; a < b.A; a++) { if (x) { if (put) { b.rel[a] = x[at]; b.has[a] = (char)x[at + 1]; } else { x[at] = b.rel[a]; x[at + 1] = b.has[a]; } } at += 2; }
    return at;
}
static const Entry *kept(const Core *c, int64_t q) { if (q < 0 || q >= (int64_t)c->where.size()) return nullptr; const Entry &e = c->pool[c->where[q]]; return e.seq == q ? &e : nullptr; }
API int pb_relive(Core *c, int64_t n, const int64_t *q, int portion) {                                        // the reliving of pb_learn3, but for these moments; 1 = he no longer has one of them
    Flush fz; if (c->fresh) return 2;
    Vec zt(c->Z), z1(c->Z), dn(64); for (int64_t i = 0; i < n; i++) if (!kept(c, q[i])) return 1;
    auto enc = [&](const Entry &e) -> Body & { Body &b = *c->bodies[e.body]; peek(*c, b, e.s.data(), e.prev, e.d.data(), e.h.data(), zt.data());
        for (int j = 0; j < b.N; j++) dn[j] = e.needs2[j] - e.needs[j]; peek(*c, b, e.s2.data(), e.a, dn.data(), zt.data(), z1.data()); return b; };
    for (int64_t i = 0; i < n; i += portion) { const int64_t to = std::min(n, i + portion);
        for (int64_t k = i; k < to; k++) { const Entry &e = *kept(c, q[k]); Body &b = enc(e); model_learn(*c, b, zt.data(), e.a, z1.data(), dn.data()); }
        for (int64_t k = i; k < to; k++) { const Entry &e = *kept(c, q[k]); Body &b = enc(e); td(*c, b, zt.data(), c->scale * (dot(e.needs.data(), e.needs.data(), b.N) - dot(e.needs2.data(), e.needs2.data(), b.N)), z1.data(), e.term); } }
    return 0;
}
API int pb_look(Core *c, int64_t n, const int64_t *q, double *x) {                                            // read-only: what he sensed and needed in these moments, as stored
    for (int64_t i = 0; i < n; i++) { const Entry *e = kept(c, q[i]); if (!e) return 1; x = std::copy(e->s.begin(), e->s.end(), x); x = std::copy(e->needs.begin(), e->needs.end(), x); } return 0; }
API void pb_order(Core *c, int64_t *q) { for (size_t i = 0; i < c->nrec() + c->heap.size(); i++) q[i] = c->pool[c->whole(i)].seq; }   // read-only, for the check: which moment sits at which place
