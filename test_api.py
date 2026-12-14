import pandas as pd

from googleapiclient.errors import HttpError

from services.youtube_api import (
    validate_api_key,
    fetch_comments
)


print("=" * 60)
print("PENGUJIAN PENGAMBILAN KOMENTAR YOUTUBE")
print("=" * 60)

# Input API Key
api_key = input("\nMasukkan YouTube API Key: ").strip()

hasil = validate_api_key(api_key)

if not hasil["success"]:
    print("[GAGAL]", hasil["message"])
    raise SystemExit

print("[BERHASIL]", hasil["message"])

# Input link dan jumlah komentar
video_url = input("\nMasukkan link video YouTube: ").strip()

try:
    max_comments = int(
        input("Jumlah komentar yang ingin diambil: ")
    )

    print("\nSedang mengambil komentar...", flush=True)

    hasil = fetch_comments(
        api_key,
        video_url,
        max_comments
    )

    video = hasil["video_info"]
    df = pd.DataFrame(hasil["comments"])

    print("\n" + "=" * 60)
    print("INFORMASI VIDEO")
    print("=" * 60)

    print("Judul Video     :", video["title"])
    print("Nama Channel    :", video["channel"])
    print("Jumlah Views    :", video["views"])
    print("Total Komentar  :", video["total_comments"])
    print("Komentar Diambil:", hasil["total_fetched"])

    print("\n" + "=" * 60)
    print("5 KOMENTAR PERTAMA")
    print("=" * 60)

    if not df.empty:
        print(df.head(5).to_string(index=False))
    else:
        print("Tidak ada komentar yang ditemukan.")

    print("\n[BERHASIL] Proses pengambilan komentar selesai.")

except HttpError as error:
    if error.resp.status == 403:
        print(
            "[GAGAL] Komentar mungkin dinonaktifkan "
            "atau akses API ditolak."
        )
    else:
        print(
            f"[GAGAL] Kesalahan API HTTP "
            f"{error.resp.status}."
        )

except ValueError as error:
    print("[GAGAL]", error)

except Exception:
    print("[GAGAL] Terjadi kesalahan koneksi atau program.")