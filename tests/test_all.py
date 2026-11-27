"""Автотесты для проверки задач 1 и 2 (базовые сценарии, варианты 1–10 и краевые случаи)."""

import os
import random
import sys

# Подключаем каталог src при запуске скрипта из любой директории
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(PROJECT_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from maze_dp import check_path_sum, find_all_optimal_paths, solve_maze
from palindrome_dp import solve_palindrome
from variants import (
    EXAMPLE_MAZE,
    EXAMPLE_PALINDROME,
    MAZE_EXPECTED,
    MAZE_VARIANTS,
    PALINDROME_VARIANTS,
)


def _bruteforce_palindrome_max_len(s):
    """Эталонный перебор всех подпоследовательностей для коротких строк."""
    best = 0
    n = len(s)
    for mask in range(1, 1 << n):
        sub = [s[i] for i in range(n) if mask & (1 << i)]
        if sub == sub[::-1] and len(sub) > best:
            best = len(sub)
    return best


def _bruteforce_maze_max(field):
    """Эталонный перебор всех путей вправо/вниз для маленьких лабиринтов."""
    n = len(field)
    if field[0][0] == "#" or field[n - 1][n - 1] == "#":
        return None
    best = None

    def dfs(r, c, acc):
        nonlocal best
        if r == n - 1 and c == n - 1:
            if best is None or acc > best:
                best = acc
            return
        if r + 1 < n and field[r + 1][c] != "#":
            dfs(r + 1, c, acc + field[r + 1][c])
        if c + 1 < n and field[r][c + 1] != "#":
            dfs(r, c + 1, acc + field[r][c + 1])

    dfs(0, 0, field[0][0])
    return best


def test_variant4_palindrome():
    res = solve_palindrome("ROPEQOR")
    assert res["reversed"] == "ROQEPOR"
    assert res["wf_distance"] == 4
    assert res["min_deletions"] == 2
    assert res["max_pal_len"] == 5
    assert res["palindrome"] == "ROQOR"
    assert res["palindrome"] == res["palindrome"][::-1]
    assert res["removed"] == [(3, "P"), (4, "E")]
    assert res["all_optimal"] == ["ROEOR", "ROPOR", "ROQOR"]
    # Проверяем, что ответ из таблицы задания (ROOR) действительно хуже оптимального
    assert len(PALINDROME_VARIANTS[4]["guide_answer"]) == 4 < res["max_pal_len"]


def test_variant4_maze():
    max_sum, path, moves, dp, _ = solve_maze(MAZE_VARIANTS[4])
    assert max_sum == 27
    assert moves == "RRDDRDRD"
    assert path == [(1, 1), (1, 2), (1, 3), (2, 3), (3, 3), (3, 4), (4, 4), (4, 5), (5, 5)]
    assert check_path_sum(MAZE_VARIANTS[4], path) == 27
    # В клетке (3, 3) оба предшественника равны 7, поэтому есть второй оптимальный путь
    all_paths = find_all_optimal_paths(MAZE_VARIANTS[4], dp)
    assert {m for _, m in all_paths} == {"RRDDRDRD", "DDRRRDRD"}


def test_tutorial_examples():
    pal_ex = solve_palindrome(EXAMPLE_PALINDROME)
    assert pal_ex["wf_distance"] == 4
    assert pal_ex["min_deletions"] == 2
    assert pal_ex["palindrome"] == "DD"

    max_sum, path, moves, _, _ = solve_maze(EXAMPLE_MAZE)
    assert max_sum == 28
    assert moves == "RRDDDRDR"
    assert check_path_sum(EXAMPLE_MAZE, path) == 28


def test_all_ten_variants():
    for v in range(1, 11):
        p_info = PALINDROME_VARIANTS[v]
        p_res = solve_palindrome(p_info["string"])
        pal = p_res["palindrome"]
        assert pal == pal[::-1]
        assert len(pal) == len(p_info["string"]) - p_res["min_deletions"]
        if v == 4:
            # Для 4-го варианта в методичке специально отмечена неточность (ROOR вместо ROQOR)
            assert len(pal) == 5
        else:
            assert len(pal) == len(p_info["guide_answer"])

        exp_sum, exp_moves = MAZE_EXPECTED[v]
        max_sum, path, moves, dp, _ = solve_maze(MAZE_VARIANTS[v])
        assert max_sum == exp_sum
        assert check_path_sum(MAZE_VARIANTS[v], path) == exp_sum
        all_moves = {m for _, m in find_all_optimal_paths(MAZE_VARIANTS[v], dp)}
        assert exp_moves in all_moves


def test_palindrome_edge_cases():
    empty = solve_palindrome("")
    assert empty["min_deletions"] == 0
    assert empty["palindrome"] == ""

    single = solve_palindrome("A")
    assert single["min_deletions"] == 0
    assert single["palindrome"] == "A"

    already = solve_palindrome("RACECAR")
    assert already["min_deletions"] == 0
    assert already["palindrome"] == "RACECAR"

    all_diff = solve_palindrome("ABCD")
    assert all_diff["min_deletions"] == 3
    assert len(all_diff["palindrome"]) == 1

    try:
        solve_palindrome(123)
        raise AssertionError("Ожидался TypeError для нестрокового ввода")
    except TypeError:
        pass


def test_maze_edge_cases():
    blocked_start = [["#", 1], [1, 2]]
    s1, p1, m1, _, _ = solve_maze(blocked_start)
    assert s1 is None and p1 == [] and m1 == ""

    unreachable = [
        [1, "#", 2],
        ["#", 3, 4],
        [5, 6, 7],
    ]
    s2, p2, m2, _, _ = solve_maze(unreachable)
    assert s2 is None and p2 == [] and m2 == ""

    single = [[9]]
    s3, p3, m3, _, _ = solve_maze(single)
    assert s3 == 9 and p3 == [(1, 1)] and m3 == ""

    for bad in ([], [[1, 2]], [[1, -1], [0, 0]], [[1, "X"], [0, 0]]):
        try:
            solve_maze(bad)
            raise AssertionError(f"Ожидался ValueError для поля {bad!r}")
        except ValueError:
            pass


def test_bruteforce_cross_check():
    rng = random.Random(2026)
    alphabet = "ABCD"
    for _ in range(30):
        length = rng.randint(1, 9)
        s = "".join(rng.choice(alphabet) for _ in range(length))
        res = solve_palindrome(s)
        expected_len = _bruteforce_palindrome_max_len(s)
        assert res["max_pal_len"] == expected_len
        assert res["min_deletions"] == length - expected_len
        assert res["palindrome"] == res["palindrome"][::-1]

    for _ in range(30):
        n = rng.randint(2, 5)
        field = []
        for r in range(n):
            row = []
            for c in range(n):
                if (r, c) not in ((0, 0), (n - 1, n - 1)) and rng.random() < 0.25:
                    row.append("#")
                else:
                    row.append(rng.randint(0, 9))
            field.append(row)
        dp_sum, path, _, _, _ = solve_maze(field)
        bf_sum = _bruteforce_maze_max(field)
        assert dp_sum == bf_sum
        if dp_sum is not None:
            assert check_path_sum(field, path) == dp_sum


def run_all_checks():
    checks = [
        ("Проверка 1: Задача о палиндроме (Вариант 4 — ROPEQOR)", test_variant4_palindrome),
        ("Проверка 2: Задача о лабиринте (Вариант 4 — сумма 27, маршрут RRDDRDRD)", test_variant4_maze),
        ("Проверка 3: Контрольные учебные примеры (SADD и лабиринт 5x5)", test_tutorial_examples),
        ("Проверка 4: Сверка всех 10 вариантов с таблицами методички", test_all_ten_variants),
        ("Проверка 5: Граничные и ошибочные случаи задачи о палиндроме", test_palindrome_edge_cases),
        ("Проверка 6: Граничные и ошибочные случаи задачи о лабиринте", test_maze_edge_cases),
        ("Проверка 7: Перекрёстная сверка ДП с полным перебором на случайных данных", test_bruteforce_cross_check),
    ]
    for label, fn in checks:
        fn()
        print(f"[OK] {label}")
    print("-" * 60)
    print(f"Все проверки успешно пройдены ({len(checks)}/{len(checks)}). Ошибок не обнаружено.")


if __name__ == "__main__":
    run_all_checks()
