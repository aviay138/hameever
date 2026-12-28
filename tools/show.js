/* המופע בכניסה: קו אור יורד בחושך, הים נקרע, טסים בין הציורים, אדם אור מגיע, והאור שלו נפתח לאתר.
   The opening show. Everything is a function of one clock, draw(t) in seconds, so any moment can be checked on its own. */
{
const D=document,H=D.documentElement,S=D.getElementById('show'),V='?v=1';
/* what flies past, in order; x,y: the side it passes on */
const FLY=[['art12',-1,-.5],['art47',1,.55],['book-raba',-1,.75],['art17',1,-.7],['art55',-1,.1],['art43',1,.35],['book-talsam',1,-.6],['art15',-1,.7],['art54',-1,-.65],['art10',1,.65],['art18',-1,.45],['book-rashbi',1,-.15]];
const T={sea:.95,open:1.7,fly:2.35,gap:.19,life:1.65,man:4.55,arrive:1.25,flash:5.55,word:6.1,step:.2,home:7.75,end:8.6};
const cl=x=>x<0?0:x>1?1:x,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},out=x=>1-Math.pow(1-cl(x),3);
const VS='attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
const FS=`precision highp float;uniform sampler2D tex;uniform vec2 R;uniform float t,open,zoom,kav,lit,deep;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return n(p)*.55+n(p*2.1+7.)*.3+n(p*4.3+3.)*.15;}
vec3 T(vec2 u){u=1.-abs(1.-mod(u,2.));return texture2D(tex,u).rgb;}
float edge(float y){return y<.17?.265:y<.5?mix(.265,.315,(y-.17)/.33):y<.75?mix(.315,.425,(y-.5)/.25):mix(.425,.5,cl0((y-.75)/.06));}
void main(){float A=1.648,s=R.x/R.y;float w=max(min(1.,s/A),.32);vec2 q=gl_FragCoord.xy/R;q.y=1.-q.y;
 vec2 F=vec2(.497,.43),p=vec2(.497,.5)+(q-.5)*vec2(w,min(w*A/s,1.)*step(s,1.)+w*A/s*step(1.0001,s));p=F+(p-F)/zoom;
 vec3 mid=T(p);
 /* the water: each wave of the painting slides in from its side until they meet; at open=1 it is the painting itself */
 float c=1.-open,yy=mix(p.y,.2+.5*cl0(p.y),c),e=edge(yy),wob=(fb(vec2(p.y*7.,t*1.6))-.5)*.13*sin(3.1416*cl0(open*.92+.04));
 vec2 rip=vec2(fb(vec2(p.x*9.,p.y*5.-t*1.3))-.5,fb(vec2(p.x*7.+4.,p.y*6.-t*1.6))-.5)*.05*c;
 float d=c*(.502-e);float side=step(.497,p.x);float x=side<.5?p.x-d:.994-p.x-d;
 float inside=e+wob-x;vec2 u=vec2(x+rip.x,yy+rip.y);
 vec3 wat=T(vec2(side<.5?u.x:.994-u.x+ .02*smoothstep(.2,.8,yy)*c,u.y));
 float m=smoothstep(-.004,.006,inside);vec3 col=mix(mid,wat,m);
 float mov=sin(3.1416*cl0(open));float foam=smoothstep(.03,0.,abs(inside-.006))*smoothstep(.3,.75,fb(vec2(p.x*60.,p.y*34.-t*7.)))*mov;
 float spray=step(.86,n(vec2(p.x*190.,p.y*120.-t*30.)))*smoothstep(.09,0.,abs(inside+.02))*mov;
 col+=vec3(.95,1.,1.)*(foam*.95+spray*.45);
 /* the line of light */
 float dx=abs(q.x-.5)*s,tip=kav*1.08,on=smoothstep(tip,tip-.05,q.y),o1=1.-smoothstep(0.,.45,open);
 float near=exp(-dx*mix(16.,1.1,lit))*mix(on,1.,lit);
 col*=mix(near*lit*1.15,1.,smoothstep(.1,.8,open));
 float fl=.85+.15*n(vec2(t*14.,q.y*5.));
 col+=(vec3(1.)*smoothstep(.0035,.0008,dx)+vec3(.55,.75,1.)*exp(-dx*70.)*.8+vec3(.2,.4,1.)*exp(-dx*13.)*.32)*on*o1*fl;
 float td=length(vec2(dx,q.y-tip));col+=vec3(.8,.9,1.)*exp(-td*26.)*(1.-step(1.04,tip))*step(.001,kav);
 col+=vec3(1.,.98,.9)*exp(-dx*7.)*mov*.28*o1;
 /* the dive: the painting gives way to deep blue with rays coming from the light */
 vec2 r=(q-vec2(.5,.45))*vec2(s,1.);float an=atan(r.y,r.x),l=length(r);
 float ray=.5+.5*sin(an*13.+sin(an*5.+t*.7)*2.+t*.5);ray*=.5+.5*sin(an*31.-t*1.4);
 vec3 dv=mix(vec3(.01,.03,.14),vec3(.04,.22,.6),exp(-l*2.6))+vec3(.3,.6,1.)*ray*.28*exp(-l*1.3)+vec3(.9,.96,1.)*exp(-l*11.)*1.1;
 col=mix(col,dv,deep);col+=(h(gl_FragCoord.xy+fract(t))-.5)*.035;
 gl_FragColor=vec4(col,1.);}`.replace(/cl0\(/g,'sat(').replace('float h(','float sat(float x){return clamp(x,0.,1.);}\nfloat h(');
let gl,U,cv,W,h,fly=[],man,sun,page,words=[],raf=0,t0=0,slow=0,over=0,started=0,run=0;
const load=(n,ms)=>new Promise(r=>{const i=new Image();i.alt='';i.fetchPriority='high';setTimeout(()=>r(null),ms);i.onload=()=>(i.decode?i.decode():Promise.resolve()).then(()=>r(i),()=>r(i));i.onerror=()=>r(null);i.src='img/show/'+n+'.webp'+V});
function shader(img){
  gl=cv.getContext('webgl',{alpha:false,antialias:false});if(!gl)return false;
  const P=gl.createProgram();for(const [k,s] of [[gl.VERTEX_SHADER,VS],[gl.FRAGMENT_SHADER,FS]]){const o=gl.createShader(k);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS)){console.warn(gl.getShaderInfoLog(o));return false}gl.attachShader(P,o)}
  gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS))return false;gl.useProgram(P);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const a=gl.getAttribLocation(P,'a');gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,2,gl.FLOAT,false,0,0);
  gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());for(const [k,v] of [[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,k,v);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,img);
  U={};for(const k of ['R','t','open','zoom','kav','lit','deep'])U[k]=gl.getUniformLocation(P,k);return true}
