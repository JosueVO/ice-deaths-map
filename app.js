{
/* Optional street-map tiles. Left off on purpose: a tile server would see which area a visitor
   searched, and the page promises that nothing typed leaves the browser. If you ever turn tiles on,
   also add the tile host to img-src in the Content-Security-Policy line of index.html, or they won't load.
   Example: 'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png' */
const TILE_URL = '';

/* Photos from the images/ folder, set in the CSV's photo column. Set this to false to hide every
   photo (each card then leads with the person's written profile alone). */
const SHOW_PHOTOS = true;

const $ = s => document.querySelector(s);

// If the libraries in vendor/ didn't load (for example, the folder wasn't uploaded), say so instead of showing a blank map.
if (!window.L || !window.Papa || !window.topojson) {
  $('#status').textContent = 'The map could not start because its code files did not load. Check that the vendor folder is uploaded next to index.html.';
  throw new Error('Missing vendor/ scripts');
}
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmtDate = iso => new Date(iso + 'T12:00:00').toLocaleDateString('en-US', {month:'long', day:'numeric', year:'numeric'});
const fmtDay = iso => new Date(iso + 'T12:00:00').toLocaleDateString('en-US', {month:'long', day:'numeric'});
const fmtMonth = ym => new Date(ym + '-15T12:00:00').toLocaleDateString('en-US', {month:'long', year:'numeric'});
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const US = [[24.4,-125],[49.5,-66.9]], TX = [[25.8,-106.7],[36.6,-93.5]];
const NO_STORY = 'No family statement or profile of';
// Each pin's clickable area is bigger than the dot you see: 24px with a mouse, 32px on touch screens.
const HIT = matchMedia('(pointer: coarse)').matches ? 32 : 24;

// "Filter the map" starts folded on every screen, so the map comes before its controls.

const map = L.map('map', {zoomSnap:.25, minZoom:2, attributionControl:true}).fitBounds(US);
map.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>');
if (TILE_URL) L.tileLayer(TILE_URL, {attribution:'&copy; OpenStreetMap contributors &copy; CARTO', maxZoom:18}).addTo(map);

const STATES = {AL:'Alabama',AK:'Alaska',AZ:'Arizona',AR:'Arkansas',CA:'California',CO:'Colorado',CT:'Connecticut',DE:'Delaware',
  DC:'District of Columbia',FL:'Florida',GA:'Georgia',HI:'Hawaii',ID:'Idaho',IL:'Illinois',IN:'Indiana',IA:'Iowa',KS:'Kansas',
  KY:'Kentucky',LA:'Louisiana',ME:'Maine',MD:'Maryland',MA:'Massachusetts',MI:'Michigan',MN:'Minnesota',MS:'Mississippi',
  MO:'Missouri',MT:'Montana',NE:'Nebraska',NV:'Nevada',NH:'New Hampshire',NJ:'New Jersey',NM:'New Mexico',NY:'New York',
  NC:'North Carolina',ND:'North Dakota',OH:'Ohio',OK:'Oklahoma',OR:'Oregon',PA:'Pennsylvania',RI:'Rhode Island',
  SC:'South Carolina',SD:'South Dakota',TN:'Tennessee',TX:'Texas',UT:'Utah',VT:'Vermont',VA:'Virginia',WA:'Washington',
  WV:'West Virginia',WI:'Wisconsin',WY:'Wyoming',PR:'Puerto Rico',GU:'Guam',VI:'U.S. Virgin Islands',AS:'American Samoa',
  MP:'Northern Mariana Islands'};
const TERRITORIES = new Set(['PR','GU','VI','AS','MP']);
// Names the map file uses where they differ from STATES.
const SHAPE_NAME = {MP:'Commonwealth of the Northern Mariana Islands', VI:'United States Virgin Islands'};
const nameOf = ab => STATES[ab] || ab;
const shapes = new Map();

let rows = [], months = [], selected = null, timer = null, groups = new Map();
const layer = L.layerGroup().addTo(map);

function ring() {
  // Spread people who share one location into a small ring, recomputed per zoom.
  for (const g of groups.values()) {
    // Far enough apart that neighbors' clickable areas barely overlap.
    const n = g.length, r = n > 1 ? Math.max(HIT * 0.42, HIT * n * 0.13) : 0;
    const base = map.latLngToLayerPoint(g[0].ll);
    g.forEach((row, i) => {
      const a = 2 * Math.PI * i / n - Math.PI / 2;
      row.marker.setLatLng(map.layerPointToLatLng(base.add([r * Math.cos(a), r * Math.sin(a)])));
    });
  }
}
map.on('zoomend', ring);

function visible() {
  const showC = $('#fCustody').checked, showO = $('#fOp').checked;
  const cutoff = months[+$('#month').value], st = $('#fState').value;
  return rows.filter(r => (r.type === 'custody' ? showC : showO) && r.date_of_death.slice(0, 7) <= cutoff && (!st || r.state === st));
}

// The map follows the filters. The list of names always shows everyone.
function render() {
  const vis = visible();
  layer.clearLayers();
  vis.forEach(r => layer.addLayer(r.marker));
  if (selected) selected.marker.getElement()?.classList.add('on');
  $('#monthLabel').textContent = 'Through ' + fmtMonth(months[+$('#month').value]);
  $('#count').textContent = `Showing ${vis.length} of ${rows.length}`;
}

function renderNames() {
  let html = '', year = '';
  rows.forEach(r => {
    if (r.year !== year) { year = r.year; html += `<li class="yr"><h3>${esc(year)}</h3></li>`; }
    html += `<li><button type="button" data-id="${esc(r.id)}">`
      + `<span class="nm"><span class="dot${r.type === 'operation' ? ' op' : ''}"></span>${esc(r.name)}</span>`
      + `<small>${esc([r.country, r.age && 'age ' + r.age].filter(Boolean).join(', '))}</small>`
      + `<small>${esc(fmtDay(r.date_of_death))}, ${esc(r.city)}, ${esc(nameOf(r.state))}</small></button></li>`;
  });
  $('#names').innerHTML = html;
}

// When the "No official cause made public" label shows, don't repeat it in the text.
function causeText(r) {
  let t = r.reported_cause || '';
  if (r.cause_status === 'not released') t = t.replace(/^Not made public;?\s*/i, '');
  return t.charAt(0).toUpperCase() + t.slice(1);
}

function show(r, pan) {
  selected?.marker.getElement()?.classList.remove('on');
  selected = r;
  r.marker.getElement()?.classList.add('on');
  document.querySelectorAll('.names button.on').forEach(b => b.classList.remove('on'));
  document.querySelectorAll(`.names button[data-id="${CSS.escape(r.id)}"]`).forEach(b => b.classList.add('on'));
  const op = r.type === 'operation';
  const inName = r.city && r.place_name.includes(r.city);
  const where = nameOf(r.state) + (TERRITORIES.has(r.state) ? ' (U.S. territory)' : '');
  const place = [r.place_name, [inName ? '' : r.city, where].filter(Boolean).join(', ')].filter(Boolean).join(inName ? ', ' : ', ');
  const src = [r.source_1, r.source_2].filter(u => /^https?:\/\//.test(u))
    .map((u, i) => `<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(op ? 'News source ' + (i + 1) : i ? 'ICE detainee death report' : 'ICE notice')}</a>`).join('<br>');
  // Photo on top when there is one (see SHOW_PHOTOS), then who the person was, in their written profile.
  const pic = SHOW_PHOTOS && /^(images\/|https:\/\/)[^\s"'<>]+$/i.test(r.photo || '') ? r.photo : '';
  const noPhoto = SHOW_PHOTOS ? '<p class="meta nopic">No public photo</p>' : '';
  $('#card').innerHTML =
    (pic ? `<figure class="photo"><img src="${esc(pic)}" alt="Photo of ${esc(r.name)}" loading="lazy">`
      + (r.photo_credit ? `<figcaption>Photo: ${esc(r.photo_credit)}</figcaption>` : '') + `</figure>` : '')
    + `<span class="tag"><span class="dot${op ? ' op' : ''}"></span>${op ? 'Died during an enforcement operation' : 'Died in ICE custody'}</span>`
    + `<h3>${esc(r.name)}</h3>`
    + `<p class="meta who">${esc([r.age && 'Age ' + r.age, r.country].filter(Boolean).join(', '))}</p>`
    + (pic ? '' : noPhoto)
    + (r.profile ? `<p class="profile">${esc(r.profile)}</p>`
      + (/^https?:\/\//.test(r.profile_source || '') ? `<small class="psrc"><a href="${esc(r.profile_source)}" target="_blank" rel="noopener noreferrer">Profile source</a></small>` : '') : '')
    + `<div class="sect"><h4>When and where</h4><p>${esc(fmtDate(r.date_of_death))}</p><p>${esc(place)}</p>`
      + (r.how_died ? `<p>${esc(r.how_died)}.</p>` : '') + `</div>`
    + (r.reported_cause ? `<div class="sect"><h4>Reported cause of death</h4>`
      + (r.cause_status === 'not released' ? `<span class="nr">No official cause made public</span>` : '')
      + (causeText(r) ? `<p>${esc(causeText(r))}.</p>` : '')
      + `<small>Source: ${esc(r.cause_source)}`
      + (/^https?:\/\//.test(r.cause_link || '') ? `, <a href="${esc(r.cause_link)}" target="_blank" rel="noopener noreferrer">read more</a>` : '')
      + `</small></div>` : '')
    + (r.cause_dispute ? `<div class="accounts"><div><h4>What others say</h4>${esc(r.cause_dispute)}</div></div>` : '')
    + (r.official_account || r.other_account ? `<div class="accounts">`
      + (r.official_account ? `<div><h4>Official account</h4>${esc(r.official_account)}</div>` : '')
      + (r.other_account ? `<div><h4>Other accounts</h4>${esc(r.other_account)}</div>` : '') + `</div>` : '')
    + (src ? `<p class="src">${src}</p>` : '');
  $('#card .photo img')?.addEventListener('error', e => {
    e.target.closest('figure').remove();
    $('#card .who')?.insertAdjacentHTML('afterend', noPhoto);
  });
  if (pan) map.setView(r.ll, Math.max(map.getZoom(), 6), {animate: !reduced});
}

// Any name button outside the map (the names list, the lists of what isn't known) opens that person's card.
document.addEventListener('click', e => {
  const b = e.target.closest('.names button[data-id], .unknown button[data-id]');
  const r = b && rows.find(x => x.id === b.dataset.id);
  if (r) { show(r, true); $('#map').scrollIntoView({behavior: reduced ? 'auto' : 'smooth', block:'center'}); }
});
['#fCustody', '#fOp', '#month'].forEach(s => $(s).addEventListener('input', render));
$('#fState').addEventListener('change', () => {
  const st = $('#fState').value, shape = shapes.get(SHAPE_NAME[st] || nameOf(st));
  shapes.forEach(l => l.getElement()?.classList.toggle('on', l === shape));
  render();
  const pts = rows.filter(r => r.state === st).map(r => r.ll);
  const bounds = !st ? L.latLngBounds(US) : shape ? shape.getBounds().extend(L.latLngBounds(pts)) : L.latLngBounds(pts);
  const opts = {padding:[24, 24], maxZoom:8};
  reduced ? map.fitBounds(bounds, opts) : map.flyToBounds(bounds, {...opts, duration:.8});
});
const pickState = v => { $('#fState').value = v; $('#fState').dispatchEvent(new Event('change')); };
$('#tx').addEventListener('click', () => pickState('TX'));
$('#us').addEventListener('click', () => pickState(''));
$('#play').addEventListener('click', () => {
  const s = $('#month'), b = $('#play');
  if (timer) { clearInterval(timer); timer = null; b.textContent = 'Play'; return; }
  if (+s.value >= +s.max) s.value = 0;
  b.textContent = 'Pause'; render();
  timer = setInterval(() => {
    if (+s.value >= +s.max) { clearInterval(timer); timer = null; b.textContent = 'Play'; return; }
    s.value = +s.value + 1; render();
  }, reduced ? 120 : 450);
});

/* "How close is this to you?" City names come from cities.json (GeoNames), loaded only
   when someone starts typing. Nothing typed here leaves the page. */
const nearLayer = L.layerGroup().addTo(map);
let cities = null, citiesLoading = null;
const norm = s => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
  .replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim()
  .replace(/^st /, 'saint ').replace(/^ste /, 'sainte ').replace(/^ft /, 'fort ').replace(/^mt /, 'mount ');
const loadCities = () => citiesLoading ??= fetch('cities.json')
  .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
  .then(list => cities = list.map(([name, st, lat, lng]) => ({name, st, lat, lng, n: norm(name)})));
const STATE_BY_NAME = Object.fromEntries(Object.entries(STATES).map(([ab, nm]) => [norm(nm), ab]));
const stateCode = s => { const t = s.trim(); return STATES[t.toUpperCase()] ? t.toUpperCase() : STATE_BY_NAME[norm(t)] || ''; };

function splitPlace(q) {
  // "Austin, TX", "Austin TX", "Austin, Texas" or just "Austin".
  if (q.includes(',')) {
    const i = q.lastIndexOf(','), st = stateCode(q.slice(i + 1));
    if (st) return {city: q.slice(0, i), st};
  }
  const words = q.trim().split(/\s+/);
  for (let k = Math.min(3, words.length - 1); k >= 1; k--) {
    const st = stateCode(words.slice(-k).join(' '));
    if (st) return {city: words.slice(0, -k).join(' '), st};
  }
  return {city: q.replace(/,\s*$/, ''), st: ''};
}

function miles(a, b) {
  const R = 3958.8, rad = Math.PI / 180;
  const dLat = (b.lat - a.lat) * rad, dLng = (b.lng - a.lng) * rad;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * rad) * Math.cos(b.lat * rad) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}
const fmtMi = d => d < 1 ? 'less than a mile' : `${Math.round(d).toLocaleString('en-US')} mile${Math.round(d) === 1 ? '' : 's'}`;

$('#city').addEventListener('focus', () => loadCities().catch(() => {}), {once:true});
$('#city').addEventListener('input', async () => {
  const q = $('#city').value;
  if (q.trim().length < 2) { $('#cityList').innerHTML = ''; return; }
  await loadCities().catch(() => {});
  if (!cities) return;
  const {city, st} = splitPlace(q), n = norm(city || q);
  const hits = cities.filter(c => c.n.startsWith(n) && (!st || c.st === st)).slice(0, 8);
  $('#cityList').innerHTML = hits.map(c => `<option value="${esc(c.name)}, ${esc(c.st)}">`).join('');
});

// Labels and the city pin shrink when zoomed out and grow back when zoomed in.
// When the line is too short to hold its distance label, the label hides (the miles are in the text above the map).
let nearState = null;
function fitLabels() {
  const z = map.getZoom(), el = map.getContainer();
  el.style.setProperty('--lab', (z <= 3 ? 11 : z <= 4 ? 12 : z <= 5 ? 13 : 14) + 'px');
  el.style.setProperty('--pin', z <= 3 ? .6 : z <= 4 ? .75 : z <= 5 ? .9 : 1);
  const px = nearState ? map.latLngToContainerPoint(nearState.here).distanceTo(map.latLngToContainerPoint(nearState.end)) : 999;
  el.classList.toggle('neartight', px < 80);
  nearLayer.eachLayer(l => { const t = l.getTooltip && l.getTooltip(); if (t) t.update(); });
}
map.on('zoomend', fitLabels);

function clearNear() {
  nearState = null;
  map.getContainer().classList.remove('neartight');
  nearLayer.clearLayers();
  $('#nearLead').innerHTML = '';
  $('#nearMore').innerHTML = '';
  $('#nearClear').hidden = true;
}
$('#nearClear').addEventListener('click', () => { clearNear(); $('#city').value = ''; $('#city').focus(); });

// After a search, bring the key sentence and the map under it into view.
const toResult = () => $('#nearLead').scrollIntoView({behavior: reduced ? 'auto' : 'smooth', block:'start'});

function placeLine(r) {
  // Custody pins sit at the last detention facility; many people died later in a hospital.
  const when = fmtDate(r.date_of_death);
  return r.type === 'operation'
    ? `died during an enforcement operation in ${r.city}, ${nameOf(r.state)}, on ${when}`
    : `was held in ICE custody at ${r.place_name}${r.city && !r.place_name.includes(r.city) ? ` in ${r.city}` : ''}, ${nameOf(r.state)}, and died on ${when}`;
}

function showNear(c) {
  // Search everyone the map can show with the current type and time filters, in any state.
  if ($('#fState').value) { $('#fState').value = ''; shapes.forEach(l => l.getElement()?.classList.remove('on')); render(); }
  const pool = visible().map(r => ({r, d: miles(c, {lat: +r.lat, lng: +r.lng})})).sort((a, b) => a.d - b.d);
  clearNear();
  $('#nearClear').hidden = false;
  const label = `${c.name}, ${c.st}`;
  if (!pool.length) { $('#nearLead').innerHTML = '<p>No one matches the current filters. Turn both types back on under "Filter the map" to search everyone.</p>'; toResult(); return; }
  const near = pool[0], here = L.latLng(c.lat, c.lng);
  L.marker(here, {icon: L.divIcon({className:'here', html:'<i></i>', iconSize:[16,16]}), keyboard:false, zIndexOffset:1000})
    .bindTooltip(esc(label), {permanent:true, direction:'top', offset:[0,-10], className:'hereTip'}).addTo(nearLayer);
  // A dotted line that draws itself from the city to the nearest pin, then shows the distance.
  const end = near.r.ll;
  nearState = {here, end};
  const line = L.polyline([here, here], {className:'nearline', interactive:false}).addTo(nearLayer);
  fitLabels();
  const finish = () => {
    line.setLatLngs([here, end]);
    line.bindTooltip(fmtMi(near.d), {permanent:true, direction:'center', className:'distTip'}).openTooltip();
    fitLabels();
  };
  let started = false;
  const drawLine = () => {
    if (started || !nearLayer.hasLayer(line)) return;
    started = true;
    if (reduced) return finish();
    const t0 = performance.now(), dur = 1100;
    const step = now => {
      if (!nearLayer.hasLayer(line)) return;
      const k = Math.min(1, (now - t0) / dur), e = 1 - (1 - k) ** 3;
      line.setLatLngs([here, L.latLng(here.lat + (end.lat - here.lat) * e, here.lng + (end.lng - here.lng) * e)]);
      k < 1 ? requestAnimationFrame(step) : finish();
    };
    requestAnimationFrame(step);
  };
  const within = m => pool.filter(p => p.d <= m).length;
  const n100 = within(100), n250 = within(250);
  $('#nearLead').innerHTML =
    `<p>The nearest death on this map to <b>${esc(label)}</b> is about ${esc(fmtMi(near.d))} away: <button type="button" class="lnk" data-near="${esc(near.r.id)}">${esc(near.r.name)}</button>`
    + `${near.r.age ? ', ' + esc(near.r.age) : ''}, who ${esc(placeLine(near.r))}.</p>`;
  $('#nearMore').innerHTML =
    `<p>Of the people on this map, ${n100} ${n100 === 1 ? 'is' : 'are'} pinned within 100 miles of ${esc(c.name)}, and ${n250} within 250 miles.</p>`
    + `<p class="fine">Distances are straight-line, measured to the pin: the detention facility for deaths in custody, an approximate spot for deaths during operations.</p>`
    + `<p>Next closest:</p><ul class="more">` + pool.slice(1, 5).map(p =>
        `<li><button type="button" data-near="${esc(p.r.id)}">${esc(p.r.name)} <small>${esc(fmtMi(p.d))}</small></button></li>`).join('') + `</ul>`;
  show(near.r, false);
  toResult();
  // Frame the city with the five nearest pins, but stay zoomed out enough to see state lines.
  const opts = {padding:[48, 48], maxZoom:7};
  const b = L.latLngBounds([here, ...pool.slice(0, 5).map(p => p.r.ll)]);
  if (reduced) { map.fitBounds(b, opts); drawLine(); return; }
  // Start drawing once the map has finished moving (with a fallback in case it barely moves).
  map.once('moveend', drawLine);
  setTimeout(drawLine, 1200);
  map.flyToBounds(b, {...opts, duration:.8});
}

['#nearLead', '#nearMore'].forEach(s => $(s).addEventListener('click', e => {
  const b = e.target.closest('[data-near]');
  const r = b && rows.find(x => x.id === b.dataset.near);
  if (r) show(r, true);
}));

$('#nearForm').addEventListener('submit', async e => {
  e.preventDefault();
  const q = $('#city').value.trim();
  if (!q) { $('#city').focus(); return; }
  if (!cities) $('#nearLead').innerHTML = '<p>Loading the city list…</p>';
  try { await loadCities(); } catch { $('#nearLead').innerHTML = '<p>The city list did not load. Check your connection and search again.</p>'; toResult(); return; }
  const {city, st} = splitPlace(q), n = norm(city);
  let hits = cities.filter(c => c.n === n && (!st || c.st === st));
  if (!hits.length && st) hits = cities.filter(c => c.n === norm(q));
  if (hits.length === 1) return showNear(hits[0]);
  const pick = hits.length ? hits : cities.filter(c => c.n.startsWith(n) && (!st || c.st === st));
  clearNear();
  $('#nearClear').hidden = false;
  $('#nearLead').innerHTML = pick.length
    ? `<p>${hits.length ? 'Which one?' : `No exact match for "${esc(q)}". Did you mean:`}</p><ul class="more">`
      + pick.slice(0, 8).map((c, i) => `<li><button type="button" data-city="${i}">${esc(c.name)}, ${esc(c.st)}</button></li>`).join('') + `</ul>`
    : `<p>No U.S. city called "${esc(q)}" is in the list. Try the nearest larger city, with its state.</p>`;
  $('#nearLead').querySelectorAll('[data-city]').forEach(b => b.addEventListener('click', () => {
    const c = pick[+b.dataset.city]; $('#city').value = `${c.name}, ${c.st}`; showNear(c);
  }));
  toResult();
});

// Counts in the header and the lists of what isn't known, from the data itself.
function counts() {
  const n = t => rows.filter(t).length;
  document.querySelectorAll('.nTotal').forEach(el => el.textContent = rows.length);
  $('#nCustody').textContent = n(r => r.type === 'custody');
  $('#nOp').textContent = n(r => r.type === 'operation');
  const list = (sel, countSel, test) => {
    const who = rows.filter(test);
    $(countSel).textContent = who.length;
    $(sel).innerHTML = who.map(r => `<li><button type="button" data-id="${esc(r.id)}">`
      + `<span class="nm"><span class="dot${r.type === 'operation' ? ' op' : ''}"></span>${esc(r.name)}</span></button></li>`).join('');
  };
  list('#noCause', '#nNoCause', r => r.cause_status === 'not released');
  list('#noStory', '#nNoStory', r => (r.profile || '').includes(NO_STORY));
}

Promise.all([
  fetch('states-10m.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }),
  fetch('deaths.csv').then(r => { if (!r.ok) throw new Error(r.status); return r.text(); }),
]).then(([topo, csv]) => {
  L.geoJSON(topojson.feature(topo, topo.objects.states), {
    interactive:false, style:{className:'state'},
    onEachFeature:(f, l) => shapes.set(f.properties.name, l),
  }).addTo(map);
  rows = Papa.parse(csv, {header:true, skipEmptyLines:true}).data
    .filter(r => r.lat && r.lng && r.date_of_death)
    .sort((a, b) => a.date_of_death.localeCompare(b.date_of_death));
  rows.forEach(r => {
    r.ll = L.latLng(+r.lat, +r.lng);
    r.marker = L.marker(r.ll, {
      icon: L.divIcon({className:'pin ' + (r.type === 'operation' ? 'operation' : 'custody'), html:'<i></i>', iconSize:[HIT, HIT]}),
      title: r.name, keyboard:true, riseOnHover:true,
    }).on('click', () => show(r, false));
    const key = (+r.lat).toFixed(3) + ',' + (+r.lng).toFixed(3);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(r);
  });
  const first = rows[0].date_of_death.slice(0, 7), last = rows.at(-1).date_of_death.slice(0, 7);
  for (let d = new Date(first + '-15'); ; d.setMonth(d.getMonth() + 1)) {
    const ym = d.toISOString().slice(0, 7); months.push(ym); if (ym >= last) break;
  }
  $('#month').max = months.length - 1; $('#month').value = months.length - 1;
  const perState = {};
  rows.forEach(r => perState[r.state] = (perState[r.state] || 0) + 1);
  $('#fState').insertAdjacentHTML('beforeend', Object.entries(perState)
    .sort((a, b) => b[1] - a[1] || nameOf(a[0]).localeCompare(nameOf(b[0])))
    .map(([ab, n]) => `<option value="${esc(ab)}">${esc(nameOf(ab))}${TERRITORIES.has(ab) ? ' (territory)' : ''} (${n})</option>`).join(''));
  ring(); counts(); renderNames(); render();
  $('#status').textContent = `Data through ${fmtDate(rows.at(-1).date_of_death)}.`;
}).catch(err => {
  $('#status').textContent = 'The map data did not load. If you opened this page straight from a folder, run a local server in that folder (see README) and open it through http://localhost.';
  console.error(err);
});
}
