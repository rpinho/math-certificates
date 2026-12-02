/* k7count.c -- clean-room exact monochromatic K_t counter for a Cayley step graphon
 * on F_2^m (n = 2^m equal parts), red density q(x XOR y) between parts x, y.
 *
 * Written for the c89d_referee2 job from the definition only.
 *
 * Input (text, stdin-free, file argument):
 *   n L
 *   n integers type[d], d = 0..n-1, for the colour being counted:
 *       -1 = colour absent (weight 0), 0 = hard (weight 1), l in 1..L = variable y_l
 * Output: anchored counts N[e] = #{(x_2..x_t) in G^(t-1), x_1 = 0 :
 *          all pairs present} grouped by exponent vector e, where the
 *          weight of a tuple is prod_l y_l^{e_l} and e_l counts the PAIRS i<j of
 *          tuple positions with type[x_i ^ x_j] = l.  Repeated parts are included
 *          (a pair of positions in the same part has difference 0, type[0]).
 *
 * Method: enumerate vertex sets S = {0} u {c_1 < ... < c_{s-1}} that are cliques of the
 * support (all pairwise differences of type >= 0) with bitset candidate lists split by
 * the vector of variable-edge counts to S; for each clique S and every multiplicity
 * vector (m_u >= 1, sum m_u = t, anchor counted with m_0 >= 1) add
 *   (t-1)! / ((m_0-1)! prod_{u != 0} m_u!)  tuples with exponent e_l = sum_{uv var l} m_u m_v.
 * If type[0] < 0 only s = t contributes (no repeats possible).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

#define T 7
#define MAXN 2048
#define MAXW (MAXN / 64)
#define MAXL 2
#define EMAX 22             /* exponents 0..21 */
#define NKEY (EMAX * EMAX)  /* key = e1 + EMAX*e2 */

typedef unsigned __int128 u128;

static int n, L, W, TT = T;
static int type_[MAXN];
static uint64_t *HB; /* HB[(v*(L+1)+k)*W + w]: bitset of u with type[u^v] == k (k=0 hard, 1..L var) */
static int diag_hard;

/* multiplicity vectors per clique size s */
typedef struct { int m[T]; uint64_t mult; } mv_t;
static mv_t MV[T + 1][64];
static int NMV[T + 1];

static uint64_t fact(int k) { uint64_t r = 1; for (int i = 2; i <= k; i++) r *= i; return r; }

static void gen_mv(int s, int idx, int rem, int *m) {
    if (idx == s) {
        if (rem != 0) return;
        mv_t *x = &MV[s][NMV[s]++];
        uint64_t den = fact(m[0] - 1);
        for (int i = 0; i < s; i++) x->m[i] = m[i];
        for (int i = 1; i < s; i++) den *= fact(m[i]);
        x->mult = fact(TT - 1) / den;
        return;
    }
    for (int v = 1; v <= rem - (s - idx - 1); v++) { m[idx] = v; gen_mv(s, idx + 1, rem - v, m); }
}

typedef struct {
    u128 acc[NKEY];
    uint64_t nodes;
} res_t;

/* per-depth state */
typedef struct {
    int nk;                /* number of nonempty classes */
    int key[32];
    uint64_t bs[32][MAXW];
} lvl_t;

typedef struct {
    int c[T];          /* members, c[0] = 0 */
    int et[T][T];      /* type of edge between members */
    lvl_t lv[T + 1];
    res_t *r;
} ctx_t;

static inline int popc(uint64_t x) { return __builtin_popcountll(x); }

static void add_repeats(ctx_t *X, int s) {
    if (!diag_hard) return;
    /* clique of size s < T: add all multiplicity vectors */
    for (int a = 0; a < NMV[s]; a++) {
        const int *m = MV[s][a].m;
        int e[MAXL + 1] = {0};
        for (int i = 0; i < s; i++)
            for (int j = i + 1; j < s; j++) {
                int k = X->et[i][j];
                if (k > 0) e[k] += m[i] * m[j];
            }
        int key = e[1] + EMAX * e[2];
        X->r->acc[key] += MV[s][a].mult;
    }
}

