// mouth from perf.json, blinks and winks from config.json; morphs a model lacks are skipped
const {min,max}=Math,cl=x=>min(1,max(0,x)),st=(t,a,b,e=.1)=>cl((t-a)/e)*cl((b-t)/e);
export function expr(t,i,lip,C){let bl=0;for(const b of C.blinks||[])bl=max(bl,cl(1-Math.abs(t-b)/.085)**.7);let wink=0;for(const[a,b]of C.winks||[])wink=max(wink,st(t,a,b));
 const v=k=>(lip[k]||[])[i]||0,a=v('あ'),e=v('い'),u=v('う'),o=v('お'),eh=v('え'),m=min(1,a+e+u+o+eh);
 return{'まばたき':bl*(1-wink),wink:wink*(1-bl),'あ':a*.95,'い':e*.55,'う':u*.7,'え':eh*.7,'お':o*.8,'にっこり':.55*(1-m*.55)+.2*wink,'にこり':.45,'優しい':.12*(1-bl),'上':.14}}
