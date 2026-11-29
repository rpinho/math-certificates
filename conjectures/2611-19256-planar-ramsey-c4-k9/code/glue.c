/* Planar adaptation of the (C4,K_m) Glue algorithm of Lange, Livinsky,
   and Radziszowski. Read graph6 cores, output canonically labeled extensions. */
#include <inttypes.h>
#include <stdint.h>
#include <stdlib.h>
#include "nauty.h"
#include "planar_fast.h"
#include "unique_rows.h"

static int order, cap, degree, core_order, max_edges, paired, count_limit;
static uint64_t core[32], common_neighbor[32], all, required, union_mask, cones[3];
static uint64_t cores, eligible, unions, assignments, emitted;
static unsigned char *alpha;
static uint32_t *seen, epoch;
static int emit_one, stop, outerplanar, unique_output, defer_planarity;
static unsigned remaining_slots[3];

static inline uint64_t vertex_bit(int v) { return UINT64_C(1) << v; }
static inline uint64_t low(uint64_t x) { return x & -x; }
static inline int count(uint64_t x) { return __builtin_popcountll(x); }
static inline int label(uint64_t x) { return __builtin_ctzll(x); }

enum { ALPHA_MASK = 63, FACE_TESTED = 64, FACE_OK = 128 };

static unsigned char *memo(uint64_t subset)
{
    if (seen[subset] != epoch) {
        seen[subset] = epoch;
        alpha[subset] = 0;
    }
    return &alpha[subset];
}

static int alpha_of(uint64_t vertices)
{
    unsigned char *entry = memo(vertices);
    int cached = *entry & ALPHA_MASK;
    if (cached) return cached - 1;
    int best = 0;
    if (vertices) {
        int minimum = 32;
        uint64_t choices = 0;
        for (uint64_t scan = vertices; scan; scan &= scan - 1) {
            int v = label(scan);
            uint64_t neighbors = core[v] & vertices;
            int val = count(neighbors);
            if (val < minimum) {
                minimum = val;
                choices = val < 2 ? vertex_bit(v) : neighbors | vertex_bit(v);
                if (val < 2) break;
            }
        }
        for (; choices; choices &= choices - 1) {
            int v = label(choices);
            int val = 1 + alpha_of(vertices & ~(core[v] | vertex_bit(v)));
            if (val > best) best = val;
        }
    }
    *entry |= best + 1;
    return best;
}

static void emit_extension(void)
{
    ++assignments;
    uint64_t adj[32] = {0};
    memcpy(adj, core, core_order * sizeof(*adj));
    int center = order - 1;
    for (int i = 0; i < degree; ++i) {
        int arm = core_order + i;
        adj[center] |= vertex_bit(arm);
        adj[arm] = cones[i] | vertex_bit(center);
        for (uint64_t scan = cones[i]; scan; scan &= scan - 1)
            adj[label(scan)] |= vertex_bit(arm);
    }
    if (paired) {
        adj[core_order] |= vertex_bit(core_order + 1);
        adj[core_order + 1] |= vertex_bit(core_order);
    }
    if (!defer_planarity && degree > 1 && !planar(adj, order)) return;

    graph g[32], canonical[32];
    for (int v = 0; v < order; ++v) {
        g[v] = 0;
        for (uint64_t scan = adj[v]; scan; scan &= scan - 1)
            ADDELEMENT1(&g[v], label(scan));
    }
    int lab[32], ptn[32], orbits[32];
    static DEFAULTOPTIONS_GRAPH(options);
    statsblk stats;
    options.getcanon = TRUE;
    densenauty(g, lab, ptn, orbits, &options, &stats, 1, order, canonical);
    if (stats.errstatus) exit(1);
    char *row = ntog6(canonical, 1, order);
    if (!unique_output || first_graph6(row)) {
        fputs(row, stdout);
        ++emitted;
    }
    if (emit_one) {
        fflush(stdout);
        stop = 1;
    }
}

