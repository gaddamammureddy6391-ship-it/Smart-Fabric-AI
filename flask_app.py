import os
import json
import uuid
from pathlib import Path

from flask import (
    Flask, render_template, request, session,
    jsonify, redirect, url_for, send_from_directory
)
from dotenv import load_dotenv

load_dotenv()

from config.config import MAX_UPLOAD_MB, validate_config, GENERATED_DIR
from utils.validation import (
    validate_fabric_inputs,
    validate_image_file,
    validate_design_inputs,
    uploaded_file_size_mb,
)
from utils.images_processing import prepare_image
from services.fabric_service import analyze_fabric
from ai.design_generator import generate_design_spec
from services.image_services import generate_design_image
from services.recommendation_service import get_recommendations
from database.db import save_design, get_design_history


# ---------------------------------------------------------
# App Setup
# ---------------------------------------------------------

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "smartfabric-secret-key-2024")

UPLOAD_FOLDER = Path("static/uploads")
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

class _UploadAdapter:
    """Adapt a saved file path into the shape that validate_image_file expects."""
    def __init__(self, filename: str, size_bytes: int):
        self.name = filename
        self.size = size_bytes


def _save_upload(file_storage) -> Path:
    """Save a Flask FileStorage object and return its path."""
    ext = Path(file_storage.filename).suffix.lower()
    fname = f"upload_{uuid.uuid4().hex[:10]}{ext}"
    path = UPLOAD_FOLDER / fname
    file_storage.save(path)
    return path


def _image_url(abs_path: str) -> str:
    """Convert an absolute generated-image path to a browser-accessible URL."""
    filename = Path(abs_path).name
    return url_for("serve_generated", filename=filename)


# ---------------------------------------------------------
# Pages
# ---------------------------------------------------------

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/fabric-analysis")
def fabric_analysis():
    return render_template(
        "fabric_analysis.html",
        result=session.get("fabric_analysis"),
        inputs=session.get("fabric_inputs", {}),
        MAX_UPLOAD_MB=MAX_UPLOAD_MB,
    )


@app.route("/design-generator")
def design_generator():
    analysis = session.get("fabric_analysis")
    image_path = session.get("generated_image_path")
    return render_template(
        "design_generator.html",
        analysis=analysis,
        design_spec=session.get("design_spec"),
        image_url=_image_url(image_path) if image_path else None,
        image_desc=session.get("generated_image_description"),
    )


@app.route("/recommendations")
def recommendations():
    return render_template(
        "recommendations.html",
        analysis=session.get("fabric_analysis"),
        result=session.get("recommendations"),
    )


@app.route("/history")
def history():
    rows = get_design_history()
    designs = []
    for row in rows:
        design_id, created_at, fabric_summary, design_spec_raw, image_path = row

        # Pretty-print JSON summaries
        try:
            fabric_obj = json.loads(fabric_summary)
            fabric_text = fabric_obj.get("overview", fabric_summary)
        except Exception:
            fabric_text = fabric_summary

        try:
            spec_obj = json.loads(design_spec_raw)
            spec_text = spec_obj.get("design_summary", design_spec_raw)
        except Exception:
            spec_text = design_spec_raw

        image_url = None
        if image_path and Path(image_path).exists():
            image_url = _image_url(image_path)

        designs.append({
            "id": design_id,
            "created_at": created_at,
            "fabric_text": fabric_text,
            "spec_text": spec_text,
            "image_url": image_url,
        })

    return render_template("history.html", designs=designs)


# ---------------------------------------------------------
# API: Fabric Analysis
# ---------------------------------------------------------

