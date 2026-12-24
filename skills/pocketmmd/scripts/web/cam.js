// shot format (config.json "shots"), all pairs are [start,end] of the move:
// b start beat | fo follow: h head, hs head smooth, c body centre | y height offset (from head, or from floor for c) | s visible height in model units
// yw/p/r yaw, pitch, roll in degrees | f lens fov | d backdrop blur 0-4 | snap: fast pull-out for a drop | x sideways shift
import {Vector3 as V} from 'three';
const {sin,cos,PI,exp,min,max}=Math,cl=x=>min(1,max(0,x)),D=PI/180;
export function camAt(t,f,sm,{B,T0,SC,NF,shots}){const b=(t-T0)/B+1e-4,E=(NF/30-T0)/B;let i=0;while(i<shots.length-1&&b>=shots[i+1].b)i++;const s=shots[i],e=i<shots.length-1?shots[i+1].b:E,st=max(s.b,-.1);let u=cl((b-st)/max(.01,e-st));u=1-Math.pow(1-u,1.7);if(s.snap)u=1-exp(-(b-st)*1.6);
 const L=a=>a[0]+(a[1]-a[0])*u,c=sm[s.fo][min(f,NF)];const tg=new V(c.x+(s.x||0)*SC,s.fo==='c'?L(s.y)*SC:c.y+(1.2+L(s.y))*SC,c.z);
 const ph=b-Math.floor(b),sp=L(s.s)*SC*(1-.022*exp(-ph*4)),d=sp/2/Math.tan(s.f*D/2),y=L(s.yw)*D,p=L(s.p)*D;
 const pos=new V(tg.x+sin(y)*cos(p)*d,max(.6,tg.y+sin(p)*d),tg.z+cos(y)*cos(p)*d);return{pos,tgt:tg,fov:s.f,roll:L(s.r)*D*.6,dof:s.d,name:s.n,fo:s.fo}}