function size(){W=S.clientWidth;h=S.clientHeight;S.style.setProperty('--w',Math.round(Math.min(W*.6,h*.62))+'px');
  if(gl){const k=Math.min(devicePixelRatio||1,1.5,1500/Math.max(W,h));cv.width=W*k;cv.height=h*k;gl.viewport(0,0,cv.width,cv.height)}
  if(man){const a=man.naturalWidth/man.naturalHeight,mw=Math.max(W,h*a)*1.02;man.style.width=mw+'px';man.k=[mw,mw/a]}
  fly.forEach(f=>{const a=f.e.naturalWidth/f.e.naturalHeight,b=Math.min(W*.6,h*.62);f.w=a>1?b*1.15:b*.82;f.h=f.w/a;f.e.style.width=f.w+'px'});
  lay()}
/* the site's name: its words start huge, one under the other, then turn upright and land exactly on the page's own title.
   a: middle of the word in the show, b: its middle on the page, r: how far it turns, k: how much it shrinks */
function lay(){const el=[...D.querySelectorAll('#home h1 [data-w]')];if(!el.length)return;
  if(!words.length)words=el.map(s=>{const e=D.createElement('span');e.className='word'+(s.classList.contains('ar')?' ar':'');e.textContent=s.textContent;S.insertBefore(e,S.querySelector('button'));return{e}});
  words.forEach(w=>w.e.style.fontSize='100px');const main=Math.max(...words.filter(w=>!w.e.classList.contains('ar')).map(w=>w.e.offsetWidth)),big=Math.min(W*.86/main,h*.27/90)*100;
  const fs=words.map(w=>w.e.classList.contains('ar')?big*.5:big),lh=fs.map(f=>f*.84),sum=lh.reduce((a,b)=>a+b);let y=(h-sum)/2;
  words.forEach((w,i)=>{const b=el[i].getBoundingClientRect();w.e.style.fontSize=fs[i]+'px';w.w=w.e.offsetWidth;w.hh=w.e.offsetHeight;w.k=parseFloat(getComputedStyle(el[i]).fontSize)/fs[i];w.a=[W/2,y+lh[i]/2];y+=lh[i];w.b=[b.left+b.width/2,b.top+b.height/2]})}
