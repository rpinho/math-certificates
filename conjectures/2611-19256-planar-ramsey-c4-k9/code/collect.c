/* Retain all graph6 inputs satisfying the exact independence cap. */
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "exact.c"

int main(int argc, char **argv)
{
    if (argc != 3) return 1;
    int n = atoi(argv[1]), cap = atoi(argv[2]);
    if (n < 1 || n > 32 || cap < 0 || cap > n) return 1;
    size_t len = 1 + (n * (n - 1) / 2 + 5) / 6;
    uint64_t read = 0, retained = 0, connected = 0;
    char line[128];
    while (fgets(line, sizeof(line), stdin)) {
        if (line[0] != 63 + n || strlen(line) != len + 1 || line[len] != '\n') return 1;
        uint64_t adj[32] = {0};
        int index = 0;
        for (int v = 1; v < n; ++v) {
            for (int u = 0; u < v; ++u, ++index) {
                unsigned byte = (unsigned char)line[1 + index / 6] - 63;
                if (byte > 63) return 1;
                if (byte & (1U << (5 - index % 6))) {
                    adj[u] |= UINT64_C(1) << v;
                    adj[v] |= UINT64_C(1) << u;
                }
            }
        }
        for (int u = 0; u < n; ++u) {
            for (int v = u + 1; v < n; ++v) {
                if (__builtin_popcountll(adj[u] & adj[v]) > 1) return 1;
            }
        }
        ++read;
        uint64_t all = (UINT64_C(1) << n) - 1;
        if (independence(adj, all) > cap) continue;
        ++retained;
        uint64_t component = 1, frontier = 1;
        while (frontier) {
            int v = __builtin_ctzll(frontier);
            frontier &= frontier - 1;
            uint64_t new_vertices = adj[v] & ~component;
            component |= new_vertices;
            frontier |= new_vertices;
        }
        connected += component == all;
        fputs(line, stdout);
    }
    fprintf(stderr, "collect n=%d cap=%d read=%" PRIu64 " retained=%" PRIu64
            " connected=%" PRIu64 "\n", n, cap, read, retained, connected);
    return ferror(stdin) || ferror(stdout);
}