static int keyadd(int key, int l) { return l == 1 ? key + 1 : key + EMAX; }

/* S has s members (c[0..s-1]); lv[s] holds candidates (all > c[s-1], or all if s == 1) */
static void rec(ctx_t *X, int s) {
    lvl_t *cur = &X->lv[s];
    if (s < TT) add_repeats(X, s);
    /* exponent of S itself (all multiplicities 1) */
    int eS = 0;
    for (int i = 0; i < s; i++)
        for (int j = i + 1; j < s; j++) {
            int k = X->et[i][j];
            if (k > 0) eS = keyadd(eS, k);
        }
    if (s == TT - 1) {
        /* last vertex: popcount each class */
        for (int a = 0; a < cur->nk; a++) {
            uint64_t cnt = 0;
            for (int w = 0; w < W; w++) cnt += popc(cur->bs[a][w]);
            if (cnt) X->r->acc[eS + cur->key[a]] += (u128)cnt * fact(TT - 1);
        }
        X->r->nodes++;
        return;
    }
    lvl_t *nx = &X->lv[s + 1];
    for (int a = 0; a < cur->nk; a++) {
        for (int w0 = 0; w0 < W; w0++) {
            uint64_t word = cur->bs[a][w0];
            while (word) {
                int b = __builtin_ctzll(word);
                word &= word - 1;
                int v = w0 * 64 + b;
                X->c[s] = v;
                for (int i = 0; i < s; i++) X->et[i][s] = X->et[s][i] = type_[X->c[i] ^ v];
                /* build next candidates: u > v, split by type[u ^ v] */
                int slot[NKEY];
                nx->nk = 0;
                int wstart = v >> 6;
                uint64_t firstmask = (b == 63) ? 0 : (~0ULL << (b + 1));
                for (int a2 = 0; a2 < cur->nk; a2++) {
                    for (int k = 0; k <= L; k++) {
                        int nkey = k == 0 ? cur->key[a2] : keyadd(cur->key[a2], k);
                        const uint64_t *hb = HB + ((size_t)v * (L + 1) + k) * W;
                        const uint64_t *cb = cur->bs[a2];
                        uint64_t tmp[MAXW];
                        int any = 0;
                        for (int w = 0; w < wstart; w++) tmp[w] = 0;
                        for (int w = wstart; w < W; w++) {
                            uint64_t x = cb[w] & hb[w];
                            if (w == wstart) x &= firstmask;
                            tmp[w] = x;
                            any |= (x != 0);
                        }
                        if (!any) continue;
                        /* find or create class */
                        int idx = -1;
                        for (int q = 0; q < nx->nk; q++) if (nx->key[q] == nkey) { idx = q; break; }
                        if (idx < 0) {
                            idx = nx->nk++;
                            nx->key[idx] = nkey;
                            memset(nx->bs[idx], 0, sizeof(uint64_t) * W);
                        }
                        for (int w = wstart; w < W; w++) nx->bs[idx][w] |= tmp[w];
                    }
                }
                (void)slot;
                if (nx->nk > 0 || s + 1 < TT) {
                    rec(X, s + 1);
                }
            }
        }
    }
}

static int next_root = 1;
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static res_t *results;
static int nthreads;

