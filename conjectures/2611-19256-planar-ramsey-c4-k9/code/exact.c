#include <stdint.h>

/* Branch on the closed neighborhood of a minimum-degree vertex.
 * A maximum independent set contains some vertex there, since otherwise
 * the branching vertex could be added to it. */
static int independence(const uint64_t adj[], uint64_t vertices)
{
    if (vertices == 0) return 0;
    int minimum = 64, branch = 0;
    uint64_t choices = 0;
    for (uint64_t scan = vertices; scan; scan &= scan - 1) {
        int v = __builtin_ctzll(scan);
        uint64_t neighbors = adj[v] & vertices;
        int degree = __builtin_popcountll(neighbors);
        if (degree < minimum) {
            minimum = degree;
            branch = v;
            choices = neighbors | (UINT64_C(1) << v);
            if (degree <= 1) break;
        }
    }
    /* If the vertex is a leaf, exchanging its neighbor for it is safe. */
    if (minimum <= 1) choices = UINT64_C(1) << branch;
    int best = 0;
    for (; choices; choices &= choices - 1) {
        int v = __builtin_ctzll(choices);
        uint64_t remaining = vertices & ~(adj[v] | (UINT64_C(1) << v));
        if (__builtin_popcountll(remaining) >= best) {
            int size = 1 + independence(adj, remaining);
            if (size > best) best = size;
        }
    }
    return best;
}
