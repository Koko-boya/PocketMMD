import * as THREE from 'three';import {MMDLoader} from 'three/addons/loaders/MMDLoader.js';
import {camAt} from '/cam.js';import buildStage from '/stage.js';import {expr} from '/face.js';
const V3=THREE.Vector3,{sin,cos,min,max,PI,exp,abs,floor}=Math,cl=(x,a=0,b=1)=>min(b,max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const C=await(await fetch('/config.json')).json(),B=C.beat.len,T0=C.beat.first,DROP=T0+C.beat.drop*B,NF=C.frames;
const Q=new URLSearchParams(location.search),W=+Q.get('w')||1080,H=+Q.get('h')||W*16/9;
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setSize(W,H,false);document.body.append(R.domElement);R.outputColorSpace=THREE.LinearSRGBColorSpace;R.autoClear=false;
THREE.ColorManagement.enabled=false;
const bin=async u=>(await fetch(u)).arrayBuffer(),js=async u=>(await fetch(u)).json();
const [bk,nm,pf]=[new Float32Array(await bin('/data/bake.bin')),await js('/data/names.json'),await js('/data/perf.json')];
const mesh=await new Promise((r,j)=>new MMDLoader().load('/'+C.model,r,null,j));
const NB=nm.names.length,ix=n=>nm.names.indexOf(n);
const RY=j=>{let y=0;for(;j>=0;j=nm.par[j])y+=nm.rest[j][1];return y};
const SC=RY(ix('頭'))/16.78; // camera distances were tuned on a model whose head bone is at 16.78 units
const tl=new THREE.TextureLoader(),TC={},px1=(...c)=>{const t=new THREE.DataTexture(new Uint8Array(c),1,1);t.needsUpdate=true;return t},WHITE=px1(255,255,255,255);
const tex=async(f,near)=>{if(TC[f])return TC[f];const t=await tl.loadAsync('/'+f.split('/').map(encodeURIComponent).join('/'));t.flipY=false;t.anisotropy=8;if(near){t.generateMipmaps=false;t.minFilter=t.magFilter=THREE.LinearFilter}else{t.wrapS=t.wrapT=THREE.RepeatWrapping}return TC[f]=t};
// wink morph: left half of the blink
{const d=mesh.morphTargetDictionary||{},k=d['まばたき'];if(k!==undefined){const g=mesh.geometry,ma=g.morphAttributes.position,p=g.attributes.position,w=ma[k].clone();for(let i=0;i<p.count;i++)if(p.getX(i)<0)w.setXYZ(i,p.getX(i),p.getY(i),p.getZ(i));w.name='wink';ma.push(w);mesh.morphTargetInfluences.push(0);d.wink=ma.length-1}else if(d['ウィンク']!==undefined)d.wink=d['ウィンク']}
const U={t:{value:0},beat:{value:0},bar:{value:0},flash:{value:0},drop:{value:0},L:{value:new V3(0,1,1)},rimD:{value:new V3},rimC:{value:new V3(1,.55,.85)},rimC2:{value:new V3(.45,.75,1)},hR:{value:new V3},hF:{value:new V3},spec:{value:new Float32Array(24)},key:{value:new V3(1,1,1)},owid:{value:1},mood:{value:new V3}};
const vs=o=>`#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
varying vec2 vU;varying vec3 vN,vW;uniform float ow,owid;
void main(){
#include <beginnormal_vertex>
#include <morphnormal_vertex>
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <begin_vertex>
#include <morphtarget_vertex>
#include <skinning_vertex>
vU=uv;vN=normalize(mat3(modelMatrix)*objectNormal);vec4 w=modelMatrix*vec4(transformed,1.);${o?`float d=distance(w.xyz,cameraPosition);w.xyz+=vN*ow*owid*(.0045+.00075*d);`:''}vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
const fsT=`varying vec2 vU;varying vec3 vN,vW;uniform sampler2D map,lm,rp;uniform int kind,am;uniform float hasL,hasR;uniform vec4 dc;uniform float rows,flash,beat,t;uniform vec3 L,rimD,rimC,rimC2,hR,hF,key;
void main(){if(vW.y<-.01){float k=smoothstep(-5.2,-1.2,vW.y);if(fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.23)))*43758.5)>=k)discard;}vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;vec4 c=texture2D(map,vU);c.rgb*=dc.rgb;if(am==3){c.a*=dc.a;if(c.a<.03)discard;}vec4 l=hasL>.5?texture2D(lm,vU):vec4(0.,.56,0.,0.);vec3 V=normalize(cameraPosition-vW);float hl=dot(n,L)*.5+.5;vec3 col=c.rgb;float lit=1.;
if(kind==1&&hasL<.5){lit=smoothstep(.28,.36,hl);if(am==2)col=mix(col,col*vec3(1.,.72,.68),c.a*.35);col*=mix(vec3(.93,.80,.86),vec3(1.),lit);}else if(kind==1){vec2 r=normalize(hR.xz),f=normalize(hF.xz),q=normalize(L.xz);float rd=dot(r,q),fd=dot(f,q);float a=acos(clamp(rd,-1.,1.))/3.14159*2.;float s;if(rd>0.){a=1.-a;s=texture2D(lm,vU).a;}else{a=a-1.;s=texture2D(lm,vec2(1.-vU.x,vU.y)).a;}
 lit=smoothstep(a-.04,a+.04,s)*step(0.,fd);if(am==2)col=mix(col,col*vec3(1.,.72,.68),c.a*.35);col*=mix(vec3(.93,.80,.86),vec3(1.),lit);}
