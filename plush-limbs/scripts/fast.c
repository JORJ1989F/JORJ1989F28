#include <math.h>
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))
void tris(const float*p,const float*c,const int*f,int n,float*img,float*zb,int w,int h){
 for(int i=0;i<n;i++){const float*a=p+3*f[3*i],*b=p+3*f[3*i+1],*d=p+3*f[3*i+2];const float*ca=c+3*f[3*i],*cb=c+3*f[3*i+1],*cd=c+3*f[3*i+2];
  float ar=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]);if(ar>=0)continue;
  int x0=MAX(0,(int)floorf(MIN(a[0],MIN(b[0],d[0])))),x1=MIN(w-1,(int)ceilf(MAX(a[0],MAX(b[0],d[0])))),y0=MAX(0,(int)floorf(MIN(a[1],MIN(b[1],d[1])))),y1=MIN(h-1,(int)ceilf(MAX(a[1],MAX(b[1],d[1]))));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float X=x+.5f,Y=y+.5f;float u=((b[0]-X)*(d[1]-Y)-(b[1]-Y)*(d[0]-X))/ar,v=((d[0]-X)*(a[1]-Y)-(d[1]-Y)*(a[0]-X))/ar,t=1-u-v;if(u<0||v<0||t<0)continue;
   float z=u*a[2]+v*b[2]+t*d[2];int k=y*w+x;if(z>=zb[k])continue;zb[k]=z;for(int j=0;j<3;j++)img[3*k+j]=u*ca[j]+v*cb[j]+t*cd[j];}}}
void hairs(const float*p,const float*c,const float*pw,int n,int K,float*img,float*zb,int w,int h,float lo,float hi){
 for(int i=0;i<n;i++){const float*q=p+3*K*i;for(int s=0;s<K-1;s++){const float*a=q+3*s,*b=a+3;float dx=b[0]-a[0],dy=b[1]-a[1];int m=(int)(MAX(fabsf(dx),fabsf(dy)))+1;if(m>400)m=400;
   for(int j=0;j<m;j++){float t=(float)j/m,g=(s+t)/(K-1),sh=lo+(hi-lo)*g,W=pw[i]*(1-.6f*g*g);float x=a[0]+dx*t,y=a[1]+dy*t,z=a[2]+(b[2]-a[2])*t;int r=(int)(W*.5f);
    int st=fabsf(dx)>fabsf(dy);for(int o=-r;o<=r;o++){int X=(int)x+(st?0:o),Y=(int)y+(st?o:0);if(X<0||Y<0||X>=w||Y>=h)continue;int k=Y*w+X;if(z>=zb[k])continue;zb[k]=z;for(int l=0;l<3;l++)img[3*k+l]=c[3*i+l]*sh;}}}}}
