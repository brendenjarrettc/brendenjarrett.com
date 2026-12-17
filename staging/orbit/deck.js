const rows = [...document.querySelectorAll('.bank button')];
const notes = [
  document.querySelector('#note').textContent,
  'Four pieces for acoustic instruments and synthesizers. The sound slowly degrades as the memories slip away.',
  'A collection of lost, deleted and unfinished songs. These demos survived the loss of a year and a half of work.',
  'A small town under the stars. Sweeping reverbs and experimental synthesizers stretch the skyline into a galaxy.',
  'A first transmission in four parts. Beats, ambience, piano and guitar under a misprinted sky.',
  'Two instrumental pieces from 2018, framed by a monolith against the twilight sky of southern Utah.'
];
const cover = document.querySelector('.cover');
let selected = 0;
function selectRecord(index) {
  selected = (index + rows.length) % rows.length;
  const item = rows[selected];
  const name = item.querySelector('strong').textContent;
  rows.forEach(row => row.setAttribute('aria-pressed', row === item));
  document.querySelector('#record').textContent = name;
  document.querySelector('#note').textContent = notes[selected];
  document.querySelector('.play').href = '/sci-fi/listen/?p=' + encodeURIComponent(item.dataset.path);
  document.querySelector('.notes').href = cover.href = item.dataset.path;
  cover.firstElementChild.src = item.dataset.art;
  cover.firstElementChild.alt = name;
  document.querySelector('output').textContent = '0' + (selected+1) + ' / 06';
}
rows.forEach((row,i) => row.onclick = () => {
  selectRecord(i);
  if (cover.getBoundingClientRect().top < 0 || document.querySelector('#record').getBoundingClientRect().top < 0)
    document.querySelector('.console').scrollIntoView();
});
document.querySelector('#prev').onclick = () => selectRecord(selected-1);
document.querySelector('#next').onclick = () => selectRecord(selected+1);
selectRecord(0);
