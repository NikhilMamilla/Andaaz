# Andaaz design system

Swiss editorial meets tech magazine, applied to a warm family product. The deck (`docs/PPT-STYLE.md`), the landing page and the app share one system, so the demo video, slides and screens look like one team made them.

Principles: typography does the work; hairlines instead of boxes; one accent colour that marks only what matters (the vague phrase, the calibrated number, the live pipeline step); generous whitespace; square corners; nothing decorative that carries no information.

## 1. Colour

| Token | Hex | Use |
|---|---|---|
| `--ivory` | `#F3EFE6` | Page background |
| `--paper` | `#FAF8F3` | Raised surfaces (sheet, sticky player background, inputs) |
| `--charcoal` | `#151515` | Main text, primary buttons, solid emphasis blocks, header bar |
| `--grey` | `#7A756B` | Captions and labels at 18px+ or bold 14px+; decorative rules |
| `--grey-text` | `#6B665D` | Secondary body text under 18px (contrast 5.0:1 on ivory; `--grey` is only 4.0:1) |
| `--hairline` | `#C9C3B6` | 1px dividers between rows and sections |
| `--orange` | `#E8572A` | THE accent: vague-phrase chips, calibrate button fill, active pipeline step, key numbers in large type, focus ring |
| `--orange-ink` | `#B33F1A` | Orange text under 18px (contrast 5.0:1 on ivory; `--orange` is 3.1:1 and fails WCAG AA for small text) |
| `--on-dark` | `#A9A398` | Secondary text on charcoal |
| `--dark-rule` | `#3A3935` | Dividers on charcoal |

Rules:
- At most 3 orange elements visible per screen. Orange means "this is the Andaaz moment": a vague phrase, a calibrated value, a live step, the primary call to action.
- Calibrated state is charcoal-solid (a filled charcoal tag with ivory text), not green. Confidence dots: high = charcoal filled, medium = charcoal outline, low = orange outline. No reds, greens, blues or purples.
- Text on orange: charcoal (5.1:1). Never white text on orange (3.6:1).
- Text on charcoal: ivory or `--on-dark`.

CSS (paste into `:root`; the right column maps the current frontend variables so the restyle is a variable swap):

```css
:root{
  --ivory:#F3EFE6; --paper:#FAF8F3; --charcoal:#151515; --grey:#7A756B; --grey-text:#6B665D;
  --hairline:#C9C3B6; --orange:#E8572A; --orange-ink:#B33F1A; --on-dark:#A9A398; --dark-rule:#3A3935;
  /* current variable -> new token */
  --cream:var(--ivory); --ink:var(--charcoal); --mute:var(--grey-text); --line:var(--hairline);
  --red:var(--charcoal); --red2:var(--charcoal); --saffron:var(--orange-ink); --good:var(--charcoal);
  --r:2px;
}
```
After the swap, check every place that used `--saffron` as a fill (chips, Measure it button): fills use `--orange` with charcoal text; text uses `--orange-ink`.

## 2. Typography

| Role | Font | Size / weight | Notes |
|---|---|---|---|
| Display (hero, recipe title) | Fraunces 800, opsz 144 | `clamp(2.4rem, 7vw, 4.5rem)`, line-height 1.02, letter-spacing -0.02em | The only serif. Wordmark ends in an orange full stop: `Andaaz.` |
| Section heading | Fraunces 600 | `clamp(1.5rem, 3.5vw, 2.2rem)` | Sentence case, no full stop |
| Big number | Inter 700, tabular figures | 2.5rem to 8rem | Calibrated values, landing stats; `font-variant-numeric: tabular-nums` |
| Body | Inter 400 | 17px / 1.55 | Never below 15px in the app |
| Body strong | Inter 600 | 17px | Ingredient names, step text lead |
| Label | JetBrains Mono 500 | 12px, uppercase, letter-spacing 0.08em | Editorial labels: `01 — INGREDIENTS`, `FIG. A`, timestamps `▶ 0:34`, service names in the pipeline panel |
| Indic script | Noto Sans Telugu / Devanagari / Tamil 500 and 700 | Same size as the surrounding text, never italic | Pick by `lang`: `:lang(te)`, `:lang(hi)`, `:lang(ta)` |

Google Fonts URL (one request):
`https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Inter:wght@400;600;700&family=JetBrains+Mono:wght@500&family=Noto+Sans+Telugu:wght@500;700&family=Noto+Sans+Devanagari:wght@500;700&family=Noto+Sans+Tamil:wght@500;700&display=swap`

Quotes from the cook: Indic text in `--grey-text`, upright, preceded by a 2px charcoal left rule. Never italic (synthetic italic distorts Indic scripts).

