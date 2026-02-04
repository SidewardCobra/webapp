"""
Fingerprint Verification System - FastAPI Backend
Endpoints: POST /enroll, GET /references, GET /reference/{id}, POST /verify/{id}
"""

import base64
import json
import os
import shutil
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import cv2
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from minutiae.extractor import extract_minutiae
from matcher import match_templates
from formal_language.symbolization import minutiae_to_word
from formal_language.dfa import run_dfa, run_weighted_dfa, REGEX_PATTERN
from formal_language.dfa_viz import render_dfa_png
from formal_language.edit_distance import edit_distance_similarity

# Paths
BASE_DIR = Path(__file__).parent
MAX_UPLOAD_SIZE = int(os.environ.get("MAX_UPLOAD_SIZE", 5 * 1024 * 1024))  # 5 Mo
CORS_ORIGINS = os.environ.get(
    "CORS_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001,http://127.0.0.1:3001,http://localhost:3002,http://127.0.0.1:3002"
).split(",")
STORAGE_IMAGES = BASE_DIR / "storage" / "images"
STORAGE_TEMPLATES = BASE_DIR / "storage" / "templates"
DB_PATH = BASE_DIR / "db.sqlite"

for d in [STORAGE_IMAGES, STORAGE_TEMPLATES]:
    d.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Fingerprint Verification API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in CORS_ORIGINS if o.strip()] or ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "storage")), name="static")


@app.get("/")
def root():
    """Page d'accueil de l'API."""
    return {
        "api": "Vérification d'empreintes digitales",
        "version": "1.0",
        "endpoints": {
            "enroll": "POST /enroll",
            "references": "GET /references",
            "reference": "GET /reference/{id}",
            "verify": "POST /verify/{id}",
            "symbolize": "POST /symbolize",
            "health": "GET /health",
        },
        "docs": "/docs",
    }


@app.post("/symbolize")
async def symbolize_endpoint(file: UploadFile = File(...)):
    """
    Conversion empreinte → langage formel (Σ={E,B}) → DFA.
    Pour la vue pédagogique sans vérification biométrique.
    """
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(400, "Le fichier doit être une image")

    data = await file.read()
    if len(data) > MAX_UPLOAD_SIZE:
        raise HTTPException(400, f"Fichier trop volumineux (max. {MAX_UPLOAD_SIZE // (1024*1024)} Mo)")

    probe_path = STORAGE_IMAGES / f"symbol_{uuid.uuid4().hex[:12]}.tmp"
    try:
        with open(probe_path, "wb") as f:
            f.write(data)
        probe_template = extract_minutiae(str(probe_path), return_visualization=False)
    except Exception as e:
        probe_path.unlink(missing_ok=True)
        raise HTTPException(500, f"Échec de l'extraction : {str(e)}")
    finally:
        probe_path.unlink(missing_ok=True)

    word, sequence, word_length = minutiae_to_word(probe_template)
    dfa_accepted, visited_states, visited_edges, final_state = run_dfa(sequence)
    weighted_score, _, _, _ = run_weighted_dfa(sequence)
    language_decision = "ACCEPTÉ" if dfa_accepted else "REJETÉ"
    dfa_png_b64 = None
    try:
        png_bytes = render_dfa_png(visited_edges)
        if png_bytes:
            dfa_png_b64 = base64.b64encode(png_bytes).decode("utf-8")
    except Exception:
        pass

    return {
        "formal_language": {
            "alphabet": "Σ = {T, B}",
            "legend": {"T": "Terminaison de crête", "B": "Bifurcation"},
            "word": word,
            "sequence": sequence,
            "word_length": word_length,
        },
        "dfa": {
            "regex": REGEX_PATTERN,
            "visited_states": visited_states,
            "visited_edges": [{"from": f, "symbol": s, "to": t} for f, s, t in visited_edges],
            "final_state": final_state,
            "decision": language_decision,
            "accepted": dfa_accepted,
            "weighted_score": weighted_score,
            "diagram_base64": dfa_png_b64,
        },
    }