function draw(t){
  const open=ss(0,1,(t-T.sea)/T.open),dive=cl((t-T.fly)/3),home=ss(T.home,T.end-.1,t);
  if(gl&&t<T.flash+.9){gl.uniform2f(U.R,cv.width,cv.height);gl.uniform1f(U.t,t);gl.uniform1f(U.open,open);gl.uniform1f(U.zoom,(1.12-.12*open)*Math.exp(Math.pow(dive,1.5)*2.6));gl.uniform1f(U.kav,Math.pow(cl(t/.85),1.7));gl.uniform1f(U.lit,ss(.7,1.35,t));gl.uniform1f(U.deep,ss(.12,.62,dive));gl.drawArrays(gl.TRIANGLES,0,3)}
  fly.forEach((f,i)=>{const u=(t-T.fly-i*T.gap)/T.life;if(u<=0||u>=1){f.e.style.opacity=0;return}
    const s=.035*Math.exp(u*4.9),x=f.x*(W*.3+f.w*.33)*s,y=f.y*h*.3*s-h*.05*(1-u);
    f.e.style.opacity=ss(0,.16,u)*(1-ss(.93,1,u));f.e.style.zIndex=Math.round(10+s*100);
    f.e.style.transform=`translate3d(${x-f.w/2}px,${y-f.h/2}px,0) scale(${s}) perspective(900px) rotateY(${-f.x*26}deg) rotateZ(${f.x*f.y*5}deg)`});
  if(man){const u=cl((t-T.man)/T.arrive),s=u?.03*Math.exp(Math.log(1/.03)*(1-Math.pow(1-u,1.7)))*(1+.05*Math.max(0,t-T.man-T.arrive)):0,[mw,mh]=man.k,hx=.505*mw,hy=.145*mh;
    /* grows out of the light in the middle; ends covering the screen */
    const ex=(W-mw)/2+hx,ey=Math.min(hy,h*.24),cx=W/2+(ex-W/2)*u,cy=h*.45+(ey-h*.45)*u*u;man.style.opacity=ss(0,.2,u);man.style.zIndex=60;
    man.style.transform=`translate3d(${cx-hx*s}px,${cy-hy*s}px,0) scale(${s})`;
    const g=Math.max(0,t-T.man),fl=ss(T.flash,T.flash+.85,t),r=mw*.0021*s+fl*fl*Math.hypot(W,h)/28;sun.style.opacity=ss(.1,.6,g)*(.55+.45*fl);sun.style.zIndex=61;sun.style.transform=`translate3d(${cx}px,${cy}px,0) scale(${r*(1+.05*Math.sin(t*9))})`}
  page.style.opacity=ss(T.flash+.4,T.flash+.85,t)*(1-home);page.style.zIndex=62;S.querySelector('button').style.opacity=1-home;
  if(home>0){S.querySelector('.bg').style.opacity=0;cv.style.opacity=0;if(man)man.style.opacity=0;sun.style.opacity=0}
  words.forEach((w,i)=>{const u=cl((t-T.word-i*T.step)/.42),v=ss(0,1,(t-T.home-i*.05)/.7),k=(1+(w.k-1)*v)*(1+1.9*Math.pow(1-u,3)),x=w.a[0]+(w.b[0]-w.a[0])*v,y=w.a[1]+(w.b[1]-w.a[1])*v;
    w.e.style.zIndex=70;w.e.style.opacity=ss(0,.6,u);w.e.style.transform=`translate3d(${x-w.w/2}px,${y-w.hh/2}px,0) rotate(${-90*v}deg) scale(${k})`});
  const d=D.querySelectorAll('#home [data-in]'),q=t-T.home;d.forEach((e,i)=>{const u=out((q-.12*i)/.7);e.style.transform=u<1?`translateY(${(1-u)*70}px)`:'';e.style.opacity=u<1?u:''});
}
function clear(){D.querySelectorAll('#home [data-in]').forEach(e=>{e.style.transform=e.style.opacity=''})}
function stop(){if(over)return;over=1;run++;cancelAnimationFrame(raf);clear();try{sessionStorage.setItem('hm-show',1)}catch{}
  const a=S.animate&&started&&S.dataset.t<T.end?S.animate([{opacity:1},{opacity:0}],{duration:260,fill:'both'}):null,z=()=>{H.classList.remove('opening');S.innerHTML='';if(gl){const x=gl.getExtension('WEBGL_lose_context');x&&x.loseContext()}gl=null;fly=[];words=[];man=null;removeEventListener('resize',size);if(a)a.cancel()};
  a?a.onfinish=z:z()}
