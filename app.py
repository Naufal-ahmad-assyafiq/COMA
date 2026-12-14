import os
import nltk

nltk.data.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "nltk_data"
    )
)
import secrets
import io
import re

import pandas as pd

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    session,
    redirect,
    url_for,
    send_file
)

from werkzeug.middleware.proxy_fix import ProxyFix
from googleapiclient.errors import HttpError

from services.session_store import (
    encrypt_api_key,
    decrypt_api_key
)

from services.youtube_api import (
    validate_api_key,
    fetch_comments
)

from services.preprocessing import preprocess_comments

from services.visualization import (
    get_word_frequency,
    generate_wordcloud,
    generate_frequency_chart
)

from services.feature_extraction import (
    generate_bow,
    generate_tfidf,
    get_top_tfidf
)

from services.dataset import (
    get_dataset_statistics,
    export_csv,
    import_csv
)


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

app = Flask(__name__)

IS_PRODUCTION = (
    os.getenv("COMA_ENV") == "production"
    or os.getenv("VERCEL") == "1"
)

SECRET_KEY = os.getenv("COMA_SECRET_KEY")

if IS_PRODUCTION and not SECRET_KEY:
    raise RuntimeError(
        "COMA_SECRET_KEY belum dikonfigurasi."
    )

app.config.update(
    SECRET_KEY=SECRET_KEY or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=IS_PRODUCTION,
    SESSION_COOKIE_SAMESITE="Strict",
    MAX_CONTENT_LENGTH=4 * 1024 * 1024
)

if IS_PRODUCTION:

    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_proto=1
    )

MAX_COMMENTS = 1000
MAX_FEATURES = 50
MAX_TEXT_LENGTH = 3000
MAX_RESPONSE_BYTES = 4 * 1024 * 1024


# ==========================================
# SESSION MANAGEMENT
# ==========================================

def get_api_key():

    encrypted_key = session.get("encrypted_api_key")

    api_key = decrypt_api_key(encrypted_key)

    if not api_key:

        session.clear()

        return None

    return api_key


def error_response(message, status=400):

    return jsonify({
        "success": False,
        "message": message
    }), status


def unauthorized():

    return error_response(
        "Sesi tidak aktif. Hubungkan API kembali.",
        401
    )


# ==========================================
# REQUEST SECURITY
# ==========================================

@app.before_request
def protect_requests():

    if request.method in {
        "POST", "PUT", "PATCH", "DELETE"
    }:

        origin = request.headers.get("Origin")

        if origin and origin != request.host_url.rstrip("/"):

            return error_response(
                "Request tidak diizinkan.",
                403
            )

        if request.headers.get("Sec-Fetch-Site") == "cross-site":

            return error_response(
                "Request lintas situs tidak diizinkan.",
                403
            )


@app.after_request
def security_headers(response):

    response.headers["X-Content-Type-Options"] = "nosniff"

    response.headers["X-Frame-Options"] = "DENY"

    response.headers["Referrer-Policy"] = "no-referrer"

    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    if not request.path.startswith("/static/"):

        response.headers["Cache-Control"] = "no-store"

    return response


# ==========================================
# APPLICATION PAGES
# ==========================================

@app.route("/")
def index():

    if get_api_key():

        return redirect(
            url_for("dashboard")
        )

    return render_template("index.html")


@app.route("/dashboard")
def dashboard():

    if not get_api_key():

        return redirect(
            url_for("index")
        )

    return render_template(
        "dashboard.html",
        platform="youtube",
        max_comments=MAX_COMMENTS
    )


# ==========================================
# API CONNECTION
# ==========================================

@app.route("/api/connect", methods=["POST"])
def connect():

    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):

        return error_response(
            "Format request tidak valid."
        )

    platform = data.get("platform", "youtube")

    api_key = data.get("api_key", "")

    if platform != "youtube":

        return error_response(
            "Platform belum tersedia."
        )

    if not isinstance(api_key, str):

        return error_response(
            "Format API Key tidak valid."
        )

    api_key = api_key.strip()

    if not api_key or len(api_key) > 256:

        return error_response(
            "API Key tidak valid."
        )

    result = validate_api_key(api_key)

    if not result["success"]:

        return error_response(
            result["message"]
        )

    session.clear()

    session["encrypted_api_key"] = encrypt_api_key(
        api_key
    )

    session["platform"] = "youtube"

    return jsonify({

        "success": True,

        "message": "YouTube API berhasil terhubung.",

        "redirect": url_for("dashboard")
    })


