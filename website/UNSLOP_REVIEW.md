# Unslop review

Source of the sign list: Unslop by Damir Sokolovsky, references/signs.md, CC BY 4.0, commit 620163e. Screens reviewed as images: qa/screenshots/desktop-home.png (second QA run), qa/screenshots/tablet-text-200.png (top 3200 px, third run) and qa/screenshots/phone-text-250.png (full page at 25130 px, too tall to read in one image; the QA narrow-column and overflow checks cover it). 3 screenshots opened.

## Signs found and fixed

- Visuals: in the saved example and the bench, the r = 2 slope label sat above the top of the tick drawing and was clipped. Fix: a taller drawing with the origin lower, so both labels sit inside.
- Surfaces and color: the first table row was lit at rest, and the lit row drew an accent bar on every cell, so the accent repeated six times in one row. Fix: no row is lit until the step-through runs, and the bar sits on the first cell only.
- Spacing: the seed list was one 20-row column beside a shorter card. Fix: a wider list column so the seeds wrap into two columns.

## Signs checked and absent

Gradients and glows: none; one paper tone with a faint graph ruling and one violet accent. Gradient text: none. Uppercase tracked labels: none; headings are sentence case at weight 500. Emoji or sparkle icons: none. Pills and badges: none. Chart: one series on a muted axis, the accent only on the mean, the interval and the selected seed, the paper's target as a dashed rule. Copy: no greetings, exclamation marks or hype words; the measured D sits beside its reference (0.124 against 0.089). Motion: one finite, user-started step-through, hidden under reduced motion; no pulsing, parallax or load animation.

## Template look

The direction (log-log graph paper in brown ink, slope ticks as the signature) comes from the research object: the paper's results are slopes on log-log axes. The accent #983cb8 (dark theme #c99be0) was claimed in the design registry before building. It replaced #705800, which sat within CIEDE2000 2.3 of an earlier registered accent; the chart reads the same, with the GD series in violet against the rust ridge series.

## QA runs

- Run 1: 35 of 40 passed. Failures: the number token 4.0 (license version) outside the allow list; the loaded status line squeezed into a narrow column at 200% and 250% text; the reduced-motion check, because a CSS display rule overrode the hidden attribute on the play button; Lighthouse layout shift on both presets (0.861 mobile, 0.783 desktop) as the content appeared.
- Run 2, after fixes: 40 of 40.
- Run 3, after the Unslop fixes above: 40 of 40. Earlier reports are in qa/history/.
