// Build static HTML and Markdown for the nine public route prefixes. The
// proxy rewrites the documents. JS, data, worker and tile URLs stay relative.
import { existsSync, readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";

const origin = "https://tripofisch.com";
const home = origin + "/sturgeon/";
const privacy = origin + "/privacy/";
// Match the main site's first-party tracker and opt-out. Only the path matters
// here. Map movement changes #view and scenarios can put IDs in the query.
// Umami removes both before comparing history entries or sending a referrer.
const analytics = '<script defer src="/u/script.js" data-website-id="e683271e-79c6-4a90-a35f-d687b6d03cec" ' +
  'data-host-url="/u" data-do-not-track="true" data-performance="true" ' +
  'data-domains="tripofisch.com" data-exclude-search="true" data-exclude-hash="true"></script>' +
  '<script defer src="/assets/engaged-time.js"></script>';
const disclosure = '<p class="privacy-disclosure">Cookie-free usage analytics · <a href="'+privacy+'" rel="privacy-policy">Privacy</a></p>';
const esc = value => String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const regions = {
  "sf-bay-delta": ["San Francisco Bay–Delta", "Follow the Sacramento from Keswick near Redding, the San Joaquin and their tributaries through the Delta to the Golden Gate."],
  "rhine-meuse": ["Rhine–Meuse delta", "Trace river flow toward Rotterdam, the Zeeland inlets and the North Sea. Explore where fresh and salt water meet."],
  columbia: ["Columbia River estuary", "Follow the lower Columbia and Willamette rivers past Astoria and Chinook to the Pacific."],
  "ny-harbor": ["New York Harbor", "Trace the Hudson, East River, Newark Bay and Raritan Bay through the harbor."],
  "puget-sound": ["Puget Sound", "Explore tides around Seattle, Tacoma and Bremerton and the Green–Duwamish river corridor."],
  "venice-lagoon": ["Venice Lagoon", "Explore how tidal exchange at the Adriatic inlets affects water in the lagoon."],
  "humboldt-bay": ["Humboldt Bay", "Examine tidal exchange between the Pacific and the bay near Eureka and the nearby Mad River."],
  "mississippi-atchafalaya": ["Mississippi–Atchafalaya delta", "Follow river flow to the Gulf and compare the Atchafalaya branches at Morgan City and Wax Lake."],
  bosporus: ["Bosporus", "Explore the strait between the Black Sea and the Sea of Marmara and the Golden Horn at Istanbul."],
};
const pages = {
  "": ["Water forecast map", "Explore modeled water movement and trace a release. The interactive map requires JavaScript and WebGL."],
  "validation/": ["Forecast accuracy", "Compare predictions with measurements at gauges. Check the dates, forecast lead and whether each station also supplied model inputs."],
  "editor/": ["Model editor", "Inspect channel connections, equations and settings. Explore how changes to the model affect the water it represents."],
  "help/": ["Map guide", "Learn how to read the water symbols, timeline, flow colors and tracer controls."],
  "assumptions.html": ["Assumptions and limitations", "Review sources of uncertainty, modeling choices and gaps in the available measurements."],
  "check.html": ["Published model checks", "Inspect the checks, comparisons and input data attached to a published model run."],
  "nightly.html": ["Nightly runs", "Read the model run log and see which checks and inputs were available each night."],
  "references.html": ["Sources and references", "Find the publications, surveys and data services used to build and evaluate Sturgeon."],
  "blooms.html": ["Bloom forecast", "Read the cyanobacteria bloom estimates and their limits. These experimental estimates cannot establish water safety."],
  "fishing.html": ["Fish habitat", "See which water conditions are within the modeled habitat ranges. Habitat ratings do not predict catches."],
};

function write(path, text) {
  mkdirSync(dirname(path), {recursive:true});
  writeFileSync(path, text);
}

// Only public regional builds receive the tags. Keep the generic viewer
// usable from an offline archive and never add a second tracker to redirects.
function regionalShell(original, id, isApp) {
  if (original.includes("data-website-id") || original.includes("/assets/engaged-time.js")) {
    throw Error("A regional page already contains analytics");
  }
  const html = original
    .replace("<head>", '<head><meta name="referrer" content="origin"><meta name="fdmr-region" content="'+esc(id)+'">')
    .replace("</head>", analytics+"</head>");
  if (!html.includes(analytics) || !html.includes('name="fdmr-region"')) {
    throw Error("Missing regional document head");
  }
  // The four Svelte pages have a privacy link in their own navigation.
  return isApp ? html : html.replace(/<body[^>]*>/, tag=>tag+disclosure);
}

export function regionalPages(dist) {
  const registry = JSON.parse(readFileSync(join(dist,"blocks.json"),"utf8")).regions;
  if (Object.keys(registry).sort().join() !== Object.keys(regions).sort().join()) {
    throw Error("Supply discovery text for every registered region");
  }
  for (const [id, [name, about]] of Object.entries(regions)) {
    const slug = id === "sf-bay-delta" ? "bay-delta" : id;
    const base = home + slug + "/";
    const map = base + (id === "sf-bay-delta" ? "" : "?region=" + id);
    const rivers = registry[id].blocks.filter(b => b.kind === "river-routing").map(b => b.name);
    const supported = key => existsSync(join(dist,"region-data",id,key+".toml"));
    const sources = home + "bay-delta/references.html";
    const links = [["Map", map], ["Forecast scores",base+"validation/"], ["Map guide",base+"help/"],
      ["Model editor",base+"editor/"], ["Data limits",base+"assumptions.html"], ["Published checks",base+"check.html"],
      ["Nightly runs",base+"nightly.html"], ["Sources",sources],
      ...(supported("blooms") ? [["Bloom forecast",base+"blooms.html"]] : []),
      ...(supported("fishing") ? [["Fish habitat",base+"fishing.html"]] : []),
      ["Research notebook",home+"lab-notebook/"], ["All regions",home]];
    // Link to measurements and limitations without copying a live forecast
    // into a static page that can outlast the run it describes.
    const markdown = [
      "# "+name+" · Sturgeon", about,
      ...(rivers.length ? ["Routed rivers include "+rivers.join(", ")+"."] : []),
      "This educational water model is unsuitable for emergencies, permitting or legal decisions.",
      "The interactive map requires JavaScript and WebGL. The forecast scores show how closely the model matched station readings where measurements were available.",
      "## Explore the region",
      [...links, ["Regional model configuration","https://github.com/TripoFisch/FischerDeltaModelReturns/tree/main/regions/"+id],
        ["Research index in Markdown",home+"lab-notebook/index.md"], ["Privacy",privacy]]
        .map(([label,href])=>"- ["+label+"]("+href+")").join("\n"),
    ].join("\n\n")+"\n";
    write(join(dist,"regional",slug,"index.md"),markdown);
    for (const [route, [topic, explain]] of Object.entries(pages)) {
      const path = route.endsWith(".html") ? route : route+"index.html";
      const isApp = path.endsWith("index.html");
      let original = regionalShell(readFileSync(join(dist,path),"utf8"),id,isApp)
        .replaceAll("{region}", encodeURIComponent(id));
      if (!isApp && id !== "sf-bay-delta" && route !== "references.html") {
        original = original.replaceAll('href="references.html"', 'href="'+sources+'"');
      }
      if (route === "check.html") {
        if (!supported("blooms")) original = original.replace('<a href="blooms.html">the bloom forecast</a>; ', "");
        if (!supported("fishing")) original = original.replace('<a href="fishing.html">the sturgeon forecast</a>; ', "");
      }
      // A reader may have bookmarked a view that has no local data. Keep the
      // view functional but do not list an unsupported forecast in search.
      if ((route==="blooms.html" && !supported("blooms")) ||
          (route==="fishing.html" && !supported("fishing"))) {
        write(join(dist,"regional",slug,path), original.replace("</head>",
          '<meta name="robots" content="noindex,follow"></head>'));
        continue;
      }
      // The reference catalogue is the same for all regions.
      const shared = route==="references.html";
      const title = shared ? topic+" | Sturgeon" : name+" · "+topic+" | Sturgeon";
      const description = shared ? explain : name+" — "+explain;
      const url = shared ? sources : route ? base+route : map;
      const img = origin+"/assets/tripofisch.png";
      const graph = {
        "@context":"https://schema.org","@graph":[
          {"@type":"WebPage",name:title,url,description,inLanguage:"en",
            isPartOf:{"@id":origin+"/#website"},publisher:{"@id":origin+"/#organization"},
            ...(shared ? {} : {about:{"@type":"Place",name}})},
          {"@type":"BreadcrumbList",itemListElement:[
            ["TripoFisch",origin+"/"],["Sturgeon",home],...(route && !shared?[[name,map]]:[]),[route?topic:name,url]
          ].map(([label,item],i)=>({"@type":"ListItem",position:i+1,name:label,item}))},
        ],
      };
      const metadata = [
        '<title>'+esc(title)+'</title>', '<link rel="canonical" href="'+esc(url)+'">',
        '<meta name="description" content="'+esc(description)+'">',
        '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">',
        '<meta property="og:site_name" content="TripoFisch"><meta property="og:type" content="website">',
        '<meta property="og:url" content="'+esc(url)+'"><meta name="twitter:card" content="summary">',
        ...Object.entries({title,description,image:img,"image:alt":"TripoFisch logo"}).map(([k,v])=>
          '<meta property="og:'+k+'" content="'+esc(v)+'"><meta name="twitter:'+k+'" content="'+esc(v)+'">'),
        ...(!route ? ['<link rel="alternate" type="text/markdown" href="'+base+'index.md" title="Regional model guide">'] : []),
        '<link rel="alternate" type="text/markdown" href="'+origin+'/llms.txt" title="TripoFisch site index">',
        '<script type="application/ld+json">'+JSON.stringify(graph).replaceAll("<","\\u003c")+'</script>',
      ].join("\n");
      const navigation = links.filter(([,target])=>target!==url)
        .map(([text,target])=>'<a href="'+esc(target)+'">'+esc(text)+'</a>').join(" · ");
      const catalogue = shared ? '<ol>'+JSON.parse(readFileSync(join(dist,"references.json"),"utf8")).references.map(
        r=>'<li>'+esc(r.authors)+' ('+esc(r.year)+'). <a href="'+esc(r.doi ? "https://doi.org/"+r.doi : r.url)+'">'+
           esc(r.title)+'</a> · '+esc(r.key)+'</li>').join("")+'</ol>' : "";
      const reader = '<section style="max-width:55rem;margin:2rem auto;padding:1rem;font:17px/1.6 system-ui">'+
        (isApp ? '<h1>'+esc(name+" · "+topic)+'</h1>' : '<h2>'+esc(name)+'</h2>')+
        '<p>'+esc(about)+'</p><p>'+esc(explain)+'</p>'+
        (rivers.length ? '<p>Routed rivers include '+rivers.map(esc).join(" · ")+'.</p>' : '')+
        '<p>Educational model. Enable JavaScript to load current data. See the <a href="'+home+'">regional results</a> for published comparisons.</p>'+
        '<nav aria-label="Explore Sturgeon">'+navigation+'</nav>'+catalogue+(isApp ? disclosure : "")+'</section>';
      const html = original.replace(/<title>[^<]*<\/title>/,()=>metadata)
        .replace(/<body[^>]*>/, tag=>tag+"<noscript>"+reader+"</noscript>");
      if (!html.includes(metadata) || !html.includes(reader)) throw Error("Missing regional metadata for "+path);
      write(join(dist,"regional",slug,path),html);
    }
  }
}