@app.route("/api/status")
def connection_status():

    connected = bool(get_api_key())

    return jsonify({

        "connected": connected,

        "platform": "youtube" if connected else None,

        "has_dataset": False,

        "max_comments": MAX_COMMENTS,

        "message": (
            "YouTube API terhubung."
            if connected
            else "API belum terhubung."
        )
    })


@app.route("/api/disconnect", methods=["POST"])
def disconnect():

    session.clear()

    return jsonify({

        "success": True,

        "message": "Koneksi API berhasil diputus.",

        "redirect": url_for("index")
    })


# ==========================================
# DATA CONVERSION
# ==========================================

def dataframe_records(df):

    return df.to_dict(orient="records")


def matrix_to_json(df):

    return {

        "columns": df.columns.tolist(),

        "rows": df.index.tolist(),

        "values": df.round(4).values.tolist(),

        "shape": list(df.shape)
    }


def prepare_comments(comments):

    if not comments:

        raise ValueError(
            "Tidak ada komentar untuk dianalisis."
        )

    if len(comments) > MAX_COMMENTS:

        raise ValueError(
            f"Dataset maksimal {MAX_COMMENTS} komentar."
        )

    prepared = []

    for comment in comments:

        prepared.append({

            "comment": str(
                comment.get("comment", "")
            )[:MAX_TEXT_LENGTH],

            "likes": comment.get("likes", 0),

            "published_at": str(
                comment.get("published_at", "")
            )
        })

    return prepared


# ==========================================
# NLP ANALYSIS
# ==========================================

def process_analysis(comments, video_info):

    comments = prepare_comments(comments)

    df = preprocess_comments(comments)

    texts = df["final_text"].fillna("").astype(str).tolist()

    statistics = get_dataset_statistics(df)

    frequency = get_word_frequency(texts)

    wordcloud = generate_wordcloud(texts)

    frequency_chart = generate_frequency_chart(
        texts,
        top_n=15
    )

    valid_features = any(
        re.search(r"(?u)\b\w\w+\b", text)
        for text in texts
    )

    if valid_features:

        bow = generate_bow(
            texts,
            max_features=MAX_FEATURES
        )

        tfidf = generate_tfidf(
            texts,
            max_features=MAX_FEATURES
        )

    else:

        bow = pd.DataFrame(
            index=[
                f"Komentar {i + 1}"
                for i in range(len(texts))
            ]
        )

        tfidf = bow.copy()

    if tfidf.shape[1] > 0:

        top_tfidf = get_top_tfidf(
            tfidf,
            top_n=15
        )

    else:

        top_tfidf = pd.DataFrame(
            columns=["word", "score"]
        )

    return {

        "video_info": video_info,

        "statistics": statistics,

        "word_frequency": dataframe_records(
            frequency
        ),

        "wordcloud": wordcloud,

        "frequency_chart": frequency_chart,

        "bow": matrix_to_json(bow),

        "tfidf": matrix_to_json(tfidf),

        "top_tfidf": dataframe_records(
            top_tfidf.round(4)
        ),

        "comments": dataframe_records(df)
    }


def analysis_response(analysis, message):

    response = jsonify({

        "success": True,

        "message": message,

        "analysis": analysis
    })

    if len(response.get_data()) > MAX_RESPONSE_BYTES:

        return error_response(

            "Hasil analisis terlalu besar untuk hosting. "
            "Kurangi jumlah komentar dan coba kembali.",

            413
        )

    return response


# ==========================================
# YOUTUBE ANALYSIS
# ==========================================

