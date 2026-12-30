import os
from flask import Blueprint, abort, current_app, jsonify, render_template, send_from_directory

main_bp = Blueprint("main", __name__)

_SERVER_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_DIST_CANDIDATES = [
    os.path.join(_SERVER_DIR, "dist"),
    os.path.abspath(os.path.join(_SERVER_DIR, "..", "client", "dist")),
]


def _get_dist_dir():
    """Return the React build directory if index.html exists, else None."""
    if current_app.config.get("TESTING") and not current_app.config.get("SERVE_REACT_DIST"):
        return None
    for candidate in _DIST_CANDIDATES:
        if os.path.isfile(os.path.join(candidate, "index.html")):
            return candidate
    return None


@main_bp.route("/")
def index():
    """Serve the React production build if present, otherwise the Jinja2 homepage."""
    dist_dir = _get_dist_dir()
    if dist_dir:
        return send_from_directory(dist_dir, "index.html")
    return render_template("index.html")


@main_bp.route("/health")
def health():
    """Simple health check endpoint."""
    return jsonify({"status": "ok"}), 200


@main_bp.route("/assets/<path:filename>")
def react_assets(filename):
    """Serve Vite-compiled JS/CSS assets from dist/assets."""
    dist_dir = _get_dist_dir()
    if not dist_dir:
        abort(404)
    return send_from_directory(os.path.join(dist_dir, "assets"), filename)


@main_bp.route("/<path:path>")
def react_spa_fallback(path):
    """Serve React index.html for client-side routes, excluding /api/*."""
    if path.startswith("api/") or path == "api":
        abort(404)
    dist_dir = _get_dist_dir()
    if not dist_dir:
        abort(404)
    full_path = os.path.join(dist_dir, path)
    if os.path.isfile(full_path):
        return send_from_directory(dist_dir, path)
    return send_from_directory(dist_dir, "index.html")
