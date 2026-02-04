"""
Symbolisation : minuties extraites → mot sur l'alphabet Σ = {T, B}.
T = terminaison de crête (ridge ending)
B = bifurcation
Note : les crêtes (lignes) ne sont pas des minuties ; on n'extrait que les points singuliers (T et B).
"""


def minutiae_to_word(template: dict) -> tuple[str, list[str], int]:
    """
    Convertit les minuties en mot sur Σ = {E, B}.
    Tri gauche-droite (abscisse x) pour former une séquence.

    Args:
        template: {terminations: [...], bifurcations: [...], all: [...]}

    Returns:
        (word_string, sequence, length)
        ex: ("T T B T B B T", ["T", "T", "B", "T", "B", "B", "T"], 7)
    """
    sequence = []
    for m in template.get("all", []):
        t = m.get("type", "")
        if t == "ending":
            sequence.append(("T", m.get("x", 0)))
        elif t == "bifurcation":
            sequence.append(("B", m.get("x", 0)))

    # Fallback si "all" absent : reconstruire depuis terminations + bifurcations
    if not sequence:
        for m in template.get("terminations", []):
            sequence.append(("T", m.get("x", 0)))
        for m in template.get("bifurcations", []):
            sequence.append(("B", m.get("x", 0)))

    # Tri par x (gauche → droite)
    sequence.sort(key=lambda p: p[1])
    symbols = [s for s, _ in sequence]

    word = " ".join(symbols) if symbols else "ε"
    return word, symbols, len(symbols)
