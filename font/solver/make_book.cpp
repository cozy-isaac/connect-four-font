#include "eng.h"
#include <ctime>
#include <map>
Solver S((size_t)201326557); Eng*E; FILE*f; int L; double t0;
int val(const P&q,int c,u64 lim){S.nodes=0;S.limit=lim;S.out=false;int v=S.after(q,c);return S.out?9:v;}
std::map<std::string,int> fixed;
int choose(const P&q,const std::string&k){ auto it=fixed.find(k); if(it!=fixed.end())return it->second;
  std::vector<std::pair<int,int>>o; static const int od[7]={3,2,4,1,5,0,6}; for(int i=0;i<7;i++)if(q.can(od[i]))o.push_back({-E->score(q,od[i])*10+i,od[i]}); std::sort(o.begin(),o.end());
  int bc=o[0].second,bv=-5; u64 lim=q.n<=3?400000000ull:q.n<=5?120000000ull:40000000ull; for(auto&x:o){int v=val(q,x.second,lim); if(v==1)return x.second; int r=v==9?1:v==0?2:v==-1?0:0; if(r>bv)bv=r,bc=x.second;} return bc;}
void rec(P q,std::string k,int d,int part){ for(int c=0;c<7;c++){ if(!q.can(c)||q.winc(c))continue; if(d==1&&(c>3||(c==3)!=(part==1)))continue; if(d==2&&k=="4"&&c>3)continue; P r=q;r.col(c);std::string s=k+char('1'+c); int a=choose(r,s); fprintf(f,"%s %d\n",s.c_str(),a);fflush(f); if(r.winc(a))continue; if(d<L){P z=r;z.col(a);rec(z,s,d+1,part);} } if(d<=2){fprintf(stderr,"done %s %.0fs\n",k.c_str(),(clock()-t0)/CLOCKS_PER_SEC);} }
int main(int ac,char**av){t0=clock();E=new Eng("../table.txt");int part=atoi(av[1]);L=atoi(av[2]);f=fopen(av[3],"w");fixed["1"]=3;fixed["2"]=2;fixed["4"]=3;if(ac>4)fixed["3"]=atoi(av[4]);
 // breadth by iterative deepening of the book so a usable prefix always exists
 P q;rec(q,"",1,part);}
