/* glue.c -- clean-room one-step "min-degree gluing" for planar C4-free graphs.

   Usage: glue n k d [nonplanar_out] < H_catalog.g6 > G_candidates.g6

   Reads every H in P(m,k-1) (m = n-1-d) and writes every graph G (labelled,
   possibly with isomorphic repeats) such that
       G - N[v] = H for a vertex v of degree d,
       N(v) = {a_0..a_{d-1}} induces a matching,
       G planar, C4-free, alpha(G) <= k, min degree(G) >= d, e(G) <= Dowden(n).
   Every G in P(n,k) with min degree exactly d is produced from H = G - N[v]
   for any min-degree vertex v (Lemma G in REPORT.md).

   Vertex numbering of G: H = 0..m-1, a_i = m+i, v = n-1.
   Graphs that pass every test except planarity are written to nonplanar_out
   (if given) so they can be re-tested by an independent planarity code. */
#define WITH_NAUTY_PLANARITY
#include "common.h"

static int n, k, d, m;
static FILE *npout = NULL;
static long long RES = 0; static char **resv = NULL; static uint64_t rng = 88172645463325252ULL;
static uint64_t xr(void){ rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static long long n_in = 0, n_out = 0, n_nonplanar = 0, n_leaf = 0, n_skipdeg = 0;
static G H;
static mask conflict[32], allH;
static int eH;

/* candidate neighbour sets in H for one a_i */
static mask *C = NULL; static int nC = 0, capC = 0;
static void addC(mask s) { if (nC == capC) { capC = capC ? 2 * capC : 1024; C = realloc(C, capC * sizeof(mask)); } C[nC++] = s; }
static void gen_cand(int x, mask cur, mask forb, int sz, int maxsz) {
    if (x == m) { addC(cur); return; }
    gen_cand(x + 1, cur, forb, sz, maxsz);
    if (sz < maxsz && !(forb & BIT(x))) gen_cand(x + 1, cur | BIT(x), forb | conflict[x], sz + 1, maxsz);
}
static int cmpC(const void *a, const void *b) {
    mask x = *(const mask *)a, y = *(const mask *)b;
    int px = POP(x), py = POP(y);
    if (px != py) return px - py;
    return x < y ? -1 : x > y;
}

/* witness caches */
#define WC 24
typedef struct { mask w[WC]; int cnt, pos; } Cache;
static Cache *pc = NULL; static int cap_pc = 0;     /* per-candidate pair cache */
static void cache_add(Cache *c, mask w) { c->w[c->pos] = w; c->pos = (c->pos + 1) % WC; if (c->cnt < WC) c->cnt++; }
static int cache_hit(const Cache *c, mask U) { for (int i = 0; i < c->cnt; i++) if (!(c->w[i] & U)) return 1; return 0; }

/* independent set of size >= t in H[P]? returns witness via *W */
static int ag_w(mask P, int t, mask *W) {
    if (t <= 0) { *W = 0; return 1; }
    if (POP(P) < t) return 0;
    mask Q = P; int best = -1, bestdeg = -1;
    while (Q) {
        int v = LOWB(Q); Q &= Q - 1;
        int dg = POP(H.adj[v] & P);
        if (dg <= 1) { if (ag_w(P & ~(H.adj[v] | BIT(v)), t - 1, W)) { *W |= BIT(v); return 1; } return 0; }
        if (dg > bestdeg) { bestdeg = dg; best = v; }
    }
    if (ag_w(P & ~(H.adj[best] | BIT(best)), t - 1, W)) { *W |= BIT(best); return 1; }
    return ag_w(P & ~BIT(best), t, W);
}
/* pair condition for two non-adjacent a's: alpha(H - Si - Sj) <= k-2 */
static int pair_ok(int i, int j) {
    mask U = C[i] | C[j];
    if (cache_hit(&pc[i], U) || cache_hit(&pc[j], U)) return 0;
    mask W;
    if (ag_w(allH & ~U, k - 1, &W)) { cache_add(&pc[i], W); cache_add(&pc[j], W); return 0; }
    return 1;
}

static mask need;  /* H-vertices of H-degree d-1: must get an a-neighbour */

static void leaf(const mask *S, int matched) {
    n_leaf++;
    G g; g.n = n; memset(g.adj, 0, sizeof g.adj);
    for (int x = 0; x < m; x++) g.adj[x] = H.adj[x];
    int vv = n - 1;
    for (int i = 0; i < d; i++) {
        int a = m + i;
        g.adj[a] |= BIT(vv); g.adj[vv] |= BIT(a);
        mask s = S[i];
        while (s) { int x = LOWB(s); s &= s - 1; g.adj[a] |= BIT(x); g.adj[x] |= BIT(a); }
    }
    if (matched) { g.adj[m] |= BIT(m + 1); g.adj[m + 1] |= BIT(m); }
    /* full re-verification of every non-planarity condition */
    if (has_c4(&g)) { fprintf(stderr, "BUG: C4 at leaf\n"); exit(3); }
    for (int x = 0; x < n; x++) if (POP(g.adj[x]) < d) { fprintf(stderr, "BUG: degree\n"); exit(3); }
    if (POP(g.adj[vv]) != d) { fprintf(stderr, "BUG: deg v\n"); exit(3); }
    if (nedges(&g) > emax_dowden(n)) { fprintf(stderr, "BUG: edges\n"); exit(3); }
    mask all = (n == 32) ? 0xffffffffu : (BIT(n) - 1);
    if (alpha_ge(g.adj, all, k + 1)) { fprintf(stderr, "BUG: alpha\n"); exit(3); }
    char buf[256]; g6_write(&g, buf);
    if (nauty_planar(&g)) { n_out++; fputs(buf, stdout); }
    else {
        n_nonplanar++;
        if (npout && RES == 0) fputs(buf, npout);
        else if (npout) {   /* Algorithm R: uniform sample of size RES */
            if (n_nonplanar <= RES) resv[n_nonplanar - 1] = strdup(buf);
            else { uint64_t r = xr() % (uint64_t)n_nonplanar; if (r < (uint64_t)RES) { free(resv[r]); resv[r] = strdup(buf); } }
        }
    }
}

static void process(void) {
    m = H.n; allH = (m == 32) ? 0xffffffffu : (BIT(m) - 1);
    if (m != n - 1 - d) { fprintf(stderr, "order mismatch\n"); exit(2); }
    if (alpha_ge(H.adj, allH, k)) { fprintf(stderr, "input alpha too big\n"); exit(2); }
    if (has_c4(&H)) { fprintf(stderr, "input has C4\n"); exit(2); }
    eH = nedges(&H);
    int Emax = emax_dowden(n);
    need = 0;
    for (int x = 0; x < m; x++) {
        int dg = POP(H.adj[x]);
        if (dg < d - 1) { n_skipdeg++; return; }
        if (dg == d - 1) need |= BIT(x);
    }
    if (d == 0) {
        G g = H; g.n = n; g.adj[n - 1] = 0;
        if (nedges(&g) > Emax) return;
        char buf[256]; g6_write(&g, buf); n_out++; fputs(buf, stdout); n_leaf++;
        return;
    }
    for (int x = 0; x < m; x++) {
        mask c = 0, nb = H.adj[x];
        while (nb) { int w = LOWB(nb); nb &= nb - 1; c |= H.adj[w]; }
        conflict[x] = c & ~BIT(x);
    }
    int budget0 = Emax - eH - d;               /* sum |S_i| + #matching edges <= budget0 */
    int lo_un = d - 1, lo_m = d - 2 < 0 ? 0 : d - 2;
    int minlo = (d >= 2) ? lo_m : lo_un;
    int maxsz = budget0 - (d - 1) * minlo;
    if (maxsz < minlo) return;
    if (maxsz > m) maxsz = m;
    nC = 0; gen_cand(0, 0, 0, 0, maxsz);
    qsort(C, nC, sizeof(mask), cmpC);
    if (nC > cap_pc) { cap_pc = nC; pc = realloc(pc, cap_pc * sizeof(Cache)); }
    for (int i = 0; i < nC; i++) { pc[i].cnt = 0; pc[i].pos = 0; }
    mask S[3];

    if (d == 1) {
        for (int i = 0; i < nC; i++) {
            if (POP(C[i]) > budget0) break;
            if (need & ~C[i]) continue;
            S[0] = C[i]; leaf(S, 0);
        }
        return;
    }
    if (d == 2) {
        /* unmatched: S0 < S1, |S|>=1, alpha(H-S0-S1) <= k-2 */
        for (int i = 0; i < nC; i++) {
            int si = POP(C[i]); if (si < 1) continue; if (2 * si > budget0) break;
            for (int j = i + 1; j < nC; j++) {
                int sj = POP(C[j]); if (si + sj > budget0) break;
                if (C[i] & C[j]) continue;
                if (need & ~(C[i] | C[j])) continue;
                if (!pair_ok(i, j)) continue;
                S[0] = C[i]; S[1] = C[j]; leaf(S, 0);
            }
        }
        /* matched a0~a1: S0 <= S1, disjoint, no H-edge between S0 and S1 */
        int b = budget0 - 1;
        for (int i = 0; i < nC; i++) {
            int si = POP(C[i]); if (2 * si > b) break;
            mask nbi = 0, t = C[i]; while (t) { int x = LOWB(t); t &= t - 1; nbi |= H.adj[x]; }
            for (int j = i; j < nC; j++) {
                int sj = POP(C[j]); if (si + sj > b) break;
                if (C[i] & C[j]) continue;
                if (nbi & C[j]) continue;
                if (need & ~(C[i] | C[j])) continue;
                S[0] = C[i]; S[1] = C[j]; leaf(S, 1);
            }
        }
        return;
    }
    if (d == 3) {
        int *L = malloc(sizeof(int) * (nC + 1));
        /* unmatched: S0 < S1 < S2, each |S|>=2 */
        for (int i = 0; i < nC; i++) {
            int si = POP(C[i]); if (si < 2) continue; if (3 * si > budget0) break;
            int nl = 0;
            for (int j = i + 1; j < nC; j++) {
                int sj = POP(C[j]); if (2 * si + sj > budget0) break;
                if (C[i] & C[j]) continue;
                if (!pair_ok(i, j)) continue;
                L[nl++] = j;
            }
            for (int a = 0; a < nl; a++) {
                int j = L[a]; int sj = POP(C[j]);
                mask U2 = C[i] | C[j];
                Cache tc; tc.cnt = tc.pos = 0;
                for (int b = a + 1; b < nl; b++) {
                    int l = L[b]; int sl = POP(C[l]);
                    if (si + sj + sl > budget0) break;
                    if (U2 & C[l]) continue;
                    mask U = U2 | C[l];
                    if (need & ~U) continue;
                    if (cache_hit(&tc, U)) continue;
                    if (!pair_ok(j, l)) continue;
                    mask W;
                    if (ag_w(allH & ~U, k - 2, &W)) { cache_add(&tc, W); continue; }
                    S[0] = C[i]; S[1] = C[j]; S[2] = C[l]; leaf(S, 0);
                }
            }
        }
        /* matched a0~a1 (|S|>=1 each), a2 free (|S|>=2) */
        int b = budget0 - 1;
        for (int l = 0; l < nC; l++) {
            int sl = POP(C[l]); if (sl < 2) continue; if (sl + 2 > b) break;
            int nl = 0;
            for (int i = 0; i < nC; i++) {
                int si = POP(C[i]); if (si < 1) continue; if (sl + si + 1 > b) break;
                if (i == l || (C[i] & C[l])) continue;
                if (!pair_ok(i, l)) continue;
                L[nl++] = i;
            }
            for (int a = 0; a < nl; a++) {
                int i = L[a]; int si = POP(C[i]);
                mask nbi = 0, t = C[i]; while (t) { int x = LOWB(t); t &= t - 1; nbi |= H.adj[x]; }
                for (int bb = a + 1; bb < nl; bb++) {
                    int j = L[bb]; int sj = POP(C[j]);
                    if (sl + si + sj > b) break;
                    if (C[i] & C[j]) continue;
                    if (nbi & C[j]) continue;
                    if (need & ~(C[i] | C[j] | C[l])) continue;
                    S[0] = C[i]; S[1] = C[j]; S[2] = C[l]; leaf(S, 1);
                }
            }
        }
        free(L);
        return;
    }
    fprintf(stderr, "d=%d unsupported\n", d); exit(2);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: glue n k d [nonplanar_out]\n"); return 2; }
    n = atoi(argv[1]); k = atoi(argv[2]); d = atoi(argv[3]);
    if (argc > 4) { npout = fopen(argv[4], "w"); if (!npout) { perror("np"); return 2; } }
    if (argc > 5) { RES = atoll(argv[5]); resv = calloc(RES, sizeof(char *)); rng ^= (uint64_t)atoll(argc > 6 ? argv[6] : "1") * 0x9E3779B97F4A7C15ULL; for (int i = 0; i < 10; i++) xr(); }
    if (n > 32 || d < 0 || d > 3) { fprintf(stderr, "bad args\n"); return 2; }
    char line[512];
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>' ) continue;
        line[strcspn(line, "\r\n")] = 0;
        if (!line[0]) continue;
        if (g6_read(line, &H)) { fprintf(stderr, "bad g6\n"); return 2; }
        n_in++; process();
    }
    if (npout && RES) { for (long long i = 0; i < RES && i < n_nonplanar; i++) fputs(resv[i], npout); }
    if (npout) fclose(npout);
    fprintf(stderr, "glue n=%d k=%d d=%d: in=%lld skipdeg=%lld leaves=%lld planar_out=%lld nonplanar=%lld\n",
            n, k, d, n_in, n_skipdeg, n_leaf, n_out, n_nonplanar);
    return 0;
}
