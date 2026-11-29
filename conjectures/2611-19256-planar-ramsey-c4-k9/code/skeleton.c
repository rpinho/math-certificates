/* Search the six-vertex edge-replacement family derived from Kelly Figure 1. */
#include <inttypes.h>
#include "nauty.h"
#include "planar_fast.h"
#include "nauty_bits.h"

static uint64_t evaluated;

static int has_independent(const uint64_t *adj, uint64_t candidates, int size)
{
    if (size == 1) return candidates != 0;
    while (__builtin_popcountll(candidates) >= size) {
        int v = __builtin_ctzll(candidates);
        candidates &= candidates - 1;
        if (has_independent(adj, candidates & ~adj[v], size - 1)) return 1;
    }
    return 0;
}

/* Each cycle is the mask of its four edge indices. Choose an edge in
   the first still-uncovered cycle. The returned mask hits all cycles. */
static uint64_t transversal(const uint64_t *cycles, int count, uint64_t chosen, int left)
{
    while (count && (*cycles & chosen)) {
        ++cycles;
        --count;
    }
    if (!count) return chosen;
    if (!left) return UINT64_MAX;

    uint64_t packed = 0;
    int packing = 0;
    for (int i = 0; i < count; ++i) {
        if (!(cycles[i] & (packed | chosen))) {
            packed |= cycles[i];
            if (++packing > left) return UINT64_MAX;
        }
    }

    for (uint64_t options = *cycles; options; options &= options - 1) {
        uint64_t next = chosen | (options & -options);
        uint64_t answer = transversal(cycles + 1, count - 1, next, left - 1);
        if (answer != UINT64_MAX) return answer;
    }
    return UINT64_MAX;
}

static uint64_t cover(const uint64_t *adj, int n, int budget,
                      int *edge_u, int *edge_v)
{
    uint64_t index[12][12] = {{0}};
    int e = 0;
    for (int v = 0; v < n; ++v) {
        for (uint64_t scan = adj[v] & ((UINT64_C(1) << v) - 1); scan; scan &= scan - 1) {
            int u = __builtin_ctzll(scan);
            index[u][v] = index[v][u] = UINT64_C(1) << e;
            edge_u[e] = u;
            edge_v[e] = v;
            ++e;
        }
    }
    /* At most 3 * choose(12,4) four-cycles in any simple graph. */
    uint64_t cycles[1485];
    int count = 0;
    for (int u = 0; u < n; ++u) {
        for (int v = u + 1; v < n; ++v) {
            uint64_t common = adj[u] & adj[v] & ~((UINT64_C(2) << u) - 1);
            while (common) {
                int x = __builtin_ctzll(common);
                common &= common - 1;
                for (uint64_t scan = common; scan; scan &= scan - 1) {
                    int y = __builtin_ctzll(scan);
                    cycles[count++] = index[u][x] | index[x][v] | index[v][y] | index[y][u];
                }
            }
        }
    }
    return transversal(cycles, count, 0, budget);
}

static int alpha_cap(int n)
{
    return (5 * n - 3) / 16;
}

int skeleton_prune(graph *g, int n, int maxn)
{
    int cap = alpha_cap(maxn);
    if (maxn > 12 || n < 2) return maxn > 12;
    uint64_t adj[32];
    convert(g, n, adj);
    uint64_t all = (UINT64_C(1) << n) - 1;
    if (has_independent(adj, all, cap + 1)) return 1;
    return !planar(adj, n);
}

void skeleton_output(FILE *output, graph *g, int n)
{
    (void)output;
    ++evaluated;
    uint64_t adj[32];
    convert(g, n, adj);
    uint64_t all = (UINT64_C(1) << n) - 1;
    int alpha = alpha_cap(n);
    while (alpha > 1 && !has_independent(adj, all, alpha)) --alpha;
    int budget = (5 * n - 16 * alpha - 1) / 2;
    int edge_u[32], edge_v[32];
    uint64_t chosen = cover(adj, n, budget, edge_u, edge_v);
    if (chosen == UINT64_MAX) return;
    printf("hit n=%d alpha=%d replaced=%d result_n=%d result_alpha=%d edges=",
           n, alpha, __builtin_popcountll(chosen), n + 6 * __builtin_popcountll(chosen),
           alpha + 2 * __builtin_popcountll(chosen));
    for (uint64_t scan = chosen; scan; scan &= scan - 1) {
        int e = __builtin_ctzll(scan);
        printf("%d-%d,", edge_u[e], edge_v[e]);
    }
    fputs(" base=", stdout);
    writeg6(stdout, g, 1, n);
    fflush(stdout);
}

void skeleton_total(nauty_counter nout, double cpu)
{
    printf("skeleton generated=" COUNTER_FMT " evaluated=%" PRIu64 " cpu=%.2f\n",
           nout, evaluated, cpu);
}
