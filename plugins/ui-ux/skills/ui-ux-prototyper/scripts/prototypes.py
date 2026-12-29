"""Create a prototype folder, check its HTML options in source and in a browser, and write the page that compares them."""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

FOLDER = "ui-ux-prototypes"
FIELDS = ("name", "idea", "structure", "best_for", "gives_up")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
PLACEHOLDER = re.compile(r"lorem ipsum|dolor sit amet|john doe|jane doe|\bTODO\b|\bFIXME\b", re.I)


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Page(HTMLParser):
    """Collects what the checks need from one option."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.tags, self.stack, self.text, self.title = [], [], [], ""
        self.styles, self.scripts, self.ids, self.labels = [], [], [], set()
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        node = dict(tag=tag, attrs={k: v or "" for k, v in attrs}, text="", line=self.getpos()[0],
                    labelled=any(n["tag"] == "label" for n in self.stack),
                    inert=any(n["tag"] == "template" for n in self.stack))
        self.tags.append(node)
        if node["attrs"].get("id") and not node["inert"]:
            self.ids.append(node["attrs"]["id"])
        if tag == "label" and node["attrs"].get("for"):
            self.labels.add(node["attrs"]["for"])
        if "style" in node["attrs"]:
            self.styles.append(node["attrs"]["style"])
        # An image or titled drawing gives its button or link a name.
        name = node["attrs"].get("alt") or node["attrs"].get("aria-label") or ""
        for parent in self.stack:
            parent["text"] += name
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]["tag"] == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        inside = {n["tag"] for n in self.stack}
        if "style" in inside:
            self.styles.append(data)
        elif "script" in inside:
            self.scripts.append(data)
        else:
            if "title" in inside and "svg" not in inside:
                self.title += data
            self.text.append(data)
            for node in self.stack:
                node["text"] += data


def check(path):
    """Return (level, message) pairs. The source cannot show whether a design is good, only that it is broken."""
    page = Page(path.read_text(encoding="utf-8"))
    found = []

    def fail(message, node=None):
        found.append(("FAIL", message + (f" (line {node['line']})" if node else "")))

    def warn(message, node=None):
        found.append(("WARN", message + (f" (line {node['line']})" if node else "")))

    named = {t["tag"]: t for t in reversed(page.tags)}
    css = "\n".join(page.styles)
    script = "\n".join(page.scripts)
    if not named.get("html", {"attrs": {}})["attrs"].get("lang"):
        fail("html has no lang")
    if not page.title.strip():
        fail("no title")
    if not any(t["tag"] == "meta" and t["attrs"].get("name", "").lower() == "viewport" for t in page.tags):
        fail("no viewport meta")
    if "h1" not in named and "<h1" not in script and "'h1'" not in script and '"h1"' not in script:
        fail("no h1")
    if sum(t["tag"] == "h1" for t in page.tags) > 1:
        warn("more than one h1")
    if "main" not in named and not any(t["attrs"].get("role") == "main" for t in page.tags):
        warn("no main landmark")
    for duplicate in sorted({i for i in page.ids if page.ids.count(i) > 1}):
        fail(f"duplicate id: {duplicate}")
    if match := PLACEHOLDER.search(" ".join(page.text)):
        fail(f"placeholder text: {match[0]}")

    for t in page.tags:
        a, tag = t["attrs"], t["tag"]
        name = a.get("aria-label") or a.get("aria-labelledby") or a.get("title")
        if tag == "img" and "alt" not in a:
            fail("image without alt", t)
        if tag in ("button", "a") and not t["inert"] and not (name or t["text"].strip()):
            fail(f"{tag} without a name", t)
        if tag == "a" and a.get("href", "").strip() in ("#", "javascript:void(0)", "javascript:;"):
            fail("dead link", t)
        if tag in ("input", "select", "textarea") and a.get("type") not in ("hidden", "submit", "button", "reset", "image"):
            if not (name or t["labelled"] or a.get("id") in page.labels):
                fail(f"{tag} without a label", t)
        if tag == "form" and urlsplit(a.get("action", "")).netloc:
            fail("form sends data to another site", t)
        if tag == "script" and a.get("type") == "module" and a.get("src"):
            fail("module script does not load from file://", t)
        links = [a[k] for k in ("src", "poster") if a.get(k)]
        if tag == "link" and a.get("href"):
            links.append(a["href"])
        if tag == "a" and a.get("href"):
            target = urlsplit(a["href"])
            if not target.scheme and not target.netloc and target.path:
                links.append(a["href"])
        for link in links:
            reference(path, link, tag, fail, warn, t)
    if re.search(r"^\s*import\s*[\w{*'\"]", script, re.M):
        fail("import in a script does not load from file://")
    for link in re.findall(r"@import\s+['\"]([^'\"]+)", css) + re.findall(r"url\(\s*['\"]?([^'\")]+)", css):
        reference(path, link, "css", fail, warn, None)

    if re.search(r"outline\s*:\s*(none|0)\b", css) and ":focus" not in css:
        fail("focus outline removed without a replacement")
    if re.search(r"@keyframes|(?<![\w-])(transition|animation)\s*:", css) and "prefers-reduced-motion" not in css + script:
        fail("motion without a prefers-reduced-motion rule")
    if re.search(r"transition\s*:\s*all\b", css):
        warn("transition: all; name the properties")
    if not re.search(r"@media[^{]*(width|orientation)|@container", css):
        warn("no media or container query; check the phone layout")
    if re.search(r"\b(fetch|XMLHttpRequest|sendBeacon|WebSocket)\s*\(", script):
        warn("network call in script; simulate it in the page")
    return found


def reference(path, link, tag, fail, warn, node):
    parts = urlsplit(link.strip())
    if parts.scheme in ("data", "blob", "about") or link.startswith("#"):
        return
    if parts.scheme or parts.netloc:
        if tag in ("css", "link"):
            warn(f"needs the network: {link[:80]}", node)
        else:
            fail(f"loaded from another site: {link[:80]}", node)
        return
    target = (path.parent / unquote(parts.path)).resolve()
    if parts.path.startswith("/") or not target.is_relative_to(path.parent.resolve()):
        fail(f"path outside the prototype folder: {link}", node)
    elif not target.is_file():
        fail(f"missing file: {link}", node)


# Runs inside the page, so it also sees what scripts have built. Reports to the frame that holds it.
PROBE = r"""<script>(() => {
const errors = [];
addEventListener("error", e => errors.push(e.message || "failed to load " + (e.target.src || e.target.href || "")), true);
addEventListener("unhandledrejection", e => errors.push("unhandled rejection: " + e.reason));
const say = console.error; console.error = (...a) => { errors.push("console: " + a.join(" ")); say(...a); };
addEventListener("load", () => setTimeout(() => {
  const out = [], add = (level, text) => out.push([level, text]);
  const all = s => [...document.querySelectorAll(s)];
  const box = e => e.getBoundingClientRect();
  const seen = e => e.checkVisibility({opacityProperty: true, visibilityProperty: true}) && box(e).width > 1 && box(e).height > 1;
  const label = e => { const t = (e.innerText || e.id || e.className || "").toString().trim().replace(/\s+/g, " ").slice(0, 40);
    return e.tagName.toLowerCase() + (t ? ' "' + t + '"' : ""); };
  const named = e => (e.getAttribute("aria-label") || e.getAttribute("aria-labelledby") || e.title || e.textContent.trim()
    || [...e.querySelectorAll("img[alt],[aria-label]")].some(n => n.alt || n.getAttribute("aria-label")));
  const list = (level, text, found) => { if (found.length) add(level, text + ": " + found.slice(0, 4).map(label).join(", ")
    + (found.length > 4 ? " and " + (found.length - 4) + " more" : "")); };
  errors.forEach(e => add("FAIL", "script or loading error: " + e.slice(0, 160)));
  const h1 = all("h1").filter(seen).length;
  if (h1 !== 1) add(h1 ? "WARN" : "FAIL", h1 + " visible h1");
  const wide = document.documentElement.scrollWidth - innerWidth;
  if (wide > 1) add("FAIL", "page scrolls sideways by " + wide + "px");
  const controls = all("button,a[href],input:not([type=hidden]),select,textarea,[role=button],[role=tab]").filter(seen);
  list("FAIL", "control without a name", controls.filter(e => e.matches("button,a,[role]") && !named(e)));
  list("FAIL", "field without a label", controls.filter(e => e.matches("input:not([type=submit]):not([type=button]),select,textarea")
    && !(e.labels && e.labels.length) && !named(e)));
  list("FAIL", "dead link", controls.filter(e => ["#", "javascript:void(0)", "javascript:;"].includes(e.getAttribute("href"))));
  list("FAIL", "broken image", all("img").filter(e => e.complete && !e.naturalWidth));
  list("FAIL", "image without alt", all("img:not([alt])"));
  const ids = all("[id]").map(e => e.id), twice = [...new Set(ids.filter((id, i) => ids.indexOf(id) !== i))];
  if (twice.length) add("FAIL", "duplicate id: " + twice.slice(0, 4).join(", "));
  list("WARN", "target under 24px", controls.filter(e => getComputedStyle(e).display !== "inline"
    && [e, ...(e.labels || [])].map(box).every(b => b.width < 24 || b.height < 24)));
  list("WARN", "text cut off", all("body *").filter(e => { const c = getComputedStyle(e);
    return seen(e) && [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim())
      && (/hidden|clip/.test(c.overflowX) && e.scrollWidth > e.clientWidth + 1
        || /hidden|clip/.test(c.overflowY) && e.scrollHeight > e.clientHeight + 2); }));
  const remote = performance.getEntriesByType("resource").map(r => r.name).filter(n => /^(https?|wss?):/.test(n));
  if (remote.length) add("FAIL", "loads from the network: " + remote[0].slice(0, 100));
  // What the user can see, so that a state that changes nothing is noticed.
  out.push(["LOOK", all("body *").filter(seen).map(e => e.tagName + e.className + [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.data.trim()).join("")).join("|")]);
  parent.postMessage({probe: out}, "*");
}, 1200));
})();</script>"""


def browser():
    """A Chromium-type browser: $CHROME_PATH, then the usual names and places."""
    places = [os.environ.get("CHROME_PATH"), "google-chrome-stable", "google-chrome", "chromium", "chromium-browser",
              "chrome", "msedge", "microsoft-edge", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
    return next((found for place in places if place and (found := shutil.which(place))), None)


def render(program, path, width, height, query="", capture=None):
    """Open one option in a frame of the given size. The frame allows phone widths that a window does not."""
    text = path.read_text(encoding="utf-8")
    head = re.search(r"<head[^>]*>", text, re.I)
    at = head.end() if head else 0
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        # The copy sits beside the option so that its relative paths keep working.
        copy = path.with_name(f".check-{os.getpid()}-{path.name}")
        frame = Path(profile) / "frame.html"
        try:
            copy.write_text(text[:at] + PROBE + text[at:], encoding="utf-8")
            frame.write_text(
                "<!DOCTYPE html><meta charset=utf-8><style>body{margin:0;background:#999}iframe{border:0;display:block;"
                f"width:{width}px;height:{height}px}}</style><iframe src=\"{html.escape(copy.as_uri() + query)}\"></iframe>"
                "<script>addEventListener('message',e=>{if(e.data&&e.data.probe){const p=document.createElement('pre');"
                "p.id='probe';p.textContent=JSON.stringify(e.data.probe);document.body.append(p)}})</script>", encoding="utf-8")
            command = [program, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", "--mute-audio",
                       f"--user-data-dir={profile}/user", f"--window-size={max(width, 500)},{height}",
                       "--virtual-time-budget=6000"]
            if capture:
                subprocess.run([*command, f"--screenshot={capture}", frame.as_uri()], capture_output=True, timeout=40)
                return []
            done = subprocess.run([*command, "--dump-dom", frame.as_uri()], capture_output=True, timeout=40)
        except (OSError, subprocess.SubprocessError) as error:
            return [("WARN", f"browser check did not run: {type(error).__name__}")]
        finally:
            copy.unlink(missing_ok=True)
    match = re.search(r'<pre id="probe">(.*?)</pre>', done.stdout.decode("utf-8", "replace"), re.S)
    if not match:
        return [("WARN", "browser check gave no result")]
    return [tuple(item) for item in json.loads(html.unescape(match[1]))]


def initialize(root, slug, count, lang="en"):
    require(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug), "Use a lowercase name such as checkout-flow")
    require(count >= 1, "Make at least one option")
    base = root / FOLDER
    base.mkdir(exist_ok=True)
    numbers = [int(m[1]) for p in base.iterdir() if (m := re.match(r"(\d+)-", p.name))]
    out = base / f"{max(numbers, default=0) + 1:03d}-{slug}"
    (out / "assets").mkdir(parents=True)
    data = dict(title="", brief="", lang=lang, inventory=[], states=[], chosen=None,
                options=[dict(file=f"option-{i}.html", **dict.fromkeys(FIELDS, "")) for i in range(1, count + 1)])
    (out / "prototypes.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def load(out):
    data = json.loads((out / "prototypes.json").read_text(encoding="utf-8"))
    for key in ("title", "brief"):
        require(isinstance(data.get(key), str) and data[key].strip(), f"prototypes.json needs {key}")
    options = data.get("options")
    require(isinstance(options, list) and options, "prototypes.json needs options")
    for option in options:
        for key in ("file", *FIELDS):
            require(isinstance(option.get(key), str) and option[key].strip(),
                    f"{option.get('file', 'option')} needs {key}")
        require(re.fullmatch(r"[\w.-]+\.html", option["file"]) and option["file"] != "index.html",
                f"Invalid option file: {option['file']}")
    for key in ("file", "name", "idea", "structure"):
        values = [" ".join(o[key].lower().split()) for o in options]
        require(len(set(values)) == len(values), f"Two options share the same {key}")
    states = data.get("states") or []
    require(isinstance(states, list) and all(isinstance(s, str) and re.fullmatch(r"[\w-]+", s) for s in states),
            "states must be a list of short names")
    require(data.get("chosen") in (None, *(o["file"] for o in options)), "chosen must be null or an option's file")
    return data


def compare(data):
    """The comparison page: plain, so that it does not compete with the designs."""
    e = lambda value: html.escape(value, quote=True)
    tabs = "\n".join(
        f'<button type="button" data-i="{i}" aria-pressed="false">{i + 1}. {e(o["name"])}'
        f'{" ✓" if data.get("chosen") == o["file"] else ""}</button>' for i, o in enumerate(data["options"]))
    options = json.dumps([{k: o[k] for k in ("file", *FIELDS)} for o in data["options"]],
                         ensure_ascii=False).replace("<", "\\u003c")
    states = "".join(f'<option value="{e(s)}">{e(s)}</option>' for s in data.get("states") or [])
    picker = f'<label>State <select id="state"><option value="">default</option>{states}</select></label>' if states else ""
    return (TEMPLATE.replace("@STATES@", picker).replace("@LANG@", e(data.get("lang") or "en")).replace("@TITLE@", e(data["title"]))
            .replace("@BRIEF@", e(data["brief"])).replace("@TABS@", tabs).replace("@OPTIONS@", options))


TEMPLATE = """<!DOCTYPE html>
<html lang="@LANG@">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@TITLE@</title>
<style>
*{box-sizing:border-box}
body{margin:0;height:100dvh;display:flex;flex-direction:column;font:15px/1.45 system-ui,sans-serif;color:#1b1b1b;background:#e4e4e4}
header{background:#fff;padding:10px 16px;border-bottom:1px solid #c9c9c9}
h1{font-size:15px;margin:0 0 8px}
.bar{display:flex;flex-wrap:wrap;gap:8px 24px;align-items:center}
.group{display:flex;flex-wrap:wrap;gap:4px}
button,select,.bar a{font:inherit;color:inherit;background:#fff;border:1px solid #8a8a8a;border-radius:4px;padding:5px 11px;min-height:34px;cursor:pointer}
button[aria-pressed=true]{background:#1b1b1b;border-color:#1b1b1b;color:#fff}
.bar a{border-color:transparent;text-decoration:underline}
:focus-visible{outline:3px solid #0a63c9;outline-offset:2px}
details{margin-top:8px}
summary{cursor:pointer}
dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 16px;margin:8px 0 0;max-width:90ch}
dt{color:#555}dd{margin:0}
main{flex:1;min-height:0;overflow:auto;display:flex}
iframe{border:0;background:#fff;width:100%;height:100%;margin:0 auto;flex:none}
@media(max-width:600px){#sizes{display:none}dl{grid-template-columns:1fr}dd{margin-bottom:6px}}
</style>
</head>
<body>
<header>
<h1>@TITLE@</h1>
<div class="bar">
<div class="group" id="tabs" role="group" aria-label="Options">
@TABS@
</div>
<div class="group" id="sizes" role="group" aria-label="Preview width">
<button type="button" data-w="" aria-pressed="true">Full</button>
<button type="button" data-w="768" aria-pressed="false">768</button>
<button type="button" data-w="390" aria-pressed="false">390</button>
</div>
@STATES@
<a id="open" href="./" target="_blank" rel="noopener">Open alone</a>
</div>
<details><summary>About this option</summary>
<p>@BRIEF@</p>
<dl><dt>Idea</dt><dd id="idea"></dd><dt>Structure</dt><dd id="structure"></dd><dt>Best for</dt><dd id="best_for"></dd><dt>Gives up</dt><dd id="gives_up"></dd></dl>
</details>
</header>
<main><iframe id="view" title="Prototype"></iframe></main>
<script>
const options = @OPTIONS@;
const $ = id => document.getElementById(id);
const state = $("state");
let current = 0;
const press = (group, on) => group.querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b === on));
function show(i) {
  const o = options[current = i], address = o.file + (state && state.value ? "?state=" + state.value : "");
  $("view").src = address; $("view").title = o.name; $("open").href = address;
  for (const k of ["idea", "structure", "best_for", "gives_up"]) $(k).textContent = o[k];
  press($("tabs"), $("tabs").children[i]);
  history.replaceState(null, "", "#" + (i + 1));
}
$("tabs").addEventListener("click", e => { const b = e.target.closest("button"); if (b) show(+b.dataset.i); });
$("sizes").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  $("view").style.width = b.dataset.w ? b.dataset.w + "px" : ""; press($("sizes"), b);
});
if (state) state.addEventListener("change", () => show(current));
show(Math.min(Math.max(parseInt(location.hash.slice(1)) || 1, 1), options.length) - 1);
</script>
</body>
</html>
"""


def build(out, sizes=((1440, 900), (390, 844)), captures=False, rendered=True):
    """Check every option and write index.html. Returns the number of failures."""
    out = out.resolve()
    data = load(out)
    program = browser() if rendered else None
    if rendered and not program:
        print("WARN no Chrome, Chromium or Edge found (set CHROME_PATH); only the source was checked")
    failures = 0
    for option in data["options"]:
        path = out / option["file"]
        found = check(path) if path.is_file() else [("FAIL", "file not written yet")]
        if program and path.is_file():
            for width, height in sizes:
                default = None
                for state in ("", *(data.get("states") or [])):
                    query, where = (f"?state={state}" if state else ""), f"{width}px{' ' + state if state else ''}"
                    results = render(program, path, width, height, query)
                    look = next((message for level, message in results if level == "LOOK"), None)
                    default = default if state else look
                    if state and look and look == default:
                        found.append(("WARN", f"state looks the same as the default until used [{where}]"))
                    found += [(level, f"{message} [{where}]") for level, message in results if level != "LOOK"]
                if captures:
                    (out / "captures").mkdir(exist_ok=True)
                    render(program, path, width, height, capture=out / "captures" / f"{path.stem}-{width}.png")
        failures += sum(level == "FAIL" for level, _ in found)
        print(f"{option['file']} — {option['name']}: {'ok' if not found else ''}")
        for level, message in found:
            print(f"  {level} {message}")
    (out / "index.html").write_text(compare(data), encoding="utf-8")
    print(f"wrote {out / 'index.html'}")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--init", metavar="NAME", help="Create a numbered prototype folder")
    parser.add_argument("--count", type=int, default=3, help="Number of options (default 3)")
    parser.add_argument("--out", type=Path, help="Check this folder and write its index.html")
    parser.add_argument("--lang", default="en", help="Interface language of the options, for --init")
    parser.add_argument("--sizes", default="1440x900,390x844", help="Sizes to open the options at")
    parser.add_argument("--captures", action="store_true", help="Also save the first screen at each size")
    parser.add_argument("--source-only", action="store_true", help="Skip the browser check")
    args = parser.parse_args()
    try:
        require(bool(args.init) != bool(args.out), "Use either --init NAME or --out FOLDER")
        if args.init:
            print(initialize(args.root.resolve(), args.init, args.count, args.lang))
            return
        require(re.fullmatch(r"\d+x\d+(,\d+x\d+)*", args.sizes), "Write sizes as 1440x900,390x844")
        sizes = [tuple(map(int, size.split("x"))) for size in args.sizes.split(",")]
        sys.exit(1 if build(args.out, sizes, args.captures, not args.source_only) else 0)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
