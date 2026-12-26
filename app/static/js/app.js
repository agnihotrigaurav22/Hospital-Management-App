const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const all = (q, from = document) => [...from.querySelectorAll(q)];

/* Ask before anything that can't be taken back. */
all('form[data-ask]').forEach(f => f.addEventListener('submit', e => { if (!confirm(f.dataset.ask)) e.preventDefault(); }));

/* Arrow keys move between tabs. */
function arrows(tabs, pick) {
  tabs.forEach((t, i) => t.addEventListener('keydown', e => {
    const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
    if (!step) return;
    e.preventDefault();
    let n = i;
    do n = (n + step + tabs.length) % tabs.length; while (tabs[n].disabled && n !== i);
    tabs[n].focus(); pick(tabs[n]);
  }));
}

/* The lobby. One painted line runs from the way in to each door. */
const corridor = document.getElementById('corridor');
if (corridor) {
  const svg = corridor.querySelector('svg'), doors = all('.door', corridor), NS = 'http://www.w3.org/2000/svg';
  const paths = doors.map(d => { const p = document.createElementNS(NS, 'path'); p.setAttribute('stroke', d.dataset.colour); svg.append(p); return p; });
  const walker = document.createElementNS(NS, 'circle'); walker.setAttribute('r', 12); walker.setAttribute('class', 'walker'); walker.setAttribute('visibility', 'hidden'); svg.append(walker);
  let walk = 0, chosen = -1;

  function lay() {
    const box = corridor.getBoundingClientRect(), n = doors.length, narrow = innerWidth <= 680, gap = 17, bend = 22;
    doors.forEach((d, i) => {
      const f = (narrow ? d : d.querySelector('.frame')).getBoundingClientRect();
      if (narrow) {
        const x = 8 + (n - 1 - i) * gap, y = f.top - box.top + f.height / 2, end = f.left - box.left;
        paths[i].setAttribute('d', `M${x} 30V${y - bend}Q${x} ${y} ${x + bend} ${y}H${end}`);
      } else {
        const x = f.left - box.left + f.width / 2, top = f.bottom - box.top, y = top + 42 + i * gap;
        paths[i].setAttribute('d', `M${-box.left} ${y}H${x - bend}Q${x} ${y} ${x} ${y - bend}V${top}`);
      }
    });
    if (chosen >= 0) place(1);
  }
  function place(t) { const p = paths[chosen], at = p.getPointAtLength(Math.max(0, p.getTotalLength() - 24) * t); walker.setAttribute('cx', at.x); walker.setAttribute('cy', at.y); }
  function pick(door) {
    chosen = doors.indexOf(door);
    corridor.classList.add('picked'); walker.setAttribute('visibility', 'visible');
    doors.forEach((d, i) => { const on = i === chosen; d.setAttribute('aria-selected', on); d.tabIndex = on ? 0 : -1; paths[i].classList.toggle('on', on); document.getElementById(d.getAttribute('aria-controls')).classList.toggle('on', on); });
    svg.insertBefore(paths[chosen], walker);
    cancelAnimationFrame(walk);
    if (calm) return place(1);
    const start = performance.now(), time = 650 + paths[chosen].getTotalLength() * .5;
    (function step(t) { const k = Math.min(1, Math.max(0, (t - start) / time)); place(k < .5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2); if (k < 1) walk = requestAnimationFrame(step); })(start);
  }
  doors.forEach(d => d.addEventListener('click', () => pick(d))); arrows(doors, pick);
  lay(); document.fonts.ready.then(lay); new ResizeObserver(lay).observe(corridor);
  if (!calm) paths.forEach((p, i) => { const l = p.getTotalLength(); p.animate([{ strokeDasharray: `${l} ${l}`, strokeDashoffset: l }, { strokeDasharray: `${l} ${l}`, strokeDashoffset: 0 }], { duration: 900, delay: i * 110, easing: 'cubic-bezier(.4,0,.2,1)', fill: 'backwards' }); });
  document.getElementById('dept1').classList.add('on');
  setTimeout(() => { if (chosen < 0) pick(doors[0]); }, calm ? 0 : 1300);
}

/* Booking: a day, then a time. */
const book = document.getElementById('book');
if (book && document.getElementById('confirm')) {
  const days = all('.days button', book), button = document.getElementById('confirm');
  const pick = d => {
    days.forEach(x => { x.setAttribute('aria-selected', x === d); const p = document.getElementById(x.getAttribute('aria-controls')); if (p) p.hidden = x !== d; });
    document.getElementById('date').value = d.dataset.date;
    all('[name=time]', book).forEach(r => { r.checked = false; }); button.disabled = true; button.textContent = 'Pick a time';
  };
  days.forEach(d => d.addEventListener('click', () => pick(d))); arrows(days, pick);
  book.addEventListener('change', e => { if (e.target.name === 'time') { button.disabled = false; button.textContent = `Book ${e.target.nextElementSibling.textContent}`; } });
  pick(days.find(d => !d.disabled));
}

/* Prescription rows */
const meds = document.getElementById('meds');
if (meds) {
  document.getElementById('addmed').addEventListener('click', () => { const row = document.getElementById('med').content.firstElementChild.cloneNode(true); row.classList.add('new'); meds.append(row); row.querySelector('input').focus(); });
  meds.addEventListener('click', e => {
    if (e.target.matches('[data-remove]')) return e.target.closest('.med').remove();
    if (!e.target.matches('.when button')) return;
    e.target.setAttribute('aria-pressed', e.target.getAttribute('aria-pressed') !== 'true');
    const group = e.target.parentElement;
    group.querySelector('input').value = all('button', group).map(b => b.getAttribute('aria-pressed') === 'true' ? 1 : 0).join('');
  });
}

/* A day off clears its hours, a working day starts at nine to five. */
all('[data-day]').forEach(c => c.addEventListener('change', () => { const [from, to] = all('input[type=time]', c.closest('div')); from.value = c.checked ? '09:00' : ''; to.value = c.checked ? '17:00' : ''; }));

/* Front desk: who is in this half hour? */
const who = document.getElementById('who');
if (who) {
  all('button.cell').forEach(b => {
    b.title = b.dataset.who;
    b.addEventListener('click', () => {
      who.querySelector('h2').textContent = b.dataset.who;
      for (const k of ['when', 'why', 'phone']) who.querySelector(`.d-${k}`).textContent = b.dataset[k];
      const form = who.querySelector('form'); form.hidden = !b.dataset.cancel; form.action = b.dataset.cancel; who.showModal();
    });
  });
  who.addEventListener('click', e => { if (e.target === who || e.target.matches('[data-close]')) who.close(); });
}
