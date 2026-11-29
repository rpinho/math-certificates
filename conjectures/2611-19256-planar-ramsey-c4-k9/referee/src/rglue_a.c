/* Referee's independent closed-neighbourhood reconstruction (written from scratch,
 * not derived from the producer's glue.c / verify_glue.c).
 *
 * Usage: rglue D K < cores.g6 > candidates.g6
 *   Each core H (order m, graph6) is assumed C4-free planar with alpha(H) <= K-1.
 *   Emits every graph G = H + v + arms a_1..a_D (order m+D+1) such that
 *     - N(v) = {a_1..a_D}, edges inside N(v) form a matching,
 *     - G is C4-free and alpha(G) <= K (both re-checked exactly on the full graph),
 *     - min degree of G >= D.
 *   Planarity is NOT checked here; pipe through planarg.
 * Enumeration: depth-first assignment of each core vertex to "none" or one arm,
 * with only necessary-condition pruning (C4 constraints, forced attachment of
 * low-degree core vertices, and monotone alpha bounds on decided vertices).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "planarity.h"

typedef uint32_t vset;
#undef MAXN
#define MAXN 32
static int m, D, K, N;
static vset adjH[MAXN], cnH[MAXN]; /* cnH[u]: vertices sharing a common H-neighbour with u */
static int degH[MAXN];
static int armadj[4][4];
static int lab[MAXN];
static vset A[4];
static vset decided;
static long long emitted, leaves, nodes;
static int budget, natt, forced_left[MAXN+1]; /* Dowden edge bound: e(G) <= 15(N-2)/7 */

static int popc(vset x){ return __builtin_popcount(x); }
/* necessary condition: contracting v's arms gives H + apex adjacent to the union U; must be planar */
static uint32_t *seenU, epochU; static unsigned char *okU;
static int apex_planar_raw(vset U) {
    t_ver_sparse_rep V[40]; t_adjl_sparse_rep Ar[40*40]; int pos = 0, n = m + 1;
    for (int x = 0; x < n; x++) {
        vset row = (x < m) ? (adjH[x] | ((U >> x & 1) ? (1u << m) : 0)) : U;
        V[x].first_edge = row ? pos : NIL;
        for (vset T = row; T; T &= T - 1) { Ar[pos].end_vertex = __builtin_ctz(T); Ar[pos].next = pos + 1; pos++; }
        if (row) Ar[pos-1].next = NIL;
    }
    if (n < 5) return 1;
    t_dlcl **dfs_tree, **back_edges, **mult_edges; t_ver_edge *eg; int c, ep, a, b;
    int ans = sparseg_adjl_is_planar(V, n, Ar, &c, &dfs_tree, &back_edges, &mult_edges, &eg, &ep, &a, &b);
    sparseg_dlcl_delete(dfs_tree, n); sparseg_dlcl_delete(back_edges, n); sparseg_dlcl_delete(mult_edges, n);
    embedg_VES_delete(eg, n);
    return ans ? 1 : 0;
}
static int apex_ok(vset U) {
    if (seenU[U] != epochU) { seenU[U] = epochU; okU[U] = (unsigned char)apex_planar_raw(U); }
    return okU[U];
}

/* exact independence number of the subgraph induced by S, adjacency adj[] */
static int alpha_rec(const vset *adj, vset S, int best_needed_dummy) {
    (void)best_needed_dummy;
    if (!S) return 0;
    /* pick vertex of minimum degree in S */
    int bv = -1, bd = 99;
    for (vset T = S; T; T &= T - 1) {
        int u = __builtin_ctz(T);
        int dg = popc(adj[u] & S);
        if (dg < bd) { bd = dg; bv = u; if (dg <= 1) break; }
    }
    if (bd <= 1) /* some maximum independent vset contains bv */
        return 1 + alpha_rec(adj, S & ~(adj[bv] | (1u << bv)), 0);
    /* every maximal independent vset meets N[bv]: branch on its members */
    int best = 0;
    vset C = (adj[bv] & S) | (1u << bv);
    for (vset T = C; T; T &= T - 1) {
        int u = __builtin_ctz(T);
        int r = 1 + alpha_rec(adj, S & ~(adj[u] | (1u << u)), 0);
        if (r > best) best = r;
    }
    return best;
}
static int alphaH(vset S) { return alpha_rec(adjH, S, 0); }

static int read_g6(const char *s, int *n, vset *adj) {
    int nn = s[0] - 63; if (nn < 0 || nn > 62) return 0;
    *n = nn; for (int i = 0; i < nn; i++) adj[i] = 0;
    int k = 0; const char *p = s + 1; int bits = 0, cur = 0;
    for (int j = 1; j < nn; j++) for (int i = 0; i < j; i++) {
        if (bits == 0) { cur = *p++ - 63; bits = 6; }
        bits--; if ((cur >> bits) & 1) { adj[i] |= 1u << j; adj[j] |= 1u << i; }
        k++;
    }
    return 1;
}
static void write_g6(int n, const vset *adj) {
    char buf[512]; int pos = 0; buf[pos++] = (char)(n + 63);
    int bits = 0, cur = 0;
    for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) {
        cur = (cur << 1) | ((adj[i] >> j) & 1); bits++;
        if (bits == 6) { buf[pos++] = (char)(cur + 63); bits = 0; cur = 0; }
    }
    if (bits) { cur <<= (6 - bits); buf[pos++] = (char)(cur + 63); }
    buf[pos++] = '\n'; buf[pos] = 0; fputs(buf, stdout);
}

