# Talk text (about 2.5 minutes)

The spoken text of the kickoff talk, about 360 words (2.5 minutes at about 145 words a
minute). `[→]` marks a click to the next step.

## Title

Hello, I'm Max Lindqvist, a STAR-Phy fellow at LPGP. My project is SPOKES3D: simulations of
plasma spokes, and the instabilities behind them, in three dimensions.

## Background: simulating fusion plasmas

First, where I come from. After Lund and Keio University in Japan, I did my PhD at IPP in Germany
and here at LPGP, on heating fusion plasmas with neutral beams.
[→] You generate negative hydrogen ions and accelerate them,
[→] then neutralize them and inject the fast atoms into the tokamak.
[→] With a 3D particle-in-cell code, ONIX, I simulated how these ions are pulled out of the
source plasma.
[→] As a postdoc at IPP, I worked on kinetic, fluid and hybrid codes, for tokamaks and
stellarators. The common thread: simulating plasmas, particle by particle.

## Spoke formation in magnetrons

Now, my project. This is a magnetron: it coats surfaces with thin films, for anything from
window glass to microchips.
[→] Magnets trap the electrons above the target. They drift along E cross B and ionize the
argon, and the argon ions sputter the target.
[→] Cut through the racetrack and look from above: the electrons race around the ring at about
100 kilometres per second.
[→] But the ring is not uniform. At a bump, charges separate, and the azimuthal field pushes
electrons outward: a spoke forms.
[→] It travels as an ionization wave, at about 10 kilometres per second.
[→] There can be one spoke or several. In a low-current DC magnetron they move against E cross
B; in HiPIMS, along it. Why they form, how many there are and how fast they move are still
open questions.
[→] To simulate them, we must resolve the plasma where it is dense. Here is the density of a model
DC magnetron.
[→] A uniform grid needs tenth-of-a-millimetre cells everywhere.
[→] With adaptive mesh refinement, small cells go only where they are needed: one to two
orders of magnitude fewer cells.

## SPOKES3D: the plan

So the plan has three steps. First, a 3D particle-in-cell code with adaptive mesh refinement on
GPUs. Second, simulate spokes in DC and HiPIMS magnetrons. Third, compare with the experiments
at LPGP, to explain why spokes form, how many, and how fast. I'll do this
in the TMP-D&S team, with Tiberiu Minea and Adrien Revel.

Thank you, and come and see the poster.
