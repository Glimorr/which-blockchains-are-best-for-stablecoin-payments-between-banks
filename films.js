(()=>{
const all=[...document.querySelectorAll('video')], films=[...document.querySelectorAll('.picture')];
for(const v of all)v.addEventListener('play',()=>all.forEach(other=>{if(other!==v&&!other.paused)other.pause()}));
for(const v of films)v.addEventListener('error',()=>{
 if(v.nextElementSibling?.classList.contains('notice'))return;
 const a=document.createElement('a');a.href=v.src;a.textContent='Playback unavailable. Open the MP4 ↗';a.className='notice';v.after(a);
});
if(!document.body.classList.contains('watch')){
 if('IntersectionObserver'in window){const io=new IntersectionObserver(entries=>entries.forEach(e=>{if(!e.isIntersecting&&e.target!==document.pictureInPictureElement)e.target.pause()}));films.forEach(f=>io.observe(f))}
 return;
}
const v=films[0], links=[...document.querySelectorAll('[data-at]')], chapters=links.filter(a=>a.closest('nav'));
function mark(){const active=chapters.filter(a=>+a.dataset.at<=v.currentTime+.04).at(-1);
 for(const a of links){if(a.dataset.at===active?.dataset.at)a.setAttribute('aria-current','time');else a.removeAttribute('aria-current')}}
let pending;
function seek(t,start){
 if(!Number.isFinite(t)||t<0||t>+chapters.at(-1).dataset.at+20)return;
 if(pending)v.removeEventListener('loadedmetadata',pending);
 pending=()=>{if(t<v.duration)v.currentTime=t;mark()};
 if(v.readyState===0){
  v.addEventListener('loadedmetadata',pending,{once:true});
  v.preload='metadata';
  if(v.networkState!==2)v.load();
 }else pending();
 if(start)v.play().catch(()=>{});
 mark()
}
v.addEventListener('timeupdate',mark);v.addEventListener('seeked',mark);
for(const a of links)a.addEventListener('click',e=>{
 if(e.shiftKey||e.metaKey||e.ctrlKey||e.altKey)return;
 e.preventDefault();history.replaceState(null,'',a.href);
 seek(+a.dataset.at,true);
 if(v.getBoundingClientRect().top<0||v.getBoundingClientRect().bottom>innerHeight)v.scrollIntoView({block:'center',behavior:'instant'});
});
const requested=new URLSearchParams(location.search).get('t');
if(requested!==null&&/^\d+$/.test(requested))seek(Number(requested),false);else mark()
})();