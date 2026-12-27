/* תפריט / menu */
const menu=o=>{$('nav').classList.toggle('show',o);$('burger').setAttribute('aria-expanded',o)};
$('burger').onclick=()=>menu(!$('nav').classList.contains('show'));
$('nav').onclick=()=>menu(false);
/* נגישות / accessibility */
const Z=[100,115,130,150], ax={z:0,c:[]};
try{const v=JSON.parse(localStorage.getItem('hm-a11y')||'{}');if(Z[v.z])ax.z=v.z;if(Array.isArray(v.c))ax.c=v.c}catch{}
function access(say){
  root.style.fontSize=ax.z?Z[ax.z]+'%':'';
  document.querySelectorAll('[data-c]').forEach(b=>{const on=ax.c.includes(b.dataset.c);root.classList.toggle(b.dataset.c,on);b.setAttribute('aria-pressed',on)});
  if(say)$('axs').textContent=(root.lang==='he'?'גודל טקסט: ':'Text size: ')+Z[ax.z]+'%';
  try{localStorage.setItem('hm-a11y',JSON.stringify(ax))}catch{}
}
$('opts').onclick=e=>{const b=e.target.closest('button');if(!b)return;
  if(b.dataset.z)ax.z=Math.min(Z.length-1,Math.max(0,ax.z+ +b.dataset.z));
  else if(b.dataset.c)ax.c=ax.c.includes(b.dataset.c)?ax.c.filter(x=>x!==b.dataset.c):[...ax.c,b.dataset.c];
  else if(b.id==='axr'){ax.z=0;ax.c=[]}
  else{$('axp').close();$('axd').showModal();return}
  access(true)};
$('a11y').onclick=()=>$('axp').showModal();$('stmt').onclick=()=>$('axd').showModal();
document.querySelectorAll('.panel').forEach(d=>d.onclick=e=>{if(e.target===d||e.target.closest('.shut'))d.close()});
$('nav').onkeydown=$('burger').onkeydown=e=>{if(e.key==='Escape'){menu(false);$('burger').focus()}};
access();
