"""Решение Задачи 2: поиск маршрута с максимальным числом драгоценностей в лабиринте."""


def validate_field(field):
    """Проверяет, что лабиринт задан корректной квадратной матрицей."""
    if not field or not isinstance(field, list):
        raise ValueError("Лабиринт не может быть пустым")

    n = len(field)
    for row_idx, row in enumerate(field):
        if not isinstance(row, list) or len(row) != n:
            raise ValueError(f"Строка {row_idx + 1} должна иметь длину {n}")
        for col_idx, cell in enumerate(row):
            if cell == "#":
                continue
            if not isinstance(cell, int) or isinstance(cell, bool) or cell < 0:
                raise ValueError(
                    f"Некорректное значение в клетке ({row_idx + 1}, {col_idx + 1}): {cell!r}"
                )


def solve_maze(field):
    """Находит максимальную сумму и оптимальный маршрут из (1, 1) в (N, N)."""
    validate_field(field)
    n = len(field)

    dp = [[None] * n for _ in range(n)]
    parent = [[None] * n for _ in range(n)]

    # Если старт или финиш перекрыты стеной, дойти невозможно
    if field[0][0] == "#" or field[n - 1][n - 1] == "#":
        return None, [], "", dp, parent

    for i in range(n):
        for j in range(n):
            if field[i][j] == "#":
                continue

            if i == 0 and j == 0:
                dp[i][j] = field[i][j]
                continue

            candidates = []
            # Сначала проверяем соседа сверху, при равенстве сумм приоритет будет у него
            if i > 0 and dp[i - 1][j] is not None:
                candidates.append((dp[i - 1][j], (i - 1, j)))
            if j > 0 and dp[i][j - 1] is not None:
                candidates.append((dp[i][j - 1], (i, j - 1)))

            if not candidates:
                continue

            best_value, best_cell = max(candidates, key=lambda item: item[0])
            dp[i][j] = best_value + field[i][j]
            parent[i][j] = best_cell

    if dp[n - 1][n - 1] is None:
        return None, [], "", dp, parent

    path = []
    i, j = n - 1, n - 1
    while True:
        path.append((i + 1, j + 1))
        if i == 0 and j == 0:
            break
        i, j = parent[i][j]

    path.reverse()
    moves = path_to_moves(path)
    return dp[n - 1][n - 1], path, moves, dp, parent


def path_to_moves(path):
    """Переводит список координат в строку переходов из букв R (вправо) и D (вниз)."""
    if len(path) < 2:
        return ""
    moves = []
    for (r1, c1), (r2, c2) in zip(path, path[1:]):
        if r2 == r1 and c2 == c1 + 1:
            moves.append("R")
        elif r2 == r1 + 1 and c2 == c1:
            moves.append("D")
        else:
            raise ValueError(f"Недопустимый переход {(r1, c1)} -> {(r2, c2)}")
    return "".join(moves)


def check_path_sum(field, path):
    """Считает сумму драгоценностей напрямую по клеткам маршрута для самопроверки."""
    total = 0
    for r, c in path:
        val = field[r - 1][c - 1]
        if val == "#":
            raise ValueError(f"Маршрут заходит в стену ({r}, {c})")
        total += val
    return total


def find_all_optimal_paths(field, dp):
    """Восстанавливает все оптимальные маршруты по уже посчитанной таблице dp."""
    n = len(field)
    if dp[n - 1][n - 1] is None:
        return []

    results = []

    def backtrack(i, j, acc):
        if i == 0 and j == 0:
            full = list(reversed(acc))
            results.append((full, path_to_moves(full)))
            return

        need = dp[i][j] - field[i][j]
        if i > 0 and dp[i - 1][j] == need:
            acc.append((i, j + 1))
            backtrack(i - 1, j, acc)
            acc.pop()
        if j > 0 and dp[i][j - 1] == need:
            acc.append((i + 1, j))
            backtrack(i, j - 1, acc)
            acc.pop()

    backtrack(n - 1, n - 1, [(n, n)])
    return results
