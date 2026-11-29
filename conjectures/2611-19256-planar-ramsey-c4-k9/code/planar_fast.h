/* Uses the original planarg planarity routine from nauty, Apache 2.0. */
#define main unused_planarg_main
#include "planarg.c"
#undef main

static int planar(const uint64_t *adj, int n)
{
    uint64_t core[63];
    memcpy(core, adj, n * sizeof(*core));
    uint64_t active = (UINT64_C(1) << n) - 1;
    uint64_t changed = active;
    /* Removing degree 0/1 vertices and smoothing degree 2 preserves
       planarity, including when the two neighbors were already adjacent. */
    while (changed) {
        int v = __builtin_ctzll(changed);
        uint64_t vertex = UINT64_C(1) << v;
        changed ^= vertex;
        uint64_t neighbors = core[v];
        if (__builtin_popcountll(neighbors) > 2) continue;
        active ^= vertex;
        for (uint64_t scan = neighbors; scan; scan &= scan - 1) {
            int w = __builtin_ctzll(scan);
            uint64_t other = neighbors ^ (UINT64_C(1) << w);
            core[w] = (core[w] ^ vertex) | other;
        }
        changed |= neighbors;
    }

    int order = __builtin_popcountll(active);
    if (order < 5) return 1;
    int labels[63], label = 0;
    for (uint64_t scan = active; scan; scan &= scan - 1)
        labels[__builtin_ctzll(scan)] = label++;

    t_ver_sparse_rep vertices[63];
    t_adjl_sparse_rep arcs[63 * (63 - 1)];
    int dart = 0;
    for (uint64_t scan = active; scan; scan &= scan - 1) {
        int v = __builtin_ctzll(scan);
        vertices[labels[v]].first_edge = dart;
        for (uint64_t row = core[v]; row; row &= row - 1) {
            int w = __builtin_ctzll(row);
            arcs[dart].end_vertex = labels[w];
            arcs[dart].next = dart + 1;
            ++dart;
        }
        arcs[dart - 1].next = NIL;
    }
    int components, obstruction_edges;
    return isplanar(vertices, order, arcs, dart / 2, &components,
                    NULL, NULL, NULL, &obstruction_edges, FALSE, FALSE);
}