/* full checks on G */
static int c4free(int n, const vset *adj) {
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++)
        if (popc(adj[i] & adj[j]) >= 2) return 0;
    return 1;
}

static void leaf(void) {
    leaves++;
    /* arm degree condition */
    for (int i = 0; i < D; i++) {
        int dg = 1 + popc(A[i]);
        for (int j = 0; j < D; j++) if (armadj[i][j]) dg++;
        if (dg < D) return;
    }
    vset adj[MAXN];
    for (int u = 0; u < m; u++) adj[u] = adjH[u];
    int v = m;
    adj[v] = 0;
    for (int i = 0; i < D; i++) {
        int a = m + 1 + i;
        adj[a] = 1u << v; adj[v] |= 1u << a;
        for (int j = 0; j < D; j++) if (armadj[i][j]) adj[a] |= 1u << (m + 1 + j);
        for (vset T = A[i]; T; T &= T - 1) { int u = __builtin_ctz(T); adj[a] |= 1u << u; adj[u] |= 1u << a; }
    }
    for (int u = 0; u < N; u++) if (popc(adj[u]) < D) return;
    if (!c4free(N, adj)) return;
    vset all = (N == 32) ? 0xffffffffu : ((1u << N) - 1);
    if (alpha_rec(adj, all, 0) > K) return;
    write_g6(N, adj); emitted++;
}

/* alpha bound check for independent arm subsets of size >= 2 */
static int ok_alpha(void) {
    for (int i = 0; i < D; i++) for (int j = i + 1; j < D; j++) {
        if (armadj[i][j]) continue;
        vset R = decided & ~(A[i] | A[j]);
        if (alphaH(R) > K - 2) return 0;
        for (int l = j + 1; l < D; l++) {
            if (armadj[i][l] || armadj[j][l]) continue;
            vset R3 = R & ~A[l];
            if (alphaH(R3) > K - 3) return 0;
        }
    }
    return 1;
}

static void dfs(int u) {
    nodes++;
    if (natt + forced_left[u] > budget) return;
    if (u == m) { leaf(); return; }
    /* option: u attaches to nothing (allowed only if degH[u] >= D) */
    if (degH[u] >= D) {
        decided |= 1u << u; lab[u] = -1;
        if (ok_alpha()) dfs(u + 1);
        decided &= ~(1u << u);
    }
    for (int i = 0; i < D; i++) {
        if (cnH[u] & A[i]) continue;            /* two attachments of arm i with common neighbour */
        int bad = 0;
        for (int j = 0; j < D; j++) {
            if (j == i) continue;
            if (armadj[i][j] && (adjH[u] & A[j])) { bad = 1; break; } /* i-u-w-j-i */
        }
        if (bad) continue;
        A[i] |= 1u << u; decided |= 1u << u; lab[u] = i; natt++;
        if (apex_ok(A[0] | A[1] | A[2] | A[3]) && ok_alpha()) dfs(u + 1);
        A[i] &= ~(1u << u); decided &= ~(1u << u); natt--;
    }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: rglue D K\n"); return 2; }
    D = atoi(argv[1]); K = atoi(argv[2]);
    char line[1024]; long long cores = 0, used = 0;
    while (fgets(line, sizeof line, stdin)) {
        size_t L = strlen(line); while (L && (line[L-1] == '\n' || line[L-1] == '\r')) line[--L] = 0;
        if (!L) continue;
        if (!read_g6(line, &m, adjH)) { fprintf(stderr, "bad g6\n"); return 1; }
        cores++;
        N = m + 1 + D;
        if (N > 31) { fprintf(stderr, "too big\n"); return 1; }
        int elig = 1;
        for (int u = 0; u < m; u++) {
            degH[u] = popc(adjH[u]);
            if (degH[u] < D - 1) elig = 0;
            cnH[u] = 0;
            for (vset T = adjH[u]; T; T &= T - 1) { int w = __builtin_ctz(T); cnH[u] |= adjH[w]; }
            cnH[u] &= ~(1u << u);
        }
        if (!elig) continue;
        used++;
        if (!seenU) { seenU = calloc((size_t)1 << m, sizeof *seenU); okU = calloc((size_t)1 << m, 1); }
        epochU++;
        /* matchings on the arms: D<=3 -> none, or a single edge (wlog arms 0,1 by symmetry) */
        int nmatch = (D >= 2) ? 2 : 1;
        for (int mt = 0; mt < nmatch; mt++) {
            memset(armadj, 0, sizeof armadj);
            if (mt == 1) { armadj[0][1] = armadj[1][0] = 1; }
            memset(A, 0, sizeof A); decided = 0; natt = 0;
            { int mh = 0; for (int x = 0; x < m; x++) mh += popc(adjH[x]); mh /= 2;
              budget = (15 * (N - 2)) / 7 - mh - D - mt;
              forced_left[m] = 0; for (int x = m - 1; x >= 0; x--) forced_left[x] = forced_left[x+1] + (degH[x] < D); }
            dfs(0);
        }
    }
    fprintf(stderr, "rglue D=%d K=%d cores=%lld eligible=%lld nodes=%lld leaves=%lld emitted=%lld\n",
            D, K, cores, used, nodes, leaves, emitted);
    return 0;
}
