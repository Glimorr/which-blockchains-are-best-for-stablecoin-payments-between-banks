(()=>{
'use strict';
const $=(s,p=document)=>p.querySelector(s), all=(s,p=document)=>Array.from(p.querySelectorAll(s)), root=document.documentElement;
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
const state={fit:0,step:0,replay:0,net:0,direction:1,fee:0,angle:0,paused:reduced.matches,open:false};
const emit=()=>document.dispatchEvent(new Event('atlas-redraw'));
const set=(s,v)=>$(s).textContent=v;
const clamp=(v)=>Math.min(Math.max(v,0),1);
const press=(s,el)=>all(s).forEach(b=>b.setAttribute('aria-pressed',String(b===el)));
const animate=(el,cls='stage-in')=>{
 if(!el||state.paused)return;
 el.classList.remove(cls);void el.offsetWidth;el.classList.add(cls)
};
const bind=(s,cb)=>all(s).forEach((el,i)=>el.addEventListener('click',()=>{press(s,el);cb(el,i);emit()}));
let requested=false, initialized=false;
function posters(){
 for(const e of all('.fallback-art')){
  if(e.querySelector('img'))continue;
  const image=new Image(731,731);image.alt='';image.loading='lazy';
  image.src='assets/stills/rail-'+e.dataset.art+'.webp';e.append(image)
 }
}
document.addEventListener('atlas-fallback',posters);
function startWebGL(){
 if(requested||state.paused)return;
 requested=true;
 setTimeout(()=>{if(!root.classList.contains('gl'))posters()},1750);
 import('./rail.js?v=optics4').then(m=>m.mountAtlas(state)).catch(()=>{root.classList.remove('gl');root.classList.add('no-gl');posters()})
}
function motion(pause){
 // Keep the reader's place when the pinned track collapses or reappears.
 let anchor=null,top=0,walk=0;
 if(initialized&&state.paused!==pause){
  const threshold=innerHeight*.4;
  const active=sections.find(s=>s.getBoundingClientRect().bottom>threshold)||sections.at(-1);
  if(active===journey){
   const more=$('.wrap>details',journey);
   anchor=more.getBoundingClientRect().top<innerHeight*.66?more:sceneTrack;
   if(anchor===sceneTrack)walk=state.step;
  }else anchor=active;
  top=anchor.getBoundingClientRect().top;
 }
 state.paused=pause;
 if(pause){root.classList.add("introduced");posters()}
 root.classList.toggle('paused',pause);all('.exhibit').forEach(x=>x.style.removeProperty('--label'));root.classList.toggle('motion',!pause);
 set('#motion-toggle span',pause?'Resume motion':'Pause motion');$('#motion-toggle').setAttribute('aria-pressed',String(pause));
 if(anchor){
  if(!pause&&anchor===sceneTrack&&!journey.classList.contains('unpin')&&top<innerHeight*.3){
   const start=parseFloat(getComputedStyle(sceneTrack).top);
   if(Number.isFinite(start))scrollBy({top:$('.wrap',journey).getBoundingClientRect().top-start+innerHeight*1.05*walk/4,behavior:'instant'});
  }else scrollBy({top:anchor.getBoundingClientRect().top-top,behavior:'instant'});
 }
 initialized=true;
 if(!pause)startWebGL();queue();emit();
}
$('#motion-toggle').onclick=()=>motion(!state.paused);
reduced.addEventListener('change',e=>motion(e.matches));
$('#angle-prev').onclick=()=>{state.angle-=.74;emit()};
$('#angle-next').onclick=()=>{state.angle+=.74;emit()};
const requirements=[
 ['Solana · Ethereum · Stellar','Confirm that both banks can hold and redeem the same asset on the chosen network.',[0,1,2],'Public settlement'],
 ['Canton · Rayls Private Networks','On Rayls, a Private Network connects the banks’ Sovereign ledgers. Check membership rules and auditor access.',[3,4],'Controlled visibility'],
 ['Arc · Rayls Public Chain · Tempo','Identify the fee payer, the asset and its units. Fee design alone cannot rank costs.',[5,4,7],'Stablecoin fees'],
 ['Hedera','The bank trials tested remittances on a distributed ledger. Production use needs separate evidence.',[6],'Remittance prototype']
];
function selectFit(i){
 state.fit=i;
 const [name,detail,keys,lbl]=requirements[i];
 set('#decision-name',name);set('#decision-text',detail);set('#choice-label',lbl);
 all('#network-table tbody tr').forEach((r,j)=>r.classList.toggle('highlight',keys.includes(j)));
 all('.match').forEach((el,j)=>{el.hidden=!keys.includes(j);if(!el.hidden){el.style.setProperty('--i',keys.indexOf(j));animate(el)}});
 animate($('.decision-result'));
}
bind('[data-fit]',(_,i)=>selectFit(i));selectFit(0);
const steps=[
'Agree the payment asset, destination, reference and counterparty before submitting a transaction.',
'Match the transaction identifier to the receipt and the relevant event or instruction.',
'Check the network’s finality rule against the bank’s own policy. An endpoint reports its view of the chain.',
'Reconcile the amount, fee and precision. Use the event identifier to prevent a duplicate credit.',
'Apply the agreed legal terms and redemption conditions to decide whether the obligation is discharged.'
];
const lifeButtons=all('[data-step]');
function step(i){
 if(i===state.step)return;
 state.step=i;press('[data-step]',lifeButtons[i]);
 set('#step-label',$('strong',lifeButtons[i]).textContent);set('#life-result',steps[i]);
 $('.meter').style.setProperty('--through',(i+1)/5);animate($('#step-label'));emit();
}
let lifeManual=null;
bind('[data-step]',(_,i)=>{lifeManual=scrollY;step(i)});
const totals=['23.91','48.79','347.24'],notes=['USDC · transfer A alone.','USDC · transfers A and B combined.','USDC · A, B and C explain the full balance change.'];
function replay(i){
 state.replay=i;set('#replay-total',totals[i]);set('#replay-note',notes[i]);
 all('.transfer').forEach((r,n)=>r.classList.toggle('included',n<=i));
 all('.scales span').forEach((r,n)=>r.classList.toggle('on',n<=i));
 $('#replay-next').disabled=i===2;
 animate($('#replay-total'),'amount-in');emit();
}
$('#replay-next').onclick=()=>replay(Math.min(2,state.replay+1));$('#replay-reset').onclick=()=>replay(0);replay(0);
const fees=[
 ['0.01','0.001008000000021','0.011008000000021','Test USDr · native 18 decimals / token 18 decimals. Test units only.',$('#fee-source').href,'rayls-testnet-payment','rayls-testnet-7d01d9dbed50.json'],
 ['1696.6486598094863835','0.000462','1696.6491218094863835','USDC · native 18 decimals / token 6 decimals. These are two views of the same asset.','https://explorer.arc.io/tx/0xfa9cc4b203a038f94318210078ec845d45bef33fc4ec458add68ad7db1590476','arc-native-payment','arc-mainnet-fa9cc4b203a0.json']
];
bind('[data-fee]',(_,i)=>{
 state.fee=i;const f=fees[i];['payment','fee','debit','note'].forEach((k,j)=>set('#fee-'+k,f[j]));set('#token-scale',i?'6':'18');set('#asset-label',i?'Payment · USDC':'Payment · Test USDr');
 $('#fee-source').href=f[4];$('.fee-watch').dataset.clip=f[5];$('.fee-watch').href='assets/media/'+f[5]+'.mp4';
 $('#balance-link').href=new URL(f[6],$('#balance-link').href).href;
 all('.fee-grid>div').forEach((el,n)=>{el.style.setProperty('--i',n);animate(el)});animate($('.precision-key'),'amount-in')
});
const initial=$('#control-note').textContent;
bind('[data-net]',(_,i)=>{
 state.net=i;set('#control-ratio',i?'4 of 4':'2 of 4');
 set('#control-note',i?'Once the fee paid back to each sender was credited, all four net debits matched the observed balances.':initial);
 set('#correction-label',i?'beneficiary included':'initial calculation');animate($('.control-result'))
});
const route=all('.route li'),original=$('#route-note').textContent;
bind('[data-route]',(_,i)=>{
 state.direction=i?-1:1;
 let selected=route.slice();if(i)selected.reverse();
 $('.route').replaceChildren(...selected);
 selected.forEach((el,n)=>{el.style.setProperty('--i',n);animate(el)});
 set('#route-note',i?'USDr converts back into USDC.e before bridging to Ethereum. Any redemption into fiat is a separate step.':original);
 set('#rayls-direction',i?'Rayls to Ethereum':'Ethereum to Rayls')
});
const filter=$('#network-filter'),query=$('#receipt-search'),rows=all('#receipt-table tbody tr'),receiptBox=$('.receipts');
const hay=rows.map(row=>(row.textContent+' '+$('a',row).title).toLowerCase());
function search(){
 const q=query.value.trim().toLowerCase();let count=0;
 rows.forEach((row,i)=>{row.hidden=!!((filter.value&&filter.value!==row.dataset.network)||(q&&!hay[i].includes(q)));if(!row.hidden)count++});
 set('#record-count',count+' of 33 records'+(!count?' · No matches':''));
 all('.bar').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.env===filter.value)));
 receiptBox.scrollTop=0;emit()
}
filter.onchange=search;query.oninput=search;
all('.bar').forEach((b,i)=>{b.style.setProperty('--i',i);b.onclick=()=>{filter.value=filter.value===b.dataset.env?'':b.dataset.env;search();animate($('#record-count'))}});
$('#filter-reset').onclick=()=>{filter.value='';query.value='';search()};
const player=$('#theatre-player'),poster=$('#theatre-poster'),modal=$('#viewer'),mp=$('#viewer-player'),well=$('.image-well'),img=$('#full-image');
const records=new Map(all('.media-record').map(el=>{
 const b=$('button',el),v=b.dataset.video.split('/').pop().replace('.mp4','');return [v,{...b.dataset,key:v,links:all('a',el)}]
}));
let current,back;
function cue(key,play=false){
 current=records.get(key);
 player.pause();player.hidden=true;player.removeAttribute('src');player.removeAttribute('poster');player.load();
 poster.hidden=false;poster.src=current.poster;poster.alt=current.label+' · original recording still';
 set('#theatre-title',current.label);set('#theatre-note',current.caption);$('#theatre-original').href=current.video;$('#theatre-image').href=current.poster;
 press('[data-cue]',$('[data-cue="'+key+'"]'));
 animate($('.theatre-caption'));
 if(play){
  player.hidden=false;poster.hidden=true;player.poster=current.poster;player.src=current.video;player.setAttribute('aria-label',current.label);
  player.play().catch(()=>{});
 }
}
player.onerror=()=>{if(player.getAttribute('src')){set('#theatre-note','Playback unavailable. Open the original MP4 or still.');poster.hidden=false;player.hidden=true;}};
all('[data-cue]').forEach(b=>b.onclick=()=>cue(b.dataset.cue,true));
$('.theatre-caption .load-video').onclick=()=>{if(!player.hidden&&player.paused){player.currentTime=0;player.play().catch(()=>{})}else cue(current.key,true)};
cue('rayls-testnet-payment');
function show(key,art,title,trigger){
 if(!modal.showModal)return;
 if(!modal.open){back=trigger||document.activeElement;player.pause();modal.showModal()}
 const rec=records.get(key),video=!art;
 mp.pause();mp.removeAttribute('src');mp.removeAttribute('poster');mp.load();mp.hidden=!video;well.hidden=video;
 well.classList.remove('native');img.removeAttribute('src');
 set('#viewer-title',title||rec?.label||'Research figure');
 set('#viewer-text',rec?rec.caption+(video?'':String(art).includes('native-frame')?' · Original recording frame':' · Original viewport capture'):'Original research figure · 1920 × 1080');
 const links=$('.dialog-links');links.replaceChildren();
 function control(text,fn){let btn=document.createElement('button');btn.type='button';btn.textContent=text;btn.onclick=fn;links.appendChild(btn);return btn}
 function link(text,url){let el=document.createElement('a');el.href=url;el.target='_blank';el.rel='noopener';el.textContent=text+' ↗';links.appendChild(el)}
 if(video){mp.src=rec.video;mp.poster=rec.poster;mp.setAttribute('aria-label',rec.label);mp.play().catch(()=>{});link('Original MP4',rec.video)}
 else{
  img.src=art;img.alt=title||rec?.label||'Research figure';well.scrollTop=well.scrollLeft=0;
  const zoom=control('Actual size',e=>toggle(null));
  function toggle(e){
   const r=img.getBoundingClientRect(),x=e?(e.clientX-r.left)/r.width:.5,y=e?(e.clientY-r.top)/r.height:.5;
   const native=well.classList.toggle('native');zoom.textContent=native?'Fit to window':'Actual size';
   well.scrollTop=native?img.naturalHeight*y-well.clientHeight*.5:0;well.scrollLeft=native?img.naturalWidth*x-well.clientWidth*.5:0
  }
  img.onclick=toggle;link('Original image',art);if(rec)control('Play recording',()=>show(key))
 }
 if(rec)rec.links.filter(l=>l.href.endsWith('.png')&&l.href!==new URL(art||'.',location.href).href).forEach(l=>control(l.textContent,()=>show(key,l.href)));
 $('.close-view').focus({preventScroll:true});
}
mp.onerror=()=>{if(mp.hasAttribute('src'))set('#viewer-text','Playback unavailable. Open the original MP4 or recording still below.')};
img.onerror=()=>{if(img.hasAttribute('src'))set('#viewer-text','Preview unavailable. Use the original image link.')};
modal.onclose=()=>{mp.pause();mp.removeAttribute('src');mp.load();img.removeAttribute('src');back?.focus({preventScroll:true})};
$('.close-view').onclick=()=>modal.close();
modal.onclick=e=>{if(e.target===modal){let r=modal.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)modal.close()}};
poster.tabIndex=0;poster.setAttribute('role','button');poster.setAttribute('aria-label','Enlarge recording still');
poster.onclick=()=>show(current.key,current.poster,null,poster);poster.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();poster.click()}};
all('.media-record').forEach(el=>{let b=$('.load-video',el);let k=b.dataset.video.split('/').pop().slice(0,-4);b.onclick=()=>show(k,null,null,b)});
document.addEventListener('click',e=>{
 if(e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||!modal.showModal)return;
 const a=e.target.closest('a');if(!a||a.closest('dialog'))return;
 if(a.dataset.clip){e.preventDefault();show(a.dataset.clip,null,null,a)}
 else if(a.href.endsWith('.png')&&a.href.includes('/assets/')){
  e.preventDefault();let k=Array.from(records.keys()).find(key=>a.href.includes('/'+key+'-')||a.href.endsWith('/'+key+'.png'));
  show(k,a.href,$('img',a)?.alt,a)
 }
});
new IntersectionObserver(([r])=>{if(!r.isIntersecting)player.pause()}).observe(player);
const code=$('pre code');if(code&&navigator.clipboard){let cp=document.createElement('button');cp.id='copy-code';cp.textContent='Copy';cp.onclick=async()=>{try{await navigator.clipboard.writeText(code.textContent.trim());cp.textContent='Copied'}catch{const range=document.createRange();range.selectNodeContents(code);getSelection().removeAllRanges();getSelection().addRange(range);cp.textContent='Selected'}setTimeout(()=>cp.textContent='Copy',2100)};code.parentElement.append(cp)}

