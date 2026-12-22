// The engine from ../engine.cpp for web browsers. JavaScript owns the memory and passes pointers in.
typedef struct {
    int n, m, k, driven_n;
    const int *start, *post; const short *w; const signed char *silent; const float *rate; const int *driven;
    int *slot, *id; float *x, *g; int *last, *wait, *queue, *queue_n, *fired, *counts;
    unsigned long long rng;
} Sim;
#define DELAY 18
#define REFRACTORY 22
static inline int wake(Sim* s, int i) {
    int p = s->slot[i];
    if (p < 0) { p = s->slot[i] = s->m++; s->id[p] = i; s->x[p] = s->g[p] = 0; s->last[p] = -1000000;
                 s->wait[p] = s->rate[i] > 0 ? 0 : REFRACTORY; }
    return p;
}
static inline double rnd(Sim* s) {
    s->rng ^= s->rng << 13; s->rng ^= s->rng >> 7; s->rng ^= s->rng << 17;
    return (double)(s->rng >> 11) * (1.0 / 9007199254740992.0);
}
static inline int resting(float v) { return v < 1e-7f && v > -1e-7f; }
__attribute__((visibility("default"))) void sim_step(Sim* s, int steps) {
    const float a = 0.99501247919268232f, b = 0.98019867330675525f, c = (a - b) / 3.0f;
    float *restrict x = s->x, *restrict g = s->g; int *restrict last = s->last, *restrict wait = s->wait;
    for (int t = 0; t < steps; t++) {
        const int k = s->k, m = s->m; int nf = 0;
        for (int lo = 0; lo < m; lo += 512) {
            const int hi = lo + 512 < m ? lo + 512 : m; int hit = 0;
            for (int i = lo; i < hi; i++) {
                const int on = k - last[i] >= wait[i];
                const float nx = x[i] * a + g[i] * c, ng = g[i] * b;
                x[i] = on ? nx : x[i]; g[i] = on ? ng : g[i];
                hit |= (x[i] > 7.0f) & on;
            }
            if (hit) for (int i = lo; i < hi; i++)
                if (x[i] > 7.0f && k - last[i] >= wait[i]) s->fired[nf++] = s->id[i];
        }
        const int slot = k % DELAY; int* q = s->queue + slot * s->n;
        for (int e = 0; e < s->queue_n[slot]; e++) {
            const int i = q[e]; if (s->silent[i]) continue;
            for (int j = s->start[i]; j < s->start[i + 1]; j++) {
                const int p = wake(s, s->post[j]);
                if (k - last[p] >= wait[p]) g[p] += (float)((double)s->w[j] * 0.275);
            }
        }
        for (int e = 0; e < s->driven_n; e++) { const int i = s->driven[e]; if (rnd(s) < (double)s->rate[i] * 1e-4) x[wake(s, i)] += 68.75f; }
        for (int e = 0; e < nf; e++) { const int i = s->fired[e], p = s->slot[i]; x[p] = 0; g[p] = 0; last[p] = k; s->counts[i]++; q[e] = i; }
        s->queue_n[slot] = nf;
        if (++s->k % 500 == 0) for (int p = 0; p < s->m;) {      // forget neurons that are back at rest
            if (resting(x[p]) && resting(g[p]) && s->k - last[p] >= REFRACTORY) {
                s->slot[s->id[p]] = -1; const int z = --s->m;
                if (p < z) { s->id[p] = s->id[z]; x[p] = x[z]; g[p] = g[z]; last[p] = last[z]; wait[p] = wait[z]; s->slot[s->id[p]] = p; }
            } else p++;
        }
    }
}
