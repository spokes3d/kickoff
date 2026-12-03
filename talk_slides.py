"""The stepped slides of the kickoff talk, in LaTeX (the PDF) and HTML (the browser), for its full
version (``index.qmd``) and its short one (``short.qmd``).

``write_full()`` writes the steps of the background slide and the slide of spoke formation into
``index.qmd``; ``write_short()`` writes ``short.qmd``: ``index.qmd`` with those two slides in
fewer steps. Each slide is a list of items, ``(first, last, x, y,
width, latex, html)``: shown from step ``first`` to ``last``, at ``x, y`` mm from the top left
of the 160 x 90 mm slide (``\\place`` in ``talk-beamer.tex``, ``.place`` and ``--mm`` in
``talk.css``). The figures and their JSON (positions for the zoom lines) are in ``figures/``.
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
    "onix": (
        r"\textbf{\color{mag}ONIX: 3D particle-in-cell} at one aperture, where the ions leave the plasma; IBSimu follows them through the grids.",
        '<b class="mag">ONIX: 3D particle-in-cell</b> at one aperture, where the ions leave the plasma; IBSimu follows them through the grids.',
    ),
    "extraction": (
        r"\textbf{\color{mag}H$^-$ extraction.} H$^-$ ions form on the caesium-covered plasma grid; the extraction voltage pulls them out of the plasma, through the meniscus, into a beamlet.",
        '<b class="mag">H<sup>−</sup> extraction.</b> H<sup>−</sup> ions form on the caesium-covered plasma grid; the extraction voltage pulls them out of the plasma, through the meniscus, into a beamlet.',
    ),
    "electrons": (
        r"\textbf{\color{mag}Co-extracted electrons.} Electrons, negative too, are pulled out with the ions. Magnets in the extraction grid bend them onto it; their heat load limits the beam.",
        '<b class="mag">Co-extracted electrons.</b> Electrons, negative too, are pulled out with the ions. Magnets in the extraction grid bend them onto it; their heat load limits the beam.',
    ),
    "beamlet": (
        r"\textbf{\color{mag}One beamlet.} The H$^-$ density from ONIX and IBSimu: extracted through the plasma grid (PG), then accelerated.",
        '<b class="mag">One beamlet.</b> The H<sup>−</sup> density from ONIX and IBSimu: extracted through the plasma grid (PG), then accelerated.',
    ),
    "struphy": (
        r"\textbf{\color{mag}Postdoc: Struphy}: structure-preserving finite elements (FEEC) and particle-in-cell (dots), for hybrid MHD--kinetic models on mapped geometries.",
        '<b class="mag">Postdoc: Struphy</b>: structure-preserving finite elements (FEEC) and particle-in-cell (dots), for hybrid MHD–kinetic models on mapped geometries.',
    ),
    # the short version
    "neutral_onix": (
        r"\textbf{\color{mag}Step 2:} neutralize the ions and inject them into the tokamak.",
        '<b class="mag">Step 2:</b> neutralize the ions and inject them into the tokamak.',
    ),
    "extraction_electrons": (
        r"\textbf{\color{mag}H$^-$ extraction.} H$^-$ ions form on the caesium-covered plasma grid and are pulled out into a beamlet. Electrons come out too: magnets in the extraction grid bend them onto it.",
        '<b class="mag">H<sup>−</sup> extraction.</b> H<sup>−</sup> ions form on the caesium-covered plasma grid and are pulled out into a beamlet. Electrons come out too: magnets in the extraction grid bend them onto it.',
    ),
}


def background(short=False) -> Slide:
    """The background slide: the beamline built up, the zoom into one aperture (ONIX), and the
    zoom into the tokamak (Struphy)."""
    if short:
        plan = [
            ("heat", "nbi_step_1.png"),
            ("ions", "nbi_step_2.png"),
            ("neutral_onix", "nbi_step_4.png"),
            ("extraction", "extraction_1.png"),
            # the co-extracted electrons, left out for now:
            # ("extraction_electrons", "extraction_2.png"),
            ("beamlet", "onix_density.png"),
            ("struphy", None),
        ]
    else:
        plan = [
            ("heat", "nbi_step_1.png"),
            ("ions", "nbi_step_2.png"),
            ("neutral", "nbi_step_3.png"),
            ("onix", "nbi_step_4.png"),
            ("extraction", "extraction_1.png"),
            # the co-extracted electrons, left out for now:
            # ("electrons", "extraction_2.png"),
            ("beamlet", "onix_density.png"),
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
RX, RY, RH = 86, 28, 56  # the map of the refinement in the right column
RW = RH * 5.6 / 4.6
TOP = (6, 18.5, 148)  # the sentence of a step
PHOTO = (
    129,
    2.5,
    26,
)  # the photo of a magnetron discharge, top right: x, y, width [mm]

M_TEXT = {
    1: (
        r"A metal target, the cathode at $-400$\,V, faces the substrate.",
        "A metal target, the cathode at −400 V, faces the substrate.",
    ),
    2: (
        r"Argon at 0.5\,Pa fills the gap; $\mathbf{E}$ points into the target.",
        "Argon at 0.5 Pa fills the gap; <b>E</b> points into the target.",
    ),
    3: (
        r"Electrons ionize the argon: e$^-$ + Ar $\rightarrow$ Ar$^+$ + 2\,e$^-$.",
        "Electrons ionize the argon: e<sup>−</sup> + Ar → Ar<sup>+</sup> + 2 e<sup>−</sup>.",
    ),
    4: (
        r"Magnets arch $\mathbf{B}$ over the target.",
        "Magnets arch <b>B</b> over the target.",
    ),
    5: (
        r"Trapped electrons drift along $\mathbf{E}\times\mathbf{B}$: a dense plasma.",
        "Trapped electrons drift along <b>E</b>×<b>B</b>: a dense plasma.",
    ),
    6: (
        r"$\mathbf{E}$ pulls the heavy ions into the target.",
        "<b>E</b> pulls the heavy ions into the target.",
    ),
    7: (
        r"They sputter metal atoms, which coat the substrate.",
        "They sputter metal atoms, which coat the substrate.",
    ),
    # the short version
    "short_1": (
        r"A metal target, the cathode at $-400$\,V, faces the substrate, in argon at 0.5\,Pa.",
        "A metal target, the cathode at −400 V, faces the substrate, in argon at 0.5 Pa.",
    ),
    "short_2": (
        r"Magnets trap the electrons: they drift along $\mathbf{E}\times\mathbf{B}$ and ionize the argon.",
        "Magnets trap the electrons: they drift along <b>E</b>×<b>B</b> and ionize the argon.",
    ),
    "short_3": (
        r"The ions sputter metal atoms off the target, which coat the substrate.",
        "The ions sputter metal atoms off the target, which coat the substrate.",
    ),
}
FORMATION = {
    1: (
        r"\textcolor{mag}{Slice} through the racetrack, seen from above: electrons race around the ring, at about 100\,km/s.",
        '<span class="mag">Slice</span> through the racetrack, seen from above: electrons race around the ring, at about 100 km/s.',
    ),
    2: (
        r"\textbf{A small bump} of extra plasma.",
        "<b>A small bump</b> of extra plasma.",
    ),
    3: (
        r"\textbf{Charges separate} at its edges: an azimuthal field $E_\theta$.",
        "<b>Charges separate</b> at its edges: an azimuthal field <i>E</i><sub>θ</sub>.",
    ),
    4: (
        r"\textbf{It grows}: $E_\theta\times B$ pushes electrons out, and a \textcolor{mag}{spoke} forms.",
        '<b>It grows</b>: <i>E</i><sub>θ</sub>×<i>B</i> pushes electrons out, and a <span class="mag">spoke</span> forms.',
    ),
    5: (
        r"\textbf{It moves} as an ionization wave, at about 10\,km/s.",
        "<b>It moves</b> as an ionization wave, at about 10 km/s.",
    ),
    # the short version: the bump, the charges and the growth in one step
    "grows": (
        r"\textbf{A spoke forms}: charges separate at a bump; $E_\theta\times B$ pushes electrons out.",
        "<b>A spoke forms</b>: charges separate at a bump; <i>E</i><sub>θ</sub>×<i>B</i> pushes electrons out.",
    ),
}
OPEN = (
    r"\textcolor{mag}{\textbf{Open}}: what sets their number, direction and speed, and the current they carry.",
    '<span class="mag"><b>Open</b></span>: what sets their number, direction and speed, and the current they carry.',
)
ZOOM_TEXT = (
    r"Zoom into the $r$--$z$ plane: the \textbf{Debye length} of a model DC plasma, 0.1 to 4\,mm.",
    "Zoom into the <i>r</i>–<i>z</i> plane: the <b>Debye length</b> of a model DC plasma, 0.1 to 4 mm.",
)
AMR_TEXT = (
    r"\textbf{Mesh refinement}: halve every cell larger than the local Debye length. \textcolor{mag}{Red}: new cuts.",
    '<b>Mesh refinement</b>: halve every cell larger than the local Debye length. <span class="mag">Red</span>: new cuts.',
)
HIPIMS_TEXT = (
    r"\textbf{Small cells only where needed}: in HiPIMS, 4\,$\mu$m cells, $10^{11}$ for a 2\,cm cube without it.",
    "<b>Small cells only where needed</b>: in HiPIMS, 4 µm cells, 10<sup>11</sup> for a 2 cm cube without it.",
)
DC_CAPTION = (
    r"\fontsize{7.5}{9}\selectfont\textbf{DC magnetron}, low current:\par\textcolor{mag}{against} $\mathbf{E}\times\mathbf{B}$, 1--2\,km/s",
    '<span style="font-size: calc(7.2 * var(--pt));"><b>DC magnetron</b>, low current:<br><span class="mag">against</span> <b>E</b>×<b>B</b>, 1–2 km/s</span>',
)
HIPIMS_CAPTION = (
    r"\fontsize{7.5}{9}\selectfont\textbf{HiPIMS}:\par\textcolor{mag}{along} $\mathbf{E}\times\mathbf{B}$, about 10\,km/s",
    '<span style="font-size: calc(7.2 * var(--pt));"><b>HiPIMS</b>:<br><span class="mag">along</span> <b>E</b>×<b>B</b>, about 10 km/s</span>',
)


def arrow(slide, first, last, x, y):
    slide.add(
        first,
        last,
        x,
        y,
        5,
        r"{\fontsize{14}{14}\selectfont\color{soft}$\rightarrow$}",
        '<span class="soft" style="font-size: calc(14 * var(--pt));">→</span>',
    )


def spokes(short=False) -> Slide:
    """The slide of spoke formation: the magnetron, how a spoke forms in a slice through the
    racetrack, what spokes look like, and the zoom into the r-z plane with its refinement."""
    side = (
        [(f"step_magnetron_short_{k}.png", M_TEXT[f"short_{k}"]) for k in (1, 2, 3)]
        if short
        else [(f"step_magnetron_{k}.png", M_TEXT[k]) for k in range(1, 8)]
    )
    clips = (
        [(1, FORMATION[1]), (4, FORMATION["grows"]), (5, FORMATION[5])]
        if short
        else [(k, FORMATION[k]) for k in range(1, 6)]
    )
    properties = 1 if short else 4
    depths = [0, 4, 8] if short else list(range(9))
    first_clip = len(side) + 1  # the slice comes with the first view from above
    first_property = first_clip + len(clips)
    zoom = first_property + properties
    slide = Slide(zoom + len(depths) - 1)
    # a photo of a magnetron discharge, top right, on every step, with its source on it
    slide.image(1, slide.n, *PHOTO, "magnetron_photo.jpg")
    x, y, w = PHOTO
    slide.small(1, slide.n, x, y + w * 428 / 768 - 2.4, w - 0.8, r"\hfill\color{white}Photo: KINTEK", '<div style="text-align: right; color: white;">Photo: KINTEK</div>', size=4.5)  # fmt: skip
    for k, (name, words) in enumerate(side, 1):
        slide.image(k, k, 5, 27, 150, name)
        slide.text(k, k, *TOP, *words)
    slide.image(first_clip, zoom - 1, LX, LY, LW, "step_magnetron_slice.png")
    for step, (clip, words) in enumerate(clips, first_clip):
        slide.clip(step, step, 91, 27, 60, f"spoke_form_{clip}", loop=clip == 1)
        slide.text(step, step, *TOP, *words)
    p = first_property
    if short:  # number and direction in one step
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
    else:
        p1, p2, p3, p4 = range(p, p + 4)
        slide.text(
            p1,
            p1,
            *TOP,
            r"\textbf{Number}: one to a few spokes, the mode number $m$.",
            "<b>Number</b>: one to a few spokes, the mode number <i>m</i>.",
        )
        for k in range(4):
            slide.clip(
                p1, p1, 88 + 32 * (k % 2), 26 + 31 * (k // 2), 26, f"spoke_mode_{k + 1}"
            )
            slide.centred(
                p1,
                p1,
                88 + 32 * (k % 2),
                52.3 + 31 * (k // 2),
                26,
                rf"$m = {k + 1}$",
                f"<i>m</i> = {k + 1}",
            )
        slide.text(
            p2,
            p2,
            *TOP,
            r"\textbf{Direction and speed}: 1 to 10\,km/s, not always the same way.",
            "<b>Direction and speed</b>: 1 to 10 km/s, not always the same way.",
        )
        slide.clip(p2, p2, 84, 31, 34, "spoke_dc")
        slide.clip(p2, p2, 122, 31, 34, "spoke_hipims")
        slide.centred(p2, p2, 84, 68, 34, *DC_CAPTION)
        slide.centred(p2, p2, 122, 68, 34, *HIPIMS_CAPTION)
        slide.text(
            p3,
            p4,
            *TOP,
            r"\textbf{They change}: spokes merge and split, with current, pressure and target.",
            "<b>They change</b>: spokes merge and split, with current, pressure and target.",
        )
        slide.clip(p3, p4, 84, 33, 21, "spoke_mode_4")
        arrow(slide, p3, p4, 106, 40)
        slide.clip(p3, p4, 110, 33, 21, "spoke_mode_3")
        arrow(slide, p3, p4, 132, 40)
        slide.clip(p3, p4, 136, 33, 21, "spoke_mode_2")
        for x, m in ((84, 4), (110, 3), (136, 2)):
            slide.centred(p3, p4, x, 55, 21, rf"$m = {m}$", f"<i>m</i> = {m}")
        slide.text(p4, p4, 84, 64, 72, *OPEN)
    n = slide.n
    slide.image(zoom, n, LX, LY, LW, "step_magnetron_zoom.png")
    slide.text(zoom, zoom, *TOP, *ZOOM_TEXT)
    slide.text(zoom + 1, n - 1, *TOP, *AMR_TEXT)
    slide.text(n, n, *TOP, *HIPIMS_TEXT)  # the last depth: why it matters
    for step, depth in enumerate(depths, zoom):
        slide.image(
            step, step, RX, RY, round(RW, 2), f"step_refine_{depth}.png", height=RH
        )
    box = json.loads((FIGURES / "step_magnetron_zoom.json").read_text())
    axes = json.loads((FIGURES / "step_refine.json").read_text())["axes"]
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
    b = text.index(f"## {next_title}")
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


SHORT_COMMENT = """# The short version of index.qmd: the same slides in fewer steps, about three minutes.
# Written by talk_slides.py from index.qmd: edit those, not this file.
# quarto render short.qmd --to plasma-beamer   (short.pdf)
# quarto render short.qmd --to plasma-revealjs (short.html)"""
BACKGROUND = "Background: simulating fusion plasmas"
SPOKES = "Spoke formation in magnetrons"
PLAN = "SPOKES3D: the plan"


def write_full() -> None:
    """The stepped slides of ``index.qmd``."""
    path = HERE / "index.qmd"
    text = path.read_text()
    text = replace_steps(text, BACKGROUND, SPOKES, background())
    text = replace_steps(text, SPOKES, PLAN, spokes())
    path.write_text(text)


def write_short() -> None:
    """``short.qmd``: ``index.qmd`` with the stepped slides in fewer steps."""
    text = (HERE / "index.qmd").read_text()
    text = replace_steps(text, BACKGROUND, SPOKES, background(short=True))
    text = replace_steps(text, SPOKES, PLAN, spokes(short=True))
    head, rest = text.split("\n---\n", 1)  # the YAML header: its comment replaced
    head = "\n".join(line for line in head.split("\n") if not line.startswith("#"))
    text = head + "\n" + SHORT_COMMENT + "\n---\n" + rest
    (HERE / "short.qmd").write_text(text)


if __name__ == "__main__":
    write_full()
    write_short()