const sections=all('main section'),nav=all('.nav nav a'),journey=$('.journey'),sceneTrack=$('.journey .duet'),words=all('.chapter-title');
for(let h of words){
 let i=0;const original=h.textContent;
 const walk=document.createTreeWalker(h,NodeFilter.SHOW_TEXT);let nodes=[];while(walk.nextNode())nodes.push(walk.currentNode);
 for(const n of nodes){
  const out=document.createDocumentFragment();
  for(const part of n.data.split(/(\s+)/)){if(part.trim()){let span=document.createElement('span');span.className='word';span.style.setProperty('--i',i++);span.textContent=part;out.append(span)}else out.append(document.createTextNode(part))}
  n.replaceWith(out)
 }
 if(original!==h.textContent)h.textContent=original
}
let scheduled=false;
function progress(){
 scheduled=false;
 const H=innerHeight,mid=H*.42,y=scrollY,allH=Math.max(1,root.scrollHeight-H);
 root.style.setProperty('--read',String(clamp(y/allH)));
 let active='',reveals=[];
 for(const section of sections){
  const r=section.getBoundingClientRect();
  if(r.top<mid)active=section.id;
  if(!state.paused&&r.top<1.25*H&&r.bottom>-.2*H){
   const x=clamp((H-r.top)/Math.min(H*.41,370));
   reveals.push([section,(1-Math.pow(1-x,3)).toFixed(4)]);
  }
 }
 for(const [section,r] of reveals)if(section.style.getPropertyValue('--reveal')!==r)section.style.setProperty('--reveal',r);
 if(['controls','precision'].includes(active))active='lab';if(active==='recordings')active='archive';
 nav.forEach(a=>{let selected=a.hash==='#'+active;a.classList.toggle('current',selected);if(selected)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});
 if(!state.paused&&!$('details[open]',journey)&&getComputedStyle(sceneTrack).position==='sticky'){
  const r=$('.journey .wrap').getBoundingClientRect(),start=parseFloat(getComputedStyle(sceneTrack).top),progress=clamp((start-r.top)/(H*1.05));
  if(lifeManual!==null&&Math.abs(lifeManual-y)>80)lifeManual=null;
  if(lifeManual===null&&r.top<H*.6&&r.bottom>0)step(Math.floor(progress*4.99));
 }
}
function queue(){if(!scheduled){scheduled=true;requestAnimationFrame(progress)}}
function fit(){
 journey.classList.remove('unpin');
 if(innerWidth<801||innerHeight<690||sceneTrack.offsetHeight>innerHeight-$('.nav').offsetHeight-14)journey.classList.add('unpin');
 queue();emit();
}
addEventListener('scroll',queue,{passive:true});addEventListener('resize',fit,{passive:true});
document.addEventListener('toggle',e=>{if(e.target.tagName==='DETAILS'){state.open=!!$('details[open]');queue();emit()}},true);
root.classList.add('enhanced');motion(state.paused);fit();progress();document.fonts.ready.then(fit);
})();