#include "eng.h"
#include <iostream>
#include <map>
// lines of user digits -> board + status, with optional book (file: key reply)
int main(int ac,char**av){Eng E(av[1]);std::map<std::string,int>B;if(ac>2){FILE*f=fopen(av[2],"r");char k[32];int r;while(f&&fscanf(f,"%31s %d",k,&r)==2)B[k]=r;}std::string s;
 while(std::getline(std::cin,s)){P q;std::string st="your turn";std::string used;bool over=false;for(char ch:s){int c=ch-'1';if(!q.can(c)){st="column full";break;}bool w=q.winc(c);q.col(c);used+=ch;if(w){st="you win!";break;}auto it=B.find(used);int r=it!=B.end()?it->second:E.best(q);w=q.winc(r);q.col(r);if(w){st="the font wins";break;}if(q.n==42){st="a draw";break;}}
  u64 user=q.n%2?q.p^q.m:q.p; for(int p=0;p<42;p++){u64 b=1ull<<(5-p/7+(p%7)*7);putchar(user&b?'U':q.m&b?'F':'.');}printf("|%s\n",st.c_str());}}
