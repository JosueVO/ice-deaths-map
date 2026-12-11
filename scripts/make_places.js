// Builds places.json for the "How close is this to you?" search.
// Usage: npm install zipcodes && node make_places.js <path to node_modules/zipcodes/lib/codes.js> <out.json>
// Data: the zipcodes npm package (BSD license), built from federalgovernmentzipcodes.us.
// Each city gets the median position of its ZIP codes; each ZIP points to its city.
const [, , codesPath, outPath] = process.argv;
const fs = require('fs');
const { codes } = require(require('path').resolve(codesPath));

const median = a => { const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const title = s => s.toLowerCase().replace(/\b([a-z])/g, c => c.toUpperCase()).replace(/\bMc([a-z])/g, (m, c) => 'Mc' + c.toUpperCase());

const byCity = new Map();
for (const z of Object.values(codes)) {
  if (z.country !== 'US' || !z.city || !z.state) continue;
  const lat = +z.latitude, lng = +z.longitude;
  if (!lat || !lng) continue;
  const key = z.state + '|' + title(z.city);
  if (!byCity.has(key)) byCity.set(key, { lats: [], lngs: [], zips: [] });
  const c = byCity.get(key); c.lats.push(lat); c.lngs.push(lng); c.zips.push(z.zip);
}

const cities = [], zips = {};
[...byCity.entries()].sort((a, b) => a[0].localeCompare(b[0])).forEach(([key, c], i) => {
  const [st, name] = key.split('|');
  // Drop ZIPs far from the city's median (bad coordinates in the source), then re-take the median.
  const mLat = median(c.lats), mLng = median(c.lngs);
  const keep = c.lats.map((la, j) => Math.abs(la - mLat) < 2 && Math.abs(c.lngs[j] - mLng) < 2);
  const lat = median(c.lats.filter((_, j) => keep[j])), lng = median(c.lngs.filter((_, j) => keep[j]));
  cities.push([name, st, +lat.toFixed(3), +lng.toFixed(3)]);
  c.zips.forEach((z, j) => { if (keep[j]) zips[z] = i; });
});

fs.writeFileSync(outPath, JSON.stringify({ cities, zips }));
console.log(`${cities.length} cities, ${Object.keys(zips).length} ZIP codes -> ${outPath} (${(fs.statSync(outPath).size / 1024).toFixed(0)} KB)`);
