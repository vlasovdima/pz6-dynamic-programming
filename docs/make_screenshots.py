"""Генерация наглядных иллюстраций и скриншотов работы программы через headless Chrome."""

import html
import os
import subprocess
import sys
import tempfile

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(PROJECT_ROOT, "src")
SCREEN_DIR = os.path.join(PROJECT_ROOT, "screenshots")
SKILLS_SCRIPTS = os.path.abspath(
    os.path.join(PROJECT_ROOT, "..", ".agents", "skills", "gost-student-reports", "scripts")
)

for p in (SRC_DIR, SKILLS_SCRIPTS):
    if p not in sys.path:
        sys.path.insert(0, p)

from maze_dp import solve_maze
from palindrome_dp import solve_palindrome
from screenshot_helper import ScreenshotSession
from variants import MAZE_VARIANTS, PALINDROME_VARIANTS


def build_palindrome_html(res):
    s = res["source"]
    r = res["reversed"]
    d = res["wf_matrix"]
    p = res["pal_table"]
    n = res["length"]

    wf_headers = "<th></th><th>∅</th>" + "".join(f"<th>{c}</th>" for c in r)
    wf_rows = []
    row_labels = ["∅"] + list(s)
    for i, lbl in enumerate(row_labels):
        cells = []
        for j in range(n + 1):
            cls = ""
            if i == n and j == n:
                cls = "target"
            elif i > 0 and j > 0 and s[i - 1] == r[j - 1]:
                cls = "match"
            cells.append(f'<td class="{cls}">{d[i][j]}</td>')
        wf_rows.append(f"<tr><th>{lbl}</th>{''.join(cells)}</tr>")

    p_headers = "<th></th>" + "".join(f"<th>{c}</th>" for c in s)
    p_rows = []
    for i, ch in enumerate(s):
        cells = []
        for j in range(n):
            if j < i:
                cells.append('<td class="empty">—</td>')
            elif i == 0 and j == n - 1:
                cells.append(f'<td class="target">{p[i][j]}</td>')
            elif j > i and s[i] == s[j]:
                cells.append(f'<td class="match">{p[i][j]}</td>')
            else:
                cells.append(f"<td>{p[i][j]}</td>")
        p_rows.append(f"<tr><th>{ch}</th>{''.join(cells)}</tr>")

    removed_pos = {pos for pos, _ in res["removed"]}
    letters_html = []
    for idx, ch in enumerate(s, 1):
        cls = "char-del" if idx in removed_pos else "char-keep"
        badge = "удалён" if idx in removed_pos else "остаётся"
        letters_html.append(
            f'<div class="char-box {cls}"><span class="idx">{idx}</span>'
            f'<span class="ch">{ch}</span><span class="tag">{badge}</span></div>'
        )

    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f6f8fb; margin: 0; padding: 24px; color: #1f2937; }}
  .wrap {{ max-width: 1120px; margin: 0 auto; background: #fff; border: 1px solid #dbe3ee; border-radius: 14px; padding: 24px; }}
  h1 {{ margin: 0 0 6px; font-size: 20px; color: #0f172a; }}
  .sub {{ color: #475569; margin-bottom: 18px; font-size: 14px; }}
  .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }}
  .card {{ border: 1px solid #e2e8f0; border-radius: 10px; padding: 16px; background: #fafcff; }}
  .card h2 {{ margin: 0 0 12px; font-size: 15px; color: #1e293b; }}
  table {{ border-collapse: collapse; width: 100%; text-align: center; font-size: 14px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 7px 6px; }}
  th {{ background: #e8eef6; font-weight: 700; color: #1e293b; }}
  td.match {{ background: #dcfce7; color: #14532d; font-weight: 600; }}
  td.target {{ background: #16a34a; color: #fff; font-weight: 700; }}
  td.empty {{ color: #94a3b8; background: #f8fafc; }}
  .chars {{ display: flex; gap: 10px; margin-top: 18px; align-items: center; flex-wrap: wrap; }}
  .char-box {{ width: 64px; border-radius: 10px; padding: 8px 4px; text-align: center; border: 2px solid; }}
  .char-keep {{ background: #ecfdf5; border-color: #22c55e; color: #14532d; }}
  .char-del {{ background: #fef2f2; border-color: #ef4444; color: #991b1b; }}
  .char-del .ch {{ text-decoration: line-through; }}
  .char-box .idx {{ display: block; font-size: 11px; opacity: 0.75; text-decoration: none; }}
  .char-box .ch {{ display: block; font-size: 22px; font-weight: 700; margin: 2px 0; }}
  .char-box .tag {{ display: block; font-size: 11px; text-decoration: none; }}
  .arrow {{ font-size: 24px; font-weight: 700; color: #334155; margin: 0 8px; }}
  .result-pill {{ background: #15803d; color: #fff; padding: 12px 20px; border-radius: 10px; font-size: 20px; font-weight: 700; letter-spacing: 2px; }}
  .foot {{ margin-top: 14px; font-size: 13px; color: #334155; }}
</style></head><body>
<div class="wrap">
  <h1>Задача 1 (Вариант 4): поиск палиндрома для строки «{s}»</h1>
  <div class="sub">Исходная строка S = {s} (n = 7), обратная строка R = {r}. Замена символов запрещена.</div>
  <div class="grid">
    <div class="card">
      <h2>Матрица Вагнера — Фишера D[i, j] (вставки и удаления)</h2>
      <table><tr>{wf_headers}</tr>{''.join(wf_rows)}</table>
      <div class="foot">Итог: D[7, 7] = <b>{res['wf_distance']}</b> &rarr; минимум удалений K = {res['wf_distance']} / 2 = <b>{res['min_deletions']}</b></div>
    </div>
    <div class="card">
      <h2>Таблица длин палиндромных подпоследовательностей P[i, j]</h2>
      <table><tr>{p_headers}</tr>{''.join(p_rows)}</table>
      <div class="foot">Максимальная длина палиндрома: P[1, 7] = <b>{res['max_pal_len']}</b></div>
    </div>
  </div>
  <div class="chars">
    {''.join(letters_html)}
    <div class="arrow">&rarr;</div>
    <div class="result-pill">{res['palindrome']}</div>
  </div>
  <div class="foot">Удалены символы: 'P' (поз. 3) и 'E' (поз. 4). Другие оптимальные варианты длины 5: ROPOR, ROEOR.</div>
</div></body></html>"""


def build_maze_html(field, dp, path, moves, total_sum):
    n = len(field)
    path_set = set(path)

    def render_tiles(is_dp=False):
        tiles = []
        for r in range(1, n + 1):
            for c in range(1, n + 1):
                val = field[r - 1][c - 1]
                dp_val = dp[r - 1][c - 1]
                if val == "#":
                    tiles.append('<div class="tile wall">&times;</div>')
                    continue
                if is_dp:
                    txt = "—" if dp_val is None else str(dp_val)
                else:
                    txt = str(val)
                cls = "tile path" if (r, c) in path_set else "tile open"
                sub = ""
                if (r, c) == (1, 1):
                    sub = '<span class="lbl">СТАРТ</span>'
                elif (r, c) == (n, n):
                    sub = '<span class="lbl">ФИНИШ</span>'
                coord = f'<span class="coord">({r},{c})</span>'
                tiles.append(f'<div class="{cls}">{coord}<span class="val">{txt}</span>{sub}</div>')
        return "".join(tiles)

    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f6f8fb; margin: 0; padding: 24px; color: #1f2937; }}
  .wrap {{ max-width: 1060px; margin: 0 auto; background: #fff; border: 1px solid #dbe3ee; border-radius: 14px; padding: 24px; }}
  h1 {{ margin: 0 0 6px; font-size: 20px; color: #0f172a; }}
  .sub {{ color: #475569; margin-bottom: 18px; font-size: 14px; }}
  .boards {{ display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }}
  .panel h2 {{ margin: 0 0 12px; font-size: 15px; text-align: center; color: #1e293b; }}
  .board {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; background: #ffffff; padding: 8px; }}
  .tile {{ position: relative; height: 76px; border-radius: 10px; display: flex; flex-direction: column; align-items: center; justify-content: center; font-weight: 700; }}
  .open {{ background: #eef3f8; color: #1e293b; }}
  .path {{ background: #dff1e4; color: #14532d; border: 2px solid #86efac; }}
  .wall {{ background: #475569; color: #ffffff; font-size: 28px; }}
  .val {{ font-size: 24px; line-height: 1.1; }}
  .lbl {{ font-size: 10px; font-weight: 700; letter-spacing: 0.5px; margin-top: 2px; }}
  .coord {{ position: absolute; top: 4px; left: 6px; font-size: 10px; font-weight: 600; opacity: 0.55; }}
  .summary {{ margin-top: 18px; padding: 12px 16px; background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 10px; font-size: 14px; color: #14532d; }}
</style></head><body>
<div class="wrap">
  <h1>Задача 2 (Вариант 4): квадратный лабиринт 5&times;5 и таблица ДП</h1>
  <div class="sub">Перемещения разрешены только вправо (R) и вниз (D). Зелёным отмечен оптимальный маршрут.</div>
  <div class="boards">
    <div class="panel">
      <h2>Исходный лабиринт A[i, j] и маршрут</h2>
      <div class="board">{render_tiles(is_dp=False)}</div>
    </div>
    <div class="panel">
      <h2>Таблица накопленных сумм F[i, j]</h2>
      <div class="board">{render_tiles(is_dp=True)}</div>
    </div>
  </div>
  <div class="summary">
    <b>Оптимальный маршрут ({moves}):</b> {' &rarr; '.join(f'({r},{c})' for r, c in path)}<br>
    <b>Проверка суммы:</b> 2 + 1 + 0 + 4 + 7 + 1 + 3 + 4 + 5 = <b>{total_sum}</b> драгоценностей.
  </div>
</div></body></html>"""


def build_terminal_html(main_out, test_out):
    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #0f172a; margin: 0; padding: 22px; }}
  .win {{ max-width: 1120px; margin: 0 auto; background: #111827; border: 1px solid #334155; border-radius: 12px; overflow: hidden; }}
  .bar {{ background: #1e293b; padding: 10px 16px; color: #cbd5e1; font-size: 13px; display: flex; align-items: center; gap: 8px; }}
  .dot {{ width: 11px; height: 11px; border-radius: 50%; display: inline-block; }}
  .cols {{ display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 0; }}
  pre {{ margin: 0; padding: 16px; font-family: 'Consolas', 'Courier New', monospace; font-size: 12.5px; line-height: 1.38; color: #e2e8f0; white-space: pre-wrap; }}
  .left {{ border-right: 1px solid #334155; }}
  .cmd {{ color: #38bdf8; font-weight: 700; margin-bottom: 8px; display: block; }}
  .ok {{ color: #4ade80; }}
</style></head><body>
<div class="win">
  <div class="bar">
    <span class="dot" style="background:#ef4444"></span>
    <span class="dot" style="background:#f59e0b"></span>
    <span class="dot" style="background:#22c55e"></span>
    <span style="margin-left:8px;">Python 3.13 — Проверка решения Варианта 4 и автотестов</span>
  </div>
  <div class="cols">
    <pre class="left"><span class="cmd">$ python src/main.py -v 4</span>{html.escape(main_out)}</pre>
    <pre><span class="cmd">$ python tests/test_all.py</span><span class="ok">{html.escape(test_out)}</span></pre>
  </div>
</div></body></html>"""


def main():
    os.makedirs(SCREEN_DIR, exist_ok=True)
    pal_res = solve_palindrome(PALINDROME_VARIANTS[4]["string"])
    field = MAZE_VARIANTS[4]
    max_sum, path, moves, dp, _ = solve_maze(field)

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    main_proc = subprocess.run(
        [sys.executable, os.path.join(SRC_DIR, "main.py"), "-v", "4"],
        cwd=PROJECT_ROOT, capture_output=True, text=True, encoding="utf-8", env=env, check=True,
    )
    test_proc = subprocess.run(
        [sys.executable, os.path.join(PROJECT_ROOT, "tests", "test_all.py")],
        cwd=PROJECT_ROOT, capture_output=True, text=True, encoding="utf-8", env=env, check=True,
    )

    with tempfile.TemporaryDirectory() as tmp:
        pages = [
            ("1_palindrome_variant4.html", "1_palindrome_variant4.png", 1160, 680, build_palindrome_html(pal_res)),
            ("2_maze_variant4.html", "2_maze_variant4.png", 1100, 680, build_maze_html(field, dp, path, moves, max_sum)),
            ("3_test_results.html", "3_test_results.png", 1220, 960, build_terminal_html(main_proc.stdout, test_proc.stdout)),
        ]
        for html_name, png_name, w, h, content in pages:
            html_path = os.path.join(tmp, html_name)
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(content)
            url = "file:///" + html_path.replace("\\", "/")
            with ScreenshotSession(width=w, height=h) as session:
                session.navigate(url, wait_seconds=0.8)
                res = session.eval_js("Math.ceil(document.documentElement.scrollHeight)", wait_after=0.1)
                exact_h = max(h, int(res.get("result", {}).get("value", h)) + 8)
                session._cdp(
                    "Emulation.setDeviceMetricsOverride",
                    {"width": w, "height": exact_h, "deviceScaleFactor": 1, "mobile": False},
                )
                session.capture_screenshot(os.path.join(SCREEN_DIR, png_name))


if __name__ == "__main__":
    main()
