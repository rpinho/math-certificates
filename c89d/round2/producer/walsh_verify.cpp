// Independent certificate evaluator for a single fractional class. Infer each
// row character from the 1024 input types. Sum over all anchored row sextuples
// (permutation multiplicities only) by expanding every edge in binary characters.
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
using I=__int128_t;
using U=uint32_t;
static void integer(I v){if(v<0){cout<<'-';v=-v;}if(v>=10)integer(v/10);cout<<char('0'+v%10);}
int main(int argc,char**argv){
    if(argc!=2)return 2;
    ifstream in(argv[1]);int types[32][32];int raw;
    for(int z=0;z<1024;z++){
        if(!(in>>raw)||raw<0||raw>2)return 2;
        int a=((z>>8)&1)*16,b=((z>>9)&1)*16;
        for(int j=0;j<4;j++){
            int u=(z>>(2*j))&1,v=(z>>(2*j+1))&1;
            a|=(u^v)<<j;b|=u<<j;
        }
        types[a][b]=raw; // 0 hard blue, 1 hard red, 2 soft blue
    }
    assert(types[0][0]==1);
    int slope[32],at0[32],issoft[32]={};
    for(int a=0;a<32;a++){
        int found=0;
        for(int u=0;u<32;u++){
            int phase=(types[a][0]!=1);bool fits=true;
            for(int b=0;b<32;b++)if((phase^__builtin_parity(u&b))!=(types[a][b]!=1))fits=false;
            if(fits){slope[a]=u;at0[a]=phase;found++;}
        }
        assert(found==1);
        bool soft=false,hard=false;
        for(int b=0;b<32;b++){soft|=types[a][b]==2;hard|=types[a][b]==0;}
        assert(!soft||!hard);issoft[a]=soft;
    }
    int a[7]={};I red[22][22]={},blue[22]={};long long check=0;
    int fac[]={1,1,2,6,24,120,720};
    auto add=[&](){
        int coeff=720;
        for(int i=1;i<7;){int j=i+1;while(j<7&&a[i]==a[j])j++;coeff/=fac[j-i];i=j;}
        check+=coeff;
        // Build the 30 constraints on the 21 edge-selection bits in the character expansion.
        U eq[30]={},phase=0,soft=0;int e=0;
        for(int i=0;i<7;i++)for(int j=i+1;j<7;j++,e++){
            int d=a[i]^a[j];U bit=1U<<e;
            if(issoft[d])soft|=bit;
            if(at0[d])phase|=bit;
            for(int l=0;l<5;l++)if(slope[d]>>l&1){
                if(i)eq[5*(i-1)+l]^=bit;
                eq[5*(j-1)+l]^=bit;
            }
        }
        int rank=0;int lead[21];fill(lead,lead+21,-1);
        for(int j=0;j<21;j++){
            int r=rank;while(r<30 && !(eq[r]>>j&1))r++;
            if(r==30)continue;
            swap(eq[r],eq[rank]);lead[j]=rank;
            for(int i=0;i<30;i++)if(i!=rank && (eq[i]>>j&1))eq[i]^=eq[rank];
            rank++;
        }
        U basis[21];int dim=0,m=__builtin_popcount(soft);
        for(int j=0;j<21;j++)if(lead[j]<0){
            U v=1U<<j;
            for(int k=0;k<21;k++)if(lead[k]>=0 && (eq[lead[k]]>>j&1))v|=1U<<k;
            basis[dim++]=v;
        }
        int hist[22]={},bval=0;U mask=0;
        for(int s=0;s<(1<<dim);s++){
            if(s)mask^=basis[__builtin_ctz(s)];
            int sign=__builtin_parity(mask&phase)?-1:1;
            hist[__builtin_popcount(mask&soft)]+=sign;
            bval+=(__builtin_parity(mask)?-sign:sign);
        }
        // 32^6 possible independent b labels times the 2^-21 Fourier normalization.
        for(int t=0;t<=m;t++)red[m][t]+=I(512)*coeff*hist[t];
        blue[m]+=I(512)*coeff*bval;
    };
    auto enumerate=[&](auto&& self,int i,int lo)->void{
        if(i==7){add();return;}
        for(int v=lo;v<32;v++){a[i]=v;self(self,i+1,v);}
    };
    enumerate(enumerate,1,0);assert(check==(1LL<<30));
    for(int m=0;m<=21;m++){
        cout<<"B "<<m<<" ";integer(blue[m]);cout<<"\n";
        for(int t=0;t<=m;t++)if(red[m][t]){cout<<"R "<<m<<" "<<t<<" ";integer(red[m][t]);cout<<"\n";}
    }
}
