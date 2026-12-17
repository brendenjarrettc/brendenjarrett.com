const motion = document.querySelector('#motion');
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const canvas = document.querySelector('.corridor canvas');
const ctx = canvas.getContext('2d');
const hall = new Image();
let timer;
function effect() {
  clearTimeout(timer);
  ctx.clearRect(0,0,canvas.width,canvas.height);
  const on = !reduce.matches && localStorage.getItem('fx') !== 'off';
  motion.textContent = on ? 'FX ON' : 'FX OFF';
  motion.disabled = reduce.matches;
  motion.setAttribute('aria-pressed',String(on));
  if (!on || !hall.naturalWidth || document.hidden) return;
  // Smear narrow strips of the actual background, leaving text and controls alone.
  function tear() {
    const w = canvas.width = canvas.clientWidth;
    const h = canvas.height = canvas.clientHeight;
    const scale = Math.max(w/hall.width,h/hall.height);
    const x = (w-hall.width*scale)*(matchMedia('(max-width:800px)').matches && document.body.classList.contains('home') ? .83 : .5);
    const y = (h-hall.height*scale)*.49;
    const band = Math.random()*h;
    for(let j=0;j<16;j++){
      const top = Math.floor(band+Math.random()*72);
      ctx.save();
      ctx.beginPath();
      ctx.rect(0,top,w,2+Math.random()*11);
      ctx.clip();
      ctx.drawImage(hall,x+Math.random()*105-52,y,hall.width*scale,hall.height*scale);
      ctx.drawImage(canvas,Math.floor(w*.7),top,3,8,w*.68,top,w*.22,8);
      ctx.restore();
    }
    timer=setTimeout(effect,165);
  }
  timer=setTimeout(tear,4200+Math.random()*5300);
}
hall.onload=effect;
hall.src='/tape/hall.webp';
motion.onclick=()=>{localStorage.setItem('fx',motion.textContent==='FX ON'?'off':'on');effect()};
reduce.onchange=effect;
document.addEventListener('visibilitychange',effect);
effect();

const screenBox=document.querySelector('#screen');
const movie=document.querySelector('#movie');
function intent(event, extra){
  (window.dataLayer ||= []).push({event,...extra});
}
const framed=parent!==window;
function stopBar(){
  if(framed){
    const bar=parent.document.querySelector('#bj-bandcamp');
    if(bar) bar.src=bar.src; // Reset the cross-origin player to silence it and retain its controls.
  }
}
document.querySelectorAll('[data-film],.vid-play').forEach(btn=>{
  const id=btn.dataset.film || btn.dataset.yt;
  const card=btn.closest('.vid');
  if(card){
    card.id=btn.id || 'clip-'+id;
    btn.removeAttribute('id');
    const copy=document.createElement('button');
    copy.className='copy';
    copy.textContent='Copy link';
    copy.onclick=async()=>{
      const link=location.origin+location.pathname+'#'+card.id;
      try {await navigator.clipboard.writeText(link); copy.textContent='Copied';}
      catch {prompt('Copy this address',link)}
    };
    card.append(copy);
    if(location.hash==='#'+card.id) card.scrollIntoView();
  }
  btn.onclick=e=>{
    e.stopPropagation();
    stopBar();
    const frame=document.createElement('iframe');
    frame.title=btn.ariaLabel || 'Olympus Mons';
    frame.src='https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&playsinline=1';
    frame.allow='autoplay; fullscreen';
    movie.replaceChildren(frame);
    document.querySelector('#direct').href='https://www.youtube.com/watch?v='+id;
    screenBox.showModal();
    intent('video_open',{video_id:id});
  };
});
document.querySelector('#close').onclick=()=>screenBox.close();
screenBox.onclose=()=>movie.replaceChildren();
document.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey||e.ctrlKey||e.repeat||screenBox.open||e.target!==document.body)return;
  if(/^[1-5]$/.test(e.key))document.querySelectorAll('.site-nav li a')[Number(e.key)-1].click();
  if(e.key==='Enter'){e.preventDefault();document.querySelector('[data-film]')?.click();}
});
const platforms=document.querySelector('.platforms');
if(platforms){
  const details=document.createElement('details');
  details.innerHTML='<summary>Other platforms · Artist profiles</summary>';
  platforms.previousElementSibling.replaceWith(details);
  details.append(platforms);
  platforms.querySelectorAll('img').forEach(img=>img.replaceWith(img.alt+' ↗'));
}
document.addEventListener('click',e=>{
  const a=e.target.closest('a');
  if(!a)return;
  if(a.href.includes('/@brendenjarrett'))intent('follow_click',{destination:a.href});
  else if(a.hostname==='brendenjarrett.bandcamp.com'||a.closest('.platforms')){
    intent('streaming_click',{release_slug:location.pathname.split('/')[2]||'quailentime',placement:a.closest('.platforms')?'profiles':a.closest('.tracks')?'tracklist':'feature',destination:a.href});
  }
});
if(sessionStorage.getItem('returnFocus')){
  sessionStorage.removeItem('returnFocus');
  document.querySelector('.open-album,.bj-listen')?.focus();
}
const brief=document.querySelector('#brief');
if(brief)brief.onclick=()=>{
  const field=document.querySelector('#message');
  if(!field.value)field.value='Track and timestamps:\nChannel link:\nMonetization:\nDeadline:\n';
  field.focus();
};
const demo=document.querySelector('#demo');
if(demo)demo.onclick=()=>{
  stopBar();
  const audio=new AudioContext();
  const phase=document.querySelector('#phase');
  demo.disabled=true;
  phase.textContent='Dry';
  const impulse=audio.createBuffer(1,audio.sampleRate*2,audio.sampleRate);
  const samples=impulse.getChannelData(0);
  for(let i=0;i<samples.length;i++)samples[i]=(Math.random()*2-1)*Math.exp(-7*i/samples.length);
  const room=audio.createConvolver();
  room.buffer=impulse;
  room.connect(audio.destination);
  for(const delay of [0,1]){
    const t=audio.currentTime+delay, tone=audio.createOscillator(), gain=audio.createGain();
    tone.frequency.setValueAtTime(680,t);
    tone.frequency.exponentialRampToValueAtTime(80,t+.1);
    gain.gain.setValueAtTime(.25,t);
    gain.gain.exponentialRampToValueAtTime(.0001,t+.16);
    tone.connect(gain).connect(delay?room:audio.destination);
    tone.start(t);tone.stop(t+.17);
  }
  setTimeout(()=>phase.textContent='Corridor',1000);
  setTimeout(()=>{audio.close();demo.disabled=false;phase.textContent=''},3200);
};
for(const [id, slug, title] of [['olympus','closing-the-shuttle-doors','Closing the Shuttle Doors'],['martian','heretic','Heretic']]){
  const card=document.getElementById(id);
  if(!card)continue;
  const next=document.createElement('a');
  next.href='https://brendenjarrett.bandcamp.com/track/'+slug;
  next.textContent='Next · '+title+' ↗';
  card.append(next);
}
