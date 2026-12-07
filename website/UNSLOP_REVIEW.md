# Unslop review

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md). Screenshots opened: 3 of 3 allowed (desktop-home, phone-text-250, tablet-text-200), from the first passing QA run.

## Audit, by group
- Surfaces and color: no gradients, glows, blobs or glass. One accent (#0070c0) used on the polish series, links, the selected seed and the export button. Neutrals tinted warm toward paper. No sign found.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, no italics for emphasis. Figures in Menlo with tabular numerals. No sign found.
- Icons: none used. No sign found.
- Spacing: steps on the 4 px scale. Found: the "Saved results loaded" status line sat in a large gap between the header and the inspector. Fixed by shrinking it and tightening its margin.
- Copy: no greetings, exclamation marks or hype. Headings name their setting (paper, reproduction on 10 development seeds, extension on 12 sealed seeds). No sign found.
- Components: one chart form (cumulative regret plus gap strip), two series, muted grid lines and mono labels. No pills or badges. No sign found.
- Layout: found at 200% and 250% text: the header split and the inspector split stayed two columns because their breakpoints were in pixels, so the readout values collapsed to one character per line and the signature chart shrank to a thumbnail. Fixed by switching both to auto-fit columns with rem minimums and stacking the readout list; measured after the fix, the readout and chart each take the full 672 px column at 768 px and 200% text and 310 px at 390 px and 250% text.
- Motion: one user-started, finite trace playback; hidden under reduced motion; pauses on hidden tabs. No sign found.

## Result
QA rerun after the fixes: 38 of 38 checks passed. The fixed layouts were checked by measuring element widths in a headless browser, not by opening a fourth screenshot.
