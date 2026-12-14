import os
import secrets
import time
import threading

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
    filter_comments,
    get_dataset_statistics,
    export_csv,
    import_csv
)


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

app = Flask(__name__)

IS_PRODUCTION = os.getenv("COMA_ENV") == "production"

SECRET_KEY = os.getenv("COMA_SECRET_KEY")

if IS_PRODUCTION and not SECRET_KEY:
    raise RuntimeError(
        "COMA_SECRET_KEY wajib tersedia pada production."
    )

app.config.update(
    SECRET_KEY=SECRET_KEY or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=IS_PRODUCTION,
    SESSION_COOKIE_SAMESITE="Strict",
    MAX_CONTENT_LENGTH=10 * 1024 * 1024
)

if IS_PRODUCTION:
    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_proto=1
    )

connections = {}

connection_lock = threading.RLock()
analysis_lock = threading.Lock()

SESSION_TIMEOUT = 1800
MAX_COMMENTS = 1000
MAX_SESSIONS = 2 if IS_PRODUCTION else 5
MAX_FEATURES = 50


# ==========================================
# SESSION MANAGEMENT
# ==========================================

def get_connection():

    session_id = session.get("session_id")

    if not session_id:
        return None

    with connection_lock:

        connection = connections.get(session_id)

        if not connection:
            session.clear()
            return None

        if (
            time.time() - connection["last_activity"]
            > SESSION_TIMEOUT
            and not connection.get("processing")
        ):

            connections.pop(session_id, None)
            session.clear()

            return None

        connection["last_activity"] = time.time()

        return connection


def cleanup_connections():

    current_time = time.time()

    with connection_lock:

        expired = [
            session_id
            for session_id, connection in connections.items()
            if (
                current_time - connection["last_activity"]
                > SESSION_TIMEOUT
                and not connection.get("processing")
            )
        ]

        for session_id in expired:
            connections.pop(session_id, None)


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

    if not request.path.startswith("/static/"):
        cleanup_connections()

    if request.method in {
        "POST",
        "PUT",
        "DELETE",
        "PATCH"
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

    if IS_PRODUCTION:

        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000"
        )

    if not request.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store"

    return response


# ==========================================
# APPLICATION PAGES
# ==========================================

@app.route("/")
def index():

    if get_connection():
        return redirect(url_for("dashboard"))

    return render_template("index.html")


@app.route("/dashboard")
def dashboard():

    connection = get_connection()

    if not connection:
        return redirect(url_for("index"))

    return render_template(
        "dashboard.html",
        platform=connection["platform"],
        max_comments=MAX_COMMENTS
    )


# ==========================================
# API CONNECTION
# ==========================================

@app.route("/api/connect", methods=["POST"])
def connect():

    cleanup_connections()

    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):
        return error_response("Format request tidak valid.")

    platform = data.get("platform", "youtube")

    api_key = data.get("api_key", "")

    if not isinstance(api_key, str):
        return error_response("Format API Key tidak valid.")

    api_key = api_key.strip()

    if platform != "youtube":
        return error_response("Platform belum tersedia.")

    if not api_key:
        return error_response("API Key tidak boleh kosong.")

    if len(api_key) > 256:
        return error_response("Format API Key tidak valid.")

    with connection_lock:

        old_session_id = session.get("session_id")

        old_connection = connections.get(old_session_id)

        if old_connection and old_connection.get("processing"):

            return error_response(
                "Analisis sedang berjalan.",
                409
            )

        if (
            len(connections) >= MAX_SESSIONS
            and old_session_id not in connections
        ):

            return error_response(
                "Kapasitas sesi COMA sedang penuh.",
                503
            )

    result = validate_api_key(api_key)

    if not result["success"]:
        return error_response(result["message"])

    with connection_lock:

        old_session_id = session.get("session_id")

        old_connection = connections.get(old_session_id)

        if old_connection and old_connection.get("processing"):

            return error_response(
                "Analisis sedang berjalan.",
                409
            )

        if (
            len(connections) >= MAX_SESSIONS
            and old_session_id not in connections
        ):

            return error_response(
                "Kapasitas sesi COMA sedang penuh.",
                503
            )

        if old_session_id:
            connections.pop(old_session_id, None)

        session.clear()

        session_id = secrets.token_urlsafe(32)

        connections[session_id] = {

            "platform": platform,

            "api_key": api_key,

            "connected_at": time.time(),

            "last_activity": time.time(),

            "processing": False,

            "dataset": None,

            "analysis": None
        }

        session["session_id"] = session_id

    return jsonify({
        "success": True,
        "message": "YouTube API berhasil terhubung.",
        "redirect": url_for("dashboard")
    })