else if(kind==3){col=c.rgb*1.04;}
else{float ao=l.g;float th=1.02-ao*1.12;lit=ao>.72?1.:smoothstep(th-.035,th+.035,hl);if(ao<.03)lit=0.;float id=rows>1.?floor(min(l.a,.99)*8.):0.;vec3 ra=hasR>.5?texture2D(rp,vec2(.18+.80*lit,1.-(id+.5)/rows)).rgb:vec3(.88,.84,.95);
 col*=mix(ra*vec3(.90,.86,.95),vec3(1.),lit);
 vec3 h=normalize(V+L);float sp=pow(max(dot(n,h),0.),kind==2?14.:22.);float m=step(1.-l.b,sp+.02)*step(.05,l.b);col+=m*c.rgb*(kind==2?.35:.45)*max(lit,.4);
 if(kind==0&&l.r>.86&&l.b>.1){float g=pow(max(dot(n,normalize(V+vec3(.3,.5,.2))),0.),6.);col+=c.rgb*g*.4;}
 if(am==1)col+=c.rgb*c.a*(1.1+.9*beat);}
col*=key;
float fr=1.-max(dot(n,V),0.);float side=dot(n,rimD);float rim=smoothstep(.58,.80,fr);if(kind==1)rim*=.35;if(kind==2)rim*=.42;if(kind==0)rim*=.7;if(kind==3)rim=0.;
col+=rim*(max(side,0.)*rimC+max(-side,0.)*rimC2)*(.55+.35*beat)*(.35+.65*c.rgb);
col+=flash*.06*vec3(1.,.8,.95)*c.rgb;gl_FragColor=vec4(col,am==3?c.a:1.);}`;
const fsO=`varying vec2 vU;uniform sampler2D map;uniform int kind,am;uniform vec4 dc;void main(){vec4 tc=texture2D(map,vU);if(am==3&&tc.a*dc.a<.6)discard;vec3 c=tc.rgb*dc.rgb;vec3 o=c*c*vec3(.50,.36,.50);if(kind==1)o=vec3(.62,.36,.36);if(kind==2)o=c*c*vec3(.48,.47,.66);gl_FragColor=vec4(o,1.);}`;
const F=THREE.FrontSide,D=THREE.DoubleSide,KN={body:0,face:1,hair:2,eye:3},AN={none:0,emission:1,blush:2,blend:3};
const seen={},mats=[];for(const [i,mm] of [].concat(mesh.material).entries()){const nmz=mm.name,key=C.materials[nmz+'#'+i]?nmz+'#'+i:nmz,m=C.materials[key]||{kind:'body',alpha:'none',outline:1},bl=m.alpha==='blend',hid=!!m.hide;
 const [t,l,rm]=[m.tex?await tex(m.tex):WHITE,m.light?await tex(m.light):null,m.ramp?await tex(m.ramp,1):null];
 const u=()=>({...U,map:{value:t},lm:{value:l||WHITE},rp:{value:rm||WHITE},hasL:{value:l?1:0},hasR:{value:rm?1:0},kind:{value:KN[m.kind]??0},am:{value:AN[m.alpha]??0},dc:{value:new THREE.Vector4(...(m.tint||(m.tex?[1,1,1,m.diffuse?.[3]??1]:m.diffuse)||[1,1,1,1]))},rows:{value:m.rows||1},ow:{value:m.outline??1}});
 mats.push([new THREE.ShaderMaterial({uniforms:u(),vertexShader:vs(0),fragmentShader:fsT,side:m.double?D:F,transparent:bl,visible:!hid}),new THREE.ShaderMaterial({uniforms:u(),vertexShader:vs(1),fragmentShader:fsO,side:THREE.BackSide,visible:!hid&&(m.outline??1)>0})])}
mesh.material=mats.map(m=>m[0]);const I=new THREE.Matrix4;
const out=new THREE.SkinnedMesh(mesh.geometry,mats.map(m=>m[1]));out.morphTargetInfluences=mesh.morphTargetInfluences;out.morphTargetDictionary=mesh.morphTargetDictionary;
const sk=mesh.skeleton;out.bind(sk,I);mesh.bindMode=out.bindMode='detached';mesh.bindMatrix.identity();mesh.bindMatrixInverse.identity();mesh.frustumCulled=out.frustumCulled=false;
mesh.children.slice().forEach(c=>mesh.remove(c));
const char=new THREE.Group;char.add(mesh,out);
let fr=0;const M1=new THREE.Matrix4,M2=new THREE.Matrix4,cam=new THREE.PerspectiveCamera(30,W/H,.5,300);
const bw=(f,j,m)=>m.fromArray(bk,(f*NB+j)*16),bp=(f,j)=>{const o=(f*NB+j)*16;return new V3(bk[o+12],bk[o+13],bk[o+14])};
const jH=ix('頭'),jC=ix('センター'),eyes=[ix('左目'),ix('右目')];
sk.update=function(){for(let j=0;j<NB;j++){bw(fr,j,M1);if(eyes.includes(j)){ // look towards the camera, within a small range
  bw(fr,jH,M2);const p=bp(fr,j),d=cam.position.clone().sub(p).applyMatrix3(new THREE.Matrix3().setFromMatrix4(M2).transpose()).normalize();
  const yw=cl(Math.atan2(d.x,d.z),-.8,.8)*.30,pt=cl(Math.asin(d.y),-.6,.6)*.24;
  M2.setPosition(0,0,0);M1.copy(M2).multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(-pt,yw,0,'YXZ'))).setPosition(p);}
 M1.multiply(sk.boneInverses[j]).toArray(sk.boneMatrices,j*16)}
 if(sk.boneTexture===null)sk.computeBoneTexture();sk.boneTexture.needsUpdate=true};
// ---------- stage (stage.js)
const HS={star:`float heart(vec2 p){p.y-=.08;float an=3.14159/5.,en=3.14159/3.3;vec2 acs=vec2(cos(an),sin(an)),ecs=vec2(cos(en),sin(en));float bn=mod(atan(p.x,p.y),2.*an)-an;p=length(p)*vec2(cos(bn),abs(sin(bn)));p-=.95*acs;p+=ecs*clamp(-dot(p,ecs),0.,.95*acs.y/ecs.y);return length(p)*sign(p.x);}`,circle:`float heart(vec2 p){return length(p)-.72;}`,heart:`float heart(vec2 p){p.x=abs(p.x);p.y+=.5;if(p.y+p.x>1.)return length(p-vec2(.25,.75))-.35355;return sqrt(min(dot(p-vec2(0.,1.),p-vec2(0.,1.)),dot(p-.5*max(p.x+p.y,0.),p-.5*max(p.x+p.y,0.))))*sign(p.x-p.y);}`}[C.motif||'heart']+`
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}`;
const vP=`varying vec2 vU;varying vec3 vW;void main(){vU=uv;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
const SM=(f,o={})=>new THREE.ShaderMaterial({uniforms:{...U,...(o.u||{})},...(o.p||{}),vertexShader:o.v||vP,fragmentShader:`varying vec2 vU;varying vec3 vW;uniform float t,beat,bar,flash,drop;uniform vec3 mood;uniform float spec[24];`+HS+f,transparent:!!o.add,blending:o.add?THREE.AdditiveBlending:THREE.NoBlending,depthWrite:!o.add,side:D});
const plane=(w,h,m,x,y,z)=>{const q=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);q.position.set(x,y,z);q.frustumCulled=false;return q};
const ST=buildStage({THREE,C,U,B,T0,DROP,SC,NF,SM,plane,motif:HS}),bg=ST.bg,parts=ST.near||new THREE.Group;if(ST.rim){U.rimC.value.set(...ST.rim[0]);U.rimC2.value.set(...ST.rim[1])}
for(const g of[bg,parts])g.traverse(o=>{o.frustumCulled=false});
// floor
const rt=(w,h,o={})=>new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,...o});
const rMain=rt(W,H,{samples:4}),rBg=rt(W/2,H/2),rB2=rt(W/2,H/2),rRef=rt(W/3|0,H/3|0),rSh=rt(512,512),rb=[4,8,16].map(k=>[rt(W/k|0,H/k|0),rt(W/k|0,H/k|0)]);
const shCam=new THREE.OrthographicCamera(-11,11,11,-11,1,80),shM=new THREE.Matrix4;
const floorM=new THREE.ShaderMaterial({uniforms:{...U,...(ST.uniforms||{}),ref:{value:rRef.texture},sh:{value:rSh.texture},sM:{value:shM},res:{value:new THREE.Vector2(W,H)},ctr:{value:new V3},fad:{value:new THREE.Vector2(...(ST.fade||[26,44]))}},transparent:true,vertexShader:vP,fragmentShader:`varying vec2 vU;varying vec3 vW;uniform sampler2D ref,sh;uniform mat4 sM;uniform vec2 res,fad;uniform vec3 ctr,mood;uniform float t,beat,bar,flash,drop,spec[24];`+HS+(ST.floor||'vec3 ground(vec2 wp,vec2 q,vec3 r,float fre){return mood*.25+r*fre;}')+`
void main(){vec2 s=gl_FragCoord.xy/res;vec3 r=vec3(0.);float ws=0.;for(int i=-3;i<=3;i++)for(int j=-1;j<=1;j++){float w=exp(-float(i*i)*.16-float(j*j)*.5);r+=texture2D(ref,s+vec2(float(j)*.0022,float(i)*.0034)).rgb*w;ws+=w;}r/=ws;
vec3 V=normalize(cameraPosition-vW);float fre=.34+.5*pow(1.-V.y,3.);vec3 col=ground(vW.xz,vW.xz-ctr.xz,r,fre);
vec4 sp=sM*vec4(vW,1.);vec2 su=sp.xy*.5+.5;float sd=0.;for(int i=0;i<9;i++)sd+=texture2D(sh,su+vec2(float(i%3)-1.,float(i/3)-1.)*.005).r;sd/=9.;col*=1.-.42*sd;
float fd=smoothstep(fad.y,fad.x,-vW.z);gl_FragColor=vec4(col,fd);}`});
const floorG=new THREE.PlaneGeometry(200,120);floorG.rotateX(-PI/2);const flr=new THREE.Mesh(floorG,floorM);flr.position.z=14;
// ---------- passes
const q0=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),qs=new THREE.Scene;qs.add(q0);q0.frustumCulled=false;const qc=new THREE.Camera;
const FS=(f,u)=>new THREE.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:'varying vec2 v;'+f});
const blurM=FS(`uniform sampler2D s;uniform vec2 d;void main(){vec3 c=texture2D(s,v).rgb*.227;c+=(texture2D(s,v+d*1.385).rgb+texture2D(s,v-d*1.385).rgb)*.316;c+=(texture2D(s,v+d*3.231).rgb+texture2D(s,v-d*3.231).rgb)*.0703;gl_FragColor=vec4(c,1.);}`,{s:{value:null},d:{value:new THREE.Vector2}});
const brM=FS(`uniform sampler2D s;void main(){vec3 c=texture2D(s,v).rgb;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(min(c*smoothstep(1.0,1.6,l),vec3(1.6)),1.);}`,{s:{value:null}});
const cpM=FS(`uniform sampler2D s;void main(){gl_FragColor=vec4(texture2D(s,v).rgb,1.);}`,{s:{value:null}});
const fin=FS(`uniform sampler2D s,b0,b1,b2;uniform float flash,fade;void main(){vec3 c=texture2D(s,v).rgb;c+=texture2D(b0,v).rgb*.22+texture2D(b1,v).rgb*.20+texture2D(b2,v).rgb*.24;c+=flash*vec3(.09,.05,.08);vec2 p=(v-.5)*vec2(.9,1.);c*=1.-dot(p,p)*.55;vec3 hi=.82+.18*(1.-exp(-(c-.82)/.30));c=mix(c,hi,step(.82,c));c=clamp(c,0.,1.);c=mix(c,c*c*(3.-2.*c),.22);gl_FragColor=vec4(clamp(c*fade,0.,1.),1.);}`,{s:{value:rMain.texture},b0:{value:rb[0][0].texture},b1:{value:rb[1][0].texture},b2:{value:rb[2][0].texture},flash:U.flash,fade:{value:1}});
const pass=(m,to)=>{q0.material=m;R.setRenderTarget(to);R.render(qs,qc)};
const blur=(a,b,k)=>{const w=a.width,h=a.height;blurM.uniforms.s.value=a.texture;blurM.uniforms.d.value.set(k/w,0);pass(blurM,b);blurM.uniforms.s.value=b.texture;blurM.uniforms.d.value.set(0,k/h);pass(blurM,a)};
const S=new THREE.Scene;S.add(bg,char,parts,flr);const all=[bg,char,parts,flr],only=(...x)=>all.forEach(o=>o.visible=x.includes(o));
const black=new THREE.ShaderMaterial({vertexShader:vs(0),fragmentShader:`void main(){gl_FragColor=vec4(1.);}`,uniforms:{ow:{value:0},owid:{value:0}},side:D});
const real=mesh.material;const smooth=(()=>{const n=NF+1,raw=[...Array(n)].map((_,f)=>[bp(f,jC),bp(f,jH)]);const g=(k,sg)=>raw.map((_,f)=>{const o=new V3;let w=0;for(let i=-Math.ceil(sg*3);i<=sg*3;i++){const e=exp(-i*i/2/sg/sg);o.addScaledVector(raw[cl(f+i,0,n-1)][k],e);w+=e}return o.divideScalar(w)});return{c:g(0,14),h:g(1,5),hs:g(1,14)}})();
const MD=C.palette,CX={B,T0,SC,NF,shots:C.shots},dF=min(NF,max(0,Math.round(DROP*30)));
window.frame=(f,opt={})=>{{const b=(f/30-T0)/B;let i=0;while(i<MD.length-2&&b>=MD[i+1][0])i++;const u=cl((b-MD[i][0])/(MD[i+1][0]-MD[i][0]));U.mood.value.set(...MD[i][1].map((v,k)=>v+(MD[i+1][1][k]-v)*u))}fr=min(NF,f);const t=f/30,b=(t-T0)/B,ph=b-floor(b);U.t.value=t;U.beat.value=exp(-ph*3.6);U.bar.value=b/2;U.drop.value=t-DROP;U.flash.value=t>=DROP-.001?exp(-(t-DROP)*4.2):0;U.spec.value.set(pf.spec[min(f,NF-1)]);
 const E=expr(t,min(f,NF-1),pf.lip,C),inf=mesh.morphTargetInfluences;inf.fill(0);for(const k in E){const j=mesh.morphTargetDictionary[k];if(j!==undefined)inf[j]=E[k]}
 const c=opt.cam||camAt(t,f,smooth,CX);cam.fov=c.fov;cam.position.copy(c.pos);cam.up.set(sin(c.roll),cos(c.roll),0);cam.lookAt(c.tgt);cam.updateProjectionMatrix();cam.updateMatrixWorld();
 const vd=cam.position.clone().sub(c.tgt);const yaw=Math.atan2(vd.x,vd.z)+(c.ly??.55);U.L.value.set(sin(yaw)*.82,.57,cos(yaw)*.82).normalize();U.rimD.value.set(cos(yaw-.55),0.1,-sin(yaw-.55)).normalize();U.key.value.set(1,.985,1).multiplyScalar(.955+.025*U.beat.value);U.owid.value=c.fov/30;
 bw(fr,jH,M1);U.hR.value.setFromMatrixColumn(M1,0).normalize();U.hF.value.setFromMatrixColumn(M1,2).normalize();
 const ct=smooth.c[fr];floorM.uniforms.ctr.value.set(ct.x,0,ct.z);ST.update?.({t,f,beat:U.beat.value,bar:U.bar.value,drop:t-DROP,camera:cam,centre:ct,dropCentre:smooth.c[dF],spec:U.spec.value});
 R.info.autoReset=false;
 // shadow
 only(char);out.visible=false;mesh.material=black;shCam.position.set(ct.x+6,34,ct.z+9);shCam.lookAt(ct.x,0,ct.z);shCam.updateMatrixWorld();shCam.updateProjectionMatrix();shM.multiplyMatrices(shCam.projectionMatrix,shCam.matrixWorldInverse.copy(shCam.matrixWorld).invert());R.setClearColor(0,1);R.setRenderTarget(rSh);R.clear();R.render(S,shCam);mesh.material=real;out.visible=true;
 // reflection
 only(bg,char);bg.scale.y=char.scale.y=-1;out.visible=false;R.setRenderTarget(rRef);R.clear();R.render(S,cam);bg.scale.y=char.scale.y=1;out.visible=true;
 // blurred backdrop
 only(bg);R.setRenderTarget(rBg);R.clear();R.render(S,cam);const n=c.dof??1;for(let i=0;i<n;i++)blur(rBg,rB2,1+i*1.4);
 R.setRenderTarget(rMain);R.clear();if(n<=0){only(bg);R.render(S,cam);R.clearDepth()}else{cpM.uniforms.s.value=rBg.texture;q0.material=cpM;R.render(qs,qc)}only(char,parts,flr);R.render(S,cam); // d 0: backdrop at full size, sharp
 brM.uniforms.s.value=rMain.texture;pass(brM,rb[0][0]);blur(rb[0][0],rb[0][1],1);cpM.uniforms.s.value=rb[0][0].texture;pass(cpM,rb[1][0]);blur(rb[1][0],rb[1][1],1);cpM.uniforms.s.value=rb[1][0].texture;pass(cpM,rb[2][0]);blur(rb[2][0],rb[2][1],1.2);
 fin.uniforms.fade.value=opt.fade??1;pass(fin,null)};
