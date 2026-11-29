#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "exact.c"

int main(int argc, char **argv)
{
    int n = argc == 2 ? atoi(argv[1]) : 0;
    if (n < 1 || n > 32) return EXIT_FAILURE;
    size_t length = 1 + ((n * (n - 1) / 2 + 5) / 6);
    uint64_t count = 0, violations = 0, histogram[33] = {0};
    int best = n + 1;
    unsigned min_edges = 0;
    char line[128], example[128] = "";
    while (fgets(line, sizeof(line), stdin)) {
        if ((unsigned char)line[0] != n + 63 || strlen(line) != length + 1 ||
            line[length] != '\n') {
            fputs("invalid graph6 record or wrong order\n", stderr);
            return EXIT_FAILURE;
        }
        uint64_t adj[32] = {0};
        unsigned edges = 0, bit = 0;
        for (int v = 1; v < n; ++v) {
            for (int u = 0; u < v; ++u, ++bit) {
                unsigned byte = (unsigned char)line[1 + bit / 6] - 63;
                if (byte > 63) return EXIT_FAILURE;
                if (byte & (1U << (5 - bit % 6))) {
                    adj[u] |= UINT64_C(1) << v;
                    adj[v] |= UINT64_C(1) << u;
                    ++edges;
                }
            }
        }
        int alpha = independence(adj, (UINT64_C(1) << n) - 1);
        ++count;
        ++histogram[alpha];
        if (alpha < best) {
            best = alpha;
            min_edges = edges;
            strcpy(example, line);
            example[length] = '\0';
        }
        if (16 * alpha < 5 * n) {
            ++violations;
            printf("candidate n=%d alpha=%d graph6=%s", n, alpha, line);
            fflush(stdout);
        }
    }
    if (ferror(stdin)) return EXIT_FAILURE;
    if (!count) best = -1;
    printf("scan n=%d planar=%" PRIu64 " min_alpha=%d min_edges=%u violations=%" PRIu64
           " witness=%s hist=", n, count, best, min_edges, violations, example);
    for (int k = 0; k <= n; ++k)
        if (histogram[k]) printf("%d:%" PRIu64 ",", k, histogram[k]);
    putchar('\n');
    return EXIT_SUCCESS;
}
