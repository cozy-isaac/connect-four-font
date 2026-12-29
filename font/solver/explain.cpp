// Prints one real decision: the score of all 49 boards. Feed it user moves on stdin, e.g. 44355. Used by tools/draw_boards.py
#include "eng.h"
#include <map>
#include <iostream>
int main(){Eng E("../table.txt");std::map<std::string,int>B;{FILE*f=fopen("book.txt","r");char k[32];int r;while(fscanf(f,"%31s %d",k,&r)==2)B[k]=r;}
 std::string s;while(std::cin>>s){P q;std::string h;bool ok=true;for(size_t i=0;i<s.size()&&ok;i++){int c=s[i]-'1';if(!q.can(c)||q.winc(c)){ok=false;break;}q.col(c);h+=s[i];if(i+1<s.size()){int r=B.count(h)?B[h]:E.best(q);if(q.winc(r)){ok=false;break;}q.col(r);}}
 if(!ok)continue;int best=E.best(q);printf("%s best %d scores",s.c_str(),best+1);
 for(int a=0;a<7;a++)printf(" %d",E.score(q,a));printf(" |");
 for(int a=0;a<7;a++){P r=q;if(!q.can(a)){for(int b=0;b<7;b++)printf(" x");continue;}bool wa=q.winc(a);r.col(a);for(int b=0;b<7;b++){if(!r.can(b)){printf(" x");continue;}if(wa){printf(" W");continue;}if(r.winc(b)){printf(" L");continue;}P z=r;z.col(b);int v=E.leaf(z.p,z.p^z.m);printf(" %d",v);}}
 printf(" | ");u64 u=q.p^q.m;for(int p=0;p<42;p++){u64 b=1ull<<(5-p/7+(p%7)*7);putchar(u&b?'U':q.m&b?'F':'.');}puts("");}}
