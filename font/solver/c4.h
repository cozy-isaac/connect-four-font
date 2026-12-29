#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
typedef uint64_t u64; 
const int W=7,HH=6,H1=7;
constexpr u64 bot(){u64 r=0;for(int c=0;c<W;c++)r|=1ull<<(c*H1);return r;}
const u64 BOT=bot(), BRD=BOT*((1ull<<HH)-1);
inline u64 colm(int c){return ((1ull<<HH)-1)<<(c*H1);}
inline u64 topm(int c){return 1ull<<(HH-1+c*H1);}
inline u64 botm(int c){return 1ull<<(c*H1);}
inline u64 wins(u64 p,u64 m){ // empty cells that complete four
  u64 r=(p<<1)&(p<<2)&(p<<3);
  for(int d:{H1,H1-1,H1+1}){ u64 q=(p<<d)&(p<<2*d); r|=q&(p<<3*d); r|=q&(p>>d); q=(p>>d)&(p>>2*d); r|=q&(p<<d); r|=q&(p>>3*d);} 
  return r&(BRD^m);}
struct P{u64 p=0,m=0;int n=0; // p: side to move
  u64 poss()const{return (m+BOT)&BRD;}
  bool can(int c)const{return !(m&topm(c));}
  void play(u64 mv){p^=m;m|=mv;n++;}
  void col(int c){play((m+botm(c))&colm(c));}
  bool winc(int c)const{return wins(p,m)&poss()&colm(c);}
  u64 key()const{return p+m;} };
struct TT{std::vector<uint32_t>k;std::vector<int8_t>v;size_t n;TT(size_t s):k(s),v(s),n(s){} };
struct Solver{TT t;u64 nodes=0,limit=~0ull;bool out=false;Solver(size_t s=(size_t)67108859):t(s){}
  static u64 mir(u64 x){u64 r=0;for(int c=0;c<W;c++)r|=((x>>(c*H1))&127)<<((W-1-c)*H1);return r;}
  // value in [a,b], weak: -1,0,1
  int neg(const P&q,int a,int b){ if(++nodes>limit){out=true;return 0;}
    u64 opp=wins(q.p^q.m,q.m),po=q.poss(),f=po&opp; if(f){if(f&(f-1))return -1;po=f;} po&=~(opp>>1); if(!po)return -1;
    if(q.n>=W*HH-2)return 0;
    u64 k=q.key(); if(q.n<14)k=std::min(k,P{mir(q.p),mir(q.m),q.n}.key()); size_t i=k%t.n; uint32_t kk=(uint32_t)(k/t.n^k*2654435761u);
    if(t.k[i]==kk&&t.v[i]){int e=t.v[i];int lo=e&3,hi=(e>>2)&3;lo-=1;hi-=1; if(lo>=b)return lo; if(hi<=a)return hi; a=std::max(a,lo);b=std::min(b,hi);if(a>=b)return a;}
    int a0=a; struct M{u64 m;int s;}ms[7];int c=0; static const int o[7]={3,2,4,1,5,0,6};
    for(int j:o){u64 m=po&colm(j);if(m){int s=__builtin_popcountll(wins(q.p|m,q.m|m));int x=c++;while(x&&ms[x-1].s<s){ms[x]=ms[x-1];x--;}ms[x]={m,s};}}
    int best=-1; for(int x=0;x<c;x++){P r=q;r.play(ms[x].m);int v=-neg(r,-b,-a);if(out)return 0;if(v>best)best=v;if(v>=b)break;a=std::max(a,v);} 
    int lo=best>a0?best:-1,hi=best<b?best:1; t.k[i]=kk;t.v[i]=(lo+1)|((hi+1)<<2)|16; return best;}
  int solve(const P&q){ if(q.n==42)return 0; if(wins(q.p,q.m)&q.poss())return 1; int v=neg(q,-1,1);return v;}
  // value for the mover of playing column c
  int after(const P&q,int c){ if(q.winc(c))return 1; P r=q;r.col(c);return -solve(r);} };