@contextmanager
def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS refs (
                id TEXT PRIMARY KEY,
                label TEXT,
                image_path TEXT NOT NULL,
                template_path TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()


init_db()


@app.post("/enroll")
async def enroll(
    file: UploadFile = File(...),
    label: str = Form(None),
):
    """Enroll a reference fingerprint. Returns reference_id and template summary."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(400, "Le fichier doit être une image (png, jpg, etc.)")

    data = await file.read()
    if len(data) > MAX_UPLOAD_SIZE:
        raise HTTPException(400, f"Fichier trop volumineux (max. {MAX_UPLOAD_SIZE // (1024*1024)} Mo)")

    ref_id = str(uuid.uuid4())[:8]
    ext = Path(file.filename or "img.png").suffix or ".png"
    image_path = STORAGE_IMAGES / f"{ref_id}{ext}"
    template_path = STORAGE_TEMPLATES / f"{ref_id}.json"

    try:
        with open(image_path, "wb") as f:
            f.write(data)
    except Exception as e:
        raise HTTPException(500, f"Échec de l'enregistrement de l'image : {e}")

    try:
        template = extract_minutiae(str(image_path), return_visualization=True)
    except FileNotFoundError:
        image_path.unlink(missing_ok=True)
        raise HTTPException(400, "Image introuvable après enregistrement")
    except ValueError as e:
        image_path.unlink(missing_ok=True)
        raise HTTPException(400, str(e))
    except Exception as e:
        image_path.unlink(missing_ok=True)
        raise HTTPException(500, f"Échec de l'extraction des minuties : {str(e)}")

    if template["total"] < 5:
        image_path.unlink(missing_ok=True)
        raise HTTPException(400, "Pas assez de minuties détectées (min. 5). Utilisez une image d'empreinte plus nette.")

    # Save minutiae overlay
    overlay_path = STORAGE_IMAGES / f"{ref_id}_overlay.png"
    overlay = template.get("pipeline_steps", {}).get("minutiae_overlay")
    if overlay is not None:
        cv2.imwrite(str(overlay_path), overlay)

    # Remove pipeline_steps before saving template (no numpy)
    template_save = {k: v for k, v in template.items() if k != "pipeline_steps"}
    with open(template_path, "w") as f:
        json.dump(template_save, f, indent=2)

    created_at = datetime.utcnow().isoformat() + "Z"
    with get_db() as conn:
        conn.execute(
            "INSERT INTO refs (id, label, image_path, template_path, created_at) VALUES (?, ?, ?, ?, ?)",
            (ref_id, label or file.filename or "unknown", str(image_path), str(template_path), created_at),
        )
        conn.commit()

    return {
        "reference_id": ref_id,
        "label": label or file.filename or ref_id,
        "template_summary": {
            "total": template["total"],
            "terminations": len(template["terminations"]),
            "bifurcations": len(template["bifurcations"]),
        },
        "image_url": f"/static/images/{ref_id}{ext}",
        "overlay_url": f"/static/images/{ref_id}_overlay.png" if overlay is not None else None,
        "created_at": created_at,
    }


@app.get("/references")
def list_references():
    """List all enrolled references."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, label, image_path, template_path, created_at FROM refs ORDER BY created_at DESC"
        ).fetchall()

    refs = []
    for r in rows:
        img_rel = Path(r["image_path"]).name
        refs.append({
            "id": r["id"],
            "label": r["label"],
            "image_url": f"/static/images/{img_rel}",
            "created_at": r["created_at"],
        })
    return {"references": refs}