@app.route("/api/status")
def connection_status():

    connection = get_connection()

    if not connection:

        return jsonify({
            "connected": False,
            "platform": None,
            "message": "API belum terhubung."
        })

    with connection_lock:

        return jsonify({
            "connected": True,
            "platform": connection["platform"],
            "has_dataset": connection["dataset"] is not None,
            "processing": connection["processing"],
            "max_comments": MAX_COMMENTS,
            "message": "YouTube API terhubung."
        })


@app.route("/api/disconnect", methods=["POST"])
def disconnect():

    session_id = session.get("session_id")

    with connection_lock:

        connection = connections.get(session_id)

        if connection and connection.get("processing"):

            return error_response(
                "Analisis sedang berjalan.",
                409
            )

        if session_id:
            connections.pop(session_id, None)

        session.clear()

    return jsonify({
        "success": True,
        "message": "Koneksi API berhasil diputus.",
        "redirect": url_for("index")
    })


# ==========================================
# ANALYSIS MANAGEMENT
# ==========================================

def start_processing(connection):

    if not analysis_lock.acquire(blocking=False):
        return False

    with connection_lock:

        connection["processing"] = True

        connection["last_activity"] = time.time()

    return True


def finish_processing(connection):

    with connection_lock:

        connection["processing"] = False

        connection["last_activity"] = time.time()

    analysis_lock.release()


def save_analysis(connection, df, analysis):

    with connection_lock:

        connection["dataset"] = df

        connection["analysis"] = analysis

        connection["last_activity"] = time.time()


def dataframe_records(df):

    return df.to_dict(orient="records")


def matrix_to_json(df):

    return {

        "columns": df.columns.tolist(),

        "rows": df.index.tolist(),

        "values": df.round(4).values.tolist(),

        "shape": list(df.shape)
    }


# ==========================================
# DATA PROCESSING
# ==========================================

def process_analysis(comments, video_info):

    if not comments:
        raise ValueError(
            "Tidak ada komentar untuk dianalisis."
        )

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
        len(word) >= 2
        for text in texts
        for word in text.split()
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

    analysis = {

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
        )
    }

    return df, analysis


# ==========================================
# YOUTUBE ANALYSIS
# ==========================================

@app.route("/api/analyze", methods=["POST"])
def analyze():

    connection = get_connection()

    if not connection:
        return unauthorized()

    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):
        return error_response("Format request tidak valid.")

    video_url = data.get("video_url", "")

    if not isinstance(video_url, str):
        return error_response("Format link tidak valid.")

    video_url = video_url.strip()

    if not video_url:
        return error_response("Link video tidak boleh kosong.")

    if len(video_url) > 2048:
        return error_response("Link video terlalu panjang.")

    try:

        raw_count = data.get("max_comments", 100)

        if isinstance(raw_count, bool):
            raise ValueError

        max_comments = int(str(raw_count))

    except (ValueError, TypeError):

        return error_response(
            "Jumlah komentar harus berupa angka bulat."
        )

    if not 1 <= max_comments <= MAX_COMMENTS:

        return error_response(
            f"Jumlah komentar harus antara 1 dan {MAX_COMMENTS}."
        )

    if not start_processing(connection):

        return error_response(
            "Analisis lain sedang berjalan. Coba kembali.",
            429
        )

    try:

        result = fetch_comments(

            connection["api_key"],

            video_url,

            max_comments
        )

        df, analysis = process_analysis(

            result["comments"],

            result["video_info"]
        )

        save_analysis(
            connection,
            df,
            analysis
        )

        return jsonify({

            "success": True,

            "message": "Analisis komentar berhasil.",

            "total_fetched": result["total_fetched"],

            "statistics": analysis["statistics"],

            "video_info": analysis["video_info"]
        })

    except ValueError as error:

        return error_response(str(error))

    except HttpError as error:

        if error.resp.status == 403:

            return error_response(
                "Akses komentar ditolak. Periksa kuota API "
                "atau pengaturan komentar video."
            )

        return error_response(
            f"Kesalahan YouTube API (HTTP {error.resp.status})."
        )

    except Exception:

        return error_response(
            "Terjadi kesalahan saat menganalisis komentar.",
            500
        )

    finally:

        finish_processing(connection)


# ==========================================
# ANALYSIS RESULTS
# ==========================================

