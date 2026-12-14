from pathlib import Path

from services.youtube_api import (
    validate_api_key,
    fetch_comments
)

from services.preprocessing import preprocess_comments

from services.dataset import (
    filter_comments,
    get_dataset_statistics,
    export_csv,
    import_csv
)


print("=" * 60)
print("PENGUJIAN FILTERING DAN EXPORT DATASET")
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

# Menampilkan statistik
statistik = get_dataset_statistics(df)

print("\n" + "=" * 60)
print("STATISTIK DATASET")
print("=" * 60)

print("Total Komentar     :", statistik["total_comments"])
print("Komentar Terproses :", statistik["processed_comments"])
print("Komentar Kosong    :", statistik["empty_comments"])
print("Total Kata         :", statistik["total_words"])
print("Kata Unik          :", statistik["unique_words"])
print("Total Likes        :", statistik["total_likes"])

# Input filtering
keyword = input("\nMasukkan kata kunci: ").strip()

filtered = filter_comments(
    df,
    keyword=keyword,
    search_column="original",
    min_likes=0,
    sort_by="Likes Terbanyak"
)

print("\n" + "=" * 60)
print("HASIL FILTERING KOMENTAR")
print("=" * 60)

print("Jumlah Komentar Awal :", len(df))
print("Jumlah Hasil Filter  :", len(filtered))
print("Kata Kunci           :", keyword)

print("\n5 Hasil Pertama:")

if not filtered.empty:

    print(
        filtered[
            ["original", "final_text", "likes"]
        ].head(5).to_string(index=False)
    )

else:
    print("Tidak ada komentar yang sesuai.")

# Membuat folder export
output_dir = Path("exports")

output_dir.mkdir(
    parents=True,
    exist_ok=True
)

# Export seluruh komentar
csv_all = export_csv(df)

(output_dir / "all_comments.csv").write_bytes(
    csv_all.getvalue()
)

# Export hasil filtering
csv_filtered = export_csv(filtered)

(output_dir / "filtered_comments.csv").write_bytes(
    csv_filtered.getvalue()
)

# Pengujian import CSV
imported = import_csv(
    output_dir / "all_comments.csv"
)

print("\n" + "=" * 60)
print("HASIL PENGUJIAN CSV")
print("=" * 60)

print("Jumlah Data Export :", len(df))
print("Jumlah Data Import :", len(imported))

print("\nFile berhasil dibuat:")

print("exports/all_comments.csv")
print("exports/filtered_comments.csv")

print("\n[BERHASIL] Pengujian dataset selesai.")