static void assign(uint64_t remaining, unsigned used_colors)
{
    if (stop) return;
    unsigned unmet = 0;
    for (int i = 0; i < degree; ++i)
        unmet += remaining_slots[i];
    if (unmet > (unsigned)count(remaining)) return;

    if (degree == 3) {
        for (int i = 0; i < degree; ++i) {
            for (int j = i + 1; j < degree; ++j) {
                if (paired && i == 0 && j == 1) continue;
                /* The ones already assigned to other arms cannot help this pair. */
                uint64_t potential = remaining | cones[i] | cones[j];
                if (alpha_of(all ^ potential) > cap - 2) return;
            }
        }
    }
    if (!remaining) {
        emit_extension();
        return;
    }

    uint64_t vertex = low(remaining);
    int v = label(vertex);
    for (int i = 0; i < degree; ++i) {
        if (common_neighbor[v] & cones[i]) continue;
        int introduce = !(used_colors & (1U << i));
        if (!paired && introduce && used_colors != (1U << i) - 1) continue;
        if (paired && i == 1 && !(used_colors & 1U)) continue;
        if (paired && i < 2 && (core[v] & cones[1 - i])) continue;
        int consumes = remaining_slots[i] > 0;
        remaining_slots[i] -= consumes;
        cones[i] |= vertex;
        assign(remaining ^ vertex, used_colors | (1U << i));
        cones[i] ^= vertex;
        remaining_slots[i] += consumes;
        if (stop) return;
    }
}

static int apex_planar(uint64_t attachments)
{
    uint64_t with_apex[32] = {0};
    memcpy(with_apex, core, core_order * sizeof(*core));
    with_apex[core_order] = attachments;
    for (uint64_t scan = attachments; scan; scan &= scan - 1)
        with_apex[label(scan)] |= vertex_bit(core_order);
    return planar(with_apex, core_order + 1);
}

static int cofacial(uint64_t attachments)
{
    if (outerplanar || count(attachments) <= 1) return 1;
    unsigned char *entry = memo(attachments);
    if (!(*entry & FACE_TESTED)) {
        *entry |= FACE_TESTED;
        if (apex_planar(attachments)) *entry |= FACE_OK;
    }
    return (*entry & FACE_OK) != 0;
}

/* Common neighbors force two ports onto different arms. When the arms
   are joined, adjacent ports in H must attach to the same arm. A parity
   conflict on a partial union persists in every larger union. */
static int two_arm_assignment(uint64_t ports)
{
    uint64_t known = 0, color_one = 0, pending = 0;
    while (known != ports || pending) {
        if (!pending) {
            pending = low(ports & ~known);
            known |= pending;
        }
        uint64_t current = low(pending);
        pending ^= current;
        int v = label(current);
        uint64_t different = common_neighbor[v] & ports & ~current;
        uint64_t same = paired ? core[v] & ports : 0;
        if (different & same) return 0;
        uint64_t touched = different | same;
        uint64_t want_one = (color_one & current) ? same : different;
        if ((color_one ^ want_one) & known & touched) return 0;
        pending |= touched & ~known;
        color_one |= want_one;
        known |= touched;
    }
    return 1;
}

static void choose_union(uint64_t optional, int size, int minimum)
{
    if (stop || size + count(optional) < minimum) return;
    if (degree == 2 && !two_arm_assignment(union_mask)) return;
    if (!cofacial(union_mask)) return;
    if (size >= minimum) {
        /* Largest independent subset of the arms has size degree - paired. */
        int arm_alpha = degree - paired;
        if (arm_alpha < 2 || alpha_of(all ^ union_mask) <= cap - arm_alpha) {
            ++unions;
            assign(union_mask, 0);
        }
    }
    if (size == count_limit) return;
    while (optional && !stop) {
        uint64_t vertex = low(optional);
        optional ^= vertex;
        union_mask |= vertex;
        choose_union(optional, size + 1, minimum);
        union_mask ^= vertex;
    }
}