@app.route("/api/results")
def results():

    connection = get_connection()

    if not connection:
        return unauthorized()

    with connection_lock:

        analysis = connection["analysis"]

    if analysis is None:

        return error_response(
            "Belum ada hasil analisis.",
            404
        )

    return jsonify({
        "success": True,
        "analysis": analysis
    })


# ==========================================
# FILTER VALIDATION
# ==========================================

def get_filter_parameters():

    keyword = request.args.get("keyword", "")[:500]

    search_column = request.args.get(
        "search_column",
        "original"
    )

    sort_by = request.args.get(
        "sort_by",
        "Terbaru"
    )

    allowed_columns = {

        "original",

        "final_text"
    }

    allowed_sort = {

        "Terbaru",

        "Terlama",

        "Likes Terbanyak",

        "Likes Tersedikit"
    }

    if search_column not in allowed_columns:
        raise ValueError("Kolom pencarian tidak valid.")

    if sort_by not in allowed_sort:
        raise ValueError("Pengurutan data tidak valid.")

    min_likes = max(
        0,
        int(request.args.get("min_likes", 0))
    )

    return {

        "keyword": keyword,

        "search_column": search_column,

        "min_likes": min_likes,

        "sort_by": sort_by
    }


# ==========================================
# COMMENTS AND DATASET
# ==========================================

@app.route("/api/comments")
def comments():

    connection = get_connection()

    if not connection:
        return unauthorized()

    with connection_lock:

        df = connection["dataset"]

    if df is None:

        return error_response(
            "Belum ada dataset.",
            404
        )

    try:

        filters = get_filter_parameters()

        page = max(
            1,
            int(request.args.get("page", 1))
        )

        per_page = min(
            100,
            max(
                1,
                int(request.args.get("per_page", 20))
            )
        )

    except (ValueError, TypeError):

        return error_response(
            "Parameter filtering tidak valid."
        )

    filtered = filter_comments(
        df,
        **filters
    )

    total = len(filtered)

    total_pages = max(

        1,

        (total + per_page - 1) // per_page
    )

    page = min(page, total_pages)

    start = (page - 1) * per_page

    end = start + per_page

    paginated = filtered.iloc[start:end]

    return jsonify({

        "success": True,

        "comments": dataframe_records(paginated),

        "total": total,

        "page": page,

        "per_page": per_page,

        "total_pages": total_pages
    })


# ==========================================
# IMPORT CSV
# ==========================================

@app.route("/api/import", methods=["POST"])
def upload_csv():

    connection = get_connection()

    if not connection:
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

    if not start_processing(connection):

        return error_response(
            "Analisis lain sedang berjalan.",
            429
        )

    try:

        imported_comments = import_csv(file)

        if not imported_comments:

            return error_response(
                "CSV tidak memiliki data komentar."
            )

        if len(imported_comments) > MAX_COMMENTS:

            return error_response(
                f"CSV maksimal berisi {MAX_COMMENTS} komentar."
            )

        video_info = {

            "title": "Dataset CSV",

            "channel": "Imported Dataset",

            "views": 0,

            "total_comments": len(imported_comments)
        }

        df, analysis = process_analysis(

            imported_comments,

            video_info
        )

        save_analysis(
            connection,
            df,
            analysis
        )

        return jsonify({

            "success": True,

            "message": "Dataset CSV berhasil diimpor.",

            "statistics": analysis["statistics"]
        })

    except ValueError as error:

        return error_response(str(error))

    except Exception:

        return error_response(
            "Gagal membaca atau memproses file CSV."
        )

    finally:

        finish_processing(connection)


# ==========================================
# EXPORT CSV
# ==========================================

@app.route("/api/export")
def download_csv():

    connection = get_connection()

    if not connection:
        return unauthorized()

    with connection_lock:

        df = connection["dataset"]

    if df is None:

        return error_response(
            "Belum ada dataset untuk diunduh.",
            404
        )

    try:

        filters = get_filter_parameters()

    except (ValueError, TypeError):

        return error_response(
            "Parameter filtering tidak valid."
        )

    filtered = filter_comments(
        df,
        **filters
    )

    buffer = export_csv(filtered)

    filename = (

        "COMA_filtered_comments.csv"

        if filters["keyword"] or filters["min_likes"]

        else "COMA_comments.csv"
    )

    return send_file(

        buffer,

        mimetype="text/csv",

        as_attachment=True,

        download_name=filename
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

        "version": "1.0.0",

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
        "Ukuran file melebihi batas request 10 MB.",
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