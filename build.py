#!/usr/bin/env python3
"""Build the deck: slides.<lang>.md + theme/ -> index.html (self-contained) and the PDFs.

    uv run --with markdown build.py                          # html, both languages
    uv run --with markdown --with playwright build.py --pdf   # + McpPrez-fr.pdf / McpPrez-en.pdf

Slides are separated by HTML comments:

    <!-- slide bg=night eyebrow="01 — Le problème" kicker="N × M" foot="…" spread -->

A line containing only `:::` splits the slide body into columns, `:::full` starts a
full-width band. Fenced blocks tagged stats / rows / flow / prs become layout widgets.
Both language files must declare the same number of slides and the same background.
"""
import argparse
import base64
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
CSS = ROOT / "theme" / "deck.css"
LANGS = {"fr": ROOT / "slides.fr.md", "en": ROOT / "slides.en.md"}
TITLES = {
    "fr": "MCP à l’Insee — du POC au portefeuille de serveurs",
    "en": "MCP at Insee — from a proof of concept to a portfolio of servers",
}
FONTS = [
    "fonts/plex-sans-var.woff2",
    "fonts/plex-mono-400.woff2",
    "fonts/plex-mono-500.woff2",
    "fonts/newsreader-var.woff2",
]

TEMPLATE = """<!DOCTYPE html>
<html lang="fr" data-lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<style>
{css}
</style>
</head>
<body>
<div id="viewport"><div id="stage">
{slides}
<div id="bar"></div>
</div></div>
<div id="lang" role="group" aria-label="Language / Langue">
  <button type="button" data-l="fr" aria-pressed="true">FR</button>
  <button type="button" data-l="en" aria-pressed="false">EN</button>
</div>
<div id="hint">← → · f · p · l</div>
<script>
(function(){{
  var slides=[].slice.call(document.querySelectorAll('.slide'));
  var i=0, stage=document.getElementById('stage'), bar=document.getElementById('bar');
  var key='mcpprez.slide', lkey='mcpprez.lang';
  var root=document.documentElement;

  function setLang(l){{
    if(l!=='fr'&&l!=='en') l='fr';
    root.setAttribute('data-lang',l);
    root.setAttribute('lang',l);
    [].forEach.call(document.querySelectorAll('#lang button'),function(b){{
      b.setAttribute('aria-pressed', b.getAttribute('data-l')===l ? 'true':'false');
    }});
    try{{ localStorage.setItem(lkey,l); }}catch(e){{}}
  }}
  function getLang(){{ return root.getAttribute('data-lang')||'fr'; }}

  function fit(){{
    var s=Math.min(window.innerWidth/1920, window.innerHeight/1080);
    var dx=(window.innerWidth-1920*s)/2, dy=(window.innerHeight-1080*s)/2;
    stage.style.transform='translate('+dx+'px,'+dy+'px) scale('+s+')';
  }}
  function show(n){{
    i=Math.max(0,Math.min(slides.length-1,n));
    slides.forEach(function(s,k){{ s.classList.toggle('on',k===i); }});
    bar.style.width=((i+1)/slides.length*100)+'%';
    try{{ localStorage.setItem(key,i); }}catch(e){{}}
  }}
  function fromHash(){{
    var m=/^#(\\\\d+)$/.exec(location.hash); return m?parseInt(m[1],10)-1:null;
  }}
  window.addEventListener('resize',fit);
  document.addEventListener('keydown',function(e){{
    if(['ArrowRight','ArrowDown','PageDown',' '].indexOf(e.key)>=0){{e.preventDefault();show(i+1);}}
    else if(['ArrowLeft','ArrowUp','PageUp'].indexOf(e.key)>=0){{e.preventDefault();show(i-1);}}
    else if(e.key==='Home'){{show(0);}}
    else if(e.key==='End'){{show(slides.length-1);}}
    else if(e.key==='f'||e.key==='F'){{
      if(!document.fullscreenElement){{document.documentElement.requestFullscreen&&document.documentElement.requestFullscreen();}}
      else{{document.exitFullscreen&&document.exitFullscreen();}}
    }}
    else if(e.key==='p'||e.key==='P'){{window.print();}}
    else if(e.key==='l'||e.key==='L'){{setLang(getLang()==='fr'?'en':'fr');}}
  }});
  document.addEventListener('click',function(e){{
    if(e.target.closest('#lang')) return;
    if(e.clientX<window.innerWidth*0.28) show(i-1);
    else if(e.clientX>window.innerWidth*0.72) show(i+1);
  }});
  [].forEach.call(document.querySelectorAll('#lang button'),function(b){{
    b.addEventListener('click',function(){{ setLang(b.getAttribute('data-l')); }});
  }});

  var stored=null;
  try{{ stored=localStorage.getItem(lkey); }}catch(e){{}}
  setLang(stored||'fr');

  var start=fromHash();
  if(start===null){{ try{{ start=parseInt(localStorage.getItem(key)||'0',10)||0; }}catch(e){{ start=0; }} }}
  fit(); show(start);
}})();
</script>
</body>
</html>
"""