@app.route("/api/analyze", methods=["POST"])
def analyze():

    api_key = get_api_key()

    if not api_key:

        return unauthorized()

    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):

        return error_response(
            "Format request tidak valid."
        )

    video_url = data.get("video_url", "")

    if not isinstance(video_url, str):

        return error_response(
            "Format link tidak valid."
        )

    video_url = video_url.strip()

    if not video_url or len(video_url) > 2048:

        return error_response(
            "Link video tidak valid."
        )

    try:

        max_comments = int(
            str(data.get("max_comments", 100))
        )

    except (ValueError, TypeError):

        return error_response(
            "Jumlah komentar harus berupa angka bulat."
        )

    if not 1 <= max_comments <= MAX_COMMENTS:

        return error_response(
            f"Jumlah komentar harus antara 1 dan {MAX_COMMENTS}."
        )

    try:

        result = fetch_comments(

            api_key,

            video_url,

            max_comments
        )

        analysis = process_analysis(

            result["comments"],

            result["video_info"]
        )

        return analysis_response(

            analysis,

            "Analisis komentar berhasil."
        )

    except ValueError as error:

        return error_response(str(error))

    except HttpError as error:

        return error_response(
            f"YouTube API gagal (HTTP {error.resp.status}). "
            "Periksa API Key, kuota, dan akses komentar."
        )

    except Exception:

        return error_response(
            "Terjadi kesalahan saat menganalisis komentar.",
            500
        )


# ==========================================
# IMPORT CSV
# ==========================================

@app.route("/api/import", methods=["POST"])
def upload_csv():

    if not get_api_key():

        return unauthorized()

    file = request.files.get("file")

    if not file or not file.filename:

        return error_response(
            "Pilih file CSV terlebih dahulu."
        )

    if not file.filename.lower().endswith(".csv"):

        return error_response(
            "File harus menggunakan format CSV."
        )

    try:

        comments = import_csv(file)

        video_info = {

            "title": "Dataset CSV",

            "channel": "Imported Dataset",

            "views": 0,

            "total_comments": len(comments)
        }

        analysis = process_analysis(

            comments,

            video_info
        )

        return analysis_response(

            analysis,

            "Dataset CSV berhasil diimpor."
        )

    except ValueError as error:

        return error_response(str(error))

    except Exception:

        return error_response(
            "Gagal membaca atau memproses file CSV."
        )


# ==========================================
# EXPORT CSV
# ==========================================

@app.route("/api/export", methods=["POST"])
def download_csv():

    if not get_api_key():

        return unauthorized()

    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):

        return error_response(
            "Format dataset tidak valid."
        )

    rows = data.get("comments", [])

    if not isinstance(rows, list):

        return error_response(
            "Format dataset tidak valid."
        )

    if len(rows) > MAX_COMMENTS:

        return error_response(
            "Dataset melebihi batas komentar."
        )

    if not rows:

        return error_response(
            "Tidak ada komentar untuk diunduh."
        )

    if not all(isinstance(row, dict) for row in rows):

        return error_response(
            "Format komentar tidak valid."
        )

    allowed_columns = [

        "original",

        "case_folding",

        "noise_removal",

        "tokenization",

        "normalization",

        "stopword_removal",

        "stemming",

        "final_text",

        "likes",

        "published_at"
    ]

    try:

        df = pd.DataFrame(rows)

        df = df.reindex(columns=allowed_columns)

        buffer = export_csv(df)

        filename = (
            "COMA_filtered_comments.csv"
            if data.get("filtered")
            else "COMA_comments.csv"
        )

        return send_file(

            buffer,

            mimetype="text/csv",

            as_attachment=True,

            download_name=filename
        )

    except Exception:

        return error_response(
            "Gagal mengekspor dataset."
        )


# ==========================================
# HEALTH CHECK
# ==========================================

@app.route("/api/health")
def health():

    return jsonify({

        "status": "success",

        "application": "COMA",

        "full_name": "Comment Media Analyzer",

        "version": "1.1.0",

        "architecture": "stateless",

        "environment": (
            "production"
            if IS_PRODUCTION
            else "development"
        ),

        "message": "Backend COMA berjalan dengan baik."
    })


# ==========================================
# ERROR HANDLING
# ==========================================

@app.errorhandler(404)
def not_found(error):

    return error_response(
        "Halaman tidak ditemukan.",
        404
    )


@app.errorhandler(413)
def file_too_large(error):

    return error_response(
        "Ukuran request melebihi batas 4 MB.",
        413
    )


@app.errorhandler(500)
def internal_error(error):

    return error_response(
        "Terjadi kesalahan pada server.",
        500
    )


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=False
    )