/* Independent Glue implementation. Enumerates each arm's attachment set
   directly, then joins compatible sets. Uses unsmoothed nauty planarg. */
#include <inttypes.h>
#include <stdint.h>
#include <stdlib.h>
#include "nauty.h"

#define main reference_planarg_main
#include "planarg.c"
#undef main

static int n, bound, delta, h, base_edges, triangle, edge_room;
static uint32_t base[32], ports, forced, conflict[32], selected[3];
static uint32_t *masks, *cache, stamp;
static size_t nmasks, allocation;
static uint64_t inputs, extensions, attempts;

static unsigned population(uint32_t bits) { return __builtin_popcount(bits); }
static int first(uint32_t bits) { return __builtin_ctz(bits); }
static uint32_t mask(int v) { return UINT32_C(1) << v; }

static int planar_raw(const uint32_t rows[], int order)
{
    t_ver_sparse_rep vertices[32];
    t_adjl_sparse_rep arcs[32 * 31];
    int next = 0;
    for (int v = 0; v < order; ++v) {
        uint32_t neighbors = rows[v];
        vertices[v].first_edge = neighbors ? next : NIL;
        if (!neighbors) continue;
        for (; neighbors; neighbors &= neighbors - 1) {
            arcs[next].end_vertex = first(neighbors);
            arcs[next].next = next + 1;
            ++next;
        }
        arcs[next - 1].next = NIL;
    }
    int components, obstruction_edges;
    return isplanar(vertices, order, arcs, next / 2, &components,
                    NULL, NULL, NULL, &obstruction_edges, FALSE, FALSE);
}

static int independent_at_least(const uint32_t rows[], uint32_t options, int need)
{
    if (need <= 1) return need <= 0 || options != 0;
    while ((int)population(options) >= need) {
        int v = first(options);
        options &= options - 1;
        if (independent_at_least(rows, options & ~rows[v], need - 1)) return 1;
    }
    return 0;
}

static int bounded_after(uint32_t removed, int loss)
{
    uint32_t *entry = &cache[removed];
    unsigned flag = 1U << (2 * loss - 4);
    if ((*entry >> 6) != stamp) *entry = stamp << 6;
    if (!(*entry & flag)) {
        *entry |= flag;
        if (!independent_at_least(base, ports ^ removed, bound - loss + 1))
            *entry |= flag << 1;
    }
    return (*entry & (flag << 1)) != 0;
}

static int fits_face(uint32_t neighbors)
{
    uint32_t *entry = &cache[neighbors];
    if ((*entry >> 6) != stamp) *entry = stamp << 6;
    if (!(*entry & 16U)) {
        uint32_t rows[32] = {0};
        memcpy(rows, base, sizeof(base));
        rows[h] = neighbors;
        for (uint32_t scan = neighbors; scan; scan &= scan - 1)
            rows[first(scan)] |= mask(h);
        *entry |= 16U;
        if (planar_raw(rows, h + 1)) *entry |= 32U;
    }
    return (*entry & 32U) != 0;
}

static void list_masks(uint32_t available, uint32_t chosen, int budget)
{
    if (nmasks == allocation) {
        allocation = allocation ? allocation * 2 : 128;
        uint32_t *resized = realloc(masks, allocation * sizeof(*masks));
        if (!resized) exit(1);
        masks = resized;
    }
    masks[nmasks++] = chosen;
    if (!budget) return;
    while (available) {
        int v = first(available);
        available &= available - 1;
        list_masks(available & ~conflict[v], chosen | mask(v), budget - 1);
    }
}

static int c4_free(const uint32_t rows[], int order)
{
    for (int i = 0; i < order; ++i)
        for (int j = i + 1; j < order; ++j)
            if (population(rows[i] & rows[j]) > 1) return 0;
    return 1;
}

static void record(void)
{
    uint32_t rows[32];
    memcpy(rows, base, sizeof(rows));
    for (int j = 0; j < delta; ++j) {
        int arm = h + j;
        rows[n - 1] |= mask(arm);
        rows[arm] = selected[j] | mask(n - 1);
        for (uint32_t subset = selected[j]; subset; subset &= subset - 1)
            rows[first(subset)] |= mask(arm);
    }
    if (triangle) {
        rows[h] |= mask(h + 1);
        rows[h + 1] |= mask(h);
    }
    ++attempts;
    if (independent_at_least(rows, mask(n) - 1, bound + 1) || !c4_free(rows, n))
        return;
    if (!planar_raw(rows, n)) return;
    graph g[32] = {0}, canonical[32];
    for (int v = 0; v < n; ++v)
        for (uint32_t neighbors = rows[v]; neighbors; neighbors &= neighbors - 1)
            ADDELEMENT1(&g[v], first(neighbors));
    int lab[32], ptn[32], orbits[32];
    static DEFAULTOPTIONS_GRAPH(options);
    options.getcanon = TRUE;
    statsblk stats;
    densenauty(g, lab, ptn, orbits, &options, &stats, 1, n, canonical);
    if (stats.errstatus) exit(1);
    writeg6(stdout, canonical, 1, n);
    ++extensions;
}

