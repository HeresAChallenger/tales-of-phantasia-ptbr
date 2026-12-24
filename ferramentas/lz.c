// descompressor/compressor dos blocos Tales (PSX)
#include <string.h>
#include <stdlib.h>
#define R 4096
static void pre(unsigned char*r){memset(r,0,R);int p=0;for(int i=0;i<256;i++)for(int k=0;k<8;k++)r[p++]=k&1?0:i;for(int i=0;i<256;i++)for(int k=0;k<7;k++)r[p++]=k&1?255:i;}
int unpack(const unsigned char*s,int n,int run,unsigned char*o,int cap){unsigned char r[R];pre(r);int p=R-(run?17:18),i=0,w=0,fl=0,b=0;
#define E(c) do{if(w>=cap)return w;unsigned char zz=(c);r[p]=zz;p=(p+1)&4095;o[w++]=zz;}while(0)
while(i<n){if(!b){fl=s[i++];b=8;}int t=fl&1;fl>>=1;b--;if(t){if(i>=n)break;E(s[i]);i++;continue;}if(i+1>=n)break;int a=s[i],c=s[i+1];i+=2;int l=c&15,h=c>>4;
if(run&&l==15){int k,v;if(h){k=h+3;v=a;}else{k=a+19;v=s[i++];}while(k--)E(v);continue;}int q=a|h<<8;for(int k=0;k<l+3;k++)E(r[(q+k)&4095]);}return w;}
// compressor com escolha ótima (tipo 3)
int packb(const unsigned char*s,int n,unsigned char*o){
 unsigned char*h=malloc(n+R);unsigned char r[R];pre(r);int st=R-17;for(int k=1;k<=R;k++)h[R-k]=r[(st-k)&4095];memcpy(h+R,s,n);unsigned char*b=h+R;
 int*ml=calloc(n+1,4),*mp=calloc(n+1,4);int*hd=malloc(65536*4*4),*pv=malloc((n+R)*4);
 #define HH(p) (((p)[0]|(p)[1]<<8|(p)[2]<<16)*2654435761u>>14)
 for(int i=0;i<262144;i++)hd[i]=-1;
 for(int i=0;i<n+R-2;i++){int x=HH(h+i);if(i>=R){int p=i-R,mx=n-p<17?n-p:17,q=hd[x];while(q>=0&&i-q<=4095){int l=0;while(l<mx&&h[q+l]==h[i+l])l++;if(l>ml[p]){ml[p]=l;mp[p]=q-R;if(l==mx)break;}q=pv[q];}}pv[i]=hd[x];hd[x]=i;}
 unsigned*c=malloc((n+1)*4);unsigned short*t=calloc(n+1,2);c[n]=0;int run=0;// t: 0 lit, 1..: comprimento; bit15=run
 for(int i=n-1;i>=0;i--){run=(i<n-1&&s[i]==s[i+1])?run+1:1;c[i]=c[i+1]+9;t[i]=0;for(int l=3;l<=ml[i];l++)if(c[i+l]+17<c[i]){c[i]=c[i+l]+17;t[i]=l;}
  int m=run<274?run:274;for(int l=4;l<=m;l++){unsigned k=c[i+l]+(l<=18?17:25);if(k<c[i]){c[i]=k;t[i]=l|0x8000;}}}
 int w=0,fp=0,bit=8;for(int i=0;i<n;){if(bit==8){fp=w++;o[fp]=0;bit=0;}int l=t[i]&0x7fff;if(!l){o[fp]|=1<<bit;o[w++]=s[i++];}
  else if(t[i]&0x8000){if(l<=18){o[w++]=s[i];o[w++]=(l-3)<<4|15;}else{o[w++]=l-19;o[w++]=15;o[w++]=s[i];}i+=l;}
  else{int a=(st+mp[i])&4095;o[w++]=a&255;o[w++]=(a>>8)<<4|(l-3);i+=l;}bit++;}
 free(h);free(ml);free(mp);free(hd);free(pv);free(c);free(t);return w;}
