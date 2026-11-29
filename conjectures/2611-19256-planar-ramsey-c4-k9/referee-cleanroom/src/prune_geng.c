/* PRUNE hook for geng: keep only planar graphs with alpha <= ALPHAK and
   e <= Dowden bound.  Use with geng -f (no C4 subgraph).  All three properties
   are hereditary under vertex deletion, so geng's output is exactly the class.
   ALPHAK is read from env var C4K. */
#include "gtools.h"
#define WITH_NAUTY_PLANARITY
#include "common.h"

static int K = -1;
int c4prune(graph *g, int n, int maxn) {
    if (K < 0) { char *e = getenv("C4K"); if (!e) { fprintf(stderr, "set C4K\n"); exit(2); } K = atoi(e); }
    G h; h.n = n;
    for (int i = 0; i < n; i++) {
        h.adj[i] = 0;
        setword w = g[i];
        for (int j = 0; j < n; j++) if (ISELEMENT(&w, j)) h.adj[i] |= BIT(j);
    }
    for (int i = n; i < 32; i++) h.adj[i] = 0;
    if (nedges(&h) > emax_dowden(n)) return 1;
    int v = n - 1;
    mask all = (n == 32) ? 0xffffffffu : (BIT(n) - 1);
    /* parent had alpha <= K; new independent sets must contain v */
    if (alpha_ge(h.adj, all & ~(h.adj[v] | BIT(v)), K)) return 1;
    if (n >= 5 && !nauty_planar(&h)) return 1;
    return 0;
}