static void pick(int arm, uint32_t used, int room)
{
    if ((int)population(forced & ~used) > room) return;
    if (arm == delta) {
        if (forced & ~used) return;
        if (!triangle && delta == 3 && !bounded_after(used, 3)) return;
        record();
        return;
    }
    uint32_t required_last = arm == delta - 1 ? forced & ~used : 0;
    int min_size = delta - 1 - (triangle && arm <= 1);
    int remaining_min = 0;
    for (int i = arm + 1; i < delta; ++i)
        remaining_min += delta - 1 - (triangle && i <= 1);

    for (size_t j = 0; j < nmasks; ++j) {
        uint32_t cone = masks[j];
        if ((cone & used) || (required_last & ~cone)) continue;
        int size = population(cone);
        if (size < min_size || size + remaining_min > room) continue;
        if (arm && (!triangle || arm == 1) && cone < selected[arm - 1]) continue;
        int okay = 1;
        for (int i = 0; i < arm; ++i) {
            if (triangle && i == 0 && arm == 1) {
                for (uint32_t scan = cone; scan; scan &= scan - 1)
                    if (base[first(scan)] & selected[i]) okay = 0;
            } else if (!bounded_after(cone | selected[i], 2)) {
                okay = 0;
            }
            if (!okay) break;
        }
        if (!okay || !fits_face(cone | used)) continue;
        selected[arm] = cone;
        pick(arm + 1, cone | used, room - size);
    }
}

static void from_core(void)
{
    forced = 0;
    for (int v = 0; v < h; ++v) {
        int d = population(base[v]);
        if (d < delta - 1) return;
        if (d == delta - 1) forced |= mask(v);
        conflict[v] = 0;
        for (uint32_t neighbors = base[v]; neighbors; neighbors &= neighbors - 1)
            conflict[v] |= base[first(neighbors)];
    }
    if (!delta) {
        record();
        return;
    }
    if (++stamp >= (1U << 26)) exit(1);
    if (!fits_face(forced)) return;
    for (triangle = 0; triangle <= (delta >= 2); ++triangle) {
        edge_room = 15 * (n - 2) / 7 - base_edges - delta - triangle;
        int min_total = delta * (delta - 1) - 2 * triangle;
        if (edge_room < min_total || edge_room < (int)population(forced)) continue;
        int min_cone = delta ? delta - 1 - triangle : 0;
        nmasks = 0;
        list_masks(ports, 0, edge_room - min_total + min_cone + (triangle && delta == 3));
        pick(0, 0, edge_room);
    }
}

int main(int argc, char **argv)
{
    if (argc != 4) return 1;
    n = atoi(argv[1]);
    bound = atoi(argv[2]);
    delta = atoi(argv[3]);
    h = n - delta - 1;
    if (n < 4 || n > 30 || bound < 2 || delta < 0 || delta > 3 || h < 1 || h > 25)
        return 1;
    ports = mask(h) - 1;
    cache = calloc(mask(h), sizeof(*cache));
    if (!cache) return 1;
    char line[128];
    size_t size = 1 + (h * (h - 1) / 2 + 5) / 6;
    while (fgets(line, sizeof(line), stdin)) {
        if (strlen(line) != size + 1 || line[0] != h + 63 || line[size] != '\n') return 1;
        graph g[32];
        stringtograph(line, g, 1);
        memset(base, 0, sizeof(base));
        base_edges = 0;
        for (int i = 0; i < h; ++i) {
            for (int j = 0; j < h; ++j) {
                if (ISELEMENT1(&g[i], j)) {
                    base[i] |= mask(j);
                    base_edges += i < j;
                }
            }
        }
        if (!c4_free(base, h) || !planar_raw(base, h) || independent_at_least(base, ports, bound))
            return 1;
        ++inputs;
        from_core();
    }
    fprintf(stderr, "reference n=%d cap=%d d=%d cores=%" PRIu64 " examined=%" PRIu64
            " emitted=%" PRIu64 "\n", n, bound, delta, inputs, attempts, extensions);
    return ferror(stdin) || ferror(stdout);
}
