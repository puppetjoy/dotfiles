const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync(`${__dirname}/../.config/nest-overview/start.html`, 'utf8');
const timers = new Map();
const images = [];
const visits = [];
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0], {
  Image: class {
    constructor() { images.push(this); }
    removeAttribute(key) { delete this[key]; }
  },
  location: {replace(url) { visits.push(url); }},
  setTimeout(fn, ms) { timers.set(fn, ms); return fn; },
  clearTimeout(fn) { timers.delete(fn); },
});
function advance(ms) {
  assert.equal(timers.size, 1);
  const [[fn, delay]] = timers;
  assert.equal(delay, ms);
  timers.delete(fn);
  fn();
}
// Stalled DNS, then a failed TLS handshake or non-image response, then recovery
advance(15000);
assert.equal(images[0].onload, null);
assert.equal(images[0].src, undefined);
advance(10000);
images[1].onerror();
advance(10000);
assert.deepEqual(visits, []);
assert.match(images[2].src, /^https:\/\/grafana-eagle\.eyrie\/public\/img\/grafana_icon\.svg\?check=/);
images[2].onload();
assert.equal(timers.size, 0);
assert.deepEqual(visits, ['https://grafana-eagle.eyrie/d/nest-overview/nest-overview?kiosk&refresh=1m']);
