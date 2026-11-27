"""Automated checks for Math Steps.

Opens index.html in a headless browser and verifies:
  1. Every step-by-step walkthrough ends with the correct answer.
  2. Every generated practice problem follows its level's rule.
  3. Number words exist in both languages.
  4. Nothing in the Learn tabs overflows or overlaps, at many screen widths.

Usage:
    pip install playwright
    python -m playwright install chromium
    python tests/verify.py

Set CHROME_PATH to use an installed Chrome instead of Playwright's Chromium.
"""
import asyncio
import os
import pathlib
import sys

from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
ROUNDS = 1500  # random problems per topic per level

LOGIC = r"""(rounds) => {
  const errs = [];
  const rowVal = (st, r) => st.items.filter(i => i.type === 'cell' && i.r === r && !i.cls.includes('op'))
    .sort((a, b) => a.c - b.c).map(i => i.t).join('');
  const quo = st => st.items.filter(i => i.r === 0 && i.cls.includes('quo')).sort((a, b) => a.c - b.c).map(i => i.t).join('');
  for (let n = 0; n < rounds; n++) for (const Lv of [1, 2, 3]) {
    let [a, b] = GEN.add(Lv); const ca = addCarries(a, b);
    if ((Lv === 1 && ca) || (Lv === 2 && !ca) || (Lv === 3 && ca < 2)) errs.push(`add L${Lv} rule: ${a}+${b}`);
    if (+rowVal(genAdd(a, b).at(-1), 5) !== a + b) errs.push(`add answer: ${a}+${b}`);

    [a, b] = GEN.subtract(Lv); const si = subInfo(a, b);
    if (b > a) errs.push(`sub negative: ${a}-${b}`);
    if ((Lv === 1 && si.borrow) || (Lv === 2 && (!si.borrow || si.zero)) || (Lv === 3 && !si.zero)) errs.push(`sub L${Lv} rule: ${a}-${b}`);
    if (+rowVal(genSub(a, b).at(-1), 6) !== a - b) errs.push(`sub answer: ${a}-${b}`);

    [a, b] = GEN.multiply(Lv);
    if ((Lv === 2 && !mulCarries(a, b)) || (Lv === 3 && b < 10)) errs.push(`mul L${Lv} rule: ${a}x${b}`);
    if (+rowVal(genMul(a, b).at(-1), String(b).length === 1 ? 5 : 9) !== a * b) errs.push(`mul answer: ${a}x${b}`);

    [a, b] = GEN.divide(Lv);
    if (Lv === 1 && a % b) errs.push(`div L1 rule: ${a}/${b}`);
    if (+quo(genDiv(a, b).at(-1)) !== Math.floor(a / b)) errs.push(`div answer: ${a}/${b}`);

    const [pn, q] = GEN.place(Lv), X = String(pn);
    if (X.length !== Lv + 1) errs.push(`place L${Lv} length: ${pn}`);
    const ok = q.type === 'digit' ? q.ans === dAt(X, q.i)
      : q.type === 'value' ? q.ans === dAt(X, q.i) * 10 ** q.i
      : q.type === 'build' ? q.ans === pn
      : q.nz.reduce((s, [d, i]) => s + d * 10 ** i, 0) === pn;
    if (!ok) errs.push(`place answer: ${pn} ${q.type}`);
    genPlace(pn);
  }
  // edge cases
  for (const [a, b] of [[1003, 1000], [1000, 1], [5, 5], [100, 99], [40005, 3999]])
    if (+rowVal(genSub(a, b).at(-1), 6) !== a - b) errs.push(`sub edge: ${a}-${b}`);
  for (const [a, b] of [[5, 7], [1005, 5], [100, 10], [99999, 99]])
    if (+quo(genDiv(a, b).at(-1)) !== Math.floor(a / b)) errs.push(`div edge: ${a}/${b}`);
  for (const [a, b] of [[9999, 99], [7, 8], [120, 30]])
    if (+rowVal(genMul(a, b).at(-1), String(b).length === 1 ? 5 : 9) !== a * b) errs.push(`mul edge: ${a}x${b}`);
  const saved = LANG;
  for (const lg of ['en', 'es']) { LANG = lg; for (const n of [0, 21, 100, 101, 1001, 21000, 31000, 99999]) if (!numWords(n)) errs.push(`words ${lg} ${n}`); }
  LANG = saved;
  return errs.slice(0, 20);
}"""

LAYOUT = r"""() => {
  const bad = [];
  if (document.documentElement.scrollWidth > innerWidth + 1) bad.push('page scrolls sideways');
  document.querySelectorAll('#tab-learn .panel').forEach((p, pi) => {
    const c = p.getBoundingClientRect();
    p.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect();
      if (r.width && (r.right > c.right + 0.5 || r.left < c.left - 0.5)) bad.push(`panel ${pi}: ${e.tagName}.${e.className} sticks out`); });
  });
  document.querySelectorAll('.pvcol, .rung').forEach(col => { const c = col.getBoundingClientRect();
    col.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect();
      if (r.width && (r.left < c.left - 0.5 || r.right > c.right + 0.5)) bad.push(`${e.className} outside its column`); });
  });
  document.querySelectorAll('.pvcol, .slide-grid, .ladder, .pv-grid').forEach(g => {
    const k = [...g.children].map(e => e.getBoundingClientRect());
    for (let i = 0; i < k.length; i++) for (let j = i + 1; j < k.length; j++) { const a = k[i], b = k[j];
      if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) bad.push(`items overlap in .${g.className}`); }
  });
  return [...new Set(bad)].slice(0, 6);
}"""

FILL_CHART = r"""() => { const b = document.querySelector('#pvBox'); if (!b) return;
  for (const i of [3, 2, 1, 0]) for (let k = 0; k < 12; k++) b.querySelector(`button[data-a="1"][data-i="${i}"]`).click(); }"""


async def main():
    failures = []
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROME_PATH"]} if os.environ.get("CHROME_PATH") else {}
        browser = await p.chromium.launch(**kw)

        page = await browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        await page.goto(URL)
        await page.wait_for_timeout(400)
        logic = await page.evaluate(LOGIC, ROUNDS)
        failures += logic + [f"page error: {e}" for e in errors]
        print(f"Logic checks: {'OK' if not logic else f'{len(logic)} problem(s)'}")
        await page.close()

        layout_issues = 0
        for lang in ["en", "es"]:
            for width in [1440, 1280, 1024, 900, 768, 600, 430, 375, 320]:
                page = await browser.new_page(viewport={"width": width, "height": 900})
                await page.goto(URL)
                await page.click(f"[data-lang={lang}]")
                for sec in ["place", "add", "subtract", "multiply", "divide"]:
                    await page.evaluate(f"location.hash = '{sec}'")
                    await page.wait_for_timeout(150)
                    if sec == "place":
                        await page.evaluate(FILL_CHART)
                    res = await page.evaluate(LAYOUT)
                    for r in res:
                        failures.append(f"layout {lang} {width}px {sec}: {r}")
                        layout_issues += 1
                await page.close()
        print(f"Layout checks: {'OK' if not layout_issues else f'{layout_issues} problem(s)'}")
        await browser.close()

    if failures:
        print("\nFAILED:")
        for f in failures:
            print("  -", f)
        sys.exit(1)
    print("\nAll checks passed ✔")


if __name__ == "__main__":
    asyncio.run(main())
