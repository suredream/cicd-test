# Hairline Studio — Compact Workbench UI Development Spec

**Theme ID**: `hairline-studio`
**Source**: `origin/f/core/spec/ui/hairline`
**Stack**: Pure HTML5 + Modern CSS (Grid, Flexbox, `:has()`, native `<dialog>`) + Vanilla JS (zero external runtime or font dependencies; strict CSP `style-src 'self'`).

---

## 1. Visual Identity & Tokens

Flat, high-density paper canvas with `1px` structural hairlines and muted sage-green accents — no nested card boxes, no drop shadows, no heavy gray page chrome.

| Token | Value | Role |
| :--- | :--- | :--- |
| `--paper` | `#fff` | Primary workspace canvas, header, inputs, dialogs |
| `--bg-side` | `#f7f8f6` | Collapsible left navigation rail |
| `--bg-hover` | `#eff3ef` | Interactive hover surface |
| `--line` | `#e3e7e3` | Structural 1px borders (header, sidebar, zones, blocks, inputs) |
| `--line-soft` | `#eef1ee` | Row-level 1px horizontal dividers inside flat lists |
| `--muted` | `#68736d` | Micro-labels, counters, secondary metadata |
| `--green` | `#28564a` | Primary CTA fill, checkbox accent |
| `--green-soft` | `#e8f0eb` | Active nav row, checked pill chips, inline source tags |
| `--mono` | `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace` | Indices, file paths, branch/commit refs |

- **Type scale**: `13px` base (`line-height: 1.4`), `16px` brand (`750`), `11px` uppercase tracked micro-labels (`letter-spacing: 0.06em`), `11px` tabular-num count pills (`.count-pill`).
- **Control density**: Standard (`5px 10px`), `.small` (`3px 8px`, `12px`), `.micro` (`2px 6px`, `11.5px`), `.icon-btn` (borderless `3px 6px`).

---

## 2. Structural Layout Contract

1. **Sticky Header (`42px`)**: Left sidebar toggle (`◧`, `aria-expanded`), brand wordmark, optional subtitle (`<=700px` hidden); right-aligned `.quiet.small` utility actions.
2. **Collapsible Two-Column Shell (`.layout`)**:
   - Strictly 2 children: `<aside id="sidebar">` (`216px`) + `<main id="main">` (`minmax(0, 1fr)`).
   - Collapsed state (`.layout.sidebar-collapsed`) transitions to `0 minmax(0, 1fr)`, sets `aria-hidden="true"` and `inert`, and persists in `localStorage`.
3. **Inline Meta Topbar (`.topbar`)**:
   - Single `~38px` strip (`#fafbf9`, 1px bottom hairline) combining inline-editable titles (borderless at rest, bordered on hover/focus), version pill, and right-aligned session actions (`Load preset`, `Save preset`, `Duplicate`, `Archive`). Replaces separate breadcrumbs, hero headings, and metadata cards.
4. **Two-Zone Workspace (`.zones`)**:
   - `grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr)` separated by a 1px vertical hairline on `.zone-left`.
   - **Left zone (Execution flow)**: Ordered checklist items + selectable questions with inline answers.
   - **Right zone (Context & outputs)**: Seed material, multi-select deliverables, and pinned repository assets.
   - Each section is a flat `.block` (`11px 16px 12px`, 1px bottom border) with a `.block-head` (`micro-label` + `.count-pill` + right-aligned `.micro` actions).
5. **Sticky Action Footer (`.bottom`)**:
   - Translucent white bar with `backdrop-filter: blur(8px)`, 1px top border, live item counts on the left, primary action button on the right.

---

## 3. Core Component Patterns

- **Flat Checklist Rows (`.list` / `.list-row`)**: 1px `--line-soft` dividers only; single-line header (`mono index + name + inline checkbox + spacer + micro controls`) with an optional 1-row `.ghost-area` note below (bottom-hairline at rest, full border on focus).
- **Inline Answer Rows (`.question-row`)**: Checkbox + label on left, compact `.source-tags` on right; checked items reveal an indented (`20px`) 1-row `.ghost-area`.
- **Pill Multi-Select (`.choice-grid` / `.output-choice`)**: Flex-wrap `999px` pill checkboxes styled with `:has(input:checked)` in `--green-soft`.
- **Single-Line Monospace Asset Rows (`.asset-row`)**: Path + `repo · branch@sha8` meta on left, compact inline mode `<select>` + `×` on right; side-by-side `1fr 1fr` repo/branch pickers above a `176px` scrollable monospace file list.
- **In-Page Modals Only (`<dialog id="dialog">`)**: All text inputs, confirmations, and library editors use native `<dialog>.showModal()`. Native `window.prompt()` and `window.confirm()` are forbidden so embedded iframe previews never silently drop interactions.
- **Status Toast (`#status`)**: Fixed top-right (`top: 50px; right: 14px`), `aria-live="polite"`; dark green default / crimson error.

---

## 4. Responsive & Quality Gates

- `<= 960px`: `.zones` collapses to 1 column (`1fr`); `.zone-left` swaps right border for bottom border.
- `<= 700px`: Hide `.header-subtitle`, narrow sidebar to `180px`, stack `.asset-pickers` to `1fr`, tighten horizontal padding to `10px`.
- **Accessibility & CSP**: Zero inline `style` attributes; explicit `aria-label` on icon buttons, checkboxes, and inputs; keyboard focus ring (`1.5px solid #3c7566`); no preview pane (`#preview` absent).