static void extend(int m)
{
    required = 0;
    for (int v = 0; v < core_order; ++v) {
        int val = count(core[v]);
        if (val < degree - 1) return;
        if (val == degree - 1) required |= vertex_bit(v);
    }
    ++eligible;
    if (count(required) > max_edges - m - degree) return;
    int forced_triangle = 0;
    for (int v = 0; v < core_order; ++v) {
        uint64_t forced_neighbors = core[v] & required;
        if (count(forced_neighbors) > degree) return;
        if (degree == 3 && (required & vertex_bit(v)) && count(forced_neighbors) == 2) {
            int u = label(forced_neighbors);
            if (core[u] & forced_neighbors) forced_triangle = 1;
        }
        common_neighbor[v] = 0;
        for (uint64_t scan = core[v]; scan; scan &= scan - 1)
            common_neighbor[v] |= core[label(scan)];
    }
    if (++epoch == 0) exit(1);
    outerplanar = 0;
    if (!cofacial(required)) return;
    if (m <= 2 * core_order - 3) outerplanar = cofacial(all);
    for (paired = 0; paired <= (degree >= 2); ++paired) {
        if (paired && forced_triangle) continue;
        count_limit = degree ? max_edges - (m + degree + paired) : 0;
        if (count(required) > count_limit) continue;
        int minimum = 0;
        for (int i = 0; i < degree; ++i) {
            remaining_slots[i] = degree - 1 - (paired && i < 2);
            minimum += remaining_slots[i];
        }
        if (minimum > count_limit) continue;
        union_mask = required;
        choose_union(degree ? all ^ required : 0, count(required), minimum);
        if (stop) return;
    }
}

static int read_graph(const char *line)
{
    size_t len = 1 + (core_order * (core_order - 1) / 2 + 5) / 6;
    if (strlen(line) != len + 1 || line[len] != '\n' || line[0] != core_order + 63)
        return -1;
    memset(core, 0, sizeof(core));
    int m = 0, index = 0;
    for (int v = 1; v < core_order; ++v) {
        for (int u = 0; u < v; ++u, ++index) {
            unsigned val = (unsigned char)line[1 + index / 6] - 63;
            if (val > 63) return -1;
            if (val & (1U << (5 - index % 6))) {
                core[u] |= vertex_bit(v);
                core[v] |= vertex_bit(u);
                ++m;
            }
        }
    }
    return m;
}

int main(int argc, char **argv)
{
    if (argc < 4 || argc > 6) return 1;
    order = atoi(argv[1]);
    cap = atoi(argv[2]);
    degree = atoi(argv[3]);
    for (int i = 4; i < argc; ++i) {
        if (!strcmp(argv[i], "--stop-on-hit")) emit_one = 1;
        else if (!strcmp(argv[i], "--unique")) unique_output = 1;
        else if (!strcmp(argv[i], "--defer-planarity")) defer_planarity = 1;
        else return 1;
    }
    if (emit_one && defer_planarity) return 1;
    core_order = order - degree - 1;
    if (order < 4 || order > 30 || cap < 2 || degree < 0 || degree > 3 ||
        core_order > 25 || core_order < 1) return 1;
    all = vertex_bit(core_order) - 1;
    max_edges = 15 * (order - 2) / 7;
    alpha = calloc(vertex_bit(core_order), sizeof(*alpha));
    seen = calloc(vertex_bit(core_order), sizeof(*seen));
    if (!alpha || !seen) return 1;
    char line[128];
    while (!stop && fgets(line, sizeof(line), stdin)) {
        int m = read_graph(line);
        if (m < 0) return 1;
        ++cores;
        extend(m);
    }
    fprintf(stderr, "glue n=%d cap=%d d=%d cores=%" PRIu64 " eligible=%" PRIu64
            " unions=%" PRIu64 " assignments=%" PRIu64 " emitted=%" PRIu64 " early_hit=%d\n",
            order, cap, degree, cores, eligible, unions, assignments, emitted, stop);
    return ferror(stdin) || ferror(stdout);
}
