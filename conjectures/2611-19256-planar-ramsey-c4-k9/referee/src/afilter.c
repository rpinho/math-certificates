/* afilter K [hist]: pass graph6 graphs that are C4-free with alpha <= K (referee's own code). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint32_t set;
static int popc(set x){ return __builtin_popcount(x); }
static int alpha_rec(const set *adj, set S) {
    if (!S) return 0;
    int bv=-1, bd=99;
    for (set T=S; T; T&=T-1){ int u=__builtin_ctz(T); int dg=popc(adj[u]&S); if(dg<bd){bd=dg;bv=u; if(dg<=1)break;} }
    if (bd<=1) return 1+alpha_rec(adj, S&~(adj[bv]|(1u<<bv)));
    int best=0; set C=(adj[bv]&S)|(1u<<bv);
    for (set T=C; T; T&=T-1){ int u=__builtin_ctz(T); int r=1+alpha_rec(adj, S&~(adj[u]|(1u<<u))); if(r>best)best=r; }
    return best;
}
int main(int argc,char**argv){
    int K=atoi(argv[1]); int hist=argc>2; long long h[40]={0}, in=0, out=0;
    char line[1024]; set adj[32];
    while(fgets(line,sizeof line,stdin)){
        int n=line[0]-63; if(n<1||n>31) continue;
        for(int i=0;i<n;i++)adj[i]=0;
        const char*p=line+1; int bits=0,cur=0;
        for(int j=1;j<n;j++)for(int i=0;i<j;i++){ if(!bits){cur=*p++-63;bits=6;} bits--; if((cur>>bits)&1){adj[i]|=1u<<j;adj[j]|=1u<<i;} }
        in++;
        int c4=0; for(int i=0;i<n&&!c4;i++)for(int j=i+1;j<n;j++) if(popc(adj[i]&adj[j])>=2){c4=1;break;}
        if(c4) continue;
        int a=alpha_rec(adj,(n==32)?0xffffffffu:((1u<<n)-1)); h[a]++;
        if(a<=K){ fputs(line,stdout); out++; }
    }
    fprintf(stderr,"afilter K=%d in=%lld out=%lld",K,in,out);
    if(hist){ fprintf(stderr," hist:"); for(int a=0;a<40;a++) if(h[a]) fprintf(stderr," a%d=%lld",a,h[a]); }
    fprintf(stderr,"\n"); return 0;
}
