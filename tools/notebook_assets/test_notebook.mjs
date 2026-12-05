import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

const script = readFileSync(new URL('./notebook.js', import.meta.url), 'utf8');
const turn = () => new Promise((resolve) => setImmediate(resolve));

// Exercise actual click handlers and rendered content. Network completion is
// controlled independently of click order; no implementation state is exposed.
function workbench() {
  const handlers = new Map();
  const requests = [];
  const items = ['first', 'second', 'third'].map((id) => ({
    dataset: { id, search: id }, hidden: false,
    classList: { toggle(name, value) { if (name === 'is-selected') this.selected = value; } },
    querySelector() { return { textContent: `${id} experiment` }; },
    addEventListener(name, callback) { handlers.set(`${id}:${name}`, callback); },
  }));
  const group = {
    dataset: { track: 'track' }, hidden: false, open: true,
    querySelectorAll() { return items; }, querySelector() { return null; },
  };
  items.forEach((item) => { item.closest = () => group; });
  const attributes = new Map();
  const reader = {
    innerHTML: '<h1>Server-rendered fallback</h1>', scrollTop: 0,
    setAttribute(name, value) { attributes.set(name, value); },
    getAttribute(name) { return attributes.get(name); },
  };
  const search = { value: '', addEventListener() {} };
  const context = {
    location: { hash: '#track-track' },
    fetch(url) {
      return new Promise((resolve, reject) => {
        requests.push({ url, resolve, reject });
      });
    },
    document: {
      getElementById(id) { return id === 'nb-search' ? search : id === 'nb-reader' ? reader : null; },
      querySelectorAll(selector) {
        return selector.includes('nb-tcard') ? [] : selector.includes('nb-group') ? [group] : items;
      },
    },
  };
  vm.runInNewContext(script, context);
  return {
    reader, requests,
    selected: () => items.find((item) => item.classList.selected)?.dataset.id,
    click(id, modifiers = {}) {
      let prevented = false;
      handlers.get(`${id}:click`)({ ...modifiers, preventDefault() { prevented = true; } });
      return prevented;
    },
    async complete(index, id) {
      requests[index].resolve({
        ok: true,
        json: async () => ({ id, title: id, phase: 'track', date: '2026-12-05', status: 'completed',
          method: [], measured: [], results: [], limitations: [] }),
      });
      await turn();
    },
    async fail(index, kind = 'network') {
      if (kind === 'network') requests[index].reject(new Error('offline'));
      else if (kind === 'http') requests[index].resolve({ ok: false, status: 404 });
      else requests[index].resolve({ ok: true, json: async () => { throw new Error('bad JSON'); } });
      await turn();
    },
  };
}

test('the latest selected experiment survives reversed response order', async () => {
  const app = workbench();
  app.click('first');
  app.click('second');
  await app.complete(1, 'second');
  assert.equal(app.selected(), 'second');
  assert.match(app.reader.innerHTML, />second<\/a>/);
  await app.complete(0, 'first');
  assert.equal(app.selected(), 'second');
  assert.match(app.reader.innerHTML, />second<\/a>/);
  assert.doesNotMatch(app.reader.innerHTML, />first<\/a>/);
});

test('a cached selection also supersedes an outstanding request', async () => {
  const app = workbench();
  app.click('first');
  await app.complete(0, 'first');
  app.click('second');
  app.click('first');
  assert.equal(app.requests.length, 2, 'cached record should not be fetched again');
  await app.complete(1, 'second');
  assert.equal(app.selected(), 'first');
  assert.match(app.reader.innerHTML, />first<\/a>/);
  // A superseded response remains useful when that record is selected later.
  app.click('second');
  assert.equal(app.requests.length, 2);
  assert.match(app.reader.innerHTML, />second<\/a>/);
});

test('modified clicks keep ordinary link navigation and the static fallback', () => {
  const app = workbench();
  for (const modifiers of [{ ctrlKey: true }, { metaKey: true }, { shiftKey: true }, { button: 1 }]) {
    assert.equal(app.click('first', modifiers), false);
  }
  assert.equal(app.requests.length, 0);
  assert.match(app.reader.innerHTML, /Server-rendered fallback/);
});

test('an uncached selection replaces the old experiment with a named loading state', async () => {
  const app = workbench();
  app.click('first');
  await app.complete(0, 'first');
  app.click('second');
  assert.equal(app.reader.getAttribute('aria-busy'), 'true');
  assert.match(app.reader.innerHTML, /second experiment/);
  assert.match(app.reader.innerHTML, /role="status"/);
  assert.match(app.reader.innerHTML, /Loading experiment/);
  assert.match(app.reader.innerHTML, /href="second.html"/);
  assert.doesNotMatch(app.reader.innerHTML, />first<\/a>/);
  await app.complete(1, 'second');
  assert.equal(app.reader.getAttribute('aria-busy'), 'false');
  assert.doesNotMatch(app.reader.innerHTML, /Loading experiment/);
});

for (const kind of ['network', 'http', 'json']) {
  test(`${kind} failure names the current experiment and offers its full page`, async () => {
    const app = workbench();
    app.click('second');
    await app.fail(0, kind);
    assert.equal(app.selected(), 'second');
    assert.equal(app.reader.getAttribute('aria-busy'), 'false');
    assert.match(app.reader.innerHTML, /second experiment/);
    assert.match(app.reader.innerHTML, /role="alert"/);
    assert.match(app.reader.innerHTML, /could not be loaded/);
    assert.match(app.reader.innerHTML, /href="second.html"/);
    // Failure is not cached; selecting the record again can recover.
    app.click('second');
    assert.equal(app.requests.length, 2);
    await app.complete(1, 'second');
    assert.match(app.reader.innerHTML, />second<\/a>/);
  });
}

test('a superseded failure cannot replace a newer loading state or its record', async () => {
  const app = workbench();
  app.click('first');
  app.click('second');
  await app.fail(0);
  assert.equal(app.reader.getAttribute('aria-busy'), 'true');
  assert.match(app.reader.innerHTML, /second experiment/);
  assert.match(app.reader.innerHTML, /Loading experiment/);
  await app.complete(1, 'second');
  app.click('third');
  app.click('second');
  await app.fail(2, 'http');
  assert.equal(app.reader.getAttribute('aria-busy'), 'false');
  assert.match(app.reader.innerHTML, />second<\/a>/);
  assert.doesNotMatch(app.reader.innerHTML, /could not be loaded/);
});
