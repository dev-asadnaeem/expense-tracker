from flask import Blueprint, jsonify, render_template

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Render the home page."""
    return render_template("index.html")


@main_bp.route("/health")
def health():
    """Simple health check endpoint."""
    return jsonify({"status": "ok"}), 200
