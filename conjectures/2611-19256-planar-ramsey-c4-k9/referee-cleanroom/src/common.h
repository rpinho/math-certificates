/* common.h -- clean-room helpers: bitmask graphs (n <= 32), graph6 I/O,
   independence number, C4 test, and a wrapper around nauty's planarity.c.
   Written for math_c4clean_1129 (referee). */
#ifndef C4CLEAN_COMMON_H
#define C4CLEAN_COMMON_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef uint32_t mask;
#define BIT(i) ((mask)1u << (i))
#define POP(x) __builtin_popcount(x)
#define LOWB(x) __builtin_ctz(x)

typedef struct { int n; mask adj[32]; } G;

static int emax_dowden(int n) {      /* Dowden: planar C4-free, n>=4 => e <= 15(n-2)/7 */
    if (n <= 1) return 0;
    if (n == 2) return 1;
    if (n == 3) return 3;
    return (15 * (n - 2)) / 7;
}

static int nedges(const G *g) { int s = 0; for (int i = 0; i < g->n; i++) s += POP(g->adj[i]); return s / 2; }

/* graph6 decode (n <= 62 header only; we need n <= 32) */
static int g6_read(const char *s, G *g) {
    int n = s[0] - 63;
    if (n < 0 || n > 32) return -1;
    g->n = n; for (int i = 0; i < 32; i++) g->adj[i] = 0;
    const char *p = s + 1; int k = 6, x = 0;
    for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) {
        if (k == 6) { x = *p++ - 63; if (x < 0 || x > 63) return -1; k = 0; }
        if (x & (32 >> k)) { g->adj[i] |= BIT(j); g->adj[j] |= BIT(i); }
        k++;
    }
    return 0;
}
static void g6_write(const G *g, char *out) {
    int n = g->n; char *p = out; *p++ = 63 + n;
    int k = 0, x = 0;
    for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) {
        x <<= 1; if (g->adj[i] & BIT(j)) x |= 1;
        if (++k == 6) { *p++ = 63 + x; k = 0; x = 0; }
    }
    if (k > 0) { x <<= (6 - k); *p++ = 63 + x; }
    *p++ = '\n'; *p = 0;
}

/* exact maximum independent set size of G[P] */
static int mis(const mask *adj, mask P) {
    if (!P) return 0;
    /* take any vertex of degree <= 1 in G[P] (always safe) */
    int best = -1, bestdeg = -1;
    mask Q = P;
    while (Q) {
        int v = LOWB(Q); Q &= Q - 1;
        int dg = POP(adj[v] & P);
        if (dg <= 1) return 1 + mis(adj, P & ~(adj[v] | BIT(v)));
        if (dg > bestdeg) { bestdeg = dg; best = v; }
    }
    int a = mis(adj, P & ~BIT(best));
    int b = 1 + mis(adj, P & ~(adj[best] | BIT(best)));
    return a > b ? a : b;
}
/* does G[P] have an independent set of size >= t ? (early exit) */
static int alpha_ge(const mask *adj, mask P, int t) {
    if (t <= 0) return 1;
    if (POP(P) < t) return 0;
    mask Q = P; int best = -1, bestdeg = -1;
    while (Q) {
        int v = LOWB(Q); Q &= Q - 1;
        int dg = POP(adj[v] & P);
        if (dg <= 1) return alpha_ge(adj, P & ~(adj[v] | BIT(v)), t - 1);
        if (dg > bestdeg) { bestdeg = dg; best = v; }
    }
    if (alpha_ge(adj, P & ~(adj[best] | BIT(best)), t - 1)) return 1;
    return alpha_ge(adj, P & ~BIT(best), t);
}

/* C4 (as subgraph) present iff two distinct vertices have >= 2 common neighbours */
static int has_c4(const G *g) {
    for (int i = 0; i < g->n; i++) for (int j = i + 1; j < g->n; j++)
        if (POP(g->adj[i] & g->adj[j]) >= 2) return 1;
    return 0;
}

#ifdef WITH_NAUTY_PLANARITY
#include "planarity.h"
static int nauty_planar(const G *g) {
    static t_ver_sparse_rep V[32];
    static t_adjl_sparse_rep A[2 * 32 * 32 + 1];
    int n = g->n, k = 0, ne = nedges(g), c;
    if (n == 0) return 1;
    for (int i = 0; i < n; i++) {
        mask m = g->adj[i];
        if (!m) { V[i].first_edge = NIL; continue; }
        V[i].first_edge = k;
        while (m) { int j = LOWB(m); m &= m - 1; A[k].end_vertex = j; A[k].next = k + 1; k++; }
        A[k - 1].next = NIL;
    }
    (void)ne;
    t_dlcl **dfs_tree, **back_edges, **mult_edges; int edge_pos, v, w; t_ver_edge *embed_graph;
    boolean ans = sparseg_adjl_is_planar(V, n, A, &c, &dfs_tree, &back_edges, &mult_edges,
                                         &embed_graph, &edge_pos, &v, &w);
    sparseg_dlcl_delete(dfs_tree, n); sparseg_dlcl_delete(back_edges, n);
    sparseg_dlcl_delete(mult_edges, n); embedg_VES_delete(embed_graph, n);
    return ans ? 1 : 0;
}
#endif
#endif