const px=new Uint8Array(W*H*4);
window.grab=(f,opt)=>{frame(f,opt);const g=R.getContext();g.readPixels(0,0,W,H,g.RGBA,g.UNSIGNED_BYTE,px);return new Promise((r,j)=>{const d=new FileReader;d.onload=()=>r(d.result.split(',')[1]);d.onerror=()=>j(d.error);d.readAsDataURL(new Blob([px]))})};
window.jpg=(f,opt,q=.93)=>{frame(f,opt);return R.domElement.toDataURL('image/jpeg',q)};
// camera path and projected body points, for eye contact and framing checks
window.campos=()=>[...Array(NF+1)].map((_,f)=>camAt(f/30,f,smooth,CX).pos.toArray());
window.framing=()=>{const pt=(f,j,y)=>{const p=bp(f,j);p.y+=y*SC;p.project(cam);return[+(p.x*.5+.5).toFixed(3),+(.5-p.y*.5).toFixed(3)]},o=[];for(let f=0;f<NF;f+=3){const c=camAt(f/30,f,smooth,CX);cam.fov=c.fov;cam.position.copy(c.pos);cam.up.set(sin(c.roll),cos(c.roll),0);cam.lookAt(c.tgt);cam.updateProjectionMatrix();cam.updateMatrixWorld();o.push({f,shot:c.name,full:c.fo==='c',top:pt(f,jH,2.4),chin:pt(f,jH,-.1),fl:pt(f,ix('左足首'),-1.2),fr:pt(f,ix('右足首'),-1.2)})}return o};
window.info={NF,SC};window.ready=true;
