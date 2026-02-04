"""
Fingerprint → Language → Automaton → Matching
Interactive demo for Formal Languages & Automata (Part 3)
"""

import os
import gradio as gr
import cv2
import numpy as np
from pathlib import Path

from src.preprocessing import preprocess, images_to_display
from src.symbolization import symbolize
from src.dfa import run_dfa, render_dfa_simple_path
from src.matching import match_against_database, get_orb_descriptors, match_pair, draw_matches


BASE_DIR = Path(__file__).parent
DATABASE_DIR = BASE_DIR / "database"

# Custom theme: iOS-like, clean, modern
CUSTOM_CSS = """
/* Override Gradio defaults */
.gradio-container {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    background: #f5f5f7 !important;
}
.gr-block {
    background: white !important;
    border-radius: 16px !important;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06) !important;
    padding: 20px !important;
    margin-bottom: 16px !important;
}
.gr-button {
    border-radius: 12px !important;
    font-weight: 500 !important;
    padding: 12px 24px !important;
    transition: all 0.2s ease !important;
}
.gr-button:hover {
    transform: translateY(-1px) !important;
}
h1, h2 {
    font-weight: 600 !important;
    letter-spacing: -0.02em !important;
}
.section-header {
    font-size: 14px;
    font-weight: 600;
    color: #6b7280;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 8px;
}
.badge-accept { background: #dcfce7; color: #166534; padding: 4px 12px; border-radius: 999px; }
.badge-reject { background: #fee2e2; color: #991b1b; padding: 4px 12px; border-radius: 999px; }
.badge-match { background: #22c55e; color: white; padding: 6px 16px; border-radius: 999px; font-weight: 600; }
.badge-no-match { background: #ef4444; color: white; padding: 6px 16px; border-radius: 999px; font-weight: 600; }
"""


def run_pipeline(
    probe_image,
    threshold: float,
    explain_mode: bool,
    progress=gr.Progress(),
):
    """Run full pipeline: preprocessing → symbolization → DFA → matching."""
    if probe_image is None:
        return (
            None, None, None, None, None,
            "ε", "—", None, "—", 0.0, "—", "NO MATCH",
            "Upload a fingerprint image to run the pipeline.",
            [], [],
        )
    
    img = np.array(probe_image)
    if len(img.shape) == 3:
        img_bgr = img
        img_gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    else:
        img_gray = img
        img_bgr = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    
    error_msg = ""
    steps = {}
    step_images = []
    
    # Step 1: Preprocessing
    progress(0.1, desc="Preprocessing...")
    try:
        steps, skeleton = preprocess(img_gray)
        step_images = images_to_display(steps)
        prep_gallery = [(cv2.cvtColor(im, cv2.COLOR_GRAY2RGB) if len(im.shape) == 2 else im, lbl) 
                        for lbl, im in step_images]
        prep_explain = "Grayscale → CLAHE normalization → adaptive binarization → skeletonization. Prepares ridges for feature extraction."
    except Exception as e:
        prep_gallery = []
        prep_explain = f"Preprocessing error: {e}"
        error_msg = str(e)
    
    # Step 2: Symbolization (use normalized image for better keypoints)
    progress(0.35, desc="Extracting features & symbolizing...")
    norm_img = steps.get("normalization", img_gray) if steps else img_gray
    try:
        word, sequence, kp_vis, (kp_probe, des_probe) = symbolize(norm_img)
        if kp_vis is not None:
            symb_img = cv2.cvtColor(kp_vis, cv2.COLOR_BGR2RGB)
        else:
            symb_img = None
        symb_explain = f"ORB keypoints → heuristic mapping to Σ={{E,B,L,A}}. Word: {word}"
        if len(sequence) < 3:
            error_msg = "Not enough features detected. Try a clearer fingerprint image."
    except Exception as e:
        word, sequence = "ε", []
        symb_img = None
        kp_probe, des_probe = [], None
        symb_explain = f"Symbolization error: {e}"
        if not error_msg:
            error_msg = str(e)
    
    # Step 3: DFA
    progress(0.6, desc="Simulating DFA...")
    try:
        accepted, visited_states, visited_edges = run_dfa(sequence)
        dfa_img_path = render_dfa_simple_path(visited_edges) if visited_edges else None
        dfa_decision = "ACCEPTED" if accepted else "REJECTED"
        dfa_explain = f"Pattern E(B|E)*(L|A)A. Visited: {' → '.join(visited_states)}"
    except Exception as e:
        dfa_img_path = None
        dfa_decision = "—"
        dfa_explain = f"DFA error: {e}"
        accepted = False
    
    # Step 4: Matching
    progress(0.85, desc="Matching against database...")
    top_matches = []
    best_score = 0.0
    best_match = "—"
    try:
        if des_probe is not None and len(kp_probe) > 0:
            matches_list = match_against_database(img_gray, kp_probe, des_probe, DATABASE_DIR)
            top_matches = matches_list[:5]
            if top_matches:
                best_match, best_score = top_matches[0]
        match_explain = f"ORB + BFMatcher. Score = good_matches / max(kp_probe, kp_db)."
    except Exception as e:
        match_explain = f"Matching error: {e}"
    
    # Final decision
    is_match = best_score >= threshold if top_matches else False
    final_decision = "MATCH" if is_match else "NO MATCH"
    
    progress(1.0, desc="Done!")
    
    # Format top matches for display
    match_rows = [f"**{name}**: {score:.3f}" for name, score in top_matches] if top_matches else ["No matches (empty database)"]
    if not DATABASE_DIR.exists() or not list(DATABASE_DIR.glob("*.png")):
        match_rows = ["Add images to `database/` folder"]
    
    return (
        prep_gallery,
        prep_explain,
        symb_img,
        symb_explain,
        dfa_img_path,
        dfa_decision,
        dfa_explain,
        word,
        best_match,
        best_score,
        f"{threshold:.2f}",
        final_decision,
        error_msg,
        match_rows,
        top_matches,
    )


