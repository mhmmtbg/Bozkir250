import sharp from 'sharp';
let seed=7;const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};
function noise(N,cells){const g=Float32Array.from({length:cells*cells},rnd),o=new Float32Array(N*N),s=t=>t*t*(3-2*t);
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const u=x/N*cells,v=y/N*cells,i=u|0,j=v|0,a=s(u-i),b=s(v-j),i1=(i+1)%cells,j1=(j+1)%cells;
 o[y*N+x]=(g[j*cells+i]*(1-a)+g[j*cells+i1]*a)*(1-b)+(g[j1*cells+i]*(1-a)+g[j1*cells+i1]*a)*b;}return o;}
const mix=(N,l)=>{const o=new Float32Array(N*N);l.forEach(([c,w])=>noise(N,c).forEach((q,i)=>o[i]+=(q-.5)*w));return o;};
function normal(h,N,k){const b=Buffer.alloc(N*N*3);for(let y=0;y<N;y++)for(let x=0;x<N;x++){const dx=(h[y*N+(x+1)%N]-h[y*N+(x+N-1)%N])*k,dy=(h[((y+1)%N)*N+x]-h[((y+N-1)%N)*N+x])*k;
 const l=1/Math.hypot(dx,dy,1),i=(y*N+x)*3;b[i]=127.5+127.5*-dx*l;b[i+1]=127.5+127.5*dy*l;b[i+2]=127.5+127.5*l;}return b;}
function orm(h,N,r,a,m){const b=Buffer.alloc(N*N*3);for(let i=0;i<N*N;i++){b[i*3]=255;b[i*3+1]=Math.max(0,Math.min(255,255*(r+a*h[i])));b[i*3+2]=255*m;}return b;}
const enc=(b,N,q=82)=>sharp(b,{raw:{width:N,height:N,channels:3}}).webp({quality:q}).toBuffer();
const N=512;
export async function textures(){
 const grain=mix(N,[[256,.8],[128,.5]]),cast=mix(N,[[300,.6],[90,.5],[12,.5]]),smudge=mix(N,[[8,.8],[30,.5],[200,.3]]);
 const brush=new Float32Array(N*N);{const l=noise(N,512);for(let y=0;y<N;y++)for(let x=0;x<N;x++)brush[y*N+x]=l[y*N+((x>>5)%N)]-.5+.5*smudge[y*N+x];}
 const fins=new Float32Array(N*N);for(let y=0;y<N;y++)for(let x=0;x<N;x++){fins[y*N+x]=Math.min(1,Math.abs((y%64)-32)/10)*.6+.4*Math.abs(((x+(y>>6)%2*8)%16)-8)/8;}
 // graphic atlas (world side projection; top half right side, bottom half left side)
 const X=x=>(x+1.1)/2.3*2048,Y=y=>(1.35-y)/1.15*1024,P=a=>a.map(([x,y])=>X(x).toFixed(1)+','+Y(y).toFixed(1)).join(' ');
 const poly=(a,c)=>`<polygon points="${P(a)}" fill="${c}"/>`;
 const art=poly([[-.02,.70],[.20,.80],[.62,.98],[.62,.40],[.0,.40]],'#e9e6dc')
  +poly([[-.06,.685],[.20,.785],[.62,.955],[.62,.925],[.20,.752],[-.06,.655]],'#f0a02c')
  +poly([[.02,.60],[.62,.845],[.62,.835],[.02,.588]],'#1d2224')
  +poly([[-.70,.62],[-.24,.62],[-.10,.95],[-.70,.95]],'#e9e6dc')+poly([[-.235,.62],[-.205,.62],[-.065,.95],[-.095,.95]],'#f0a02c');
 const txt=(x,y,s,t,c,rot)=>`<text transform="translate(${x} ${y}) rotate(${rot}) skewX(-12)" font-family="Inter" font-weight="900" font-size="${s}" fill="${c}" text-anchor="middle">${t}</text>`;
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048"><rect width="2048" height="2048" fill="#11666d"/>
 <svg width="2048" height="1024">${art}${txt(X(.225),Y(.822),44,'BOZKIR','#e9e6dc',-16)}${txt(X(-.315),Y(.735),60,'250','#11666d',-10)}</svg>
 <svg y="1024" width="2048" height="1024"><g transform="translate(2048 0) scale(-1 1)">${art}</g>${txt(2048-X(.225),Y(.822),44,'BOZKIR','#e9e6dc',16)}${txt(2048-X(-.315),Y(.735),60,'250','#11666d',10)}</svg></svg>`;
 return {graphic:await sharp(Buffer.from(svg)).webp({quality:90}).toBuffer(),
  paintORM:await enc(orm(smudge,N,.3,.12,0),N,70),
  grainN:await enc(normal(grain,N,2.2),N),grainORM:await enc(orm(grain,N,.62,.25,0),N,70),
  castN:await enc(normal(cast,N,2),N),castORM:await enc(orm(cast,N,.48,.3,1),N,70),
  brushORM:await enc(orm(brush,N,.3,.28,1),N,70),
  finN:await enc(normal(fins,N,1.6),N)};}
