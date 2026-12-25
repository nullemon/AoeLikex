/* The pen of ink.py: nearest surface, streamlines at even distance, strokes with pressure. Compiled by ink.py when it is needed. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

/* triangles in screen space (x, y in points, third = depth): the nearest triangle of every point and the place in it */
void nearest(const float*P,const int32_t*T,int nt,int W,int H,float*Z,int32_t*I,float*B){
 for(int t=0;t<nt;t++){const float*a=P+3*T[3*t],*b=P+3*T[3*t+1],*c=P+3*T[3*t+2]; if(a[2]<.05f||b[2]<.05f||c[2]<.05f)continue;
  float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
  if(x1<0||y1<0||x0>W-1||y0>H-1)continue; float d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]); if(fabsf(d)<1e-9f)continue;
  int i0=(int)fmaxf(0,ceilf(x0)),i1=(int)fminf(W-1,floorf(x1)),j0=(int)fmaxf(0,ceilf(y0)),j1=(int)fminf(H-1,floorf(y1));
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){float u=((i-a[0])*(c[1]-a[1])-(c[0]-a[0])*(j-a[1]))/d,v=((b[0]-a[0])*(j-a[1])-(i-a[0])*(b[1]-a[1]))/d; if(u<0||v<0||u+v>1)continue;
   float q=(1-u-v)/a[2]+u/b[2]+v/c[2],z=1/q; int k=j*W+i; if(z<Z[k]){Z[k]=z;I[k]=t;B[2*k]=u/b[2]*z;B[2*k+1]=v/c[2]*z;}}}}

/* streamlines: dx, dy direction (sign does not matter), dark > 0 where a line may run, id: lines end where it changes, sep: distance of the lines. Returns the number of lines; X: points, L: length of each. */
#define CELL 4
#define SLOT 10
typedef struct{float x,y;int32_t l;}Pt;
static int nearby(const Pt*G,const uint8_t*C,int gw,int gh,float x,float y,float r){int c0=(int)((x-r)/CELL),c1=(int)((x+r)/CELL),d0=(int)((y-r)/CELL),d1=(int)((y+r)/CELL); if(c0<0)c0=0; if(d0<0)d0=0; if(c1>=gw)c1=gw-1; if(d1>=gh)d1=gh-1;
 for(int d=d0;d<=d1;d++)for(int c=c0;c<=c1;c++){int k=d*gw+c;for(int i=0;i<C[k];i++){const Pt*p=G+k*SLOT+i; float a=p->x-x,b=p->y-y; if(a*a+b*b<r*r)return 1;}} return 0;}
int streams(const float*dx,const float*dy,const float*dark,const int32_t*id,const float*sep,int W,int H,const int32_t*seeds,int ns,float minlen,float maxlen,float*X,int maxp,int32_t*L,int maxl){
 int gw=W/CELL+1,gh=H/CELL+1; Pt*G=malloc(sizeof(Pt)*(size_t)gw*gh*SLOT); uint8_t*C=calloc((size_t)gw*gh,1); float*buf=malloc(sizeof(float)*2*20000); int np=0,nl=0; const float st=1.5f; int half=9999;
 for(int s=0;s<ns&&nl<maxl;s++){int k0=seeds[s]; if(dark[k0]<=0)continue; float x0=k0%W,y0=k0/W; if(nearby(G,C,gw,gh,x0,y0,sep[k0]))continue; int a=half,b=half; buf[2*half]=x0;buf[2*half+1]=y0; float len=0;
  for(int way=0;way<2;way++){float x=x0,y=y0,ux=dx[k0]*(way?-1:1),uy=dy[k0]*(way?-1:1); int n=0;
   while(len<maxlen*(way?1.f:.5f)&&n<4900){int i=(int)(x+.5f),j=(int)(y+.5f); if(i<1||j<1||i>=W-1||j>=H-1)break; int k=j*W+i; float vx=dx[k],vy=dy[k]; if(vx*ux+vy*uy<0){vx=-vx;vy=-vy;} if(n&&vx*ux+vy*uy<.35f)break; ux=.6f*ux+.4f*vx;uy=.6f*uy+.4f*vy; float m=sqrtf(ux*ux+uy*uy)+1e-9f;ux/=m;uy/=m; float X1=x+ux*st,Y1=y+uy*st; i=(int)(X1+.5f);j=(int)(Y1+.5f); if(i<1||j<1||i>=W-1||j>=H-1)break; int q=j*W+i; if(id[q]!=id[k0]||dark[q]<=0)break; if(nearby(G,C,gw,gh,X1,Y1,.62f*sep[q]))break;
    x=X1;y=Y1;n++;len+=st; if(way){a--;buf[2*a]=x;buf[2*a+1]=y;}else{b++;buf[2*b]=x;buf[2*b+1]=y;}}}
  if(len<minlen)continue; int m=b-a+1; if(np+m>maxp)break; memcpy(X+2*np,buf+2*a,sizeof(float)*2*m);
  for(int i=0;i<m;i++){float x=X[2*(np+i)],y=X[2*(np+i)+1]; int c=((int)y/CELL)*gw+(int)x/CELL; if(C[c]<SLOT){Pt*p=G+c*SLOT+C[c]++;p->x=x;p->y=y;p->l=nl;}} np+=m;L[nl++]=m;}
 free(G);free(C);free(buf);return nl;}