static void *worker(void *arg) {
    res_t *r = (res_t *)arg;
    ctx_t *X = calloc(1, sizeof(ctx_t));
    X->r = r;
    for (;;) {
        pthread_mutex_lock(&mu);
        int v = next_root++;
        pthread_mutex_unlock(&mu);
        if (v >= n) break;
        if (type_[v] < 0) continue;
        /* S = {0, v}; candidates u > v adjacent to 0 and v */
        X->c[0] = 0; X->c[1] = v;
        X->et[0][1] = X->et[1][0] = type_[v];
        lvl_t *nx = &X->lv[2];
        nx->nk = 0;
        for (int k0 = 0; k0 <= L; k0++) {
            /* u with type[u] == k0 */
            for (int k1 = 0; k1 <= L; k1++) {
                const uint64_t *h0 = HB + ((size_t)0 * (L + 1) + k0) * W;
                const uint64_t *h1 = HB + ((size_t)v * (L + 1) + k1) * W;
                int key = 0;
                if (k0) key = keyadd(key, k0);
                if (k1) key = keyadd(key, k1);
                uint64_t tmp[MAXW]; int any = 0;
                for (int w = 0; w < W; w++) {
                    uint64_t x = h0[w] & h1[w];
                    int lo = w * 64;
                    if (lo + 63 <= v) x = 0;
                    else if (lo <= v) { int b = v - lo; x &= (b == 63) ? 0 : (~0ULL << (b + 1)); }
                    tmp[w] = x; any |= x != 0;
                }
                if (!any) continue;
                int idx = -1;
                for (int q = 0; q < nx->nk; q++) if (nx->key[q] == key) { idx = q; break; }
                if (idx < 0) { idx = nx->nk++; nx->key[idx] = key; memset(nx->bs[idx], 0, sizeof(uint64_t) * W); }
                for (int w = 0; w < W; w++) nx->bs[idx][w] |= tmp[w];
            }
        }
        rec(X, 2);
    }
    free(X);
    return NULL;
}

static void print_u128(u128 x) {
    char buf[64]; int p = 63; buf[p] = 0;
    if (x == 0) { printf("0"); return; }
    while (x) { buf[--p] = '0' + (int)(x % 10); x /= 10; }
    printf("%s", buf + p);
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: k7count typefile nthreads [t]\n"); return 1; }
    FILE *f = fopen(argv[1], "r");
    nthreads = atoi(argv[2]);
    if (argc > 3) TT = atoi(argv[3]);
    if (TT < 3 || TT > T) { fprintf(stderr, "t out of range\n"); return 1; }
    if (fscanf(f, "%d %d", &n, &L) != 2) return 1;
    if (n > MAXN || (n & (n - 1)) || L > MAXL || n < 2) { fprintf(stderr, "bad n/L\n"); return 1; }
    for (int i = 0; i < n; i++) if (fscanf(f, "%d", &type_[i]) != 1) { fprintf(stderr, "short\n"); return 1; }
    fclose(f);
    W = (n + 63) / 64;

    diag_hard = type_[0] == 0;
    if (type_[0] > 0) { fprintf(stderr, "diagonal must be hard or absent\n"); return 1; }
    HB = calloc((size_t)n * (L + 1) * W, sizeof(uint64_t));
    for (int v = 0; v < n; v++)
        for (int u = 0; u < n; u++) {
            int k = type_[u ^ v];
            if (k >= 0) HB[((size_t)v * (L + 1) + k) * W + (u >> 6)] |= 1ULL << (u & 63);
        }
    int m[T];
    for (int s = 1; s <= TT; s++) { NMV[s] = 0; m[0] = 0; gen_mv(s, 0, TT, m); }
    results = calloc(nthreads, sizeof(res_t));
    pthread_t th[64];
    for (int i = 0; i < nthreads; i++) pthread_create(&th[i], NULL, worker, &results[i]);
    for (int i = 0; i < nthreads; i++) pthread_join(th[i], NULL);
    u128 acc[NKEY] = {0};
    uint64_t nodes = 0;
    for (int i = 0; i < nthreads; i++) { for (int k = 0; k < NKEY; k++) acc[k] += results[i].acc[k]; nodes += results[i].nodes; }
    /* singleton S = {0}: all positions in part 0 (only if diagonal hard) */
    if (diag_hard) acc[0] += 1;
    /* S = {0} plus repeats handled: s=1 vector is m_0 = t -> mult 1 (added above).
       s >= 2 cliques with repeats were added in rec via add_repeats. */
    printf("{\"n\": %d, \"L\": %d, \"t\": %d, \"nodes_last\": %llu, \"coeffs\": [", n, L, TT, (unsigned long long)nodes);
    int first = 1;
    for (int k = 0; k < NKEY; k++) if (acc[k]) {
        printf("%s[%d, %d, \"", first ? "" : ", ", k % EMAX, k / EMAX);
        print_u128(acc[k]); printf("\"]"); first = 0;
    }
    printf("]}\n");
    return 0;
}
