import pandas as pd
from io import BytesIO


# Memfilter komentar
def filter_comments(
    df,
    keyword="",
    search_column="original",
    min_likes=0,
    sort_by="Terbaru"
):

    result = df.copy()

    # Filter berdasarkan kata kunci
    if keyword.strip():

        if search_column not in result.columns:
            search_column = "original"

        if search_column in result.columns:
            result = result[
                result[search_column]
                .astype(str)
                .str.contains(
                    keyword.strip(),
                    case=False,
                    regex=False,
                    na=False
                )
            ]

    # Filter berdasarkan jumlah likes
    if "likes" in result.columns:

        result = result[
            result["likes"] >= min_likes
        ]

    # Mengurutkan komentar
    if sort_by == "Likes Terbanyak" and "likes" in result.columns:

        result = result.sort_values(
            "likes",
            ascending=False
        )

    elif sort_by == "Likes Tersedikit" and "likes" in result.columns:

        result = result.sort_values(
            "likes",
            ascending=True
        )

    elif sort_by == "Terbaru" and "published_at" in result.columns:

        result = result.sort_values(
            "published_at",
            ascending=False
        )

    elif sort_by == "Terlama" and "published_at" in result.columns:

        result = result.sort_values(
            "published_at",
            ascending=True
        )

    return result.reset_index(drop=True)


# Menghitung statistik dataset
def get_dataset_statistics(df):

    if df.empty:
        return {
            "total_comments": 0,
            "processed_comments": 0,
            "empty_comments": 0,
            "total_words": 0,
            "unique_words": 0,
            "total_likes": 0
        }

    texts = df["final_text"].fillna("").astype(str)

    words = " ".join(texts).split()

    return {
        "total_comments": len(df),
        "processed_comments": int(
            texts.str.strip().ne("").sum()
        ),
        "empty_comments": int(
            texts.str.strip().eq("").sum()
        ),
        "total_words": len(words),
        "unique_words": len(set(words)),
        "total_likes": int(df["likes"].sum())
    }


# Export dataset ke CSV
def export_csv(df):

    data = df.copy()

    # Mencegah teks komentar dibaca sebagai formula spreadsheet
    for column in data.columns:
        data[column] = data[column].map(
            lambda value: "'" + value
            if isinstance(value, str)
            and value.lstrip().startswith(
                ("=", "+", "-", "@")
            )
            else value
        )

    buffer = BytesIO()

    data.to_csv(
        buffer,
        index=False,
        encoding="utf-8-sig"
    )

    buffer.seek(0)

    return buffer


# Import dataset dari CSV
def import_csv(file):

    # Membaca CSV tanpa mengubah teks menjadi NaN
    df = pd.read_csv(
        file,
        keep_default_na=False,
        dtype=str,
        encoding="utf-8-sig",
        skip_blank_lines=False
    )

    # Menyeragamkan nama kolom
    df.columns = (
        df.columns.str.strip().str.lower()
    )

    # Mengecek kolom komentar
    if "comment" in df.columns:
        comment_column = "comment"

    elif "original" in df.columns:
        comment_column = "original"

    else:
        raise ValueError(
            "CSV harus memiliki kolom comment atau original."
        )

    comments = []

    for _, row in df.iterrows():

        # Mengambil komentar asli
        comment = str(row[comment_column])

        # Mengubah likes menjadi angka
        likes = pd.to_numeric(
            row.get("likes", 0),
            errors="coerce"
        )

        comments.append({
            "comment": comment,
            "likes": int(likes) if pd.notna(likes) else 0,
            "published_at": str(
                row.get("published_at", "")
            )
        })

    return comments