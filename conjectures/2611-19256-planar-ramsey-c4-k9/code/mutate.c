/* Exact scoring for a deterministic local search, separate from enumeration. */
#include <inttypes.h>
#include <stdlib.h>
#include "nauty.h"
#include "planar_fast.h"
#include "exact.c"

static uint64_t random_state;

static uint32_t draw(uint32_t limit)
{
    random_state ^= random_state << 13;
    random_state ^= random_state >> 7;
    random_state ^= random_state << 17;
    return (uint32_t)(random_state >> 32) % limit;
}

static void edge(uint64_t *adj, int u, int v)
{
    adj[u] ^= UINT64_C(1) << v;
    adj[v] ^= UINT64_C(1) << u;
}

static int makes_c4(const uint64_t *adj, int u, int v)
{
    for (uint64_t scan = adj[u]; scan; scan &= scan - 1) {
        if (adj[__builtin_ctzll(scan)] & adj[v]) return 1;
    }
    return 0;
}

static int insert(uint64_t *adj, int n)
{
    for (int trial = 0; trial < 128; ++trial) {
        int u = draw(n), v = draw(n);
        if (u == v || (adj[u] >> v & 1) || makes_c4(adj, u, v)) continue;
        edge(adj, u, v);
        if (planar(adj, n)) return 1;
        edge(adj, u, v);
    }
    return 0;
}

static int remove_edge(uint64_t *adj, int n)
{
    for (int trial = 0; trial < 128; ++trial) {
        int u = draw(n);
        uint64_t neighbors = adj[u];
        if (neighbors) {
            int index = draw(__builtin_popcountll(neighbors));
            while (index--) neighbors &= neighbors - 1;
            edge(adj, u, __builtin_ctzll(neighbors));
            return 1;
        }
    }
    return 0;
}

static void print_graph(const uint64_t *adj, int n, int alpha, int m, int trial)
{
    printf("best step=%d n=%d alpha=%d edges=%d gap=%d graph=", trial, n, alpha, m,
           16 * alpha - 5 * n);
    for (int u = 0; u < n; ++u) {
        for (uint64_t scan = adj[u] & ~((UINT64_C(2) << u) - 1); scan; scan &= scan - 1)
            printf("%d-%d,", u, __builtin_ctzll(scan));
    }
    putchar('\n');
    fflush(stdout);
}

int main(int argc, char **argv)
{
    if (argc != 3) return 1;
    random_state = strtoull(argv[1], NULL, 10);
    int steps = atoi(argv[2]), n, m;
    if (!random_state || steps <= 0 || scanf("%d %d", &n, &m) != 2 ||
        n < 1 || n > 62 || m < 0) return 1;

    uint64_t current[63] = {0}, best[63], trial[63];
    for (int i = 0; i < m; ++i) {
        int u, v;
        if (scanf("%d %d", &u, &v) != 2 || u < 0 || u >= n || v < 0 || v >= n ||
            u == v || (current[u] >> v & 1) || makes_c4(current, u, v)) return 1;
        edge(current, u, v);
    }
    if (!planar(current, n)) return 1;

    uint64_t all = (UINT64_C(1) << n) - 1;
    int alpha = independence(current, all), best_alpha = alpha, best_m = m;
    memcpy(best, current, sizeof(current));
    print_graph(best, n, best_alpha, best_m, 0);
    int evaluated = 0, accepted = 0;
    for (int step = 1; step <= steps && 16 * best_alpha >= 5 * n; ++step) {
        int position = (step - 1) % 1000;
        if (position == 0 && step > 1) {
            memcpy(current, best, sizeof(current));
            alpha = best_alpha;
            m = best_m;
        }
        memcpy(trial, current, sizeof(current));
        int edges = m;
        int action = draw(8);
        if (action) edges -= remove_edge(trial, n);
        if (action >= 5) edges -= remove_edge(trial, n);
        if (action >= 7) edges -= remove_edge(trial, n);
        if (action != 1) edges += insert(trial, n);
        if (action >= 4) edges += insert(trial, n);
        if (action == 7) edges += insert(trial, n);
        if (!memcmp(trial, current, sizeof(current))) continue;
        ++evaluated;
        int size = independence(trial, all);
        if (size < best_alpha || (size == best_alpha && edges > best_m)) {
            best_alpha = size;
            best_m = edges;
            memcpy(best, trial, sizeof(best));
            print_graph(best, n, best_alpha, best_m, step);
        }
        int delta = size - alpha;
        int temperature = 1000 - position;
        if (delta < 0 || (delta == 0 && (edges >= m || draw(5000) < (uint32_t)temperature))
                      || (delta == 1 && draw(25000) < (uint32_t)temperature)) {
            memcpy(current, trial, sizeof(current));
            alpha = size;
            m = edges;
            ++accepted;
        }
    }
    printf("local n=%d steps_cap=%d evaluated=%d accepted=%d min_alpha=%d edges=%d gap=%d\n",
           n, steps, evaluated, accepted, best_alpha, best_m, 16 * best_alpha - 5 * n);
    return 0;
}
