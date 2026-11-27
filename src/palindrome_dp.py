"""Решение Задачи 1: поиск палиндрома с минимальным числом удалений."""


def wagner_fischer_matrix(text):
    """Строит матрицу Вагнера — Фишера для строки и её обращения без замены символов."""
    if not isinstance(text, str):
        raise TypeError("Входные данные должны быть строкой")

    n = len(text)
    rev_text = text[::-1]
    dist = [[0] * (n + 1) for _ in range(n + 1)]

    # Для пустой одной из строк преобразование сводится к удалению или вставке всех символов
    for i in range(n + 1):
        dist[i][0] = i
        dist[0][i] = i

    for i in range(1, n + 1):
        for j in range(1, n + 1):
            if text[i - 1] == rev_text[j - 1]:
                dist[i][j] = dist[i - 1][j - 1]
            else:
                # Замену не используем, иначе формула D[n][n] // 2 перестанет работать
                dist[i][j] = 1 + min(dist[i - 1][j], dist[i][j - 1])

    min_deletions = dist[n][n] // 2
    return rev_text, dist, min_deletions


def palindrome_lengths_table(text):
    """Заполняет таблицу длин наибольших палиндромных подпоследовательностей P[i][j]."""
    n = len(text)
    if n == 0:
        return []

    pal_len = [[0] * n for _ in range(n)]
    for i in range(n):
        pal_len[i][i] = 1

    # Идём от коротких подстрок к длинным, чтобы внутренние значения уже были готовы
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            if text[i] == text[j]:
                inner = pal_len[i + 1][j - 1] if i + 1 <= j - 1 else 0
                pal_len[i][j] = inner + 2
            else:
                pal_len[i][j] = max(pal_len[i + 1][j], pal_len[i][j - 1])

    return pal_len


def restore_palindrome(text, pal_len=None):
    """Восстанавливает оптимальный палиндром и список удалённых символов (позиции с 1)."""
    n = len(text)
    if n == 0:
        return "", []

    if pal_len is None:
        pal_len = palindrome_lengths_table(text)

    left, right = 0, n - 1
    first_half = []
    second_half = []
    removed = []

    while left <= right:
        if text[left] == text[right]:
            first_half.append(text[left])
            if left != right:
                second_half.append(text[right])
            left += 1
            right -= 1
        elif pal_len[left + 1][right] >= pal_len[left][right - 1]:
            # При равенстве убираем левый символ, как в базовом алгоритме из методички
            removed.append((left + 1, text[left]))
            left += 1
        else:
            removed.append((right + 1, text[right]))
            right -= 1

    removed.sort(key=lambda item: item[0])
    palindrome = "".join(first_half + second_half[::-1])
    return palindrome, removed


def find_all_optimal_palindromes(text, pal_len=None):
    """Возвращает все различные палиндромы максимальной длины для наглядного сравнения."""
    n = len(text)
    if n == 0:
        return {""}
    if pal_len is None:
        pal_len = palindrome_lengths_table(text)

    memo = {}

    def collect(i, j):
        if i > j:
            return {""}
        if i == j:
            return {text[i]}
        if (i, j) in memo:
            return memo[(i, j)]

        res = set()
        if text[i] == text[j]:
            for mid in collect(i + 1, j - 1):
                res.add(text[i] + mid + text[j])
        else:
            best = pal_len[i][j]
            if pal_len[i + 1][j] == best:
                res.update(collect(i + 1, j))
            if pal_len[i][j - 1] == best:
                res.update(collect(i, j - 1))

        memo[(i, j)] = res
        return res

    return sorted(collect(0, n - 1))


def solve_palindrome(text):
    """Полное решение задачи 1 для заданной строки."""
    rev_text, dist, min_deletions = wagner_fischer_matrix(text)
    pal_len = palindrome_lengths_table(text)
    palindrome, removed = restore_palindrome(text, pal_len)
    all_optimal = find_all_optimal_palindromes(text, pal_len)

    return {
        "source": text,
        "reversed": rev_text,
        "length": len(text),
        "wf_matrix": dist,
        "wf_distance": dist[len(text)][len(text)],
        "min_deletions": min_deletions,
        "pal_table": pal_len,
        "max_pal_len": pal_len[0][len(text) - 1] if text else 0,
        "palindrome": palindrome,
        "removed": removed,
        "all_optimal": all_optimal,
    }
