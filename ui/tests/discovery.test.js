import assert from "node:assert/strict";
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { regionalPages } from "../discovery.mjs";

const ui = fileURLToPath(new URL("../", import.meta.url));
const home = "https://tripofisch.com/sturgeon/";
const apps = ["index.html", "validation/index.html", "editor/index.html", "help/index.html"];
const reports = ["assumptions.html", "check.html", "nightly.html", "references.html", "blooms.html", "fishing.html"];
const ids = Object.keys(JSON.parse(readFileSync(join(ui, "public/blocks.json"), "utf8")).regions);

// Exercise the Vite writeBundle function before CI builds the Wasm viewer.
// Use the same registry, report templates and regional features as production.
function fixture(t) {
  const dist = mkdtempSync(join(tmpdir(), "sturgeon-regional-"));
  t.after(() => rmSync(dist, { recursive: true, force: true }));
  function copy(source, path) {
    mkdirSync(dirname(join(dist, path)), { recursive: true });
    copyFileSync(join(ui, source), join(dist, path));
  }
  for (const page of apps) copy(page, page);
  for (const page of [...reports, "blocks.json", "references.json"]) copy("public/" + page, page);
  for (const id of ids) {
    for (const name of ["fishing", "blooms"]) {
      const file = id + "/" + name + ".toml";
      if (existsSync(join(ui, "../regions", file))) copy("../regions/" + file, "region-data/" + file);
    }
  }
  regionalPages(dist);
  return dist;
}

test("every regional page has one first-party tracker, privacy controls and no URL state in analytics", t => {
  const dist = fixture(t);
  for (const page of [...apps, ...reports]) {
    const generic = readFileSync(join(dist, page), "utf8");
    assert.doesNotMatch(generic, /data-website-id|engaged-time\.js/);
    for (const id of ids) {
      const slug = id === "sf-bay-delta" ? "bay-delta" : id;
      const html = readFileSync(join(dist, "regional", slug, page), "utf8");
      const [head, body] = html.split("</head>");
      assert.ok(head.includes('<meta name="fdmr-region" content="' + id + '">'));
      assert.match(head, /<meta name="referrer" content="origin">/);
      const trackers = [...head.matchAll(/<script defer src="\/u\/script\.js"([^>]*)>/g)];
      assert.equal(trackers.length, 1);
      assert.equal(html.match(/data-website-id=/g)?.length, 1);
      for (const [key, value] of Object.entries({
        "website-id": "e683271e-79c6-4a90-a35f-d687b6d03cec", "host-url": "/u",
        domains: "tripofisch.com", "do-not-track": "true", performance: "true",
        "exclude-search": "true", "exclude-hash": "true",
      })) assert.ok(trackers[0][1].includes('data-' + key + '="' + value + '"'), key);
      const engagement = '<script defer src="/assets/engaged-time.js"></script>';
      assert.equal(html.split(engagement).length, 2);
      assert.ok(trackers[0].index < head.indexOf(engagement));
      assert.match(body, /href="https:\/\/tripofisch\.com\/privacy\/" rel="privacy-policy"/);
    }
  }
});

test("regional guides link only supported views and share canonical URLs with search and social cards", t => {
  const dist = fixture(t);
  for (const id of ids) {
    const slug = id === "sf-bay-delta" ? "bay-delta" : id;
    const base = home + slug + "/";
    const read = page => readFileSync(join(dist, "regional", slug, page), "utf8");
    const guide = read("index.md");
    assert.match(guide, /^# .+ · Sturgeon/);
    assert.ok(guide.includes(home + "lab-notebook/index.md"));
    assert.ok(guide.includes("/tree/main/regions/" + id + ")"));
    for (const page of [...apps, ...reports]) {
      const html = read(page);
      // The fish report's inline script checks for a canonical link too.
      // Count only actual <link> elements in the document head.
      const head = html.split("</head>", 1)[0];
      const path = page.replace(/index\.html$/, "");
      const url = path === "references.html" ? home + "bay-delta/references.html"
        : base + (path || (id === "sf-bay-delta" ? "" : "?region=" + id));
      const feature = /^(fishing|blooms)\.html$/.exec(page)?.[1];
      if (feature && !existsSync(join(dist, "region-data", id, feature + ".toml"))) {
        assert.match(head, /name="robots" content="noindex,follow"/);
        assert.ok(!guide.includes(url));
        continue;
      }
      assert.ok(guide.includes("](" + url + ")"), url);
      assert.match(html, /<noscript>.*Explore Sturgeon/s);
      assert.match(head, /name="robots" content="index,follow,/);
      assert.equal(head.match(/<link\b[^>]*\brel="canonical"/gi)?.length, 1, url);
      assert.ok(head.includes('rel="canonical" href="' + url + '"'));
      assert.ok(head.includes('property="og:url" content="' + url + '"'));
      const [subject, crumbs] = JSON.parse(head.match(/<script type="application\/ld\+json">(.+?)<\/script>/)[1])["@graph"];
      assert.equal(subject.url, url);
      assert.equal(crumbs.itemListElement.at(-1).item, url);
      if (!path) assert.ok(head.includes('rel="alternate" type="text/markdown" href="' + base + 'index.md"'));
      assert.ok(!html.includes("{region}"), `Literal {region} left in ${slug}/${page}`);
    }
    const checkHtml = read("check.html");
    assert.ok(!checkHtml.includes("../../cycle-runs.json"), `${slug}/check.html should not reference ../../cycle-runs.json`);
    if (id !== "sf-bay-delta") {
      assert.ok(!checkHtml.includes('href="references.html"'), `${slug}/check.html should link canonical bay-delta references`);
      assert.ok(checkHtml.includes('href="' + home + 'bay-delta/references.html"'), `${slug}/check.html missing canonical references link`);
    }
    if (!existsSync(join(dist, "region-data", id, "blooms.toml"))) {
      assert.ok(!checkHtml.includes('href="blooms.html"'), `${slug}/check.html should not link noindex blooms.html`);
    }
    if (!existsSync(join(dist, "region-data", id, "fishing.toml"))) {
      assert.ok(!checkHtml.includes('href="fishing.html"'), `${slug}/check.html should not link noindex fishing.html`);
    }
  }
});
