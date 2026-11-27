<p align="center"><img src="logo.jpg" alt="Math Steps logo" width="260"></p>

# Math Steps

An interactive math learning app for elementary school students. It teaches **place value, adding, subtracting, multiplying and dividing**, one step at a time, with animations that show what happens when you **carry**, **borrow** and **bring down**.

Available in **English and Spanish** (toggle at the top). It works on computers, tablets and phones and needs no installation, account or internet connection beyond loading the page.

> 🇪🇸 *Una app interactiva para aprender matemáticas en primaria: valor posicional, suma, resta, multiplicación y división, paso a paso y con animaciones. Disponible en inglés y español.*

## ▶️ Try it now

**https://josuedcpy-boop.github.io/math-steps/** — opens in any browser, on any device.

## Quick start (offline)

1. Download this repository (green **Code** button → **Download ZIP**) and unzip it.
2. Double-click **`index.html`**. The app opens in your browser — that's it.

Nothing to install, no account, no setup.

---

## What's inside

Every topic has three tabs:

| Tab | What the student does |
|---|---|
| 📖 **Learn** | Explores the idea with pictures they can play with: combining apples, taking away cookies, rows of stars, sharing strawberries onto plates, base-ten blocks. |
| 🎬 **Step by step** | Types any problem (or gets a random one for their level) and goes through it one step at a time. Each step has a plain explanation and an animation: carried digits fly to the next column, borrowed digits get crossed out, brought-down digits slide into place. Back, Replay, Auto-play and Read-aloud controls are included. |
| ⭐ **Practice** | Solves 10 problems using an on-screen number pad. A correct first try earns a star. After a wrong answer, **"Show me how"** opens that exact problem in Step by step. |

### Topics and levels

Each topic has three levels. Practice problems and examples always match the level shown.

| Topic | Level 1 | Level 2 | Level 3 |
|---|---|---|---|
| **Place Value** | 2-digit numbers (ones, tens) | 3-digit numbers (hundreds), with zeros that hold a place | 4-digit numbers (thousands), with zeros that hold a place |
| **Adding** | No carrying | Carrying (2–3 digits) | 4-digit numbers, carrying in 2+ columns |
| **Subtracting** | No borrowing | Borrowing (never across a 0) | Borrowing across 0 (like 503 − 178) |
| **Multiplying** | Times tables (2×2 to 10×10) | × 1 digit, with carrying | × 2 digits (partial products + placeholder 0) |
| **Dividing** | Division facts, no remainder | Long division ÷ 1 digit, sometimes with a remainder | 4 digits ÷ 1 digit, or 3 digits ÷ 2 digits |

### Moving up levels

- Every topic starts at Level 1.
- A student unlocks the next level by getting **7 out of 10** stars (first-try answers) in a practice round.
- Teachers or parents can unlock every level with the link at the bottom of the home screen, and lock them again.
- Stars and progress are saved in the browser on that device (`localStorage`). They are not shared between devices or browsers.

### Place Value lesson highlights

- **What does each place count?** Explains that ones count 1s, tens count groups of 10, hundreds count groups of 100, and thousands count groups of 1,000. It includes an animation that bundles 10 ones into a ten, 10 tens into a hundred, and 10 hundreds into a thousand.
- **Build-a-number chart** with base-ten blocks, expanded form (600 + 60 + 2) and the number in words.
- **Same digit, different value:** a 7 moves left and becomes 70, 700, 7000.

---

## Running it

There is nothing to build or install. The whole app is a single file, `index.html`.

- **On your computer:** download or clone the repo and open `index.html` in any modern browser (Chrome, Edge, Firefox, Safari).
- **On the web with GitHub Pages:**
  1. In this repository, go to **Settings → Pages**.
  2. Under **Build and deployment**, choose **Deploy from a branch**, select `main` and `/ (root)`, and save.
  3. After a minute the app will be live at `https://<your-username>.github.io/<repo-name>/`.

The page loads two Google Fonts (Fredoka and Nunito). Without internet it still works and falls back to system fonts.

### Read aloud

The 🔊 option uses the browser's built-in speech (Web Speech API). It works in most browsers. Voice quality depends on the device, and some devices may not have a Spanish voice installed.

---

## Project structure

```
index.html        The complete app: HTML, CSS and JavaScript in one file
LICENSE           MIT license
logo.jpg          App logo
README.md         This file
CONTEXT.md        How the app is designed and built (for teachers, contributors and AI assistants)
tests/verify.py   Automated checks: correct answers, level rules, and no overlapping layout
```

## Testing

`tests/verify.py` opens the app in a headless browser and checks that:

- every step-by-step walkthrough ends with the correct answer, across thousands of random problems;
- every generated problem actually fits its level's rule (for example, Adding Level 1 never carries);
- number words are generated for both languages;
- nothing in the Learn tabs overflows or overlaps, at screen widths from 320 px to 1440 px, in both languages.

```bash
pip install playwright
python -m playwright install chromium
python tests/verify.py
```

## Customizing

All settings are near the top of the `<script>` in `index.html`:

- **Pass mark to unlock a level:** `const PASS = 7;`
- **Topic names, level names and level descriptions:** the `SEC` object (each one has `en` and `es` text).
- **Interface text:** the `I18N` object, and the `L('English', 'Español')` calls throughout the code.

See `CONTEXT.md` for how to add a language, a topic or a new kind of animation.

## Teaching notes

- Division uses the US long-division layout (divisor on the left under a bracket). Many Latin American schools put the divisor on the right in a box ("galera"). The math and the 4 steps are the same.
- Spanish vocabulary follows common Latin American classroom terms: *unidades, decenas, centenas, unidades de mil, llevar, pedir prestado, cociente, residuo*.

## License

[MIT](LICENSE): free to use, copy and change, including in classrooms. Please keep the copyright notice.
