# UI spec

## Audience and job
A Bayesian optimization researcher, or a student reading the paper, who wants to know in under a minute whether a random grid is good enough to maximize the acquisition function, and what one local polish step changes. The job: read the question and the paper's answer, see our measured result with its denominator, pick one seed, inspect its regret trace and acquisition gap for both solvers, and export that comparison as a file a checker accepts.

## Direction
- Product: a one-page study of the paper "Bayesian Optimization with Inexact Acquisition: Is Random Grid Search Sufficient?" and one sealed extension on Hartmann6.
- Character: exact, unhurried, a little dry.
- World: an optimizer's probe sheet. A printed log of points tried, a pencil cursor, columns of regret per iteration. The neutrals lean toward warm paper; the accent is plotter-pen blue.
- Signature: per-seed cumulative regret traces for the grid and the grid plus polish over 90 iterations, with an acquisition-gap strip beneath. It is the one rich element; everything else is quiet text.

## Type pairing
Avenir Next for headings and labels (weights 500 and 600, sentence case), Iowan Old Style for reading text, Menlo for every figure with tabular numerals. All are macOS system faces, no web font download.

## Palette with contrast
Light: background #fbfaf6, text #1d1f22, muted text #565a60, hairline #d9d6cc, accent #0070c0 (grid plus polish line, links, focus), grid series #6b6f76.
Dark: background #16181b, text #e8e6e0, muted text #a8acb2, hairline #3a3d42, accent #5aaeea, grid series #9ea3aa.
Every pair is listed in palette.json with its kind; text pairs pass 4.5:1 and line pairs pass 3:1 (checked by prt contrast).

## Spacing
4 px base, steps 4, 8, 12, 16, 24, 32, 48. Reading measure 66ch. Sections separated by 48 px and a hairline.

## Layout archetype
Probe-sheet split on wide screens: left column holds the question, the paper's answer and our finding; right column holds the signature chart for the default seed. Below, one application view (seed inspector) and disclosures for the paper, the reproduction, the extension, methods and limits, evidence, and sources. Under 760 px and at 200% text everything stacks into one column.

## Control states
Seed buttons: 44 px minimum, hairline border, selected state uses the accent border plus `aria-pressed="true"` and a bold label (not color alone). Iteration slider: native range input. Play, Pause and Export are plain buttons; focus ring 2 px accent with 2 px offset. Disabled is never used.

## Motion
One user-started playback that steps the iteration cursor from 1 to 90 at 60 ms per step, then stops. It pauses on a hidden tab. Under reduced motion the Play button is hidden and the cursor sits at the last iteration. No entrance animation.

## Copy tone
Plain declarative sentences. Every number carries its denominator (seeds, iterations). Headings name the setting they cover: "Paper, Section 5.1", "Our reproduction, 10 development seeds", "Our extension, Hartmann6, 12 sealed seeds".

## References used
1. The paper's Figure 1 cumulative regret panels: the trace with iterations on x and cumulative regret on y is kept as the signature, so a reader of the paper recognizes it at once.
2. Unslop signs list (Damir Sokolovsky, CC BY 4.0): quiet chrome, one accent used on the one series that matters, no uppercase tracked labels, tabular figures.
3. Printed optimizer logs (iteration, value columns): the gap strip under the chart and the mono per-iteration readout.
4. The /ui skill type and spacing scale: 1.25 type ratio and the 4 px spacing steps.
