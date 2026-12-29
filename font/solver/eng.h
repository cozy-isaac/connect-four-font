#include "c4.h"
struct Eng{int K,S,st;int T[11][42];
 Eng(const char*fn){FILE*f=fopen(fn,"r");if(fscanf(f,"%d %d %d",&K,&S,&st)!=3)exit(1);for(int k=0;k<K;k++)for(int p=0;p<42;p++)if(fscanf(f,"%d",&T[k][p])!=1)exit(1);fclose(f);}
 static u64 pot(u64 p,u64 e){u64 r=0;for(int d:{1,7,6,8})for(int i=0;i<4;i++)for(int k=0;k<4;k++)if(k!=i){u64 q=e;for(int j=0;j<4;j++)if(j!=i){int x=(j-i)*d;u64 s=j==k?e:p;q&=x>0?s>>x:s<<-x;}r|=q;}return r;}
 int leaf(u64 me,u64 op)const{ // me to move; returns level
  u64 m=me|op,e=BRD^m,po=(m+BOT)&BRD,ta=wins(me,m),tb=wins(op,m); if(ta&po)return 3+S; u64 y=tb&po; if((y&(y-1))||(y<<1&tb))return 2;
  u64 pa=pot(me,e),pb=pot(op,e);int run=st; for(int p=41;p>=0;p--){u64 b=1ull<<(5-p/7+(p%7)*7);int k=me&b?9:op&b?10:((ta&b)?2:(pa&b)?1:0)+3*((tb&b)?2:(pb&b)?1:0);if(K==6)k=me&b?4:op&b?5:((ta&b)?1:0)+((tb&b)?2:0);run+=T[k][p];run=std::max(0,std::min(S-1,run));}return 3+run;}
 int score(const P&q,int a)const{ if(!q.can(a))return 0; if(q.winc(a))return 4+S; P r=q;r.col(a);int v=5+S;for(int b=0;b<7;b++)if(r.can(b)){int x;if(r.winc(b))x=1;else{P z=r;z.col(b);x=leaf(z.p,z.p^z.m);}v=std::min(v,x);}return v;}
 int best(const P&q)const{static const int o[7]={3,2,4,1,5,0,6};int bv=-1,bc=0;for(int c:o){int v=score(q,c);if(v>bv)bv=v,bc=c;}return bc;}
};
