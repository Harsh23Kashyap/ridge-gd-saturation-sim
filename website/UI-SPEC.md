# UI spec: ridge against gradient descent on a power-law problem

## Audience and job

A reader who knows some statistics or machine learning and wants to know, in one sitting, what arXiv 2509.17251v2 proves about ridge regression and early-stopped gradient descent, what this study measured on one finite instance, and how to check a single seed by hand. The page has one job: let the visitor pick a seed, see its ten risk values, compare it with another seed and take away a file that a checker accepts.

## Direction

- Product: a study page for one rate theorem and one finite-sample measurement of it.
- Character: exact, unhurried, drafted by hand.
- World: log-log graph paper from an engineering drawer, the kind printed in brown ink, where a rate is a slope you read off with a ruler.
- Moment: the 20-seed paired-difference strip, the one measured chart, drawn on log-log style ruling with the interval band and the paper's target as a pencil rule.
- Signature: slope ticks. Each seed's two ratio slopes (r = 2 and r = 0.5) are drawn as two short strokes from a common origin, tilted by the measured slope, like reading a gradient off graph paper with a set square. Used in the saved example and in the bench, nowhere else.

## Type pairing

Big Caslon headings / Avenir Next text and controls / Menlo figures (system stacks). Big Caslon at weight 500 only, sizes 1.75rem and 1.25rem; Avenir Next 1rem body at line height 1.6; Menlo with tabular figures for every number in tables and the chart. Fallbacks: Georgia, then serif; Helvetica Neue, then sans-serif; ui-monospace, then monospace. No downloaded fonts, so the page stays self-contained and fast.

## Palette with contrast

Measured by `python3 -m prt contrast website/palette.json` (QA runs it). Light: paper #fbfaf4, sheet #f2eedf, ink #26221a, pencil #5d5645, accent violet #983cb8, ridge rust #8c3a1e, ruling #e4d9b4. Dark: paper #1b1913, sheet #25221a, ink #ece6d3, pencil #b8af98, accent #c99be0, ridge #e48a63. The accent marks only the GD series, the selected seed and focus rings. Text pairs need 4.5:1; lines and chart marks need 3:1.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48. Cards pad 20, page edges 24 (16 on phones). Sections are 48 apart; items inside a section 12 to 16.

## Layout archetype

Graph-sheet split: the question, the paper's rate result and our finding sit on the left of the first screen beside one saved seed's slope ticks on the right; then the paper half beside our half under headings that name their own setting; then a seed bench with seed list, setting switch, evidence table, compare picker, step-through and export, around one 20-seed paired-difference strip against the 0.089 target; then closed disclosures. Everything stacks into one column under 860px and at 200% text.

## Signature visualisation

Slope ticks drawn in SVG from the projected per-seed slopes, plus the paired-difference strip: 20 dots on a horizontal axis of D, the 95% interval as a shaded band, a dashed pencil rule at the paper's 0.089 and a solid rule at 0. The selected seed's dot is filled with the accent and ringed.

## Control states

Buttons and radio rows are at least 44px tall. Hover darkens the sheet one step (only under hover-capable pointers); focus is a 3px accent outline with 2px offset; the selected seed has the accent left rule and bold figure; disabled play shows the pencil color with "Done" text. Loading uses `aria-busy` on the status line; the error box explains the failure and offers Retry.

## Motion

One finite step-through: "Step through n" highlights the five rows of the evidence table one at a time, 700 ms apart, then stops. It is user-started, pausable, pauses when the tab is hidden, and under reduced motion the button is hidden and all rows show at once. No other motion.

## Copy tone

Plain sentences with denominators, sentence-case headings, no hype. Numbers in the static page come from claims.json display values; per-seed values come from results/evaluation.json through build/project_data.py, which asserts the validation passed and the input hash matches, and build/check_projection.py recomputes each one. The gap between the measured D and the paper's 0.089 is written as a difference in setup (finite n and d, one instance).

## References used

1. Keuffel and Esser log-log graph paper (brown ink ruling): the ruling color and the idea of reading slopes, which set the accent and the signature.
2. Edward Tufte, The Visual Display of Quantitative Information (data-ink ratio): one series, no chart junk, direct labels instead of a legend.
3. Unslop by Damir Sokolovsky, references/signs.md (CC BY 4.0, commit 620163e): the audit list applied to the screenshots, recorded in UNSLOP_REVIEW.md.
4. The paper's Figure 1 (arXiv 2509.17251v2, rate regions in the (a, r) plane): the decision to name r in every heading, because the result flips between the two regions.
