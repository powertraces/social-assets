// 3D clay-style characters, raymarched SDFs in WebGL2. Original designs.
// kind 0 = shopper (yellow sweater, ponytail, bag), kind 1 = developer (coral hoodie, laptop)
const VS=`#version 300 es
in vec2 p;out vec2 uv;void main(){uv=p*.5+.5;gl_Position=vec4(p,0,1);}`;
const FS=`#version 300 es
precision highp float;in vec2 uv;out vec4 o;
uniform vec2 res;uniform float kind,yaw,phase,amp,bob,mood,tap,breathe,type_,headTilt,aspect;
#define PI 3.14159
float sdS(vec3 p,float r){return length(p)-r;}
float sdC(vec3 p,vec3 a,vec3 b,float r){vec3 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);return length(pa-ba*h)-r;}
float sdB(vec3 p,vec3 b,float r){vec3 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float sdE(vec3 p,vec3 r){float k0=length(p/r);float k1=length(p/(r*r));return k0*(k0-1.)/k1;}
float smin(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
vec2 U(vec2 a,vec2 b){return a.x<b.x?a:b;}
// leg: returns knee and ankle given hip, swing a, knee bend k (sagittal plane, +z forward)
void leg(vec3 hip,float a,float k,out vec3 kn,out vec3 an){kn=hip+.40*vec3(0,-cos(a),sin(a));an=kn+.40*vec3(0,-cos(a-k),sin(a-k));}
vec2 map(vec3 p){
 p.xz=rot(yaw)*p.xz;
 float by=bob+breathe*.01;
 vec2 r=vec2(1e9,0.);
 // legs
 for(int i=0;i<2;i++){float s=i==0?1.:-1.;float ph=phase+(i==0?0.:PI);
  float a=amp*.55*sin(ph);float k=amp*1.1*max(0.,sin(ph+1.3))+.06;
  vec3 hip=vec3(s*.12,.86+by,0.);vec3 kn,an;leg(hip,a,k,kn,an);
  float lg=smin(sdC(p,hip,kn,.095),sdC(p,kn,an,.085),.04);
  r=U(r,vec2(lg,3.));
  vec3 fp=an+vec3(0,-.02,.07);float lift=0.;
  float sh=sdE(p-fp,vec3(.1,.07,.16));r=U(r,vec2(sh,4.));}
 // torso
 vec3 tq=p-vec3(0,1.10+by,0);tq.yz=rot(-headTilt*.3)*tq.yz;
 float tor=sdB(tq,vec3(.17,.2,.11),.12);
 r=U(r,vec2(tor,2.));
 // arms
 for(int i=0;i<2;i++){float s=i==0?1.:-1.;
  vec3 sh=vec3(s*.31,1.30+by,0.);
  float sw=amp*.5*sin(phase+(i==0?PI:0.));float el=.2+amp*.2;float out_=.16;
  if(kind>.5){sw=.6;el=1.0+.08*sin(float(i)*2.3+type_*22.);out_=-.05;}
  if(kind<.5&&i==1&&tap>0.){float w=clamp(tap*4.,0.,1.);sw=mix(sw,1.25,w);el=mix(el,.25+.35*max(0.,sin(tap*22.)),w);}
  vec3 el3=sh+.30*vec3(s*sin(out_),-cos(sw)*cos(out_),sin(sw));
  vec3 hd=el3+.27*vec3(s*sin(out_)*.4,-cos(sw+el),sin(sw+el));
  float arm=smin(sdC(p,sh,el3,.075),sdC(p,el3,hd,.07),.03);
  r=U(r,vec2(arm,2.));
  r=U(r,vec2(sdS(p-hd,.085),1.));
  if(kind<.5&&i==0){ // shopping bag in left hand
   vec3 bq=p-(hd+vec3(.0,-.2,0.));r=U(r,vec2(sdB(bq,vec3(.13,.14,.07),.02),6.));
   r=U(r,vec2(max(abs(length((p-hd-vec3(0,-.04,0)).xy)-.07)-.012,abs(p.z-hd.z)-.012),6.));}
 }
 // neck+head
 vec3 hc=vec3(0,1.66+by,0.02);vec3 q=p-hc;q.yz=rot(headTilt)*q.yz;
 r=U(r,vec2(sdC(p,vec3(0,1.34+by,0),hc,.07),1.));
 float head=sdS(q,.31);r=U(r,vec2(head,1.));
 // ears
 r=U(r,vec2(sdE(vec3(abs(q.x)-.30,q.y+.01,q.z),vec3(.04,.07,.05)),1.));
 // hair cap
 float hr=max(sdS(q,.33),-max(q.y-.04,-q.z-.12));
 if(kind<.5){hr=smin(hr,sdS(q-vec3(0,.1,-.33),.13),.06);hr=smin(hr,sdC(q,vec3(0,.05,-.4),vec3(0,-.18,-.42),.08),.04);}
 else hr=max(sdS(q,.33),-max(q.y-.10,-q.z-.05));
 r=U(r,vec2(hr,5.));
 // eyes
 vec3 e=vec3(abs(q.x)-.11,q.y-.02,q.z-.27);
 float blink=1.;r=U(r,vec2(sdE(e,vec3(.04,.05*blink,.035)),7.));
 // brows (mood 0 happy, 1 upset)
 float bx=abs(q.x);vec3 b0=vec3(.06,.12+mood*.03,.285),b1=vec3(.16,.12-mood*.02,.25);
 r=U(r,vec2(sdC(vec3(bx,q.y,q.z),b0,b1,.014),5.));
 // mouth: 2 segments, smile <-> frown
 float c=.022*(1.-2.*mood);
 vec3 m0=vec3(.06,-.095+c,.285),m1=vec3(0,-.11,.305);
 r=U(r,vec2(sdC(vec3(abs(q.x),q.y,q.z),m0,m1,.013),7.));
 // cheeks
 if(mood<.5)r=U(r,vec2(sdE(vec3(abs(q.x)-.17,q.y+.06,q.z-.23),vec3(.05,.03,.02)),8.));
 // laptop for dev
 if(kind>.5){vec3 lp=p-vec3(0,1.02+by,.48);r=U(r,vec2(sdB(lp,vec3(.26,.012,.17),.01),9.));
  vec3 ld=lp-vec3(0,.17,-.17);ld.yz=rot(.35)*ld.yz;r=U(r,vec2(sdB(ld,vec3(.26,.17,.01),.01),9.));
  r=U(r,vec2(sdS(ld-vec3(0,0,-.02),.035),10.));}
 return r;}
vec3 nrm(vec3 p){vec2 e=vec2(.001,0);return normalize(vec3(map(p+e.xyy).x-map(p-e.xyy).x,map(p+e.yxy).x-map(p-e.yxy).x,map(p+e.yyx).x-map(p-e.yyx).x));}
float shadow(vec3 ro,vec3 rd){float res=1.,t=.02;for(int i=0;i<24;i++){float h=map(ro+rd*t).x;res=min(res,10.*h/t);t+=clamp(h,.02,.2);if(res<.01||t>3.)break;}return clamp(res,0.,1.);}
float ao(vec3 p,vec3 n){float o=0.,s=1.;for(int i=1;i<=4;i++){float h=.04*float(i);o+=(h-map(p+n*h).x)*s;s*=.7;}return clamp(1.-2.*o,0.,1.);}
vec3 col(float m){
 if(m<1.5)return vec3(.96,.80,.66);           // skin
 if(m<2.5)return kind<.5?vec3(1.,.79,.29):vec3(1.,.44,.35); // sweater/hoodie
 if(m<3.5)return vec3(.13,.16,.28);            // pants
 if(m<4.5)return kind<.5?vec3(1.,.44,.35):vec3(1.,.96,.9); // shoes
 if(m<5.5)return kind<.5?vec3(.26,.17,.13):vec3(.08,.08,.1); // hair/brows
 if(m<6.5)return vec3(1.,.96,.9);              // bag
 if(m<7.5)return vec3(.06,.06,.08);            // eyes/mouth
 if(m<8.5)return vec3(1.,.55,.5);              // cheeks
 if(m<9.5)return vec3(.17,.19,.24);            // laptop
 return vec3(1.,.79,.29);}
void main(){
 vec2 s=(uv-.5)*vec2(aspect,1.);
 vec3 ro=vec3(0,1.15,7.),ta=vec3(0,1.0,0);vec3 ww=normalize(ta-ro),uu=normalize(cross(ww,vec3(0,1,0))),vv=cross(uu,ww);
 vec3 rd=normalize(s.x*uu+s.y*vv+2.9*ww);
 float t=5.;vec2 h;bool hit=false;
 for(int i=0;i<96;i++){h=map(ro+rd*t);if(h.x<.0015){hit=true;break;}t+=h.x;if(t>9.5)break;}
 if(!hit){o=vec4(0);return;}
 vec3 p=ro+rd*t,n=nrm(p);vec3 L=normalize(vec3(-.5,.9,.7));
 float dif=clamp(dot(n,L),0.,1.)*shadow(p+n*.01,L);
 float sky=.5+.5*n.y;float rim=pow(1.-clamp(dot(n,-rd),0.,1.),3.);
 float a=ao(p,n);vec3 c=col(h.y);
 vec3 lin=1.25*dif*vec3(1.,.95,.88)+.45*sky*vec3(.75,.82,1.)*a+.35*rim*vec3(.55,.65,1.)+.12*a;
 vec3 hl=pow(clamp(dot(reflect(-L,n),-rd),0.,1.),24.)*dif*vec3(.25);
 c=c*lin+hl;c=pow(c,vec3(.9));
 o=vec4(c,1.);}`;
function makeChar(canvas,kind){
 const gl=canvas.getContext('webgl2',{premultipliedAlpha:false,preserveDrawingBuffer:true,antialias:false});
 const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(x);return x};
 const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pr);gl.useProgram(pr);
 const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
 const l=gl.getAttribLocation(pr,'p');gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,2,gl.FLOAT,false,0,0);
 const u={};['res','kind','yaw','phase','amp','bob','mood','tap','breathe','type_','headTilt','aspect'].forEach(k=>u[k]=gl.getUniformLocation(pr,k));
 return function draw(o){gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
  gl.uniform1f(u.kind,kind);gl.uniform1f(u.aspect,canvas.width/canvas.height);
  for(const k of ['yaw','phase','amp','bob','mood','tap','breathe','type_','headTilt'])gl.uniform1f(u[k],o[k]||0);
  gl.drawArrays(gl.TRIANGLE_STRIP,0,4);gl.finish();};
}