@app.get("/reference/{ref_id}")
def get_reference(ref_id: str):
    """Get reference metadata and template info."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, label, image_path, template_path, created_at FROM refs WHERE id = ?",
            (ref_id,),
        ).fetchone()

    if not row:
        raise HTTPException(404, "Référence introuvable")

    with open(row["template_path"], "r") as f:
        template = json.load(f)

    img_rel = Path(row["image_path"]).name
    return {
        "id": row["id"],
        "label": row["label"],
        "image_url": f"/static/images/{img_rel}",
        "template_summary": {
            "total": template["total"],
            "terminations": len(template["terminations"]),
            "bifurcations": len(template["bifurcations"]),
        },
        "created_at": row["created_at"],
    }


@app.post("/verify/{ref_id}")
async def verify(
    ref_id: str,
    file: UploadFile = File(...),
    threshold: float = Form(0.2),
):
    """Vérification sonde vs référence. Retourne score et décision biométrique."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, label, image_path, template_path FROM refs WHERE id = ?",
            (ref_id,),
        ).fetchone()

    if not row:
        raise HTTPException(404, "Référence introuvable")

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(400, "Le fichier doit être une image")

    data = await file.read()
    if len(data) > MAX_UPLOAD_SIZE:
        raise HTTPException(400, f"Fichier trop volumineux (max. {MAX_UPLOAD_SIZE // (1024*1024)} Mo)")

    probe_path = STORAGE_IMAGES / f"probe_{uuid.uuid4().hex[:12]}.tmp"
    try:
        with open(probe_path, "wb") as f:
            f.write(data)

        probe_template = extract_minutiae(str(probe_path), return_visualization=False)
    except Exception as e:
        probe_path.unlink(missing_ok=True)
        raise HTTPException(500, f"Échec de l'extraction de la sonde : {str(e)}")
    finally:
        probe_path.unlink(missing_ok=True)

    with open(row["template_path"], "r") as f:
        ref_template = json.load(f)

    score, matched_pairs = match_templates(
        probe_template, ref_template, distance_eps=25, angle_eps=1.0
    )
    th = max(0.0, min(1.0, float(threshold)))
    biometric_decision = "CORRESPONDANCE" if score >= th else "NON_CORRESPONDANCE"

    probe_word, probe_sequence, word_length = minutiae_to_word(probe_template)
    ref_word, ref_sequence, _ = minutiae_to_word(ref_template)
    edit_score = edit_distance_similarity(probe_sequence, ref_sequence)

    dfa_accepted, visited_states, visited_edges, final_state = run_dfa(probe_sequence)
    weighted_score, _, _, _ = run_weighted_dfa(probe_sequence)
    language_decision = "ACCEPTÉ" if dfa_accepted else "REJETÉ"
    dfa_png_b64 = None
    try:
        png_bytes = render_dfa_png(visited_edges)
        if png_bytes:
            dfa_png_b64 = base64.b64encode(png_bytes).decode("utf-8")
    except Exception:
        pass

    # Décision finale : DFA + biométrie (coordonnées) ET similarité des mots (distance d'édition)
    # Seuil edit_score 0.4 = mots sonde/réf doivent être raisonnablement proches
    edit_threshold = 0.4
    biometric_ok = score >= th
    edit_ok = edit_score >= edit_threshold
    grant_access = dfa_accepted and biometric_ok and edit_ok
    final_decision = "ACCÈS AUTORISÉ" if grant_access else "ACCÈS REFUSÉ"

    return {
        "reference_id": ref_id,
        "score": round(score, 4),
        "threshold": th,
        "biometric_decision": biometric_decision,
        "matched_pairs_count": len(matched_pairs),
        "probe_minutiae_count": probe_template["total"],
        "reference_minutiae_count": ref_template["total"],
        "matched_pairs": [
            {"probe": {"x": p["x"], "y": p["y"]}, "ref": {"x": r["x"], "y": r["y"]}}
            for p, r in matched_pairs[:50]
        ],
        "formal_language": {
            "alphabet": "Σ = {T, B}",
            "legend": {"T": "Terminaison de crête", "B": "Bifurcation"},
            "word": probe_word,
            "sequence": probe_sequence,
            "word_length": word_length,
            "ref_word": ref_word,
            "ref_sequence": ref_sequence,
        },
        "edit_distance": {
            "score": round(edit_score, 4),
            "probe_word": probe_word,
            "ref_word": ref_word,
            "above_threshold": edit_score >= 0.4,
        },
        "dfa": {
            "regex": REGEX_PATTERN,
            "visited_states": visited_states,
            "visited_edges": [{"from": f, "symbol": s, "to": t} for f, s, t in visited_edges],
            "final_state": final_state,
            "decision": language_decision,
            "accepted": dfa_accepted,
            "weighted_score": weighted_score,
            "diagram_base64": dfa_png_b64,
        },
        "final_decision": final_decision,
    }


@app.get("/health")
def health():
    return {"status": "ok"}
