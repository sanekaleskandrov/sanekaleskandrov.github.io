const toggle = document.querySelector('#menu');
const header = toggle.closest('header');
toggle.hidden = false;
header.classList.add('enhanced');
function toggleMenu(open) {
  toggle.setAttribute('aria-expanded', String(open));
  header.classList.toggle('open', open);
}
toggle.onclick = () => toggleMenu(!header.classList.contains('open'));
header.addEventListener('keydown', event => {
  if (event.key === 'Escape' && header.classList.contains('open')) {
    event.stopPropagation();
    toggleMenu(false);
    toggle.focus();
  }
});

const liveRoot = 'https://raw.githubusercontent.com/sanekaleskandrov/Cardputer-Ports/main/store/v2/';
async function catalogue() {
  const res = await fetch(liveRoot+'live/catalog.txt', {cache:'no-cache'});
  if (!res.ok) throw new Error('Catalogue unavailable');
  const [version,...rows] = (await res.text()).trim().split(/\r?\n/);
  if (version!=='DECK3' || rows.length>100) throw new Error('Invalid catalogue');
  return rows.map(line => {
    const fields=line.split('|');
    const [id,title,rev,size,,,total,,,,layout,sha]=fields;
    if (fields.length!==12 || !/^[A-Z0-9_-]{1,8}$/.test(id) || !/^[0-9a-f]{64}$/.test(sha)) return null;
    return {id,title,rev:+rev,size:+size,total:+total,layout,sha};
  }).filter(Boolean);
}
async function syncCards(deck, memory, redraw) {
  const rows=await catalogue();
  const encoder=new TextEncoder();
  for (let start=0; start<rows.length; start+=4) {
    const batch=rows.slice(start,start+4);
    const files=await Promise.allSettled(batch.map(async ({id,sha}) => {
      const res=await fetch(liveRoot+'live/'+id+'.ART?v='+sha);
      if (!res.ok) return;
      const data=new Uint8Array(await res.arrayBuffer());
      if (data.length!==152048) return;
      const hash=new Uint8Array(await crypto.subtle.digest('SHA-256',data));
      if (Array.from(hash,b=>b.toString(16).padStart(2,'0')).join('')===sha) return data;
    }));
    for (const [j,result] of files.entries()) {
      if (!result.value) continue;
      const {id,rev,size,total}=batch[j], i=start+j, ptr=deck.slot(i);
      if (!ptr) continue;
      memory.set(encoder.encode(id+'\0'),ptr);
      memory.set(result.value,ptr+9);
      deck.addCard(i,rev,size,total);
    }
    redraw();
  }
}
async function demo(preview) {
  const ru = document.documentElement.lang === 'ru';
  const viewer = preview.querySelector('#viewer');
  const lcd = preview.querySelector('.lcd');
  const keys = preview.querySelector('.keys');
  const label = preview.querySelector('.stepper strong');
  const zoom = preview.querySelector('.zoom');
  const response = await fetch('/deck.wasm?v=9');
  if (!response.ok) throw new Error(response.statusText);
  const {instance} = await WebAssembly.instantiate(await response.arrayBuffer());
  const deck = instance.exports;
  const now = new Date();
  deck._initialize();
  deck.init(+ru, now.getHours()*60+now.getMinutes(), -now.getTimezoneOffset());
  const contexts = [...preview.querySelectorAll('canvas')].map(c => c.getContext('2d'));
  const frame = contexts[0].createImageData(240,135);
  const decoder = new TextDecoder();
  const memory = new Uint8Array(deck.memory.buffer);
  function draw(fade) {
    const pixels = new Uint16Array(memory.buffer, deck.render(fade), 240*135);
    for (let i=0, j=0; i<pixels.length; i++) {
      const v = pixels[i];
      frame.data[j++] = (v >> 8) & 248;
      frame.data[j++] = (v >> 3) & 252;
      frame.data[j++] = (v << 3) & 248;
      frame.data[j++] = 255;
    }
    for (const ctx of contexts) ctx.putImageData(frame,0,0);
  }
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  let animation, release;
  const clip = document.createElement('video');
  clip.playsInline = true;
  clip.preload = 'none';
  let clipName = '', audio;
  function tickSound(key) {
    if (!deck.volume() || !window.AudioContext) return;
    audio ??= new AudioContext();
    if (audio.state === 'suspended') audio.resume().catch(() => {});
    const t = audio.currentTime;
    const open = key==='Enter' || key==='Space' || /^\d$/.test(key);
    const back = key==='Del' || key==='Esc';
    const length = open || back ? .035 : .017;
    const oscillator = audio.createOscillator(), gain = audio.createGain();
    oscillator.type = 'triangle';
    oscillator.frequency.setValueAtTime(open ? 438 : back ? 940 : 790,t);
    oscillator.frequency.linearRampToValueAtTime(open ? 950 : back ? 430 : 660,t+length);
    gain.gain.setValueAtTime(0,t);
    gain.gain.linearRampToValueAtTime(.009*deck.volume(),t+.0015);
    gain.gain.linearRampToValueAtTime(0,t+length);
    oscillator.connect(gain).connect(audio.destination);
    oscillator.start(t);
    oscillator.stop(t+length);
  }
  function videoFrame() {
    if (!deck.clip()) return;
    if (clip.readyState>=2) for (const ctx of contexts) ctx.drawImage(clip,0,0,240,135);
    if (!clip.paused) animation = requestAnimationFrame(videoFrame);
  }
  clip.onplaying = () => { cancelAnimationFrame(animation); videoFrame(); };
  clip.onended = () => press('Esc');
  clip.onerror = () => { if (deck.clip()) press('Esc'); };
  document.addEventListener('play', event => { if (event.target!==clip) clip.pause(); },true);
  document.addEventListener('visibilitychange', () => { if (document.hidden) clip.pause(); });
  function render(previous) {
    cancelAnimationFrame(animation);
    const start = deck.title();
    const title = decoder.decode(memory.subarray(start, memory.indexOf(0,start)));
    label.textContent = title;
    viewer.querySelector('p').textContent = title + (ru ? ' · Демо интерфейса' : ' · Interface demo');
    lcd.setAttribute('aria-label', (ru ? 'Увеличить экран: ' : 'Enlarge screen: ') + title);
    if (deck.clip()) {
      clip.volume=deck.volume()/10;
      clip.muted=!deck.volume();
      if (clipName!==title) {
        clipName=title;
        clip.src='/video/'+title.toLowerCase();
        document.querySelectorAll('video').forEach(el => el.pause());
        clip.play().catch(() => {});
      } else videoFrame();
      return;
    }
    if (clipName) { clip.pause(); clipName=''; clip.removeAttribute('src'); clip.load(); }
    if (previous === deck.selected() || deck.selected() < 0 || motion.matches) return draw(32);
    const time = performance.now();
    function tick(t) {
      const fade = Math.min(32, Math.max(0, Math.round((t-time)*32/190)));
      draw(fade);
      if (fade < 32) animation = requestAnimationFrame(tick);
    }
    tick(time);
  }
  const codes = {Enter:13, Esc:27, Del:8, Space:32};
  function press(key) {
    const previous = deck.selected();
    if (deck.clip() && (key==='Space'||key==='Enter')) {
      if (clip.paused) clip.play().catch(() => {});
      else clip.pause();
      return;
    }
    deck.press(codes[key] ?? key.charCodeAt(0));
    if (!deck.clip()) tickSound(key);
    clearTimeout(release);
    const buttons = keys.querySelectorAll('[data-key]');
    buttons.forEach(b => b.classList.toggle('pressed',b.dataset.key===key));
    release = setTimeout(() => buttons.forEach(b => b.classList.remove('pressed')),160);
    render(previous);
  }
  render(deck.selected());
  syncCards(deck,memory,()=>{ if (!deck.clip()) render(deck.selected()); })
    .catch(()=>{}); // Offline: keep the bundled preview.
  for (const el of preview.querySelectorAll('canvas,.keys,.stepper,.hint')) el.hidden = false;
  lcd.querySelector('img').hidden = preview.querySelector('.fallback').hidden = true;
  for (const button of preview.querySelectorAll('[data-key]')) {
    button.onclick = event => {
      press(button.dataset.key);
      if (event.detail) button.blur();
    };
  }
  if (viewer.showModal) {
    lcd.onclick = event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey) return;
      event.preventDefault();
      viewer.showModal();
    };
    zoom.onclick = () => viewer.showModal();
    viewer.querySelector('.close').onclick = () => viewer.close();
    viewer.onclick = event => { if (event.target === viewer) viewer.close(); };
  } else zoom.hidden = true;
  const aliases = {ArrowUp:'W',ArrowDown:'S',ArrowLeft:'A',ArrowRight:'D',
    Escape:'Esc',Backspace:'Del',Space:'Space',Enter:'Enter',NumpadEnter:'Enter',Minus:'-',Equal:'+',KeyM:'M'};
  document.addEventListener('keydown', event => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey ||
        header.classList.contains('open') || event.target.closest('video,#video') ||
        document.querySelector('dialog[open]:not(#viewer)')) return;
    if (!viewer.open && (lcd.getBoundingClientRect().bottom<0 ||
        lcd.getBoundingClientRect().top>innerHeight)) return;
    if (event.key === 'Escape' && viewer.open) return;
    if (['Enter','Space'].includes(event.code) && event.target.closest('button,a')) return;
    const key = aliases[event.code] ?? event.code.match(/^(?:Key([WASDRIQE])|Digit([0-9]))$/)?.[0].slice(-1);
    if (!key || (event.repeat && !'WASD'.includes(key))) return;
    if (['ArrowDown','ArrowUp','Space','Backspace'].includes(event.code) &&
        !viewer.open && !deck.clip() && !preview.contains(event.target)) return;
    event.preventDefault();
    press(key);
  });
  for (const surface of preview.querySelectorAll('.handheld,#viewer canvas')) {
    let start;
    surface.addEventListener('touchstart', event => {
      start = event.touches.length===1 ? event.touches[0] : null;
    }, {passive:true});
    surface.addEventListener('touchend', event => {
      if (!start) return;
      const end = event.changedTouches[0];
      const dx = end.clientX-start.clientX;
      const dy = end.clientY-start.clientY;
      start = null;
      if (Math.abs(dx)>40 && Math.abs(dx)>Math.abs(dy)) {
        if (event.cancelable) event.preventDefault();
        press(dx<0?'S':'W');
      }
    });
  }
}
const device = document.querySelector('.preview');
if (device) demo(device).catch(error => console.warn('DeckDuo demo unavailable',error));
const ports=document.querySelector('#downloads + .collection .tiles');
const jumpMenu=document.querySelector('.jump');
async function showNewGames() {
  const ru=document.documentElement.lang==='ru';
  const res=await fetch(liveRoot+'live/games.json',{cache:'no-cache'});
  if (!res.ok) return;
  const element=(tag,text='')=>{
    const node=document.createElement(tag);
    node.textContent=text;
    return node;
  };
  for (const {id,title,sd,shots,cover,sha} of await res.json()) {
    if (!/^[A-Z0-9_-]{1,8}$/.test(id) || !/^[0-9a-f]{64}$/.test(sha)) continue;
    const frames=shots.filter(n=>[1,2,3].includes(n));
    const url='https://github.com/sanekaleskandrov/Cardputer-Ports/tree/main/store/v2/games/'+id;
    const picture=name=>{
      const img=element('img');
      img.alt=title; img.loading='lazy'; img.width=720; img.height=405;
      img.src=name?`${liveRoot}games/${id}/${name}.png?v=${sha}`:'/images/store.png';
      return img;
    };
    if (ports) {
      const hint=sd?(ru?'Нужны данные: ':'Data required: ')+'/Games/'+sd:
                    (ru?'Установка через магазин':'Install via the store');
      const row=element('li'), link=element('a',ru?'Как установить':'Install guide');
      link.href=url;
      row.append(element('strong',title),element('span',hint),link);
      document.querySelector('#downloads ul').append(row);
      const tile=element('a'), info=element('div');
      tile.className='tile'; tile.href=url;
      info.append(element('small',hint),element('h3',title));
      tile.append(picture(cover?'cover':frames[0]),info);
      ports.append(tile);
    }
    if (jumpMenu && frames.length) {
      const sectionID='game-'+id.toLowerCase();
      let grid=document.querySelector('#'+sectionID+' .tiles');
      if (!grid) {
        const section=element('section'), anchor=element('a',title);
        section.className='collection'; section.id=sectionID;
        grid=element('div'); grid.className='tiles'; anchor.href='#'+sectionID;
        section.append(element('h2',title),grid);
        jumpMenu.append(anchor);
        document.querySelector('#content').append(section);
      }
      for (const n of frames) {
        const tile=element('a'), img=picture(n);
        tile.className='tile shot'; tile.href=img.src;
        tile.append(img,element('span',title+' · '+n));
        grid.append(tile);
      }
      if (location.hash==='#'+sectionID) document.getElementById(sectionID).scrollIntoView();
    }
  }
}
if (ports || jumpMenu) showNewGames().catch(()=>{});