/* strokes: points x, y, half width; ink lies where the pen has been, its edge soft over one point */
void pen(const float*X,const int32_t*L,int nl,float*A,int W,int H,float ink){const float*p=X; for(int l=0;l<nl;l++){for(int i=0;i+1<L[l];i++){const float*a=p+3*i,*b=a+3; float r=fmaxf(a[2],b[2])+1; int i0=(int)fmaxf(0,floorf(fminf(a[0],b[0])-r)),i1=(int)fminf(W-1,ceilf(fmaxf(a[0],b[0])+r)),j0=(int)fmaxf(0,floorf(fminf(a[1],b[1])-r)),j1=(int)fminf(H-1,ceilf(fmaxf(a[1],b[1])+r)); float dx=b[0]-a[0],dy=b[1]-a[1],q=dx*dx+dy*dy+1e-9f;
   for(int y=j0;y<=j1;y++)for(int x=i0;x<=i1;x++){float t=((x-a[0])*dx+(y-a[1])*dy)/q; t=t<0?0:t>1?1:t; float ex=x-a[0]-t*dx,ey=y-a[1]-t*dy,d=sqrtf(ex*ex+ey*ey),w=a[2]+(b[2]-a[2])*t,c=w-d+.5f; if(w<.5f)c=fminf(c,1)*w*2; c=c<0?0:c>1?1:c; c*=ink; float*o=A+y*W+x; if(c>*o)*o=c;}} p+=3*L[l];}}

/* lines one point wide out of a mask (Zhang and Suen), then chains of points. Returns the number of chains. */
void thin(uint8_t*M,int W,int H){int go=1; uint8_t*D=calloc((size_t)W*H,1); while(go){go=0; for(int s=0;s<2;s++){for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){uint8_t*p=M+y*W+x; if(!*p)continue; int n[8]={p[-W],p[-W+1],p[1],p[W+1],p[W],p[W-1],p[-1],p[-W-1]},b=0,a=0; for(int i=0;i<8;i++){b+=n[i];a+=(!n[i]&&n[(i+1)&7]);} if(b<2||b>6||a!=1)continue; if(s==0?(n[0]&&n[2]&&n[4])||(n[2]&&n[4]&&n[6]):(n[0]&&n[2]&&n[6])||(n[0]&&n[4]&&n[6]))continue; D[y*W+x]=1;}
  for(size_t i=0;i<(size_t)W*H;i++)if(D[i]){M[i]=0;D[i]=0;go=1;}}} free(D);}
int chains(uint8_t*M,int W,int H,int32_t*X,int maxp,int32_t*L,int maxl){static const int ox[8]={1,0,-1,0,1,-1,-1,1},oy[8]={0,1,0,-1,1,1,-1,-1}; int np=0,nl=0;
 for(int pass=0;pass<2;pass++)for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int k=y*W+x; if(!M[k])continue; if(!pass){int b=0;for(int i=0;i<8;i++)b+=M[k+oy[i]*W+ox[i]]; if(b!=1)continue;}
  if(nl>=maxl||np+4>=maxp)return nl; int s=np,cx=x,cy=y; float ux=0,uy=0; M[k]=0; X[2*np]=x;X[2*np+1]=y;np++;
  while(np<maxp){int best=-1;float q=-9; for(int i=0;i<8;i++){int a=cx+ox[i],b=cy+oy[i]; if(a<1||b<1||a>=W-1||b>=H-1||!M[b*W+a])continue; float r=(ox[i]*ux+oy[i]*uy)/(i<4?1.f:1.4142f); if(r>q){q=r;best=i;}} if(best<0||(np-s>6&&q<-.1f))break; cx+=ox[best];cy+=oy[best];M[cy*W+cx]=0; ux=.75f*ux+.25f*ox[best];uy=.75f*uy+.25f*oy[best]; X[2*np]=cx;X[2*np+1]=cy;np++;}
  L[nl++]=np-s;} return nl;}
