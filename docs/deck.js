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
    toggleMenu(false);
    toggle.focus();
  }
});

const keys = document.querySelector('.keys');
if (keys) {
  const image = document.querySelector('.screen img');
  const caption = document.querySelector('figcaption');
  const render = document.documentElement.lang === 'ru' ? 'Рендер на ПК' : 'Desktop render';
  const buttons = [...keys.querySelectorAll('button')];
  keys.hidden = false;
  for (const button of buttons) {
    button.onclick = () => {
      for (const other of buttons) other.setAttribute('aria-pressed', String(other === button));
      image.src = `/images/${button.dataset.shot}.png`;
      image.alt = `DeckDuo — ${button.title}`;
      caption.textContent = `${button.title} · ${render}`;
    };
  }
  keys.addEventListener('keydown', event => {
    const index = buttons.indexOf(event.target);
    if (/^[0-6]$/.test(event.key) && !event.ctrlKey && !event.altKey && !event.metaKey) {
      buttons[Number(event.key)].focus();
      buttons[Number(event.key)].click();
    }
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      const step = event.key === 'ArrowLeft' ? -1 : 1;
      const selected = buttons[(index + step + buttons.length) % buttons.length];
      selected.focus();
      selected.click();
    }
  });
}