function tick(now){if(over)return;if(!t0)t0=now;let t=(now-t0)/1000;const last=+S.dataset.t||0;if(t-last>.12){if(++slow>14)return stop();t0+=(t-last-.033)*1000;t=last+.033}  /* a stall or a hidden tab pauses the show instead of skipping part of it */
  S.dataset.t=t;if(t>=T.end)return stop();draw(t);raf=requestAnimationFrame(tick)}
window.opening=async function(manual){
  if(gl||started&&!over)return;const me=++run;over=0;started=0;t0=0;slow=0;S.dataset.t=0;H.classList.add('opening');
  S.innerHTML='<div class="bg"></div><canvas></canvas><div class="sun"></div><div class="page"></div><button type="button">'+(H.lang==='he'?'דילוג':'Skip')+'</button>';
  cv=S.querySelector('canvas');sun=S.querySelector('.sun');page=S.querySelector('.page');S.onclick=stop;
  const sea=load('sea',4000),m=load('man',6500),pics=FLY.map(f=>load(f[0],4500));
  const img=await sea;if(me!==run||over)return;if(!img)return stop();
  let ok=false;try{ok=shader(img)}catch{}if(!ok)gl=null;
  /* waits a little for the rest, then goes on with what has arrived */
  const rest=Promise.all([m,D.fonts?Promise.all(['900 80px Heebo','500 80px Ruhl'].map(f=>D.fonts.load(f,'אבגA'))).catch(()=>0):0,...pics]);await Promise.race([rest,new Promise(r=>setTimeout(r,2500))]);
  if(D.readyState==='loading')await new Promise(r=>D.addEventListener('DOMContentLoaded',r,{once:true}));if(me!==run||over)return;
  const got=await Promise.all([m,...pics].map(p=>Promise.race([p,Promise.resolve(null)].map((x,i)=>i?new Promise(r=>setTimeout(r,0,null)):x))));if(me!==run||over)return;
  if(!got[0])return stop();man=got[0];man.className='man';S.insertBefore(man,sun);
  fly=FLY.map((f,i)=>({e:got[i+1],x:f[1],y:f[2]})).filter(f=>f.e);fly.forEach(f=>{f.e.className='fly';S.insertBefore(f.e,man)});
  scrollTo({top:0,behavior:'instant'});size();addEventListener('resize',size);started=1;
  if(manual){S.dataset.ready=1;window.showAt=draw}else raf=requestAnimationFrame(tick)};
addEventListener('keydown',e=>{if(H.classList.contains('opening')&&['Escape','Enter',' ','Tab'].includes(e.key)){e.preventDefault();stop()}},true);
if(H.classList.contains('opening'))window.opening(/[?&]frame/.test(location.search));
}
