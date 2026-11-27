# Math Steps: Project Context

This document explains **why** the app works the way it does and **how** the code is organized. It's for teachers who want to know the teaching approach, for developers who want to change the app, and for AI coding assistants that need to understand the project before editing it.

---

## 1. Purpose and audience

- **Who it's for:** elementary school students (about ages 6–11) learning the four operations and place value, plus the teachers and parents helping them.
- **Goal:** students should understand *why* each step of a written method works, not just memorize it. Every carry, borrow and bring-down is animated and explained in plain words.
- **Languages:** English and Spanish, with the same content in both. The Spanish uses common Latin American classroom vocabulary.
- **Constraints:** it has to run anywhere a browser runs (school computers, tablets, phones), with no install, no login and no server. That's why the app is one self-contained HTML file.

## 2. Teaching approach

Each topic moves from **concrete → pictorial → abstract**:

1. **Learn:** concrete objects and pictures (emoji groups, base-ten blocks) that students can manipulate.
2. **Step by step:** the written column method, with each step animated and explained, including *why* (for example, "12 ones is 1 ten and 2 ones, so we carry the 1").
3. **Practice:** independent problems with immediate feedback and a way back to the explanation ("Show me how").

Key ideas the app keeps coming back to:

- **Place value is the foundation.** Each place counts groups: ones = 1, tens = groups of 10, hundreds = groups of 100, thousands = groups of 1,000. Carrying is "bundling 10 into the next place", and borrowing is "unbundling 1 into 10". The Place Value topic teaches this directly, and the other topics refer back to it.
- **Mastery before moving on.** A level unlocks only after 7/10 first-try correct answers on the level before. Levels are strict about what they contain (see §5), so a student is never surprised by a skill they haven't reached yet.
- **Mistakes lead to explanations.** A wrong answer offers "Show me how", which opens that exact problem as a walkthrough. After two wrong tries the answer is revealed so the student isn't stuck.

## 3. Architecture at a glance

Everything is in `index.html`: HTML structure, then a `<style>` block, then one `<script>`. There are no frameworks, no build step and no dependencies apart from two Google Fonts.

The script is organized in sections, marked with `/* ==== ... ==== */` comments:

| Section | What it does |
|---|---|
| **language** | `LANG`, `L(en, es)`, place names (`PLS`), static text (`I18N`, `applyStatic()`) |
| **helpers** | `$`, random numbers, `dAt(number, i)` (digit at place *i*, counted from the right), `toast()` |
| **SEC / ORDER** | Topic config: symbol, colors, emoji, names, level names and level descriptions in both languages |
| **progress & levels** | `STORE` (in `localStorage`), best scores, `unlocked()`, `PASS` |
| **BOARD** | The step-snapshot engine used by every walkthrough (§4) |
| **Generators** | `genPlace`, `genAdd`, `genSub`, `genMul`, `genDiv`: build the list of steps for one problem |
| **RENDER + ANIMATION** | Draws a step on the CSS grid and runs its animations |
| **PROBLEM GENERATORS** | `GEN[topic](level)`: random problems that follow each level's rules (§5) |
| **LEARN TAB** | Per-topic lesson HTML (`learnHTML`) and interactive demos |
| **STEPS / PRACTICE TABS** | Input handling, keypad, checking answers, end-of-round and unlocking |
| **NAV** | Hash routing (`#place`, `#add`, `#subtract`, `#multiply`, `#divide`), tabs, levels, language switching |

## 4. The step engine (`Board`)

Each walkthrough is a list of **snapshots**. A `Board` is a grid of cells (rows × columns). A generator places digits, lines and signs on it, and calls `bd.step(title, text, options)` to save a snapshot:

- `bd.set(row, col, text, cssClass, anim)` puts something in a cell. `anim` is optional and only plays in the step where it was added.
- `bd.line(row, col, span)` draws a horizontal rule.
- `bd.addCls(key, cls, anim)` changes an existing cell, for example to mark it `struck` (crossed out) or `used` (faded carry).
- `options.hlCols` highlights whole columns, `options.hl` highlights specific cells, and `options.final` triggers confetti.

**Animation types** (in `runAnim`):

