import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { runInNewContext } from "node:vm";

const script = readFileSync(new URL("../public/pages.js", import.meta.url), "utf8");

function openPage(path, hrefs = []) {
  const links = hrefs.map((href) => ({
    href,
    getAttribute() { return this.href; },
    setAttribute(_, value) { this.href = value; },
  }));
  const window = {};
  let loaded;
  runInNewContext(script, {
    location: new URL(path, "https://tripofisch.com"), window, URL, URLSearchParams,
    document: { querySelectorAll: () => links },
    addEventListener: (_, callback) => { loaded = callback; },
  });
  loaded();
  return { ...window.pages, links };
}

test("bare Rhine reading page loads Rhine files and preserves its region in links", () => {
  const page = openPage("/sturgeon/rhine-meuse/assumptions.html", ["check.html#budget", "editor/?region={region}", "/sturgeon/"]);
  assert.equal(page.region, "rhine-meuse");
  assert.equal(page.data("current"), "https://tripofisch.com/sturgeon/rhine-meuse/data/rhine-meuse/current/");
  assert.deepEqual(page.links.map((a) => a.href), ["check.html?region=rhine-meuse#budget", "editor/?region=rhine-meuse", "/sturgeon/"]);
});

test("Bay route alias resolves to the full region ID", () => {
  const page = openPage("/sturgeon/bay-delta/check.html");
  assert.equal(page.region, "sf-bay-delta");
  assert.equal(page.data(""), "https://tripofisch.com/sturgeon/bay-delta/data/sf-bay-delta/");
});

test("explicit query region takes precedence over the deployment path", () => {
  const page = openPage("/sturgeon/rhine-meuse/check.html?region=columbia", ["references.html#flow"]);
  assert.equal(page.region, "columbia");
  assert.equal(page.links[0].href, "references.html?region=columbia#flow");
});

test("empty query still infers the path and other regional routes work", () => {
  assert.equal(openPage("/sturgeon/columbia/assumptions.html?region=").region, "columbia");
  assert.equal(openPage("/sturgeon/sf-bay-delta/assumptions.html").region, "sf-bay-delta");
});

test("unscoped and local reading pages retain the default", () => {
  for (const path of ["/assumptions.html", "/sturgeon/assumptions.html", "/preview/assumptions.html"]) {
    const page = openPage(path, ["check.html"]);
    assert.equal(page.region, "sf-bay-delta");
    assert.equal(page.links[0].href, "check.html");
  }
});
