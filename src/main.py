"""Консольный запуск решения практического занятия №6 (по умолчанию Вариант 4)."""

import argparse
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from maze_dp import check_path_sum, find_all_optimal_paths, solve_maze
from palindrome_dp import solve_palindrome
from variants import MAZE_EXPECTED, MAZE_VARIANTS, PALINDROME_VARIANTS


def print_wf_matrix(source, reversed_str, matrix):
    header = [" ", "∅"] + list(reversed_str)
    print("Матрица Вагнера — Фишера D (только вставка и удаление):")
    print("  " + " ".join(f"{h:>3}" for h in header))
    row_labels = ["∅"] + list(source)
    for label, row in zip(row_labels, matrix):
        print("  " + f"{label:>3}" + " " + " ".join(f"{val:>3}" for val in row))


def print_pal_table(source, pal_table):
    print("\nТаблица длин максимальных палиндромов P[i, j]:")
    print("  " + " ".join(f"{ch:>3}" for ch in [" "] + list(source)))
    for i, ch in enumerate(source):
        cells = []
        for j in range(len(source)):
            cells.append(f"{pal_table[i][j]:>3}" if j >= i else "  —")
        print("  " + f"{ch:>3}" + " " + " ".join(cells))


def print_maze_grid(title, grid):
    print(f"\n{title}")
    n = len(grid)
    print("    " + " ".join(f"{c:>3}" for c in range(1, n + 1)))
    for i, row in enumerate(grid, 1):
        vals = []
        for cell in row:
            if cell is None:
                vals.append("  —")
            else:
                vals.append(f"{str(cell):>3}")
        print(f" {i:>2} " + " ".join(vals))


def run_variant(variant_num):
    p_data = PALINDROME_VARIANTS[variant_num]
    s = p_data["string"]
    res = solve_palindrome(s)

    print("=" * 68)
    print(f"ВАРИАНТ {variant_num} — ЗАДАЧА 1: ПАЛИНДРОМ С МИНИМУМОМ УДАЛЕНИЙ")
    print("=" * 68)
    print(f"Исходная строка S : {res['source']} (длина n = {res['length']})")
    print(f"Обратная строка R : {res['reversed']}")
    print()
    print_wf_matrix(res["source"], res["reversed"], res["wf_matrix"])
    print(
        f"\nD[{res['length']}, {res['length']}] = {res['wf_distance']} "
        f"=> минимальное число удалений K = {res['wf_distance']} / 2 = {res['min_deletions']}"
    )
    print_pal_table(res["source"], res["pal_table"])

    removed_str = ", ".join(f"'{ch}' (поз. {pos})" for pos, ch in res["removed"]) or "нет"
    print(f"\nУдалённые символы      : {removed_str}")
    print(f"Восстановленный ответ  : {res['palindrome']} (длина L = {res['max_pal_len']})")
    print(f"Все оптимальные ответы : {', '.join(res['all_optimal'])}")
    print(f"Ответ в таблице задания: {p_data['guide_answer']}")

    field = MAZE_VARIANTS[variant_num]
    expected_sum, expected_moves = MAZE_EXPECTED[variant_num]
    max_sum, path, moves, dp, _ = solve_maze(field)
    all_paths = find_all_optimal_paths(field, dp)

    print("\n" + "=" * 68)
    print(f"ВАРИАНТ {variant_num} — ЗАДАЧА 2: МАРШРУТ В ЛАБИРИНТЕ С ДРАГОЦЕННОСТЯМИ")
    print("=" * 68)
    print_maze_grid("Исходный лабиринт A (5x5):", field)
    print_maze_grid("Таблица динамического программирования F (максимальные суммы):", dp)

    print(f"\nМаксимум драгоценностей : {max_sum} (контроль: {expected_sum})")
    print("Оптимальный маршрут     : " + " -> ".join(f"({r},{c})" for r, c in path))
    print(f"Последовательность шагов: {moves} (контроль: {expected_moves})")
    print(f"Проверка суммы по пути  : {check_path_sum(field, path)}")
    if len(all_paths) > 1:
        alt_moves = ", ".join(m for _, m in all_paths)
        print(f"Все маршруты с суммой {max_sum}: {alt_moves}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Решение задач ПЗ №6 по ДП")
    parser.add_argument("-v", "--variant", type=int, default=4, choices=range(1, 11))
    args = parser.parse_args()
    run_variant(args.variant)
