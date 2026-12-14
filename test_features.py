from services.youtube_api import (
    validate_api_key,
    fetch_comments
)

from services.preprocessing import preprocess_comments

from services.feature_extraction import (
    generate_bow,
    generate_tfidf,
    get_top_tfidf
)


print("=" * 60)
print("PENGUJIAN EKSTRAKSI FITUR KOMENTAR YOUTUBE")
print("=" * 60)

# Input API Key
api_key = input("\nMasukkan YouTube API Key: ").strip()

validasi = validate_api_key(api_key)

if not validasi["success"]:
    print("[GAGAL]", validasi["message"])
    raise SystemExit

print("[BERHASIL]", validasi["message"])

# Input link YouTube
video_url = input("\nMasukkan link YouTube: ").strip()

jumlah = int(input("Jumlah komentar: "))

# Mengambil komentar
print("\nSedang mengambil komentar...", flush=True)

hasil = fetch_comments(
    api_key,
    video_url,
    jumlah
)

# Preprocessing
print("Sedang melakukan preprocessing...", flush=True)

df = preprocess_comments(hasil["comments"])

if df.empty:
    print("Tidak ada komentar untuk diproses.")
    raise SystemExit

texts = df["final_text"].tolist()

# Bag of Words
print("Sedang menghitung Bag of Words...", flush=True)

bow = generate_bow(texts)

# TF-IDF
print("Sedang menghitung TF-IDF...", flush=True)

tfidf = generate_tfidf(texts)

top_tfidf = get_top_tfidf(tfidf)

# Informasi dataset
print("\nJudul Video:")
print(hasil["video_info"]["title"])

print("\nJumlah Komentar:", len(df))

# Hasil Bag of Words
print("\n" + "=" * 60)
print("BAG OF WORDS")
print("=" * 60)

print("Dimensi Matriks:", bow.shape)

print("\n5 Komentar dan 10 Fitur Pertama:")
print(bow.iloc[:5, :10].to_string())

# Hasil TF-IDF
print("\n" + "=" * 60)
print("TF-IDF")
print("=" * 60)

print("Dimensi Matriks:", tfidf.shape)

print("\n5 Komentar dan 10 Fitur Pertama:")
print(tfidf.iloc[:5, :10].round(4).to_string())

# Kata dengan bobot TF-IDF tertinggi
print("\n" + "=" * 60)
print("15 KATA DENGAN TOTAL BOBOT TF-IDF TERTINGGI")
print("=" * 60)

print(top_tfidf.round(4).to_string(index=False))

print("\n[BERHASIL] Ekstraksi fitur selesai.")