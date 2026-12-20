# How to Play

Slide decks (LaTeX Beamer) on getting better at board games.

**Download the slides (PDF):** https://mristin.github.io/how-to-play/

| Game | Lectures |
|------|----------|
| [Catan](settlers-of-catan/README.md) | 10 weekly lectures, each with a 20-question quiz and solutions |

## Building locally

You need a TeX Live installation with `latexmk`
(on Debian/Ubuntu: `latexmk lmodern texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended texlive-pictures`).

```bash
make          # build main.pdf (animated slides) and handout.pdf for every lecture
make check    # quick structural checks (no TeX needed)
make site     # build and assemble the download site in _site/
make clean    # remove build files
```

Build artefacts (including PDFs) are git-ignored. On every push to `main`,
GitHub Actions builds all lectures and publishes them to GitHub Pages
(`.github/workflows/publish.yml`).
