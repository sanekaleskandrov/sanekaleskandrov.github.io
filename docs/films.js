const movie = document.querySelector('#gameplay');
const launcher = document.querySelector('.launcher-film video');
const cues = [...document.querySelectorAll('.chapters [data-cue]')];
const segments = [...document.querySelectorAll('.timeline button')];
const mark = () => {
  const active = cues.findLastIndex(cue => Number(cue.dataset.cue) <= movie.currentTime + 0.001);
  cues.forEach((cue, i) => {
    for (const el of [cue, segments[i]]) {
      if (i === active) el.setAttribute('aria-current','true');
      else el.removeAttribute('aria-current');
    }
  });
};
document.querySelector('.timeline').hidden = false;
for (const el of [...cues, ...segments]) {
  el.onclick = event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    movie.currentTime = Number(el.dataset.cue);
    movie.play().catch(() => movie.focus());
    if (movie.getBoundingClientRect().top < 0) movie.scrollIntoView({block:'center'});
  };
}
movie.addEventListener('timeupdate',mark);
const players = [movie, launcher, document.querySelector('#postal video')];
for (const player of players) {
  player.onplay = () => players.forEach(other => { if (other !== player) other.pause(); });
}
launcher.closest('details').ontoggle = event => { if (!event.target.open) launcher.pause(); };
mark();
