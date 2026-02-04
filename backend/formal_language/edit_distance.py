"""
Matching flou par distance d'édition (Levenshtein) sur les mots de symboles.
Conforme à la séance 6 du cours : distance d'édition, score d'acceptation.
"""


def levenshtein_distance(s1: list[str], s2: list[str]) -> int:
    """
    Distance de Levenshtein entre deux séquences de symboles.
    Coût insertion/suppression/substitution = 1.
    """
    m, n = len(s1), len(s2)
    if m == 0:
        return n
    if n == 0:
        return m

    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if s1[i - 1] == s2[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,      # suppression
                dp[i][j - 1] + 1,      # insertion
                dp[i - 1][j - 1] + cost  # substitution
            )

    return dp[m][n]


def edit_distance_similarity(seq1: list[str], seq2: list[str]) -> float:
    """
    Score de similarité basé sur la distance d'édition.
    score = 1 - (distance / max(len1, len2))
    Retourne une valeur dans [0, 1] (1 = identique).
    """
    if not seq1 and not seq2:
        return 1.0
    max_len = max(len(seq1), len(seq2), 1)
    dist = levenshtein_distance(seq1, seq2)
    return 1.0 - (dist / max_len)
