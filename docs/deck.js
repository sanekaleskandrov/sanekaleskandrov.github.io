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

async function demo(preview) {
  const ru = document.documentElement.lang === 'ru';
  const viewer = preview.querySelector('#viewer');
  const lcd = preview.querySelector('.lcd');
  const keys = preview.querySelector('.keys');
  const label = preview.querySelector('strong');
  const zoom = preview.querySelector('.zoom');
  const response = await fetch('/deck.wasm?v=1');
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
  function render(previous) {
    cancelAnimationFrame(animation);
    const start = deck.title();
    const title = decoder.decode(memory.subarray(start, memory.indexOf(0,start)));
    label.textContent = title;
    viewer.querySelector('p').textContent = title + (ru ? ' · Демо интерфейса' : ' · Interface demo');
    lcd.setAttribute('aria-label', (ru ? 'Увеличить экран: ' : 'Enlarge screen: ') + title);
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
    deck.press(codes[key] ?? key.charCodeAt(0));
    clearTimeout(release);
    const buttons = keys.querySelectorAll('[data-key]');
    buttons.forEach(b => b.classList.toggle('pressed',b.dataset.key===key));
    release = setTimeout(() => buttons.forEach(b => b.classList.remove('pressed')),160);
    render(previous);
  }
  render(deck.selected());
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
    Escape:'Esc',Backspace:'Del',Space:'Space',Enter:'Enter',NumpadEnter:'Enter'};
  document.addEventListener('keydown', event => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey ||
        header.classList.contains('open') || event.target.closest('video,#video') ||
        document.querySelector('dialog[open]:not(#viewer)')) return;
    if (!viewer.open && (lcd.getBoundingClientRect().bottom<0 ||
        lcd.getBoundingClientRect().top>innerHeight)) return;
    if (event.key === 'Escape' && viewer.open) return;
    if (['Enter','Space'].includes(event.code) && event.target.closest('button,a')) return;
    const key = aliases[event.code] ?? event.code.match(/^(?:Key([WASDR])|Digit([0-9]))$/)?.[0].slice(-1);
    if (!key || (event.repeat && !'WASD'.includes(key))) return;
    if (['ArrowDown','ArrowUp','Space','Backspace'].includes(event.code) &&
        !viewer.open && !preview.contains(event.target)) return;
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
