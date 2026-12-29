#include "c4.h"
#include <ctime>
// values of every font reply along the font's own best lines. usage: book userdepth
Solver S((size_t)268435399);
FILE*f; double t0;
int solveq(P q){return S.solve(q);}
int D; 
void user(P q,std::string s,int d); 
void font(P q,std::string s,int d){ // font to move
  int v[7],best=-2; std::string line;
  for(int c=0;c<7;c++)v[c]=-9;
  static const int o[7]={3,2,4,1,5,0,6};
  for(int c:o)if(q.can(c)){v[c]=S.after(q,c);best=std::max(best,v[c]);}
  fprintf(f,"%s",s.c_str());for(int c=0;c<7;c++)fprintf(f," %d",v[c]);fprintf(f,"\n");fflush(f);
  if(d==1)fprintf(stderr,"%s best %d nodes %.0fM %.0fs\n",s.c_str(),best,S.nodes/1e6,(clock()-t0)/CLOCKS_PER_SEC);
}
int main(int ac,char**av){t0=clock();f=fopen("book_raw.txt","a");
 // first: level-one nodes only, by symmetry columns 0..3
 for(int c=0;c<4;c++){P q;q.col(c);font(q,std::string(1,'1'+c),1);} 
}
