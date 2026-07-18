import random
import string
from datetime import datetime
from io import BytesIO

import qrcode
import validators
from flask import Flask, Response, jsonify, redirect, render_template, request

from config import Config
from models import URL, db


app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)


with app.app_context():
    db.create_all()


def generate_short_code():
    """Generate a unique 6-character short code."""
    characters = string.ascii_letters + string.digits
    while True:
        code = "".join(random.choice(characters) for _ in range(6))
        if not URL.query.filter_by(short_code=code).first():
            return code


def generate_qr_code_image(short_url):
    """Create a PNG QR code image for a shortened URL."""
    image = qrcode.make(short_url)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer.getvalue()


def create_short_url(url):
    """Create or return an existing short URL for the given long URL."""
    if not url:
        raise ValueError("URL is required.")

    cleaned_url = url.strip()
    if not validators.url(cleaned_url):
        raise ValueError("Please enter a valid URL starting with http:// or https://.")

    existing = URL.query.filter_by(original_url=cleaned_url).first()
    if existing:
        return existing.short_code

    short_code = generate_short_code()
    new_url = URL(
        original_url=cleaned_url,
        short_code=short_code,
        created_at=datetime.utcnow(),
    )

    db.session.add(new_url)
    db.session.commit()
    return short_code


@app.route("/", methods=["GET", "POST"])
def index():
    """Render the home page and handle form submissions."""
    context = {"short_url": None, "error": None}

    if request.method == "POST":
        target_url = request.form.get("url", "").strip()
        try:
            short_code = create_short_url(target_url)
            context["short_url"] = f"{app.config['BASE_URL']}/{short_code}"
        except ValueError as error:
            context["error"] = str(error)
        except Exception:
            context["error"] = "Database error occurred while saving the URL."

    return render_template("index.html", **context)


@app.route("/shorten", methods=["POST"])
def shorten():
    """API endpoint to shorten a URL."""
    data = request.get_json(silent=True) or {}
    target_url = data.get("url", "").strip() if isinstance(data, dict) else ""

    if not target_url:
        return jsonify({"error": "Missing URL"}), 400

    try:
        short_code = create_short_url(target_url)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception:
        return jsonify({"error": "Database error occurred while saving the URL."}), 500

    return jsonify({"short_url": f"{app.config['BASE_URL']}/{short_code}"})


@app.route("/<short_code>")
def redirect_to_url(short_code):
    """Redirect to the original URL for a valid short code."""
    url_entry = URL.query.filter_by(short_code=short_code).first()
    if not url_entry:
        return "URL Not Found", 404

    url_entry.clicks += 1
    url_entry.last_accessed = datetime.utcnow()
    db.session.commit()

    return redirect(url_entry.original_url, code=302)


@app.route("/urls")
def list_urls():
    """Return all stored URLs in JSON format."""
    urls = URL.query.order_by(URL.created_at.desc()).all()
    result = [
        {
            "id": url_entry.id,
            "original_url": url_entry.original_url,
            "short_code": url_entry.short_code,
            "clicks": url_entry.clicks,
            "created_at": url_entry.created_at.isoformat() if url_entry.created_at else None,
            "last_accessed": url_entry.last_accessed.isoformat() if url_entry.last_accessed else None,
        }
        for url_entry in urls
    ]
    return jsonify(result)


@app.route("/qr/<short_code>")
def qr_code(short_code):
    """Return a QR code image for a shortened URL."""
    url_entry = URL.query.filter_by(short_code=short_code).first()
    if not url_entry:
        return "URL Not Found", 404

    short_url = f"{app.config['BASE_URL']}/{short_code}"
    image_bytes = generate_qr_code_image(short_url)
    return Response(image_bytes, mimetype="image/png")


@app.route("/delete/<short_code>", methods=["DELETE"])
def delete_url(short_code):
    """Delete a shortened URL entry."""
    url_entry = URL.query.filter_by(short_code=short_code).first()
    if not url_entry:
        return jsonify({"error": "URL Not Found"}), 404

    db.session.delete(url_entry)
    db.session.commit()
    return jsonify({"message": f"Deleted short URL {short_code}"})


if __name__ == "__main__":
    app.run(debug=True)
