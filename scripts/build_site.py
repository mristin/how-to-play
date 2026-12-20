#!/usr/bin/env python3
"""Assemble the GitHub Pages site from built lecture PDFs.

For every `<game>/lecture-NN-slug/`, `main.pdf` (animated slides) is copied to
`<out>/<game>/lecture-NN-slug-slides.pdf` and `handout.pdf` to
`<out>/<game>/lecture-NN-slug-handout.pdf`; an index.html listing all games
and lectures is written to `<out>/index.html`.
"""
import html
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def lecture_info(tex: pathlib.Path):
    m = re.search(r"\\lecturesetup\{(\d+)\}\{([^}]*)\}\{([^}]*)\}", tex.read_text("utf-8"))
    if not m:
        return None, tex.parent.name, ""
    clean = lambda s: s.replace("--", "\u2013").replace("``", "\u201c").replace("''", "\u201d")
    return int(m.group(1)), clean(m.group(2)), clean(m.group(3))


def main() -> int:
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site").resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    sections = []
    for game_dir in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith(".")):
        lectures = sorted(game_dir.glob("lecture-*/main.tex"))
        if not lectures:
            continue
        items = []
        for tex in lectures:
            links = []
            for src, kind, label in (("handout.pdf", "handout", "handout"),
                                     ("main.pdf", "slides", "slides with animations")):
                pdf = tex.parent / src
                if not pdf.exists():
                    print(f"missing {pdf}", file=sys.stderr)
                    return 1
                target = out / game_dir.name / f"{tex.parent.name}-{kind}.pdf"
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(pdf, target)
                href = f"{game_dir.name}/{target.name}"
                links.append(f'<a href="{html.escape(href)}">{label}</a>')
            num, title, subtitle = lecture_info(tex)
            label = f"Lecture {num}: {title}" if num is not None else title
            items.append(
                f'<li><strong>{html.escape(label)}</strong>'
                f'<span class="sub">{html.escape(subtitle)}</span>'
                f'<span class="dl">PDF: {" &middot; ".join(links)}</span></li>')
        name = game_dir.name.replace("-", " ").title()
        sections.append(f"<section><h2>{html.escape(name)}</h2><ol>{''.join(items)}</ol></section>")

    (out / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>How to Play: lecture slides</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 46rem; margin: 3rem auto; padding: 0 1rem; color: #222; line-height: 1.5; }}
  h1 {{ color: #B5452B; }}
  h2 {{ border-bottom: 2px solid #B5452B; padding-bottom: .2rem; }}
  li {{ margin: .6rem 0; }}
  a {{ color: #1565C0; font-weight: 600; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  .sub {{ display: block; color: #666; font-style: italic; }}
  .dl {{ display: block; font-size: .95rem; }}
</style>
</head>
<body>
<h1>How to Play</h1>
<p>Free slide decks (PDF) on getting better at board games. Each lecture ends with a 20-question quiz and solutions. The <em>handout</em> has one page per slide for reading; the <em>slides</em> version contains the animation steps for presenting.</p>
{''.join(sections)}
</body>
</html>
""", "utf-8")
    print(f"site written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
