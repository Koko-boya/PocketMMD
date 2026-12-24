// The stage. Everything the viewer sees except the dancer: replace this file with PROJ/web/stage.js to design your own.
// Contract and design advice: references/stage.md. This built-in one is a neon-arch club, the fallback look.
export default function stage({THREE,C,U,B,SM,plane:P,motif:HS}){
const V3=THREE.Vector3,D=THREE.DoubleSide,{sin,PI}=Math,bg=new THREE.Group,near=new THREE.Group;
// back wall
bg.add(P(260,150,SM(`void main(){vec2 p=vW.xy;float y=abs(p.y);vec3 a=mood,b=mix(vec3(.30,.18,.60),mood,.18),c=vec3(.08,.06,.25);vec3 col=mix(a,b,smoothstep(0.,26.,y));col=mix(col,c,smoothstep(20.,62.,y));
 vec2 q=vec2(p.x,y-19.)/ (13.);float d=heart(q);float w=fract(d*1.35-bar*.5);float ring=smoothstep(.0,.08,w)*smoothstep(.34,.20,w)*smoothstep(3.6,.3,d);
 col+=vec3(1.,.42,.78)*ring*(.24+.22*beat)*step(0.,d);
 col+=vec3(1.,.72,.86)*smoothstep(.03,-.10,d)*(.20+.18*beat);
 float bx=floor(p.x/3.2);float k=min(23.,abs(bx));int id=int(k);float s=0.;for(int i=0;i<24;i++)if(i==id)s=spec[i];float cell=floor(y/1.1);float on=step(cell*1.1,s*s*21.)*step(.16,fract(p.x/3.2))*step(.22,fract(y/1.1))*step(9.,abs(p.x));
 col+=on*mix(vec3(1.,.45,.75),vec3(.45,.8,1.),clamp(y/20.,0.,1.))*.34;
 vec2 g=floor(p/2.6);float h=hash(g);vec2 f=fract(p/2.6)-.5;float st=smoothstep(.13,.0,length(f+(vec2(hash(g+3.),hash(g+7.))-.5)*.6))*step(.80,h)*(.5+.5*sin(t*3.+h*40.))*smoothstep(16.,40.,y);col+=st*vec3(1.,.85,.95);
 col*=.92+.2*flash;gl_FragColor=vec4(col,1.);}`),0,0,-46));
// neon heart arches for depth
const arch=[];for(let i=0;i<4;i++){const z=-15-i*8.5,s=1+i*.13;const m=SM(`uniform float i0;void main(){vec2 p=(vU-.5)*2.6;float d=abs(heart(p*vec2(1.,1.)));float ph=smoothstep(.75,1.,sin((bar*.5-i0*.125)*6.28318)*.5+.5);float core=smoothstep(.014,.004,d),gl=exp(-d*26.);vec3 c=mix(vec3(1.,.38,.72),vec3(.42,.72,1.),mod(i0,2.));gl_FragColor=vec4((core*mix(c,vec3(1.),.7)*.75+gl*c*.30)*(.30+.50*ph+.18*beat+.30*flash)*smoothstep(-1.1,.35,(vU.y-.5)*2.6),1.);}`,{add:1,u:{i0:{value:i}}});const q=P(60*s,60*s,m,0,17.5,z);arch.push(q);bg.add(q)}
// beams
const beams=[];for(let i=0;i<8;i++){const m=SM(`uniform float i0;void main(){float x=abs(vU.x-.5)*2.;float w=mix(1.,.10,vU.y);float a=smoothstep(w,0.,x);a*=a*smoothstep(0.,.35,vU.y)*(.35+.65*vU.y);vec3 c=mix(vec3(1.,.5,.8),vec3(.5,.72,1.),mod(i0,2.));gl_FragColor=vec4(c*a*(.13+.09*beat+.22*flash),1.);}`,{add:1,u:{i0:{value:i}}});const g=new THREE.PlaneGeometry(9,62);g.translate(0,-31,0);const q=new THREE.Mesh(g,m);q.position.set((i-3.5)*9.5,46,-24-(i%3)*5);q.frustumCulled=false;beams.push(q);bg.add(q)}
// particles: hearts and sparkles, all a function of time
const NP=420,ig=new THREE.InstancedBufferGeometry;ig.index=new THREE.PlaneGeometry(1,1).index;ig.setAttribute('position',new THREE.PlaneGeometry(1,1).attributes.position);ig.setAttribute('uv',new THREE.PlaneGeometry(1,1).attributes.uv);
{let s=7;const r=()=>(s=(s*16807)%2147483647)/2147483647;const a=new Float32Array(NP*4),b=new Float32Array(NP*4);for(let i=0;i<NP*4;i++){a[i]=r();b[i]=r()}ig.setAttribute('a',new THREE.InstancedBufferAttribute(a,4));ig.setAttribute('b',new THREE.InstancedBufferAttribute(b,4));ig.instanceCount=NP;if(C.confetti===false)for(let i=0;i<NP;i++)b[i*4+3]=1}
const pm=new THREE.ShaderMaterial({uniforms:{...U,ctr:{value:new V3},front:{value:0}},transparent:true,depthWrite:false,side:D,vertexShader:`attribute vec4 a,b;uniform float t,drop,front;uniform vec3 ctr;varying vec2 vU;varying vec4 vC;varying float vK;
void main(){vU=uv-.5;bool conf=b.w<.55;float al=1.;vec3 p;float sz;vec3 c;c=b.x<.34?vec3(1.,.42,.70):b.x<.67?vec3(.55,.80,1.):vec3(1.,.88,.55);
if(conf){float e=drop-b.y*.18;float th=a.y*6.2832;float sp=10.+20.*a.x;float r=sp*(1.-exp(-max(e,0.)*1.5))*.75;p=ctr+vec3(cos(th)*r,6.+(16.+16.*a.z)*(1.-exp(-max(e,0.)*2.2))-max(e,0.)*(2.6+2.*a.w)-max(e,0.)*max(e,0.)*.25,sin(th)*r*.42-11.);if(a.w>.90){p.z+=17.;p.x+=sign(cos(th))*7.;}p.x+=sin(e*2.+a.w*9.)*.8;sz=.42+.45*b.z;al=step(0.,e)*smoothstep(a.w>.90?2.1:6.5,a.w>.90?1.5:4.5,e)*step(.05,p.y);vK=1.;}
else{float y=mod(a.y*34.+t*(.7+1.2*a.w),34.);p=vec3((a.x-.5)*44.+sin(t*.8+a.w*20.)*1.2,y,(a.z-.5)*34.-4.);sz=.16+.26*b.z;al=(.35+.65*pow(.5+.5*sin(t*3.+a.w*30.),2.))*smoothstep(0.,3.,y)*smoothstep(34.,28.,y);vK=0.;}
vec4 v=viewMatrix*modelMatrix*vec4(p,1.);float near=smoothstep(3.,7.,-v.z);al*=near;float an=confAngle();float cs=cos(an),sn=sin(an);vec2 q=mat2(cs,sn,-sn,cs)*(position.xy*sz*vec2(vK>.5?.35+.65*abs(cos(t*3.+a.w*20.)):1.,1.));v.xy+=q;vC=vec4(c,al);gl_Position=projectionMatrix*v;}`.replace('void main()','float conf0(){return 0.;}\nfloat confAngle(){return a.w*6.28+t*(a.z-.5)*3.;}\nvoid main()'),
fragmentShader:`varying vec2 vU;varying vec4 vC;varying float vK;`+HS+`void main(){float m;vec3 c=vC.rgb;if(vK>.5){float d=heart(vU*1.25);m=smoothstep(.02,-.02,d);}else{float r=length(vU)*2.;float cr=max(0.,1.-abs(vU.x)*14.)*max(0.,1.-r)+max(0.,1.-abs(vU.y)*14.)*max(0.,1.-r);m=clamp(smoothstep(.35,0.,r)+cr,0.,1.);c=mix(c,vec3(1.),.5)*1.3;}gl_FragColor=vec4(c,m*vC.a);}`});
const parts=new THREE.Mesh(ig,pm);parts.frustumCulled=false;
near.add(parts);
// floor colour. wp: world x,z | q: x,z from the dancer | r: blurred reflection | fre: how mirror-like at this angle
const floor=`vec3 ground(vec2 wp,vec2 q,vec3 r,float fre){vec3 base=vec3(.20,.12,.34);
vec2 g=abs(fract(wp/4.)-.5);float line=smoothstep(.485,.5,max(g.x,g.y));vec2 id=floor(wp/4.);float h=hash(id+floor(bar*2.));base+=vec3(.55,.20,.48)*step(.72,h)*(.25+.55*beat)*smoothstep(26.,8.,length(q));
vec3 col=base*(.55)+r*fre+line*vec3(.75,.45,.8)*.16;
q.y=-q.y;float d=heart(q/8.5);col+=vec3(1.,.5,.8)*(exp(-abs(d)*24.)*.30+smoothstep(.016,.006,abs(d))*.6)*(.40+.5*beat);
float wv=drop*2.4;float dd=heart(q/8.5/max(wv,.01));if(drop>0.&&drop<1.6)col+=vec3(1.,.75,.9)*exp(-abs(dd)*wv*16.)*smoothstep(1.6,.2,drop)*.9;return col;}`;
return{bg,near,floor,rim:[[1,.55,.85],[.45,.75,1]],
 update({t,dropCentre}){beams.forEach((q,i)=>{q.rotation.z=.32*sin(t*PI/(4*B)+i*1.1)+(i-3.5)*.05});pm.uniforms.ctr.value.set(dropCentre.x,0,dropCentre.z)}};
}
