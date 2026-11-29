/* Nauty geng OUTPROC plug-in. No edits to the upstream sources. */
#include <inttypes.h>
#include "nauty.h"

#include "planar_fast.h"
#include "nauty_bits.h"
#include "exact.c"

static uint64_t histogram[WORDSIZE + 1], violations;
static graph witness[WORDSIZE];
static int witness_n, minimum = WORDSIZE + 1;

int prune_nonplanar(graph *g, int n, int maxn)
{
    if (n < 9 || n == maxn) return 0;
    uint64_t adj[WORDSIZE];
    convert(g, n, adj);
    return !planar(adj, n);
}

void examine(FILE *output, graph *g, int n)
{
    (void)output;
    uint64_t adj[WORDSIZE];
    convert(g, n, adj);
    if (!planar(adj, n)) return;
    int alpha = independence(adj, (UINT64_C(1) << n) - 1);
    ++histogram[alpha];
    if (alpha < minimum) {
        minimum = alpha;
        witness_n = n;
        memcpy(witness, g, n * sizeof(*witness));
    }
    if (16 * alpha < 5 * n) {
        ++violations;
        printf("candidate n=%d alpha=%d graph6=", n, alpha);
        writeg6(stdout, g, 1, n);
        fflush(stdout);
    }
}

void totals(nauty_counter nout, double cpu)
{
    uint64_t count = 0;
    for (int k = 0; k <= WORDSIZE; ++k) count += histogram[k];
    printf("integrated generated=" COUNTER_FMT " planar=%" PRIu64
           " min_alpha=%d violations=%" PRIu64 " cpu=%.2f hist=",
           nout, count, minimum <= WORDSIZE ? minimum : -1, violations, cpu);
    for (int k = 0; k <= WORDSIZE; ++k)
        if (histogram[k]) printf("%d:%" PRIu64 ",", k, histogram[k]);
    putchar('\n');
    if (count) {
        fputs("witness=", stdout);
        writeg6(stdout, witness, 1, witness_n);
    }
}
