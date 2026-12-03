"""The stepped slides of the kickoff talk (``index.qmd``), in LaTeX (the PDF) and HTML (the
browser).

``write()`` writes the steps of the background slide and the slide of spoke formation into
``index.qmd``. Each slide is a list of items, ``(first, last, x, y, width, latex, html)``: shown
from step ``first`` to ``last``, at ``x, y`` mm from the top left of the 160 x 90 mm slide
(``\\place`` in ``talk-beamer.tex``, ``.place`` and ``--mm`` in ``talk.css``). The figures and
their JSON (positions for the zoom lines) are in ``figures/``.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"
DASH_TEX = "mag, line width=0.9pt, dash pattern=on 2.5pt off 1.5pt"
DASH_SVG = (
    'stroke="#d7261e" stroke-width="0.32" stroke-dasharray="0.9 0.55" fill="none"'
)


def mm(x):
    """A length in the units of the slide, for the HTML."""
    return f"calc({x} * var(--mm))"


def at(x, y):
    """A point of the slide, for TikZ."""
    return f"([xshift={x:.2f}mm, yshift=-{y:.2f}mm]current page.north west)"


class Slide:
    """The steps of one slide: items, and dashed zoom lines over the whole page."""

    def __init__(self, steps):
        self.n = steps
        self.items = []
        self.zooms = []  # (first, last, segments, rectangle or None)

    def spec(self, first, last):
        """The Beamer overlay of steps ``first`` to ``last``."""
        if last == self.n:
            return f"{first}-"
        return f"{first}" if first == last else f"{first}-{last}"

    def fragment(self, first, last, style, content):
        """A block shown from step ``first`` to ``last`` in reveal.js."""
        if first == 1 and last == self.n:
            return f'<div class="place" style="{style}">{content}</div>'
        if last == self.n:
            return f'<div class="place fragment fade-in" data-fragment-index="{first - 1}" style="{style}">{content}</div>'
        if first == 1:
            return f'<div class="place fragment fade-out" data-fragment-index="{last}" style="{style}">{content}</div>'
        if first == last:
            return f'<div class="place fragment fade-in-then-out" data-fragment-index="{first - 1}" style="{style}">{content}</div>'
        return (
            f'<div class="place fragment fade-in" data-fragment-index="{first - 1}" style="{style}">'
            f'<div class="fragment fade-out" data-fragment-index="{last}">{content}</div></div>'
        )

    def add(self, first, last, x, y, w, latex, html):
        self.items.append((first, last, x, y, w, latex, html))

    def text(self, first, last, x, y, w, latex, html):
        self.add(first, last, x, y, w, latex, html)

    def small(self, first, last, x, y, w, latex, html, size=8):
        self.add(
            first,
            last,
            x,
            y,
            w,
            rf"\fontsize{{{size}}}{{{size * 1.22:.1f}}}\selectfont " + latex,
            f'<span style="font-size: calc({size * 0.96:.1f} * var(--pt));">{html}</span>',
        )

    def centred(self, first, last, x, y, w, latex, html):
        self.add(
            first,
            last,
            x,
            y,
            w,
            r"\centering " + latex,
            f'<div style="text-align: center;">{html}</div>',
        )

    def image(self, first, last, x, y, w, name, height=None):
        if height:
            self.add(
                first,
                last,
                x,
                y,
                w,
                rf"\includegraphics[height={height}mm]{{figures/{name}}}",
                f'<img src="figures/{name}" style="height: {mm(height)};">',
            )
        else:
            self.add(
                first,
                last,
                x,
                y,
                w,
                rf"\includegraphics[width={w}mm]{{figures/{name}}}",
                f'<img src="figures/{name}" style="width: {mm(w)};">',
            )

    def clip(self, first, last, x, y, w, name, still=None, loop=True):
        """A clip in the browser (``name.mp4``), its still in the PDF (``still`` or ``name.png``)."""
        self.add(
            first,
            last,
            x,
            y,
            w,
            rf"\includegraphics[width={w}mm]{{figures/{still or name + '.png'}}}",
            f'<video data-autoplay muted playsinline{" loop" if loop else ""} src="figures/{name}.mp4" style="width: {mm(w)};"></video>',
        )

    def zoom(self, first, last, segments, rectangle=None):
        self.zooms.append((first, last, segments, rectangle))

    def code(self):
        """The LaTeX and the HTML lines of the steps."""
        tex, html = [], []
        for first, last, x, y, w, latex, content in self.items:
            tex.append(
                rf"\only<{self.spec(first, last)}>{{\place{{{x}}}{{{y}}}{{{w}}}{{{latex}}}}}"
            )
            html.append(
                self.fragment(
                    first,
                    last,
                    f"left: {mm(x)}; top: {mm(y)}; width: {mm(w)};",
                    content,
                )
            )
        for first, last, segments, rectangle in self.zooms:
            draw = []
            if rectangle:
                draw.append(
                    rf"  \draw[{DASH_TEX}] {at(*rectangle[0])} rectangle {at(*rectangle[1])};"
                )
            draw += [rf"  \draw[{DASH_TEX}] {at(*a)} -- {at(*b)};" for a, b in segments]
            tex.append(
                rf"\only<{self.spec(first, last)}>{{\begin{{tikzpicture}}[remember picture, overlay]"
                + "\n"
                + "\n".join(draw)
                + "\n"
                + r"\end{tikzpicture}}"
            )
            svg = ""
            if rectangle:
                (x0, y0), (x1, y1) = rectangle
                svg += f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{x1 - x0:.2f}" height="{y1 - y0:.2f}" {DASH_SVG}/>'
            svg += "".join(
                f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" {DASH_SVG}/>'
                for a, b in segments
            )
            page = f'<svg style="position: absolute; left: 0; top: 0; width: {mm(160)}; height: {mm(90)}; overflow: visible;" viewBox="0 0 160 90">{svg}</svg>'
            html.append(
                self.fragment(
                    first,
                    last,
                    f"left: 0; top: 0; width: {mm(160)}; height: {mm(90)};",
                    page,
                )
            )
        return tex, html


# --- the background: the beamline, ONIX, Struphy ----------------------------------------------

BEAM = (4, 45, 76)  # the beamline while zoomed: x, y, width [mm]
PANEL = (79, 33, 79)  # the ONIX panel: x, y, width [mm]
FRAME = (169, 941, 69, 543)  # the plot frame in the ONIX picture [px], of 1150 x 630
SENTENCE = (6, 25.5, 148)

B_TEXT = {
    "heat": (
        r"\textbf{\color{mag}PhD: heating a fusion plasma with neutral beam injection.}",
        '<b class="mag">PhD: heating a fusion plasma with neutral beam injection.</b>',
    ),
    "ions": (
        r"\textbf{\color{mag}Step 1:} generate and accelerate H$^-$ ions.",
        '<b class="mag">Step 1:</b> generate and accelerate H<sup>−</sup> ions.',
    ),
    "neutral": (
        r"\textbf{\color{mag}Step 2:} neutralize the ions and inject them into the tokamak.",
        '<b class="mag">Step 2:</b> neutralize the ions and inject them into the tokamak.',
    ),
    "extraction": (
        r"\textbf{\color{mag}H$^-$ extraction.} H$^-$ ions form on the caesium-covered plasma grid; the extraction voltage pulls them out of the plasma, through the meniscus, into a beamlet.",
        '<b class="mag">H<sup>−</sup> extraction.</b> H<sup>−</sup> ions form on the caesium-covered plasma grid; the extraction voltage pulls them out of the plasma, through the meniscus, into a beamlet.',
    ),
    "beamlet": (
        r"\textbf{\color{mag}H$^-$ extraction:} the H$^-$ density of one beamlet, pulled out of the source plasma through the plasma grid (PG), then accelerated.",
        '<b class="mag">H<sup>−</sup> extraction:</b> the H<sup>−</sup> density of one beamlet, pulled out of the source plasma through the plasma grid (PG), then accelerated.',
    ),
    "struphy": (
        r"\textbf{\color{mag}Postdoc:} worked on various codes for kinetic, fluid and hybrid plasma simulations.",
        '<b class="mag">Postdoc:</b> worked on various codes for kinetic, fluid and hybrid plasma simulations.',
    ),
    # the co-extracted electrons, left out for now
    "extraction_electrons": (
        r"\textbf{\color{mag}H$^-$ extraction.} H$^-$ ions form on the caesium-covered plasma grid and are pulled out into a beamlet. Electrons come out too: magnets in the extraction grid bend them onto it.",
        '<b class="mag">H<sup>−</sup> extraction.</b> H<sup>−</sup> ions form on the caesium-covered plasma grid and are pulled out into a beamlet. Electrons come out too: magnets in the extraction grid bend them onto it.',
    ),
}


def background() -> Slide:
    """The background slide: the beamline built up, the zoom into one aperture (ONIX), and the
    zoom into the tokamak (Struphy)."""
    plan = [
        ("heat", "nbi_step_1.png"),
        ("ions", "nbi_step_2.png"),
        ("neutral", "nbi_step_4.png"),
        # the schematic of the extraction and of the co-extracted electrons, left out for now:
        # ("extraction", "extraction_1.png"),
        # ("extraction_electrons", "extraction_2.png"),
        ("beamlet", "onix_marked.png"),
        ("struphy", None),
    ]
    slide = Slide(len(plan))
    panels = [
        k for k, (_, name) in enumerate(plan, 1) if name and not name.startswith("nbi_")
    ]
    struphy = len(plan)
    for k, (key, name) in enumerate(plan, 1):
        slide.text(k, k, *SENTENCE, *B_TEXT[key])
        if name and name.startswith("nbi_"):
            slide.image(k, k, 14, 36, 132, name)
        elif name:
            slide.image(k, k, *PANEL, name)
    slide.image(panels[0], struphy, *BEAM, "nbi_step_4.png")
    slide.image(struphy, struphy, 84, 35, 48, "struphy_tokamak_markers.png")
    slide.image(struphy, struphy, 84, 61, 50, "struphy_stellarator_markers.png")
    slide.small(
        struphy,
        struphy,
        133,
        41,
        25,
        r"\textbf{ASDEX Upgrade}\par{\color{soft}tokamak, EQDSK equilibrium}",
        '<b>ASDEX Upgrade</b><br><span class="soft">tokamak, EQDSK equilibrium</span>',
        size=7,
    )
    slide.small(
        struphy,
        struphy,
        135,
        67,
        23,
        r"\textbf{W7-X}\par{\color{soft}stellarator, GVEC equilibrium}",
        '<b>W7-X</b><br><span class="soft">stellarator, GVEC equilibrium</span>',
        size=7,
    )
    # the zoom into the aperture: the ONIX box of the beamline to the frame of the plot
    box = json.loads((FIGURES / "nbi_step_4.json").read_text())
    bx, by, bw = BEAM
    bh = bw * 3.7 / 10.4
    px, py, pw = PANEL
    ph = pw * 630 / 1150
    left, _, top, bottom = FRAME
    start = [
        (bx + bw * box[c][0], by + bh * box[c][1])
        for c in ("top_right", "bottom_right")
    ]
    end = [
        (px + pw * left / 1150, py + ph * top / 630),
        (px + pw * left / 1150, py + ph * bottom / 630),
    ]
    slide.zoom(panels[0], panels[-1], list(zip(start, end, strict=True)))
    # the zoom into the tokamak: Struphy's devices
    (t0x, t0y), (t1x, t1y) = box["tokamak"]
    x0, y0, x1, y1 = bx + bw * t0x, by + bh * t0y, bx + bw * t1x, by + bh * t1y
    slide.zoom(
        struphy,
        struphy,
        [((x1, y0), (83.0, 35.0)), ((x1, y1), (83.0, 85.0))],
        ((x0, y0), (x1, y1)),
    )
    return slide


# --- spoke formation in magnetrons ------------------------------------------------------------

LX, LY, LW = 6, 31, 66  # the side view in the left column
LH = LW * 4.65 / 6.5
LABELLED = (9.3 + 3.25) / 6.5  # the width of the side views with labels, in that of LW
RX, RY, RH = 86, 28, 56  # the map of the refinement in the right column
RW = RH * 5.6 / 4.6
TOP = (6, 18.5, 108)  # the sentence of a step, left of the photo
#: The photo of a magnetron discharge, top right: x, y, width [mm].
PHOTO = (117, 3, 38)

#: The sentences of the side views ``step_magnetron_left_{k}.png``; the third, the ions and
#: the sputtering, is left out for now.
M_TEXT = {
    1: None,  # the figure needs no sentence
    2: (
        r"Magnets trap the electrons: they drift along $\mathbf{E}\times\mathbf{B}$ and ionize the argon.",
        "Magnets trap the electrons: they drift along <b>E</b>×<b>B</b> and ionize the argon.",
    ),
    3: (
        r"The ions sputter metal atoms off the target, which coat the substrate.",
        "The ions sputter metal atoms off the target, which coat the substrate.",
    ),
}
#: How a spoke forms: (clip ``spoke_form_{k}``, sentence).
FORMATION = [
    (
        1,
        (
            r"\textcolor{mag}{Slice} through the racetrack, seen from above: electrons race around the ring, at about 100\,km/s.",
            '<span class="mag">Slice</span> through the racetrack, seen from above: electrons race around the ring, at about 100 km/s.',
        ),
    ),
    (
        4,
        (
            r"\textbf{A spoke forms}: charges separate at a bump; $E_\theta\times B$ pushes electrons out.",
            "<b>A spoke forms</b>: charges separate at a bump; <i>E</i><sub>θ</sub>×<i>B</i> pushes electrons out.",
        ),
    ),
    (
        5,
        (
            r"\textbf{It moves} as an ionization wave, at about 10\,km/s.",
            "<b>It moves</b> as an ionization wave, at about 10 km/s.",
        ),
    ),
]
ZOOM_TEXT = (
    r"Zoom into the $r$--$z$ plane: the \textbf{plasma density} of a model DC magnetron.",
    "Zoom into the <i>r</i>–<i>z</i> plane: the <b>plasma density</b> of a model DC magnetron.",
)
#: The refinement in three steps: the map alone, the finest cell everywhere, and the refined
#: mesh, each with its picture (``step_grid_{name}.png``) and sentence.
MAPS = [
    ("plasma", ZOOM_TEXT),
    (
        "uniform",
        (
            r"\textbf{Uniform grid}: 0.1\,mm cells everywhere, 65\,536 cells.",
            "<b>Uniform grid</b>: 0.1 mm cells everywhere, 65 536 cells.",
        ),
    ),
    (
        "amr",
        (
            r"\textbf{Mesh refinement}: small cells only where needed, one to two orders of magnitude fewer cells.",
            "<b>Mesh refinement</b>: small cells only where needed, one to two orders of magnitude fewer cells.",
        ),
    ),
]
DC_CAPTION = (
    r"\fontsize{7.5}{9}\selectfont\textbf{DC magnetron}, low current:\par\textcolor{mag}{against} $\mathbf{E}\times\mathbf{B}$, 1--2\,km/s",
    '<span style="font-size: calc(7.2 * var(--pt));"><b>DC magnetron</b>, low current:<br><span class="mag">against</span> <b>E</b>×<b>B</b>, 1–2 km/s</span>',
)
HIPIMS_CAPTION = (
    r"\fontsize{7.5}{9}\selectfont\textbf{HiPIMS}:\par\textcolor{mag}{along} $\mathbf{E}\times\mathbf{B}$, about 10\,km/s",
    '<span style="font-size: calc(7.2 * var(--pt));"><b>HiPIMS</b>:<br><span class="mag">along</span> <b>E</b>×<b>B</b>, about 10 km/s</span>',
)


def spokes(photo=False) -> Slide:
    """The slide of spoke formation: the magnetron, how a spoke forms in a slice through the
    racetrack, what spokes look like, and the zoom into the r-z plane: the uniform grid it
    would need, and the refined one. With ``photo``, the side views are drawn over the photo
    of a magnetron discharge, which then is not shown on its own."""
    tail = "_photo" if photo else ""
    # the first side views in the left column already, with their labels on the right
    side = [(f"step_magnetron_left_{k}{tail}.png", M_TEXT[k]) for k in (1, 2)]
    clips = FORMATION
    properties = 1  # number and direction in one step
    first_clip = len(side) + 1  # the slice comes with the first view from above
    first_property = first_clip + len(clips)
    zoom = first_property + properties
    slide = Slide(zoom + len(MAPS) - 1)
    # a photo of a magnetron discharge, top right, on every step, with its source on it
    if photo:
        slide.small(1, slide.n, 6, 84, 60, r"\color{soft}Background photo: KINTEK", '<span class="soft">Background photo: KINTEK</span>', size=5)  # fmt: skip
    else:
        slide.image(1, slide.n, *PHOTO, "magnetron_photo.jpg")
        x, y, w = PHOTO
        slide.small(1, slide.n, x, y + w * 428 / 768 - 2.4, w - 0.8, r"\hfill\color{white}Photo: KINTEK", '<div style="text-align: right; color: white;">Photo: KINTEK</div>', size=4.5)  # fmt: skip
    for k, (name, words) in enumerate(side, 1):
        slide.image(k, k, LX, LY, round(LW * LABELLED, 2), name)
        if words:
            slide.text(k, k, *TOP, *words)
    slide.image(first_clip, zoom - 1, LX, LY, LW, f"step_magnetron_slice{tail}.png")
    for step, (clip, words) in enumerate(clips, first_clip):
        slide.clip(step, step, 91, 27, 60, f"spoke_form_{clip}", loop=clip == 1)
        slide.text(step, step, *TOP, *words)
    p = first_property
    slide.text(
        p,
        p,
        *TOP,
        r"\textbf{Number and direction}: one to a few spokes, against or along $\mathbf{E}\times\mathbf{B}$.",
        "<b>Number and direction</b>: one to a few spokes, against or along <b>E</b>×<b>B</b>.",
    )
    for k in range(4):
        slide.clip(p, p, 84 + 18 * k, 28, 16, f"spoke_mode_{k + 1}")
        slide.centred(
            p,
            p,
            84 + 18 * k,
            44.2,
            16,
            rf"\fontsize{{7}}{{8}}\selectfont $m = {k + 1}$",
            f'<span style="font-size: calc(6.8 * var(--pt));"><i>m</i> = {k + 1}</span>',
        )
    slide.clip(p, p, 88, 49, 27, "spoke_dc")
    slide.clip(p, p, 123, 49, 27, "spoke_hipims")
    slide.centred(p, p, 84, 76.5, 35, *DC_CAPTION)
    slide.centred(p, p, 119, 76.5, 35, *HIPIMS_CAPTION)
    n = slide.n
    slide.image(zoom, n, LX, LY, LW, f"step_magnetron_zoom{tail}.png")
    for step, (name, words) in enumerate(MAPS, zoom):
        slide.text(step, step, *TOP, *words)
        slide.image(
            step, step, RX, RY, round(RW, 2), f"step_grid_{name}.png", height=RH
        )
    box = json.loads((FIGURES / "step_magnetron_zoom.json").read_text())
    axes = json.loads((FIGURES / "step_grid.json").read_text())["axes"]
    start = [
        (LX + LW * box[c][0], LY + LH * box[c][1])
        for c in ("top_right", "bottom_right")
    ]
    end = [
        (RX + RW * axes[0], RY + RH * axes[1]),
        (RX + RW * axes[0], RY + RH * axes[3]),
    ]
    slide.zoom(zoom, n, list(zip(start, end, strict=True)))
    return slide


# --- writing the talks ------------------------------------------------------------------------


#: The lines that mark where the generated steps of a slide begin, in its LaTeX and its HTML.
TEX_MARK = "% the steps, written by talk_slides.py"
HTML_MARK = "<!-- the steps, written by talk_slides.py -->"


def replace_steps(text, title, next_title, slide):
    """``text`` with the steps of the slide ``title`` replaced: from the first stepped line of its
    LaTeX and of its HTML block to the end of the block (what comes before, a timeline, stays)."""
    a = text.index(f"## {title}\n")
    b = text.index(f"## {next_title}") if next_title else len(text)
    lines = text[a:b].split("\n")
    tex, html = slide.code()
    for marker, code, first in (
        (TEX_MARK, tex, r"\only<"),
        (HTML_MARK, html, '<div class="place fragment'),
    ):
        # the steps begin at their marker, or else (the first time) at the first stepped line
        i = next(
            (k for k, line in enumerate(lines) if line == marker),
            None,
        )
        if i is None:
            i = next(k for k, line in enumerate(lines) if line.startswith(first))
        j = next(k for k in range(i, len(lines)) if lines[k] == "```")
        lines[i:j] = [marker, *code]
    return text[:a] + "\n".join(lines) + text[b:]


BACKGROUND = "Background: simulating fusion plasmas"
SPOKES = "Spoke formation in magnetrons"
PLAN = "SPOKES3D: the plan"
#: A test: the slide of spoke formation again, its side views over the photo, at the end.
TEST = "Test: spokes over the photo"


def write() -> None:
    """The stepped slides of ``index.qmd``."""
    path = HERE / "index.qmd"
    text = path.read_text()
    text = replace_steps(text, BACKGROUND, SPOKES, background())
    text = replace_steps(text, SPOKES, PLAN, spokes())
    if "\n## Test:" in text:  # the test slide is written anew from the slide of spokes
        text = text[: text.index("\n## Test:")].rstrip("\n") + "\n"
    copy = text[text.index(f"## {SPOKES}\n") : text.index(f"## {PLAN}")]
    text += "\n" + copy.replace(f"## {SPOKES}\n", f"## {TEST}\n", 1).rstrip("\n") + "\n"
    text = replace_steps(text, TEST, None, spokes(photo=True))
    path.write_text(text)


if __name__ == "__main__":
    write()
