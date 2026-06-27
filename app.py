import os
import json
import logging
from flask import Flask, request, jsonify, render_template, send_file, abort
from flask_login import LoginManager, login_required, current_user
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from flasgger import Swagger

from models import db, User, Analysis
from auth import auth_bp
from utils.pdf_extractor import extract_text, get_pdf_stats
from utils.summarizer import summarize_text
from utils.keyword_extractor import extract_keywords
from utils.report_generator import build_pdf_report

load_dotenv()
logging.basicConfig(filename="app.log", level=logging.INFO)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXT = {"pdf"}

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "fallback-dev-key")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "database.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db.init_app(app)
swagger = Swagger(app)

login_manager = LoginManager()
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@login_manager.unauthorized_handler
def unauthorized():
    return jsonify({"error": "Login required"}), 401


app.register_blueprint(auth_bp)

with app.app_context():
    db.create_all()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
@login_required
def upload_pdf():
    """
    Upload and analyze a PDF
    ---
    tags:
      - PDF Analysis
    consumes:
      - multipart/form-data
    parameters:
      - name: file
        in: formData
        type: file
        required: true
    responses:
      200:
        description: Analysis result
    """
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files allowed"}), 400

    try:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        text = extract_text(filepath)
        if not text.strip():
            return jsonify({"error": "Could not extract text from PDF"}), 400

        stats = get_pdf_stats(filepath, text)
        summary = summarize_text(text)
        keywords = extract_keywords(text)

        analysis = Analysis(
            user_id=current_user.id,
            filename=filename,
            full_text=text,
            summary=summary,
            keywords=json.dumps(keywords),
            word_count=stats.get("word_count", 0),
            char_count=stats.get("char_count", 0),
            page_count=stats.get("page_count", 0),
            sentence_count=stats.get("sentence_count", 0),
            file_size_kb=stats.get("file_size_kb", 0)
        )
        db.session.add(analysis)
        db.session.commit()

        return jsonify({
            "id": analysis.id,
            "filename": filename,
            "summary": summary,
            "keywords": keywords,
            "stats": stats
        })
    except Exception as e:
        db.session.rollback()
        logging.error(f"Upload error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/search", methods=["POST"])
@login_required
def search_pdf():
    data = request.get_json(silent=True) or {}
    analysis_id = data.get("id")
    query = data.get("query", "").strip()

    if not analysis_id or not query:
        return jsonify({"error": "id and query required"}), 400

    record = Analysis.query.filter_by(id=analysis_id, user_id=current_user.id).first()
    if not record:
        return jsonify({"error": "Analysis not found"}), 404

    text = record.full_text
    sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
    query_lower = query.lower()
    matches = [s for s in sentences if query_lower in s.lower()]

    return jsonify({"matches": matches[:50], "count": len(matches)})


@app.route("/history", methods=["GET"])
@login_required
def history():
    try:
        records = Analysis.query.filter_by(user_id=current_user.id).order_by(
            Analysis.created_at.desc()
        ).all()
        return jsonify([r.to_dict() for r in records])
    except Exception as e:
        logging.error(f"History error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/download/<int:analysis_id>", methods=["GET"])
@login_required
def download_summary(analysis_id):
    record = Analysis.query.filter_by(id=analysis_id, user_id=current_user.id).first()
    if not record:
        abort(404)

    try:
        out_path = build_pdf_report(
            record.id, record.filename, record.summary,
            record.keywords, record.to_dict()
        )
        return send_file(out_path, as_attachment=True,
                          download_name=f"summary_{record.id}.pdf")
    except Exception as e:
        logging.error(f"Report generation error: {e}")
        return jsonify({"error": str(e)}), 500


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def server_error(e):
    logging.error(f"Server error: {e}")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    from waitress import serve
    print("Running on http://127.0.0.1:5000")
    print("Swagger docs at http://127.0.0.1:5000/apidocs")
    serve(app, host="0.0.0.0", port=5000)