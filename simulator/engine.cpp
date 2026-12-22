// Fast engine for the leaky integrate-and-fire model in ../model.py.
// Same equations, constants, 0.1 ms step and per-step order as Brian2:
// update -> threshold -> synapses and Poisson input -> reset.
//
// Most of the brain is silent, so only neurons that have received input are
// simulated. They occupy "slots" 0..m-1; neurons that fade back to rest are dropped.
#include <cmath>
#include <cstdint>
#include <vector>

// Treat vanishingly small numbers as zero; they are slow to compute with.
#if defined(__x86_64__)
#include <xmmintrin.h>
typedef unsigned FpMode;
static FpMode fast_math_on() { FpMode m = _mm_getcsr(); _mm_setcsr(m | 0x8040); return m; }
static void fast_math_restore(FpMode m) { _mm_setcsr(m); }
#elif defined(__aarch64__)
typedef uint64_t FpMode;
static FpMode fast_math_on() { FpMode m; __asm__ volatile("mrs %0, fpcr" : "=r"(m));
    __asm__ volatile("msr fpcr, %0" : : "r"(m | (1ull << 24))); return m; }
static void fast_math_restore(FpMode m) { __asm__ volatile("msr fpcr, %0" : : "r"(m)); }
#else
typedef int FpMode;
static FpMode fast_math_on() { return 0; }
static void fast_math_restore(FpMode) {}
#endif

static const int DELAY = 18;            // 1.8 ms
static const int REFRACTORY = 22;       // 2.2 ms
static const float V_TH = 7.0f;         // -45 mV threshold minus -52 mV rest
static const float POISSON_KICK = 68.75f; // 0.275 mV * 250
static const float AT_REST = 1e-7f;     // mV; below this a neuron counts as resting

struct Sim {
    int n, m;
    const int64_t* start; const int32_t* post; const float* w;
    std::vector<int32_t> slot, id;      // neuron -> slot (-1 = resting), slot -> neuron
    std::vector<float> x, g;            // per slot; x = v - v_rest
    std::vector<int32_t> last, wait;    // per slot; last spike, refractory steps
    std::vector<uint8_t> silent;        // per neuron
    std::vector<float> rate;            // per neuron, Hz
    std::vector<int32_t> driven;
    std::vector<int32_t> queue[DELAY];
    int32_t k; uint64_t rng;
    float a, b;
    double rnd() { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17;
                   return (rng >> 11) * (1.0 / 9007199254740992.0); }
    int wake(int32_t i) {
        int s = slot[i];
        if (s < 0) { s = slot[i] = m++; id[s] = i; x[s] = g[s] = 0; last[s] = -1000000;
                     wait[s] = rate[i] > 0 ? 0 : REFRACTORY; }
        return s;
    }
    void tidy() {
        for (int s = 0; s < m;) {
            if (std::fabs(x[s]) < AT_REST && std::fabs(g[s]) < AT_REST && k - last[s] >= REFRACTORY) {
                slot[id[s]] = -1; m--;
                if (s < m) { id[s] = id[m]; x[s] = x[m]; g[s] = g[m]; last[s] = last[m]; wait[s] = wait[m]; slot[id[s]] = s; }
            } else s++;
        }
    }
    void clear() { slot.assign(n, -1); m = 0; k = 0; for (auto& q : queue) q.clear(); }
};

extern "C" {
Sim* sim_new(int n, const int64_t* start, const int32_t* post, const float* w, uint64_t seed) {
    Sim* s = new Sim(); s->n = n; s->start = start; s->post = post; s->w = w;
    s->id.resize(n); s->x.resize(n); s->g.resize(n); s->last.resize(n); s->wait.resize(n);
    s->silent.assign(n, 0); s->rate.assign(n, 0);
    s->rng = seed * 2654435769u + 88172645463325252ull;
    s->a = std::exp(-0.1 / 20.0); s->b = std::exp(-0.1 / 5.0);
    s->clear(); return s;
}
void sim_free(Sim* s) { delete s; }
void sim_clear(Sim* s) { s->clear(); }
void sim_silence(Sim* s, int i, int on) { s->silent[i] = on; }
void sim_rate(Sim* s, int i, float hz) {
    s->rate[i] = hz;
    if (s->slot[i] >= 0) s->wait[s->slot[i]] = hz > 0 ? 0 : REFRACTORY;  // as in model.poi()
    s->driven.clear();
    for (int j = 0; j < s->n; j++) if (s->rate[j] > 0) s->driven.push_back(j);
}
// Advance `steps`; adds each neuron's spikes to counts. Returns total spikes.
int64_t sim_step(Sim* s, int steps, int32_t* counts) {
    const FpMode mode = fast_math_on();
    const float a = s->a, b = s->b, c = (a - b) / 3.0f;
    float* __restrict x = s->x.data(); float* __restrict g = s->g.data();
    const int32_t* __restrict last = s->last.data(); const int32_t* __restrict wait = s->wait.data();
    int64_t total = 0;
    std::vector<int32_t> fired;                      // neurons, not slots
    for (int t = 0; t < steps; t++) {
        const int32_t k = s->k; const int m = s->m; fired.clear();
        for (int lo = 0; lo < m; lo += 512) {
            const int hi = lo + 512 < m ? lo + 512 : m; int hit = 0;
            for (int i = lo; i < hi; i++) {
                const bool on = k - last[i] >= wait[i];
                const float nx = x[i] * a + g[i] * c, ng = g[i] * b;
                x[i] = on ? nx : x[i]; g[i] = on ? ng : g[i];
                hit |= (x[i] > V_TH) & on;
            }
            if (hit) for (int i = lo; i < hi; i++)
                if (x[i] > V_TH && k - last[i] >= wait[i]) fired.push_back(s->id[i]);
        }
        auto& q = s->queue[k % DELAY];               // spikes from 18 steps ago
        for (int32_t i : q) if (!s->silent[i])
            for (int64_t j = s->start[i]; j < s->start[i + 1]; j++) {
                const int p = s->wake(s->post[j]);   // "(unless refractory)" also blocks synaptic input
                if (k - last[p] >= wait[p]) g[p] += s->w[j];
            }
        for (int32_t i : s->driven) if (s->rnd() < s->rate[i] * 1e-4) x[s->wake(i)] += POISSON_KICK;
        for (int32_t i : fired) { const int p = s->slot[i]; x[p] = 0; g[p] = 0; s->last[p] = k; counts[i]++; }
        total += fired.size(); q = fired;
        if (++s->k % 500 == 0) s->tidy();
    }
    fast_math_restore(mode); return total;
}
}
