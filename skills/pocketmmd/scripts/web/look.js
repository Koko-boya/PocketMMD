// The look of the character: vertex shader with outline push, toon shading and outline colour.
// Replace this file with PROJ/web/look.js to give a model its own shader (contract in references/custom.md).
// Uniforms ready in every material: map (colour texture), lm (light map), rp (ramp), hasL, hasR, kind (0 body, 1 face, 2 hair, 3 eye),
// am (alpha: 0 none, 1 emission, 2 blush, 3 blend), dc (tint), rows, ow (outline weight) and the shared ones t, beat, bar, flash, drop,
// L (light direction), rimD, rimC, rimC2, hR, hF (head right and forward), key, owid, mood, spec[24].
export const vs=o=>`#include <common>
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
export const fsT=`varying vec2 vU;varying vec3 vN,vW;uniform sampler2D map,lm,rp;uniform int kind,am;uniform float hasL,hasR;uniform vec4 dc;uniform float rows,flash,beat,t;uniform vec3 L,rimD,rimC,rimC2,hR,hF,key;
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
export const fsO=`varying vec2 vU;uniform sampler2D map;uniform int kind,am;uniform vec4 dc;void main(){vec4 tc=texture2D(map,vU);if(am==3&&tc.a*dc.a<.6)discard;vec3 c=tc.rgb*dc.rgb;vec3 o=c*c*vec3(.50,.36,.50);if(kind==1)o=vec3(.62,.36,.36);if(kind==2)o=c*c*vec3(.48,.47,.66);gl_FragColor=vec4(o,1.);}`;