| Type | Used for |
|---|---|
| `pop` | A new digit appears |
| `fly` (with `from: key`) | A digit travels from another cell: carries flying up, brought-down digits in division, place-value digits dropping down |
| `strike` | Crossing out a digit when borrowing |
| `grow` | Drawing a line |

Snapshots are self-contained, so Back, Replay and jumping to any step all work by re-rendering one snapshot. Going back skips animations, and Replay plays them again.

**Row layout per topic** (row 0 is at the top):

- Add: labels · carries · top number · bottom number · line · answer
- Subtract: labels · 2nd borrow row · 1st borrow row · top · bottom · line · answer. There are two borrow rows because one digit can be lowered by lending and then raised by borrowing.
- Multiply × 2 digits: labels · carries · top · bottom · line · carries for the final addition · partial product 1 · partial product 2 · line · sum
- Divide: quotient · bar · divisor ) dividend · then 3 rows per cycle (product, line, remainder + brought-down digit)
- Place value: labels · digits · gap · one row per non-zero digit's value · line · total

## 5. Level rules (enforced in `GEN`)

Problems are generated randomly, then **retried until they meet the level's rule** (helper `until(make, ok)`):

| Topic | Rule checked |
|---|---|
| Place Value | Number length = level + 1. Levels 2–3 often include an inner 0. Question types: which digit, value of a digit, build from parts, missing part of the expanded form. |
| Add | L1: no carries. L2: at least 1 carry, sum < 1000. L3: 4-digit, at least 2 carries. Checked with `addCarries()`. |
| Subtract | L1: no borrowing. L2: borrowing but never across a 0. L3: must borrow across a 0. Checked with `subInfo()`. |
| Multiply | L1: 2–10 × 2–10. L2: × 1 digit with at least one carry (`mulCarries()`). L3: × 2-digit number whose ones digit isn't 0. |
| Divide | L1: exact facts. L2: 2–3 digits ÷ 1 digit. L3: 4 digits ÷ 1 digit, or 3 digits ÷ 11–25. |

If you change these, run `tests/verify.py`, which checks the rules over thousands of random problems.

## 6. Languages

- `L('English', 'Español')` returns the text for the current language. Every visible string goes through it, including step explanations, which are written as template strings with numbers filled in.
- `PLS` holds place names: plural (`pl(i)`), singular (`pl1(i)`) and short labels (`short(i)`: O/T/H/Th or U/D/C/UM).
- `numWords(n)` writes numbers in words for both languages (up to 999,999). It handles Spanish rules like *cien / ciento*, *veintiún mil* and *treinta y un mil*.
- Switching language re-renders the current view and keeps the student's place. A walkthrough stays on the same step, and a practice problem is kept.
- **To add a language:** add a third branch to `L()` (or switch it to a lookup table), add an entry to `PLS`, add the text to `I18N` and to each `SEC` entry, add a `numWords` branch, and add a button to `#langsw`.

## 7. Saved data

`localStorage` key `mathsteps-v2`:

```json
{ "lang": "es", "unlockAll": false,
  "add": { "1": 9, "2": 7, "cur": 2 }, "place": { "1": 10, "cur": 2 } }
```

The numbers are the best first-try score per level, and `cur` is the level last used. Every read and write is wrapped in `try/catch`, so the app still works if storage is blocked. Progress is per browser, per device.

## 8. Layout rules

- Colors come from CSS variables. Each topic sets `--accent` and `--accent-soft` when it opens.
- Board cells are sized by `--cell` (`clamp(34px, 8.5vw, 58px)`), so walkthroughs scale with the screen.
- The place-value chart uses `container-type: inline-size` so blocks and buttons shrink to fit their column. Below 560 px it switches to a 2×2 layout, and the vocabulary list stacks.
- Grids use `minmax(0, 1fr)` so content can never push a column wider than its share. **Keep this when adding new grids**, because it's what prevents overlapping.

## 9. Known limitations and ideas

- Long division uses the US layout. A Latin American layout (divisor on the right) could be added as an option.
- Progress isn't synced between devices and there's no teacher dashboard.
- Read-aloud depends on the voices installed on the device.
- Possible next steps: fractions, rounding, a "type the next digit" practice mode for the column methods, a printable worksheet generator.
