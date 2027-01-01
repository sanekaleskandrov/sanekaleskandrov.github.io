const modal = document.querySelector('dialog[aria-labelledby="caption"]');
const shots = document.getElementsByClassName('shot');
const image = modal.querySelector('img');
const [exit, previous, next] = modal.querySelectorAll('button');
let current = 0;
function show(index) {
  current = (index + shots.length) % shots.length;
  const shot = shots[current];
  image.src = shot.href;
  image.alt = shot.querySelector('img').alt;
  modal.querySelector('#caption').textContent =
    `${current + 1} / ${shots.length}  ·  ${shot.querySelector('span').textContent.trim()}`;
}
if (modal.showModal) {
  document.addEventListener('click', event => {
    const shot=event.target.closest('.shot');
    if (!shot) return;
    if (event.ctrlKey || event.shiftKey || event.metaKey || event.altKey) return;
    event.preventDefault();
    show(Array.prototype.indexOf.call(shots,shot));
    modal.showModal();
  });
  previous.onclick = () => show(current - 1);
  next.onclick = () => show(current + 1);
  exit.onclick = () => modal.close();
  modal.onkeydown = event => {
    if (event.key === 'ArrowLeft') show(current - 1);
    if (event.key === 'ArrowRight') show(current + 1);
  };
  modal.onclick = event => { if (event.target === modal) modal.close(); };
  let start;
  image.ontouchstart = event => { start = event.touches[0].clientX; };
  image.ontouchend = event => {
    const dx = event.changedTouches[0].clientX - start;
    if (Math.abs(dx) > 40) show(current + (dx < 0 ? 1 : -1));
  };
}