@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    if not validate_config():
        return jsonify({"error": "GEMINI_API_KEY is missing. Add it to your .env file."}), 400

    file = request.files.get("fabric_image")
    if not file or not file.filename:
        return jsonify({"error": "Please upload a fabric image."}), 400

    temp_path = _save_upload(file)

    adapter = _UploadAdapter(file.filename, temp_path.stat().st_size)
    errors = validate_image_file(adapter, MAX_UPLOAD_MB)
    if errors:
        temp_path.unlink(missing_ok=True)
        return jsonify({"error": errors[0]}), 400

    try:
        length = float(request.form.get("length", 2.0))
        width = float(request.form.get("width", 1.1))
    except (TypeError, ValueError):
        temp_path.unlink(missing_ok=True)
        return jsonify({"error": "Invalid fabric dimensions."}), 400

    occasion = request.form.get("occasion", "")
    garment_type = request.form.get("garment_type", "")
    preferences = request.form.get("preferences", "")

    dim_errors = validate_fabric_inputs(length, width, occasion, garment_type)
    if dim_errors:
        temp_path.unlink(missing_ok=True)
        return jsonify({"error": dim_errors[0]}), 400

    try:
        with open(temp_path, "rb") as f:
            image = prepare_image(f)

        result = analyze_fabric(
            image=image,
            length_m=length,
            width_m=width,
            occasion=occasion,
            garment_type=garment_type,
            preferences=preferences,
        )

        session["fabric_analysis"] = result
        session["fabric_image_path"] = str(temp_path)
        session["fabric_inputs"] = {
            "length_m": length,
            "width_m": width,
            "occasion": occasion,
            "garment_type": garment_type,
            "preferences": preferences,
        }
        # Clear stale downstream results
        session.pop("design_spec", None)
        session.pop("generated_image_path", None)
        session.pop("recommendations", None)

        return jsonify({"success": True, "result": result})

    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


# ---------------------------------------------------------
# API: Design Generator
# ---------------------------------------------------------

@app.route("/api/generate-design", methods=["POST"])
def api_generate_design():
    if not validate_config():
        return jsonify({"error": "GEMINI_API_KEY is missing."}), 400

    analysis = session.get("fabric_analysis")
    if not analysis:
        return jsonify({"error": "Please complete Fabric Analysis first."}), 400

    inputs = session.get("fabric_inputs", {})
    fabric_image_path = session.get("fabric_image_path")

    silhouette = request.form.get("silhouette", "")
    neckline = request.form.get("neckline", "")
    sleeves = request.form.get("sleeves", "")
    style = request.form.get("style", "")
    extra = request.form.get("extra", "")

    errors = validate_design_inputs(silhouette, neckline, sleeves, style)
    if errors:
        return jsonify({"error": errors[0]}), 400

    try:
        fabric_image = None
        if fabric_image_path and Path(fabric_image_path).exists():
            with open(fabric_image_path, "rb") as f:
                fabric_image = prepare_image(f)

        design_spec = generate_design_spec(
            analysis=analysis,
            inputs=inputs,
            silhouette=silhouette,
            neckline=neckline,
            sleeve=sleeves,
            style=style,
            extra=extra,
        )

        image_path, description = generate_design_image(
            design_spec, analysis, fabric_image
        )

        save_design(
            fabric_summary=json.dumps(analysis, ensure_ascii=False),
            design_spec=json.dumps(design_spec, ensure_ascii=False),
            image_path=image_path,
            garment_type=inputs.get("garment_type"),
            occasion=inputs.get("occasion"),
            fabric_length=inputs.get("length_m"),
            fabric_width=inputs.get("width_m"),
        )

        session["design_spec"] = design_spec
        session["generated_image_path"] = image_path
        session["generated_image_description"] = description

        return jsonify({
            "success": True,
            "design_spec": design_spec,
            "image_url": _image_url(image_path),
            "description": description,
        })

    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


# ---------------------------------------------------------
# API: Recommendations
# ---------------------------------------------------------

@app.route("/api/recommendations", methods=["POST"])
def api_recommendations():
    if not validate_config():
        return jsonify({"error": "GEMINI_API_KEY is missing."}), 400

    analysis = session.get("fabric_analysis")
    if not analysis:
        return jsonify({"error": "Please complete Fabric Analysis first."}), 400

    inputs = session.get("fabric_inputs", {})

    try:
        result = get_recommendations(analysis, inputs)
        session["recommendations"] = result
        return jsonify({"success": True, "result": result})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


# ---------------------------------------------------------
# Static: Generated images
# ---------------------------------------------------------

@app.route("/generated/<path:filename>")
def serve_generated(filename):
    return send_from_directory(GENERATED_DIR, filename)


# ---------------------------------------------------------
# Entry point
# ---------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
