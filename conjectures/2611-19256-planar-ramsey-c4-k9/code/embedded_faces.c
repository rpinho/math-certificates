/* Enumerate rotation systems of the fixed Figure 1 graph, not abstract graphs. */
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>

enum { N = 16, M = 26, DARTS = 2 * M, EXPECTED_FACES = 2 - N + M };
static uint32_t adjacency[N], maximum[1 << N];
static int deg[N], darts[N][N], tail[DARTS], successor[DARTS], maxsets, alpha;
static uint64_t rotations, spherical;
static unsigned char boundaries[1 << N];

static void inspect(void)
{
    ++rotations;
    uint16_t faces[EXPECTED_FACES + 1];
    int count = 0;
    uint64_t remaining = (UINT64_C(1) << DARTS) - 1;
    while (remaining) {
        if (count == EXPECTED_FACES) return;
        int start = __builtin_ctzll(remaining), dart = start;
        uint16_t face = 0;
        do {
            remaining ^= UINT64_C(1) << dart;
            face |= 1U << tail[dart];
            dart = successor[dart];
        } while (dart != start);
        faces[count++] = face;
    }
    if (count != EXPECTED_FACES) return;
    ++spherical;
    for (int i = 0; i < count; ++i) boundaries[faces[i]] = 1;
}

static void rotations_at(int vertex, int index)
{
    if (vertex == N) {
        inspect();
        return;
    }
    if (index == deg[vertex]) {
        for (int i = 0; i < index; ++i) {
            int outgoing = darts[vertex][i];
            int previous = darts[vertex][(i + index - 1) % index];
            successor[outgoing ^ 1] = previous;
        }
        rotations_at(vertex + 1, 1);
        return;
    }
    for (int i = index; i < deg[vertex]; ++i) {
        int first = darts[vertex][index], second = darts[vertex][i];
        darts[vertex][index] = second;
        darts[vertex][i] = first;
        rotations_at(vertex, index + 1);
        darts[vertex][index] = first;
        darts[vertex][i] = second;
    }
}

int main(void)
{
    int n, edges;
    if (scanf("%d %d", &n, &edges) != 2 || n != N || edges != M) return 1;
    for (int i = 0; i < edges; ++i) {
        int u, v;
        if (scanf("%d %d", &u, &v) != 2 || u < 0 || v < 0 || u >= N || v >= N ||
            u == v || (adjacency[u] >> v & 1)) return 1;
        darts[u][deg[u]++] = 2 * i;
        darts[v][deg[v]++] = 2 * i + 1;
        tail[2 * i] = u;
        tail[2 * i + 1] = v;
        adjacency[u] |= 1U << v;
        adjacency[v] |= 1U << u;
    }
    for (int v = 0; v < N; ++v) if (deg[v] == 0) return 1;

    for (uint32_t subset = 1; subset < 1U << N; ++subset) {
        int size = __builtin_popcount(subset);
        if (size < alpha) continue;
        int independent = 1;
        for (uint32_t scan = subset; scan; scan &= scan - 1) {
            if (adjacency[__builtin_ctz(scan)] & subset) {
                independent = 0;
                break;
            }
        }
        if (independent) {
            if (size > alpha) {
                alpha = size;
                maxsets = 0;
            }
            maximum[maxsets++] = subset;
        }
    }
    rotations_at(0, 1);
    int distinct = 0, unavoidable = 0, smallest = maxsets;
    for (uint32_t mask = 1; mask < 1U << N; ++mask) {
        if (!boundaries[mask]) continue;
        ++distinct;
        int avoid = 0;
        for (int i = 0; i < maxsets; ++i)
            if ((maximum[i] & mask) == 0) ++avoid;
        if (avoid < smallest) smallest = avoid;
        if (!avoid) ++unavoidable;
        printf("face mask=%04" PRIx32 " avoid=%d\n", mask, avoid);
    }
    printf("rotations=%" PRIu64 " spherical=%" PRIu64 " distinct_faces=%d "
           "alpha=%d max_sets=%d min_avoid=%d unavoidable=%d\n",
           rotations, spherical, distinct, alpha, maxsets, smallest, unavoidable);
    return spherical ? 0 : 1;
}
