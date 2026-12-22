# Report design

The DADS theme of `scripts/render.mjs` (`src/themes/dads/` of [md-renderer](https://github.com/knk1313/md-renderer)) matches the design of knk1313/workspace-ui-template-dads (https://github.com/knk1313/workspace-ui-template-dads). The origin is the official design tokens of the Digital Agency Design System (デジタル庁デザインシステム, DADS) (`@digital-go-jp/design-tokens` 2.0.1).

## What is matched

| Item | Content | Source in the template |
| --- | --- | --- |
| Color | Surfaces, text, lines, key color, links, and semantic colors are defined by semantic names (`--color-surface` and so on). Values are DADS primitives | `src/tokens/theme.css`, `primitives.css` |
| Dark mode | Follows the OS setting. Can also be fixed with `<html data-theme="light|dark">` | `src/tokens/theme-dark.css` |
| Text | Noto Sans JP. Body 16px with line height 1.7, headings 24px/20px/18px (bold, 1.5 to 1.6). Nothing below 14px | `src/tokens/typography.css` |
| Focus | A black 4px line with a yellow 2px band (swapped in dark) | `focus-ring` in `theme.css` |
| Table | Header has a dark gray surface and an accent-color underline; numeric columns are right-aligned with tabular figures | DADS table |
| Card | White surface on the canvas, `border-on-canvas` frame, 8px corner radius, no shadow | `docs/tokens.md` (cards have no shadow) |

## Parts specific to reports

- Evidence location `〔p.5 §3.2〕`: a small label (14px) with a subdued surface and frame. Strong enough to be found when looked for, without getting in the way of reading
- Quoted original text: a key-color line on the left and a pale surface. Has `lang="en"` so that screen readers read it as English
- Supplement from outside the paper (論文外の補足): a warning-color frame. The appearance differs to distinguish it from facts within the paper

## When changing

The appearance is inside `render.mjs`, so edit `src/themes/dads/page.html` in md-renderer and export to this repository (`node build.mjs --out <このリポジトリ>/skills/paper-analysis/scripts`, where <このリポジトリ> is this repository).

- When changing colors, fix the three places `:root`, `@media (prefers-color-scheme: dark)`, and `:root[data-theme="dark"]` in the same way
- For text and background combinations, keep at least 4.5:1 for text and at least 3:1 for lines and parts. Only combinations confirmed by the original template's `src/tokens/contrast.test.ts` are used
- When the original template's tokens change, recopy the values in `src/tokens/`
