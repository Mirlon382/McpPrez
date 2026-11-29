#!/usr/bin/env python3
"""Build the deck: slides.md + theme/ -> index.html (self-contained) and McpPrez.pdf.

    uv run --with markdown build.py            # html only
    uv run --with markdown --with playwright build.py --pdf

Slides are separated by HTML comments:

    <!-- slide bg=night eyebrow="01 — Le problème" kicker="N × M" foot="…" spread -->

A line containing only `:::` splits the slide body into columns.
Fenced blocks tagged stats / rows / flow / prs become layout widgets:

    ```stats
    131 → 0 | marqueurs « Fixme »
    ```
"""
import argparse
import base64
import html
import re
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
CSS = ROOT / "theme" / "deck.css"
SLIDES = ROOT / "slides.md"
FONTS = {
    "fonts/plex-sans-var.woff2": "Plex Sans",
    "fonts/plex-mono-400.woff2": "Plex Mono",
    "fonts/plex-mono-500.woff2": "Plex Mono",
    "fonts/newsreader-var.woff2": "Newsreader",
}

TEMPLATE = """<!DOCTYPE html>
<html lang="{lang}">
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
<div id="hint">← → · f · p</div>
<script>
(function(){{
  var slides=[].slice.call(document.querySelectorAll('.slide'));
  var i=0, stage=document.getElementById('stage'), bar=document.getElementById('bar');
  var key='mcpprez.slide';
  function fit(){{
    var s=Math.min(window.innerWidth/1920, window.innerHeight/1080);
    stage.style.transform='scale('+s+')';
  }}
  function show(n){{
    i=Math.max(0,Math.min(slides.length-1,n));
    slides.forEach(function(s,k){{ s.classList.toggle('on',k===i); }});
    bar.style.width=((i+1)/slides.length*100)+'%';
    try{{ localStorage.setItem(key,i); }}catch(e){{}}
  }}
  function fromHash(){{
    var m=/^#(\\d+)$/.exec(location.hash); return m?parseInt(m[1],10)-1:null;
  }}
  window.addEventListener('resize',fit);
  document.addEventListener('keydown',function(e){{
    if(['ArrowRight','ArrowDown','PageDown',' '].indexOf(e.key)>=0){{e.preventDefault();show(i+1);}}
    else if(['ArrowLeft','ArrowUp','PageUp'].indexOf(e.key)>=0){{e.preventDefault();show(i-1);}}
    else if(['Home'].indexOf(e.key)>=0){{show(0);}}
    else if(['End'].indexOf(e.key)>=0){{show(slides.length-1);}}
    else if(e.key==='f'||e.key==='F'){{
      if(!document.fullscreenElement){{document.documentElement.requestFullscreen&&document.documentElement.requestFullscreen();}}
      else{{document.exitFullscreen&&document.exitFullscreen();}}
    }}
    else if(e.key==='p'||e.key==='P'){{window.print();}}
  }});
  document.addEventListener('click',function(e){{
    if(e.clientX<window.innerWidth*0.28) show(i-1);
    else if(e.clientX>window.innerWidth*0.72) show(i+1);
  }});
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
    """Render inline markdown (code spans, emphasis) inside a widget cell."""
    out = markdown.markdown(text, extensions=["extra"]).strip()
    if out.startswith("<p>") and out.endswith("</p>"):
        out = out[3:-4]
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
        code = m.group(2)
        out = []
        for line in code.split("\n"):
            s = line.strip()
            if s.startswith("#") or s.startswith("//"):
                out.append(f'<span class="c">{line}</span>')
            else:
                out.append(line)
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
            blocks.append(f'<div class="cols" style="grid-template-columns:{cols}">' + "".join(f"<div>{h}</div>" for h in buf) + "</div>")
        buf.clear()

    for s in segs:
        if s["role"] == "full":
            flush()
            blocks.append(f'<div class="band">{s["html"]}</div>')
        else:
            buf.append(s["html"])
    flush()
    return "\n".join(b for b in blocks if b.strip())


def section(i: int, total: int, raw: str, content: str, cover: bool, end: bool) -> str:
    bg = raw.get("bg", "paper")
    body_cls = "body" + (" spread" if raw.get("spread") else "") + (" dense" if raw.get("dense") else "")
    if cover or end:
        cls = "slide bare" if not end else "slide"
        head = ""
        if end and raw.get("eyebrow"):
            head = (f'<div class="head"><div class="eyebrow">{raw["eyebrow"]}</div>'
                    f'<div class="kicker">{raw.get("kicker", "")}</div></div>')
        foot = (f'<div class="foot"><div>{raw.get("foot", "")}</div>'
                f'<div class="num">{i:02d} / {total:02d}</div></div>') if raw.get("foot") else ""
        return (f'<section class="{cls}" data-bg="{bg}">{head}'
                f'<div class="{"cover" if cover else "end"}">{content}</div>{foot}</section>')

    head = (f'<div class="head"><div class="eyebrow">{raw.get("eyebrow", "")}</div>'
            f'<div class="kicker">{raw.get("kicker", "")}</div></div>')
    foot = (f'<div class="foot"><div>{raw.get("foot", "")}</div>'
            f'<div class="num">{i:02d} / {total:02d}</div></div>')
    return (f'<section class="slide" data-bg="{bg}">{head}'
            f'<div class="{body_cls}">{content}</div>{foot}</section>')


def cover_content(rendered: str, raw: dict) -> str:
    meta = "".join(f"<div>{m.strip()}</div>" for m in raw.get("meta", "").split("|") if m.strip())
    rendered = rendered.replace("<p>", '<p class="lead">', 1) if "<p>" in rendered else rendered
    eyebrow = f'<div class="eyebrow">{raw.get("eyebrow", "")}</div>' if raw.get("eyebrow") else ""
    return (f'<div style="display:grid;gap:28px;align-content:center">{eyebrow}{rendered}</div>'
            f'<div><div class="rule"></div><div class="meta">{meta}</div></div>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", action="store_true")
    args = ap.parse_args()

    src = SLIDES.read_text(encoding="utf-8")
    parts = re.split(r"<!--\s*slide:?\s*(.*?)\s*-->", src, flags=re.S)
    preamble, blocks = parts[0], parts[1:]

    pairs = [(directives(blocks[k]), blocks[k + 1]) for k in range(0, len(blocks) - 1, 2)]
    total = len(pairs)

    css = CSS.read_text(encoding="utf-8")
    for rel in FONTS:
        b64 = base64.b64encode((ROOT / "theme" / rel).read_bytes()).decode()
        css = css.replace(f"url({rel})", f"url(data:font/woff2;base64,{b64})")

    slides = []
    for n, (raw, text) in enumerate(pairs, start=1):
        rendered = build_body(text, raw.get("ratio", ""))
        if raw.get("layout") == "cover":
            inner = cover_content(rendered, raw)
            slides.append(section(n, total, raw, inner, True, False))
        elif raw.get("layout") == "end":
            slides.append(section(n, total, raw, rendered, False, True))
        else:
            slides.append(section(n, total, raw, rendered, False, False))

    title = re.search(r"title:\s*(.+)", preamble)
    out = TEMPLATE.format(
        lang="fr",
        title=(title.group(1).strip() if title else "McpPrez"),
        description="MCP à l'Insee — du POC au portefeuille de serveurs",
        css=css,
        slides="\n".join(slides),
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
    print(f"{total} slides -> {target} ({len(out) / 1024:.0f} KB)")

    if args.pdf:
        import asyncio
        from playwright.async_api import async_playwright

        async def pdf():
            async with async_playwright() as p:
                b = await p.chromium.launch()
                pg = await b.new_page(viewport={"width": 1920, "height": 1080})
                await pg.goto(target.as_uri(), wait_until="load")
                await pg.wait_for_timeout(600)
                await pg.pdf(path=str(ROOT / "McpPrez.pdf"), width="1920px", height="1080px",
                             print_background=True, prefer_css_page_size=False)
                await b.close()

        asyncio.run(pdf())
        print("pdf -> McpPrez.pdf")


if __name__ == "__main__":
    main()