# ————— parsing ————————————————————————————————————————————————

def directives(raw: str) -> dict:
    out = {}
    for m in re.finditer(r'(\w+)=("[^"]*"|\S+)', raw):
        v = m.group(2)
        out[m.group(1)] = v[1:-1] if v.startswith('"') else v
    for flag in ("spread", "bare", "dense"):
        if re.search(r'(^|\s)' + flag + r'(\s|$)', raw):
            out[flag] = "1"
    return out


def inline(text: str) -> str:
    """Render inline markdown (code spans, emphasis) inside a widget cell.

    A leading '#' would be parsed as an ATX heading — `#10` came out as `<h1>10</h1>`
    inside a 15px mono cell — so escape it and unwrap any heading that sneaks through.
    """
    if text.startswith("#"):
        text = "\\" + text
    out = markdown.markdown(text, extensions=["extra"]).strip()
    out = re.sub(r"^<p>(.*)</p>$", r"\1", out, flags=re.S)
    out = re.sub(r"^<h[1-6]>(.*)</h[1-6]>$", r"\1", out, flags=re.S)
    return out


WIDGETS = {
    "stats": lambda rows: '<div class="stats">' + "".join(
        f'<div class="stat"><div class="v">{inline(v)}</div><div class="l">{inline(l)}</div></div>'
        for v, l in rows) + "</div>",
    "rows": lambda rows: '<div class="rows">' + "".join(
        f'<div class="r"><div class="t">{inline(a)}</div><div>{inline(b)}</div></div>'
        for a, b in rows) + "</div>",
    "flow": lambda rows: '<div class="flow">' + "".join(
        f'<div class="n"><div class="s">{inline(a)}</div><div class="h">{inline(b)}</div><div class="d">{inline(c)}</div></div>'
        for a, b, c in rows) + "</div>",
    "prs": lambda rows: '<div class="prs">' + "".join(
        f'<div class="p"><span class="id">{inline(a)}</span><span class="t">{inline(b)}</span><span class="w">{inline(c)}</span></div>'
        for a, b, c in rows) + "</div>",
}


def extract_widgets(text: str, store: list) -> str:
    def repl(m):
        kind, body = m.group(1), m.group(2)
        lines = [l.strip() for l in body.strip().splitlines() if l.strip()]
        rows = [[c.strip() for c in l.split("|")] for l in lines]
        store.append(WIDGETS[kind](rows))
        return f"\n\n@@W{len(store) - 1}@@\n\n"

    return re.sub(r"```(stats|rows|flow|prs)\n(.*?)```", repl, text, flags=re.S)


def colour_comments(rendered: str) -> str:
    def repl(m):
        out = []
        for line in m.group(2).split("\n"):
            s = line.strip()
            out.append(f'<span class="c">{line}</span>' if s.startswith(("#", "//")) else line)
        return f'<pre><code class="language-{m.group(1)}">' + "\n".join(out) + "</code></pre>"

    return re.sub(r'<pre><code class="language-([\w-]+)">(.*?)</code></pre>', repl, rendered, flags=re.S)


def md(text: str) -> str:
    return markdown.markdown(text, extensions=["extra", "sane_lists", "attr_list"])


def build_body(raw: str, ratio: str = "") -> str:
    """Split on `:::` lines. Consecutive column segments share a grid; `:::full`
    starts a block that spans the slide (used for banner bands)."""
    store: list = []
    text = extract_widgets(raw, store)

    segs = [{"role": "col", "lines": []}]
    for line in text.split("\n"):
        m = re.match(r"^:::\s*(\w+)?\s*$", line)
        if m:
            segs.append({"role": m.group(1) or "col", "lines": []})
        else:
            segs[-1]["lines"].append(line)

    for s in segs:
        s["html"] = md("\n".join(s["lines"]))
    for i, widget in enumerate(store):
        for s in segs:
            s["html"] = s["html"].replace(f"<p>@@W{i}@@</p>", widget).replace(f"@@W{i}@@", widget)
    for s in segs:
        s["html"] = colour_comments(s["html"])

    # the first column's leading heading belongs to the slide, not to the gutter
    blocks: list[str] = []
    first = segs[0]
    m = re.match(r"^(<h[123][^>]*>.*?</h[123]>)\s*(.*)$", first["html"], flags=re.S)
    if m and m.group(2).strip() and any(s["role"] == "col" for s in segs[1:]):
        blocks.append(m.group(1))
        first["html"] = m.group(2)

    buf: list[str] = []

    def flush():
        if not buf:
            return
        if len(buf) == 1:
            blocks.append(buf[0])
        else:
            cols = ratio or f"repeat({len(buf)},1fr)"
            blocks.append(f'<div class="cols" style="grid-template-columns:{cols}">'
                          + "".join(f"<div>{h}</div>" for h in buf) + "</div>")
        buf.clear()

    for s in segs:
        if s["role"] == "full":
            flush()
            blocks.append(f'<div class="band">{s["html"]}</div>')
        else:
            buf.append(s["html"])
    flush()
    return "\n".join(b for b in blocks if b.strip())


