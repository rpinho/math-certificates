static void convert(const graph *g, int n, uint64_t *adj)
{
    for (int v = 0; v < n; ++v) {
#if WORDSIZE == 32 && defined(__clang__)
        adj[v] = __builtin_bitreverse32(g[v]);
#else
        adj[v] = 0;
        for (setword row = g[v]; row;) {
            int w;
            TAKEBIT(w, row);
            adj[v] |= UINT64_C(1) << w;
        }
#endif
    }
}
