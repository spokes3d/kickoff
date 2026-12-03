# SPOKES3D at the STAR-Phy kickoff

The slides of the SPOKES3D talk at the STAR-Phy kickoff meeting, 4 December 2026: plasma spokes
in magnetrons, and how they will be simulated in 3D with adaptive mesh refinement.

- In the browser, with the animations: <https://spokes3d.github.io/kickoff/> (every step) and
  <https://spokes3d.github.io/kickoff/short.html> (three minutes).
- As PDF, with stills of the animations: `2026_12_04_starphy_kickoff_maxlin_slides.pdf` and
  `2026_12_04_starphy_kickoff_maxlin_slides_short.pdf`.

## Building

The slides are [Quarto](https://quarto.org) presentations with the plasma theme in
`_extensions/plasma` ([plasma-presentations](https://github.com/max-models/plasma-presentations)).
Each slide is drawn twice, in LaTeX for the PDF and in HTML for the browser, at the same
positions (`talk-beamer.tex`, `talk.css`). `index.qmd` has every step; `short.qmd` is written
from it by `talk_slides.py`, with the stepped slides in fewer steps.

```bash
python talk_slides.py                          # the stepped slides of index.qmd, and short.qmd
quarto render index.qmd --to plasma-revealjs   # index.html, served by GitHub Pages
quarto render index.qmd --to plasma-beamer     # index.pdf (lualatex)
```

The same for `short.qmd`. The rendered HTML (`index.html`, `short.html` and their `_files`) is
committed, and GitHub Pages serves it from `main`. The figures in `figures/` are drawn from
SPOKES3D simulations; the photo of a magnetron discharge is by KINTEK.