def build_ui():
    with gr.Blocks(
        title="Fingerprint → Language → Automaton → Matching",
        theme=gr.themes.Soft(primary_hue="slate", secondary_hue="gray"),
        css=CUSTOM_CSS,
    ) as demo:
        
        gr.Markdown("""
        # Fingerprint → Language → Automaton → Matching
        ### Teaching demo for Formal Languages & Automata
        """)
        
        explain_toggle = gr.Checkbox(label="Explain Mode (show short explanations)", value=True)
        
        with gr.Row():
            # LEFT PANEL
            with gr.Column(scale=1):
                gr.Markdown("#### Input")
                probe_upload = gr.Image(
                    label="Probe fingerprint",
                    type="pil",
                    height=200,
                )
                threshold_slider = gr.Slider(
                    minimum=0.0, maximum=1.0, value=0.15, step=0.01,
                    label="Match threshold (score ≥ threshold → MATCH)",
                )
                with gr.Row():
                    run_btn = gr.Button("Run Pipeline", variant="primary")
                    reset_btn = gr.Button("Reset")
                
                gr.Markdown("""
                **Alphabet Σ = {E, B, L, A}**
                - E: ridge ending
                - B: bifurcation  
                - L: loop-like
                - A: arch-like
                """)
            
            # CENTER PANEL - Pipeline steps
            with gr.Column(scale=2):
                gr.Markdown("#### Pipeline Steps")
                
                with gr.Accordion("1. Preprocessing", open=True):
                    prep_gallery = gr.Gallery(
                        label="",
                        columns=4,
                        height="auto",
                        object_fit="contain",
                    )
                    prep_explain = gr.Markdown("", visible=True)
                
                with gr.Accordion("2. Symbolization (Formal Language)", open=True):
                    symb_img = gr.Image(label="Keypoints on normalized image", height=200)
                    symb_explain = gr.Markdown("")
                
                with gr.Accordion("3. DFA Simulation", open=True):
                    dfa_img = gr.Image(label="DFA with visited path highlighted", height=280)
                    dfa_decision = gr.Markdown("**Decision:** —")
                    dfa_explain = gr.Markdown("")
                
                with gr.Accordion("4. Matching", open=True):
                    match_explain = gr.Markdown("")
            
            # RIGHT PANEL - Results summary
            with gr.Column(scale=1):
                gr.Markdown("#### Results Summary")
                summary_card = gr.Markdown("""
                | | |
                |---|---|
                | **Word** | — |
                | **DFA** | — |
                | **Best match** | — |
                | **Score** | — |
                | **Threshold** | — |
                | **Decision** | — |
                """)
                top_matches_md = gr.Markdown("**Top matches:** —")
                error_display = gr.Markdown("", visible=True)
        
        # Outputs for run_pipeline
        outputs = [
            prep_gallery,
            prep_explain,
            symb_img,
            symb_explain,
            dfa_img,
            dfa_decision,
            dfa_explain,
            gr.State(),  # word - we'll update summary
            gr.State(),  # best_match
            gr.State(),  # best_score
            gr.State(),  # threshold str
            gr.State(),  # final_decision
            error_display,
            gr.State(),  # match_rows
            gr.State(),  # top_matches
        ]
        
        def update_summary_and_display(
            prep_g, prep_e, symb_i, symb_e, dfa_i, dfa_d, dfa_ex,
            word, best_m, best_s, thresh_s, final_d, err, match_rows, top_m,
            explain,
        ):
            """Update summary card and handle visibility of explanations."""
            err_md = f"⚠️ {err}" if err else ""
            top_md = "\n".join(match_rows) if match_rows else "—"
            
            badge = f'<span class="badge-accept">{final_d}</span>' if final_d == "MATCH" else f'<span class="badge-no-match">{final_d}</span>'
            dfa_badge = f'<span class="badge-accept">{dfa_d}</span>' if dfa_d == "ACCEPTED" else (f'<span class="badge-reject">{dfa_d}</span>' if dfa_d != "—" else "—")
            
            summary = f"""
            | | |
            |---|---|
            | **Word** | `{word}` |
            | **DFA** | {dfa_badge} |
            | **Best match** | {best_m} |
            | **Score** | {best_s:.3f} |
            | **Threshold** | {thresh_s} |
            | **Decision** | {badge} |
            """
            
            return (
                prep_g, prep_e if explain else "", symb_i, symb_e if explain else "",
                dfa_i, dfa_d, dfa_ex if explain else "",
                err_md,
                f"**Top matches:**\n\n{top_md}",
                summary,
            )
        
        def run_and_update(probe, thresh, explain, progress=gr.Progress()):
            results = run_pipeline(probe, thresh, explain, progress)
            prep_g, prep_e, symb_i, symb_e, dfa_i, dfa_d, dfa_ex = results[:7]
            word, best_m, best_s, thresh_s, final_d, err, match_rows, _ = results[7:15]
            
            err_md = f"⚠️ {err}" if err else ""
            top_md = "\n".join(match_rows) if match_rows else "—"
            badge = f'<span class="badge-accept">{final_d}</span>' if final_d == "MATCH" else f'<span class="badge-no-match">{final_d}</span>'
            dfa_badge = f'<span class="badge-accept">{dfa_d}</span>' if dfa_d == "ACCEPTED" else (f'<span class="badge-reject">{dfa_d}</span>' if dfa_d != "—" else "—")
            dfa_decision_md = f"**DFA Decision:** {dfa_badge}"
            summary = f"""
            | | |
            |---|---|
            | **Word** | `{word}` |
            | **DFA** | {dfa_badge} |
            | **Best match** | {best_m} |
            | **Score** | {best_s:.3f} |
            | **Threshold** | {thresh_s} |
            | **Decision** | {badge} |
            """
            
            return (
                prep_g, prep_e if explain else "", symb_i, symb_e if explain else "",
                dfa_i, dfa_decision_md, dfa_ex if explain else "",
                err_md,
                f"**Top matches:**\n\n{top_md}",
                summary,
            )
        
        run_btn.click(
            fn=run_and_update,
            inputs=[probe_upload, threshold_slider, explain_toggle],
            outputs=[
                prep_gallery, prep_explain, symb_img, symb_explain,
                dfa_img, dfa_decision, dfa_explain,
                error_display, top_matches_md, summary_card,
            ],
        )
        
        def reset_all():
            return (
                None, "", None, "", None, "**DFA Decision:** —", "",
                "", "**Top matches:** —",
                """| | |
                |---|---|
                | **Word** | — |
                | **DFA** | — |
                | **Best match** | — |
                | **Score** | — |
                | **Threshold** | — |
                | **Decision** | — |
                """,
            )
        
        reset_btn.click(
            fn=lambda: (None, 0.15, False),
            outputs=[probe_upload, threshold_slider, explain_toggle],
        )
        reset_btn.click(fn=reset_all, outputs=[
            prep_gallery, prep_explain, symb_img, symb_explain,
            dfa_img, dfa_decision, dfa_explain,
            error_display, top_matches_md, summary_card,
        ])
        
        gr.Markdown("""
        ---
        **Why it matters:** This demo connects computer vision (fingerprints) to formal language theory (words over Σ) and automata (DFA accept/reject). Matching uses classical CV (ORB + BFMatcher) for a complete pipeline.
        """)
    
    return demo


if __name__ == "__main__":
    DATABASE_DIR.mkdir(exist_ok=True)
    demo = build_ui()
    port = int(os.environ.get("GRADIO_SERVER_PORT", 7860))
    demo.launch(server_name="127.0.0.1", server_port=port)
