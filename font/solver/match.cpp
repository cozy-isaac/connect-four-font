#include "eng.h"
#include <random>
#include <map>
#include <string>
std::mt19937 R(7);
static const int O[7]={3,2,4,1,5,0,6};
int ab(const P&q,int d,int a,int b){ if(q.n==42)return 0; if(wins(q.p,q.m)&q.poss())return 1000+d; if(d==0)return __builtin_popcountll(wins(q.p,q.m))-__builtin_popcountll(wins(q.p^q.m,q.m)); int v=-9999;for(int c:O)if(q.can(c)){P r=q;r.col(c);int x=-ab(r,d-1,-b,-a);if(x>v)v=x;if(v>=b)break;a=std::max(a,v);}return v;}
int abm(const P&q,int d){int bv=-99999,bc=0;for(int c:O)if(q.can(c)){int v; if(q.winc(c))v=5000;else{P r=q;r.col(c);v=-ab(r,d-1,-99999,99999);} v=v*4+R()%3;if(v>bv)bv=v,bc=c;}return bc;}
int main(int ac,char**av){Eng E(av[1]);int G=atoi(av[2]);std::map<std::string,int>B;{FILE*f=fopen("book.txt","r");char k[32];int r;while(f&&fscanf(f,"%31s %d",k,&r)==2)B[k]=r;if(getenv("NOBOOK"))B.clear();}bool solve=ac>3;Solver S(solve?33554393:101);
 for(int d:{0,1,2,4,6,8,10}){int w=0,l=0,dr=0;long good=0,tot=0;for(int g=0;g<G;g++){P q;std::string h;while(true){int c;if(q.n%2==0){if(d==0||q.n<4&&R()%2){do c=R()%7;while(!q.can(c));if(q.winc(c));}else c=abm(q,d);}else{auto it=B.find(h);c=it!=B.end()?it->second:E.best(q);if(solve&&q.n>=13&&d>=2){int bv=-2,cv=0;for(int x=0;x<7;x++)if(q.can(x)){int v=S.after(q,x);bv=std::max(bv,v);if(x==c)cv=v;}if(bv>-1){tot++;good+=cv==bv;}}}
   if(q.n%2==0)h+=char('1'+c);bool win=q.winc(c);q.col(c);if(win){(q.n%2?l:w)++;break;}if(q.n==42){dr++;break;}}}
  printf("vs depth %d: font wins %d draws %d losses %d",d,w,dr,l);if(tot)printf("  value-keeping moves %.1f%% of %ld",100.*good/tot,tot);puts("");fflush(stdout);}
}