def slide_inner(i: int, total: int, raw: dict, content: str, cover: bool, end: bool) -> str:
    body_cls = "body" + (" spread" if raw.get("spread") else "") + (" dense" if raw.get("dense") else "")
    foot = (f'<div class="foot"><div>{raw.get("foot", "")}</div>'
            f'<div class="num">{i:02d} / {total:02d}</div></div>')

    if cover:
        meta = "".join(f"<div>{m.strip()}</div>" for m in raw.get("meta", "").split("|") if m.strip())
        content = content.replace("<p>", '<p class="lead">', 1) if "<p>" in content else content
        eyebrow = f'<div class="eyebrow">{raw.get("eyebrow", "")}</div>' if raw.get("eyebrow") else ""
        return (f'<div class="cover"><div style="display:grid;gap:28px;align-content:center">{eyebrow}{content}</div>'
                f'<div><div class="rule"></div><div class="meta">{meta}</div></div></div>')

    if end:
        head = ""
        if raw.get("eyebrow"):
            head = (f'<div class="head"><div class="eyebrow">{raw["eyebrow"]}</div>'
                    f'<div class="kicker">{raw.get("kicker", "")}</div></div>')
        return f'{head}<div class="end">{content}</div>{foot}'

    head = (f'<div class="head"><div class="eyebrow">{raw.get("eyebrow", "")}</div>'
            f'<div class="kicker">{raw.get("kicker", "")}</div></div>')
    return f'{head}<div class="{body_cls}">{content}</div>{foot}'


def parse(path: Path):
    src = path.read_text(encoding="utf-8")
    parts = re.split(r"<!--\s*slide:?\s*(.*?)\s*-->", src, flags=re.S)
    blocks = parts[1:]
    return [(directives(blocks[k]), blocks[k + 1]) for k in range(0, len(blocks) - 1, 2)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", action="store_true")
    args = ap.parse_args()

    decks = {lang: parse(path) for lang, path in LANGS.items()}
    counts = {lang: len(slides) for lang, slides in decks.items()}
    if len(set(counts.values())) != 1:
        raise SystemExit(f"slide counts differ between languages: {counts}")
    total = counts["fr"]

    css = CSS.read_text(encoding="utf-8")
    for rel in FONTS:
        b64 = base64.b64encode((ROOT / "theme" / rel).read_bytes()).decode()
        css = css.replace(f"url({rel})", f"url(data:font/woff2;base64,{b64})")

    sections = []
    for n in range(1, total + 1):
        inners, bgs, bare = {}, set(), False
        for lang, slides in decks.items():
            raw, text = slides[n - 1]
            inners[lang] = slide_inner(n, total, raw, build_body(text, raw.get("ratio", "")),
                                       raw.get("layout") == "cover", raw.get("layout") == "end")
            bgs.add(raw.get("bg", "paper"))
            bare = bare or raw.get("layout") == "cover"
        if len(bgs) != 1:
            raise SystemExit(f"slide {n}: background differs between languages: {bgs}")
        cls = "slide bare" if bare else "slide"
        inner = "".join(f'<div class="lang" data-l="{l}">{h}</div>' for l, h in inners.items())
        sections.append(f'<section class="{cls}" data-bg="{bgs.pop()}">{inner}</section>')

    out = TEMPLATE.format(
        title=TITLES["fr"],
        description="Un protocole, un POC, un gabarit, et un agent qui pousse des pull requests.",
        css=css,
        slides="\n".join(sections),
    )

    # inline local images so the single file can be mailed as-is
    def img(m):
        path = ROOT / m.group(1)
        if not path.exists():
            return m.group(0)
        b64 = base64.b64encode(path.read_bytes()).decode()
        mime = "image/png" if path.suffix == ".png" else "image/jpeg"
        return f'src="data:{mime};base64,{b64}"'

    out = re.sub(r'src="((?:assets|theme)/[^"]+)"', img, out)
    target = ROOT / "index.html"
    target.write_text(out, encoding="utf-8")
    print(f"{total} slides × {len(LANGS)} languages -> {target} ({len(out) / 1024:.0f} KB)")

    if args.pdf:
        import asyncio
        from playwright.async_api import async_playwright

        async def pdf():
            async with async_playwright() as p:
                b = await p.chromium.launch()
                pg = await b.new_page(viewport={"width": 1920, "height": 1080})
                await pg.goto(target.as_uri(), wait_until="load")
                await pg.wait_for_timeout(500)
                for lang in LANGS:
                    await pg.evaluate(f"document.documentElement.setAttribute('data-lang','{lang}')")
                    await pg.wait_for_timeout(250)
                    name = ROOT / f"McpPrez-{lang}.pdf"
                    await pg.pdf(path=str(name), width="1920px", height="1080px",
                                 print_background=True, prefer_css_page_size=False)
                    print(f"pdf -> {name.name}")
                await b.close()

        asyncio.run(pdf())


if __name__ == "__main__":
    main()