## 3. Spacing and grid

- Base unit 4px. Scale: 4, 8, 12, 16, 24, 32, 48, 64, 96.
- Page max width 1200px; landing sections use a 12-column grid with 24px gutters; asymmetric splits (5/7, 7/5, 4/8). Phone: single column, 20px side padding.
- Vertical rhythm: 96px between landing sections on desktop, 64px on phones. 24px between blocks inside a section.
- Rows (ingredients, steps, timeline events) are separated by 1px `--hairline` rules, not boxed in cards.
- Corners: 2px (inputs, buttons, video). No radius above 2px; no pills except the vague-phrase chip, which is a 2px-radius tag.
- No shadows, gradients, glows or emoji in UI chrome. Unicode arrows (`→`, `▶`) are fine as text.

## 4. Components

**Header bar.** Charcoal, 56px, wordmark `Andaaz.` in Fraunces 800 ivory with orange full stop; right side mono label (`FAMILY · REDDY`). Footer: ivory, top hairline, mono label `BUILT ON AWS` followed by service names in Inter.

**Editorial label.** JetBrains Mono 12px uppercase `--grey-text` above a 1.5px charcoal rule; numbered `01 — INGREDIENTS`, `02 — STEPS`, `03 — TRANSCRIPT`.

**Buttons.** Primary: charcoal fill, ivory text, 48px tall (44px minimum touch target), 2px radius, Inter 600. Accent (one per screen, "Add a recipe" / "Measure it"): orange fill, charcoal text. Secondary: 1px charcoal outline, transparent. Focus: 3px orange outline offset 2px. Disabled: 40% opacity.

**Ingredient row.** One hairline-separated row: confidence marker (8px square) · name (Inter 600) + local name (Indic, `--grey-text`) · quantity right-aligned (Inter 700; estimated ranges in charcoal, calibrated as a charcoal-filled tag) · mono timestamp `▶ 0:34`. Second line only when present: cook's quote (Indic, left rule), then the vague chip `ఒక గిన్నె` (orange-outlined tag, `--orange-ink` text) with an accent `Measure it` button on the same line. Target height on phones: 72 to 120px.

**Step row.** Mono step number `01` in Fraunces-sized numerals (40px, charcoal; the active step's numeral in orange), text, quote, then a mono meta line `MEDIUM HEAT · 8 MIN · ▶ 0:45`; sensory cue on its own line prefixed by mono `CUE`. Frame thumbnail 96px square on the right on desktop, hidden on phones until the step is tapped.

**Sticky player.** Video sticks to the top (`position: sticky; top: 0`, needs `html,body{overflow-x:clip}`), max 34vh on phones, 2px radius, ivory background band so rows slide under it. The tapped row gets a 3px orange left rule.

**Calibration sheet.** Bottom sheet on phones, centered 520px dialog on desktop, square corners at the top (2px), charcoal 1px top rule. Title `Measure Ammamma's "ఒక గిన్నె"`. Preset amounts as a 4-column grid of outlined square buttons (selected: charcoal fill). Sticky action row at the bottom. After save: the old value struck through in `--grey-text`, the new value appearing in 40px Inter 700 charcoal, held 4 seconds, and a toast `Updated in all of Ammamma's recipes`.

**Pipeline timeline (Behind the scenes).** Vertical list, hairline between events; each event: mono service name, Inter description, mono time. The live event has an orange 8px square marker and a running elapsed timer `0:42`. Done events: charcoal marker. Failed: charcoal solid block with ivory text. Above it, a row of the 6 AWS services as mono labels; the active one is orange-ink with an orange underline 2px (the only underline in the system).

**Toast.** Charcoal block, ivory text, bottom center, 4s, `role="status"`.

**Empty and error states.** Fraunces heading, one sentence, one button. Errors in a charcoal block with ivory text; never a red banner.

## 5. Motion

150 to 250ms ease-out on colour and transform only. One signature motion: the calibrated number replacing the range (fade and slide up 8px). Respect `prefers-reduced-motion`. Nothing loops except the live pipeline marker (1.2s opacity pulse).

## 6. Accessibility checklist

- Contrast: body text charcoal on ivory (15.9:1); small secondary text `--grey-text` (5.0:1); small orange text `--orange-ink` (5.0:1); orange used for fills and large type only.
- Every tap target at least 44×44px; ingredient and step rows are buttons with an aria-label that includes the timestamp.
- `lang` on every Indic string; no italics on Indic.
- Visible focus ring (orange) on all interactive elements; the sheet traps focus and closes on Escape.
