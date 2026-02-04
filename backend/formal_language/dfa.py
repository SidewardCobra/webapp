"""
DFA pédagogique : états S0, S1, S2, ACCEPT, REJECT.
Alphabet: {T, B}  (T=terminaison, B=bifurcation)
Expression régulière : T+ B+ T (une ou plusieurs T, une ou plusieurs B, une ou plusieurs T)
"""

VALID_SYMBOLS = {"T", "B"}

# Expression régulière reconnue par ce DFA
REGEX_PATTERN = "T+ B+ T"

TRANSITIONS = {
    "S0": {"T": "S1", "B": "REJECT"},
    "S1": {"T": "S1", "B": "S2"},
    "S2": {"B": "S2", "T": "ACCEPT"},
    "ACCEPT": {"T": "ACCEPT", "B": "ACCEPT"},
    "REJECT": {"T": "REJECT", "B": "REJECT"},
}

# Poids des transitions (pour DFA pondéré, score continu)
# Transitions vers ACCEPT ou progression = 1, boucles = 0.5, REJECT = 0
TRANSITION_WEIGHTS = {
    ("S0", "T", "S1"): 1.0,
    ("S0", "B", "REJECT"): 0.0,
    ("S1", "T", "S1"): 0.5,
    ("S1", "B", "S2"): 1.0,
    ("S2", "B", "S2"): 0.5,
    ("S2", "T", "ACCEPT"): 1.0,
    ("ACCEPT", "T", "ACCEPT"): 1.0,
    ("ACCEPT", "B", "ACCEPT"): 1.0,
    ("REJECT", "T", "REJECT"): 0.0,
    ("REJECT", "B", "REJECT"): 0.0,
}


def run_dfa(sequence: list[str]) -> tuple[bool, list[str], list[tuple[str, str, str]], str]:
    """
    Exécute le DFA sur la séquence de symboles.

    Returns:
        (accepted, visited_states, visited_edges, final_state)
    """
    visited_states = ["S0"]
    visited_edges: list[tuple[str, str, str]] = []
    current = "S0"

    for sym in sequence:
        sym = sym.strip().upper()
        if sym not in VALID_SYMBOLS:
            continue
        next_state = TRANSITIONS.get(current, {}).get(sym, "REJECT")
        visited_edges.append((current, sym, next_state))
        visited_states.append(next_state)
        current = next_state

    accepted = current == "ACCEPT"
    return accepted, visited_states, visited_edges, current


def run_weighted_dfa(sequence: list[str]) -> tuple[float, list[str], list[tuple[str, str, str]], str]:
    """
    DFA pondéré : retourne un score continu [0, 1] au lieu d'un booléen.
    Le score est la moyenne des poids des transitions empruntées.
    """
    visited_states = ["S0"]
    visited_edges: list[tuple[str, str, str]] = []
    current = "S0"
    total_weight = 0.0
    steps = 0

    for sym in sequence:
        sym = sym.strip().upper()
        if sym not in VALID_SYMBOLS:
            continue
        next_state = TRANSITIONS.get(current, {}).get(sym, "REJECT")
        edge = (current, sym, next_state)
        visited_edges.append(edge)
        visited_states.append(next_state)
        weight = TRANSITION_WEIGHTS.get(edge, 0.0)
        total_weight += weight
        steps += 1
        current = next_state

    weighted_score = total_weight / steps if steps > 0 else 0.0
    return round(min(1.0, weighted_score), 4), visited_states, visited_edges, current
