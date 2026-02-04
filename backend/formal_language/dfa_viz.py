"""Rendu Graphviz du DFA avec chemin visité mis en évidence."""
import tempfile
from typing import Optional


def render_dfa_png(visited_edges: list[tuple[str, str, str]]) -> Optional[bytes]:
    """Retourne les bytes du PNG du DFA ou None si graphviz indisponible."""
    try:
        from graphviz import Digraph

        dot = Digraph(format="png", engine="dot")
        dot.attr(rankdir="LR", splines="line", nodesep="0.6", ranksep="0.9")
        dot.attr("node", fontname="sans-serif", fontsize="11")
        dot.attr("edge", fontname="sans-serif", fontsize="10")

        for state in ["S0", "S1", "S2", "ACCEPT", "REJECT"]:
            if state == "S0":
                dot.node(state, "S0 (départ)", shape="doublecircle")
            elif state == "ACCEPT":
                dot.node(state, "ACCEPT", shape="doublecircle", peripheries="2")
            elif state == "REJECT":
                dot.node(state, "REJECT", shape="box")
            else:
                dot.node(state, state)

        dot.node("start", "", shape="point", width="0")
        dot.edge("start", "S0", label="")

        edges: dict[tuple[str, str], list[str]] = {}
        for from_s, sym, to_s in [
            ("S0", "T", "S1"), ("S0", "B", "REJECT"),
            ("S1", "T", "S1"), ("S1", "B", "S2"),
            ("S2", "B", "S2"), ("S2", "T", "ACCEPT"),
            ("ACCEPT", "T", "ACCEPT"), ("ACCEPT", "B", "ACCEPT"),
            ("REJECT", "T", "REJECT"), ("REJECT", "B", "REJECT"),
        ]:
            k = (from_s, to_s)
            if k not in edges:
                edges[k] = []
            edges[k].append(sym)

        visited_set = {(f, s, t) for f, s, t in visited_edges}

        for (from_s, to_s), syms in edges.items():
            label = ", ".join(sorted(syms))
            any_visited = any((from_s, s, to_s) in visited_set for s in syms)
            if any_visited:
                dot.edge(from_s, to_s, label=label, color="#22c55e", penwidth="2.5", fontcolor="#22c55e")
            else:
                dot.edge(from_s, to_s, label=label, color="gray70", fontcolor="gray50")

        out_base = tempfile.mktemp(suffix="")
        dot.render(out_base, cleanup=True, format="png")
        with open(out_base + ".png", "rb") as f:
            return f.read()
    except Exception:
        return None
