#include "c4.h"
#include <random>
#include <unordered_set>
#include <ctime>
int main(int ac,char**av){ int seed=atoi(av[1]),N=atoi(av[2]);std::mt19937 R(seed);Solver S(33554393);std::unordered_set<u64>seen; FILE*f=fopen(av[3],"w");
 int got=0;double t0=clock(); while(got<N){ P q;int target=6+2*(R()%14)+0; if(target<10&&R()%4)continue; bool ok=true; while(q.n<target){ // semi sensible play
     int c;u64 w=wins(q.p,q.m)&q.poss(); if(w){ok=false;break;} u64 b=wins(q.p^q.m,q.m)&q.poss();
     if(b){for(c=0;c<7;c++)if(b&colm(c))break;} else { do{ int a=R()%7,d=R()%7; c=(R()%2)?a:(abs(a-3)<abs(d-3)?a:d);}while(!q.can(c)); P r=q;r.col(c); if((wins(r.p,r.m)&r.poss())&&R()%8){ // avoid handing over a win
         int tr=0;for(;tr<14;tr++){c=R()%7;if(!q.can(c))continue;P z=q;z.col(c);if(!(wins(z.p,z.m)&z.poss()))break;} if(!q.can(c)){ok=false;break;} } }
     q.col(c);} if(!ok||q.n%2)continue; 
   // here q.n is even: first player (user) to move. Font replies from odd counts; leaves have odd... 
   // leaf for the font = font to move = odd stone count
   int c;do c=R()%7;while(!q.can(c)); if(q.winc(c))continue; q.col(c);
   if(wins(q.p,q.m)&q.poss())continue; if(!seen.insert(q.key()).second)continue;
   S.nodes=0;S.limit=6000000;S.out=false;int v=S.solve(q);if(S.out)continue;
   fprintf(f,"%llu %llu %d %d\n",(unsigned long long)q.p,(unsigned long long)(q.p^q.m),q.n,v);got++; if(got%20000==0){fprintf(stderr,"%d %.0fs\n",got,(clock()-t0)/CLOCKS_PER_SEC);fflush(f);} }
}
