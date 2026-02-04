"""
DFA for accepting "reasonable" fingerprint sequences.
Pattern: E (B|E)* (L|A) A
States: S0 (start), S1, S2, S3, ACCEPT, REJECT
"""

from graphviz import Digraph
from typing import Optional
import tempfile
import os


# DFA definition: E (B|E)* (L|A) A
# S0 --E--> S1 --(B|E)*--> S1 --(L|A)--> S2 --A--> ACCEPT
# Any invalid transition -> REJECT
# S0 on B,L,A -> REJECT
# S1 on A (without L|A before) -> could go to S2 if we want A to count as (L|A)
# Simplified: S0->S1 on E; S1->S1 on B,E; S1->S2 on L,A; S2->ACCEPT on A; else REJECT

TRANSITIONS = {
    "S0": {"E": "S1", "B": "REJECT", "L": "REJECT", "A": "REJECT"},
    "S1": {"E": "S1", "B": "S1", "L": "S2", "A": "S2"},
    "S2": {"E": "REJECT", "B": "REJECT", "L": "REJECT", "A": "ACCEPT"},
    "ACCEPT": {"E": "REJECT", "B": "REJECT", "L": "REJECT", "A": "REJECT"},
    "REJECT": {"E": "REJECT", "B": "REJECT", "L": "REJECT", "A": "REJECT"},
}

VALID_SYMBOLS = {"E", "B", "L", "A"}


def run_dfa(sequence: list[str]) -> tuple[bool, list[str], list[tuple[str, str, str]]]:
    """
    Run DFA on symbol sequence.
    Returns: (accepted, visited_states, visited_edges)
    visited_edges: [(from_state, symbol, to_state), ...]
    """
    visited_states = ["S0"]
    visited_edges: list[tuple[str, str, str]] = []
    current = "S0"
    
    for sym in sequence:
        sym = sym.strip().upper()
        if sym not in VALID_SYMBOLS:
            sym = "E"  # fallback for invalid
        next_state = TRANSITIONS.get(current, {}).get(sym, "REJECT")
        visited_edges.append((current, sym, next_state))
        visited_states.append(next_state)
        current = next_state
        
        if current == "REJECT":
            break
        if current == "ACCEPT":
            # Stay in ACCEPT for remaining symbols (or treat as done)
            break
    
    accepted = current == "ACCEPT"
    return accepted, visited_states, visited_edges


def render_dfa(
    visited_edges: Optional[list[tuple[str, str, str]]] = None,
    highlight_path: bool = True,
) -> str:
    """
    Render DFA with Graphviz. Optionally highlight the visited path.
    Returns path to PNG image file.
    """
    dot = Digraph(format="png", engine="dot")
    dot.attr(rankdir="LR", splines="ortho", nodesep="0.5", ranksep="0.8")
    dot.attr("node", shape="circle", fontname="Inter, sans-serif", fontsize="11")
    dot.attr("edge", fontname="Inter, sans-serif", fontsize="10")
    
    # Define all states
    for state in ["S0", "S1", "S2", "ACCEPT", "REJECT"]:
        if state == "S0":
            dot.node(state, "S0", shape="doublecircle" if state == "S0" else "circle")
        elif state == "ACCEPT":
            dot.node(state, "ACCEPT", shape="doublecircle", peripheries="2")
        elif state == "REJECT":
            dot.node(state, "REJECT", shape="box")
        else:
            dot.node(state, state)
    
    # Add start arrow
    dot.node("start", "", shape="point", width="0")
    dot.edge("start", "S0", label="")
    
    # Build all edges from transition table (group by from->to for same symbol)
    edge_labels: dict[tuple[str, str], list[str]] = {}
    for from_s, syms in TRANSITIONS.items():
        for sym, to_s in syms.items():
            key = (from_s, to_s)
            if key not in edge_labels:
                edge_labels[key] = []
            edge_labels[key].append(sym)
    
    visited_set = set()
    if visited_edges and highlight_path:
        visited_set = {e for e in visited_edges}
    
    for (from_s, to_s), syms in edge_labels.items():
        label = " | ".join(sorted(syms))
        is_visited = any((from_s, s, to_s) in visited_set for s in syms.split(" | "))
        # For visited, we need to check each (from, sym, to)
        is_visited = any(
            (from_s, sym.strip(), to_s) in visited_set 
            for sym in label.split("|")
        ) if visited_edges else False
        
        if is_visited and highlight_path:
            dot.edge(from_s, to_s, label=label, color="green", penwidth="3", fontcolor="green")
        else:
            dot.edge(from_s, to_s, label=label, color="gray60")
    
    # Render to temp file
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        out_path = f.name
    dot.render(out_path.replace(".png", ""), cleanup=True, format="png")
    return out_path.replace(".png", "") + ".png"


def render_dfa_simple_path(visited_edges: list[tuple[str, str, str]]) -> Optional[str]:
    """Render DFA highlighting only the edges in visited_edges. Returns PNG path or None if graphviz unavailable."""
    try:
        dot = Digraph(format="png", engine="dot")
        dot.attr(rankdir="LR", splines="line", nodesep="0.6", ranksep="0.9")
        dot.attr("node", shape="circle", fontname="Inter, sans-serif", fontsize="11")
        dot.attr("edge", fontname="Inter, sans-serif", fontsize="10")

        for state in ["S0", "S1", "S2", "ACCEPT", "REJECT"]:
            if state == "S0":
                dot.node(state, "S0", shape="doublecircle")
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
            ("S0", "E", "S1"), ("S0", "B", "REJECT"), ("S0", "L", "REJECT"), ("S0", "A", "REJECT"),
            ("S1", "E", "S1"), ("S1", "B", "S1"), ("S1", "L", "S2"), ("S1", "A", "S2"),
            ("S2", "A", "ACCEPT"), ("S2", "E", "REJECT"), ("S2", "B", "REJECT"), ("S2", "L", "REJECT"),
            ("ACCEPT", "E", "REJECT"), ("ACCEPT", "B", "REJECT"), ("ACCEPT", "L", "REJECT"), ("ACCEPT", "A", "REJECT"),
            ("REJECT", "E", "REJECT"), ("REJECT", "B", "REJECT"), ("REJECT", "L", "REJECT"), ("REJECT", "A", "REJECT"),
        ]:
            k = (from_s, to_s)
            if k not in edges:
                edges[k] = []
            edges[k].append(sym)

        visited_triples = {(f, s, t) for f, s, t in visited_edges}

        for (from_s, to_s), syms in edges.items():
            label = ", ".join(sorted(syms))
            any_visited = any((from_s, s, to_s) in visited_triples for s in syms)
            if any_visited:
                dot.edge(from_s, to_s, label=label, color="#22c55e", penwidth="2.5", fontcolor="#22c55e")
            else:
                dot.edge(from_s, to_s, label=label, color="gray70", fontcolor="gray50")

        out_base = tempfile.mktemp(suffix="")
        dot.render(out_base, cleanup=True, format="png")
        return out_base + ".png"
    except Exception:
        return None
