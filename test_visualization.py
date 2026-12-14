import base64

from pathlib import Path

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


print("=" * 60)
print("PENGUJIAN WORD CLOUD KOMENTAR YOUTUBE")
print("=" * 60)

# Input API Key
api_key = input("\nMasukkan YouTube API Key: ").strip()

validasi = validate_api_key(api_key)

if not validasi["success"]:
    print("[GAGAL]", validasi["message"])
    raise SystemExit

print("[BERHASIL]", validasi["message"])

# Input link dan jumlah komentar
video_url = input("\nMasukkan link YouTube: ").strip()

jumlah = int(
    input("Jumlah komentar: ")
)

# Mengambil komentar
print("\nSedang mengambil komentar...", flush=True)

hasil = fetch_comments(
    api_key,
    video_url,
    jumlah
)

print("Komentar berhasil diambil:", hasil["total_fetched"])

# Melakukan preprocessing
print("\nSedang melakukan preprocessing...", flush=True)

df = preprocess_comments(
    hasil["comments"]
)

if df.empty:
    print("Tidak ada komentar untuk diproses.")
    raise SystemExit

texts = df["final_text"].tolist()

# Menghitung frekuensi kata
frekuensi = get_word_frequency(texts)

if frekuensi.empty:
    print("Tidak ada kata yang tersisa setelah preprocessing.")
    raise SystemExit

print("\nJudul Video:")
print(hasil["video_info"]["title"])

print("\nJumlah Komentar:", len(df))

print("Jumlah Kata Unik:", len(frekuensi))

print("\n15 Kata Paling Sering Muncul:")

print(
    frekuensi.head(15).to_string(index=False)
)

# Membuat folder output
output_dir = Path("static/images")

output_dir.mkdir(
    parents=True,
    exist_ok=True
)

# Membuat Word Cloud
wordcloud = generate_wordcloud(texts)

if wordcloud:
    (output_dir / "wordcloud.png").write_bytes(
        base64.b64decode(wordcloud)
    )

# Membuat grafik frekuensi
chart = generate_frequency_chart(texts)

if chart:
    (output_dir / "frequency_chart.png").write_bytes(
        base64.b64decode(chart)
    )

print("\n[BERHASIL] Visualisasi selesai.")

print("\nFile hasil visualisasi:")

print("static/images/wordcloud.png")
print("static/images/frequency_chart.png")