import re
from functools import lru_cache

import pandas as pd
from nltk.tokenize import word_tokenize
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import (
    StopWordRemoverFactory
)


# Inisialisasi Sastrawi
stemmer = StemmerFactory().create_stemmer()

stopwords = set(
    StopWordRemoverFactory().get_stop_words()
)


# Menambahkan stopword khusus komentar media sosial
stopwords.update({
    "nya", "si", "sih", "dong",
    "deh", "nih", "lho", "loh",
    "kok", "apa", "aja", "ya",
    "lah"
})


# Mempertahankan kata negasi
stopwords.difference_update({
    "tidak", "bukan", "belum",
    "jangan", "kurang", "tanpa"
})


# Kamus bahasa gaul
kamus_slang = {
    "barangny": "barangnya",
    "bgt": "banget",
    "jg": "juga",
    "cepet": "cepat",
    "gak": "tidak",
    "ga": "tidak",
    "gk": "tidak",
    "nggak": "tidak",
    "enggak": "tidak",
    "ngga": "tidak",
    "ngak": "tidak",
    "tdk": "tidak",
    "tak": "tidak",
    "nyesel": "menyesal",
    "yg": "yang",
    "dgn": "dengan",
    "udah": "sudah",
    "udh": "sudah",
    "sdh": "sudah",
    "blm": "belum",
    "aja": "saja",
    "ajalah": "saja",
    "gua": "saya",
    "gue": "saya",
    "gw": "saya",
    "sy": "saya",
    "aku": "saya",
    "lu": "kamu",
    "lo": "kamu",
    "loe": "kamu",
    "km": "kamu",
    "bener": "benar",
    "beneran": "benar",
    "kalo": "kalau",
    "emang": "memang",
    "emg": "memang",
    "knp": "kenapa",
    "krn": "karena",
    "karna": "karena",
    "utk": "untuk",
    "sm": "sama",
    "org": "orang",
    "bikin": "buat",
    "mabar": "main bersama",
    "nobar": "nonton bersama",
    "ni": "ini",
    "nih": "ini",
    "bocil": "anak kecil",
    "loh": "lho",
    "kocak": "lucu",
    "gimana": "bagaimana",
    "gmn": "bagaimana",
    "tp": "tapi",
    "tpi": "tapi",
    "trs": "terus",
    "pdhl": "padahal",
    "bkn": "bukan",
    "gpp": "tidak apa apa",
    "makasih": "terima kasih",
    "jd": "jadi",
    "pake": "pakai",
    "nyari": "mencari",
    "nahan": "menahan",
    "ketawa": "tertawa",
    "biar": "agar",
    "mending": "lebih baik",
    "ngeliat": "melihat",
    "liat": "lihat",
    "ngomong": "berbicara",
    "ngambil": "mengambil",
    "dpt": "dapat",
    "dapet": "dapat",
    "bs": "bisa",
    "bsa": "bisa",
    "skrg": "sekarang",
    "skrng": "sekarang",
    "sblm": "sebelum",
    "abis": "habis",
    "habisnya": "habis",
    "cuman": "cuma",
    "cmn": "cuma",
    "sbnrnya": "sebenarnya",
    "sebenernya": "sebenarnya",
    "pgn": "ingin",
    "pengen": "ingin",
    "pingin": "ingin",
    "tau": "tahu",
    "gatau": "tidak tahu",
    "ngerti": "mengerti",
    "ngapain": "melakukan apa",
    "ngasih": "memberi",
    "kasian": "kasihan",
    "kasih": "kasih",
    "emangnya": "memang",
    "kyk": "seperti",
    "kayak": "seperti",
    "kaya": "seperti",
    "sampe": "sampai",
    "ampe": "sampai",
    "dr": "dari",
    "dl": "dulu",
    "dlu": "dulu",
    "jg": "juga",
    "sst": "sesuatu"
}


# 1. Case Folding
def case_folding(text):

    if text is None:
        return ""

    return str(text).lower()


# 2. Noise Removal
def noise_removal(text):

    # Menghapus URL dengan protokol atau www
    text = re.sub(
        r"https?://\S+|www\.\S+",
        " ",
        text
    )

    # Menghapus URL tanpa protokol pada domain umum
    text = re.sub(
        r"\b(?:[a-z0-9-]+\.)+(?:com|id|net|org|co|io|edu|gov)\b(?:/[^\s]*)?",
        " ",
        text
    )

    # Menghapus mention
    text = re.sub(
        r"@\w+",
        " ",
        text
    )

    # Menghapus tag HTML
    text = re.sub(
        r"<[^>]+>",
        " ",
        text
    )

    # Menghapus tanda baca, angka, dan emoji
    text = re.sub(
        r"[^a-z\s]",
        " ",
        text
    )

    # Menghapus spasi berlebih
    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    return text


# 3. Tokenization
def tokenization(text):

    if not text.strip():
        return []

    return word_tokenize(
        text,
        preserve_line=True
    )


# 4. Normalization
def normalization(tokens):

    hasil = []

    for kata in tokens:

        # Mengurangi huruf yang berulang
        kata = re.sub(
            r"(.)\1{2,}",
            r"\1",
            kata
        )

        # Mengubah kata tidak baku
        kata = kamus_slang.get(
            kata,
            kata
        )

        hasil.extend(
            kata.split()
        )

    return hasil


# 5. Stopword Removal
def stopword_removal(tokens):

    return [
        kata for kata in tokens
        if kata not in stopwords
    ]


# Cache untuk mempercepat stemming
@lru_cache(maxsize=20000)
def stem_word(word):

    return stemmer.stem(word)


# 6. Stemming
def stemming(tokens):

    return [
        stem_word(kata)
        for kata in tokens
        if kata.strip()
    ]


# Menjalankan seluruh tahapan preprocessing
def preprocess_text(text):

    if text is None:
        text = ""

    text = str(text)

    case = case_folding(text)

    clean = noise_removal(case)

    tokens = tokenization(clean)

    normalized = normalization(tokens)

    filtered = stopword_removal(normalized)

    stemmed = stemming(filtered)

    return {
        "original": text,
        "case_folding": case,
        "noise_removal": clean,
        "tokenization": tokens,
        "normalization": normalized,
        "stopword_removal": filtered,
        "stemming": stemmed,
        "final_text": " ".join(stemmed)
    }


# Memproses seluruh dataset komentar
def preprocess_comments(comments):

    hasil = []

    columns = [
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

    for comment in comments:

        processed = preprocess_text(
            comment.get("comment", "")
        )

        hasil.append({
            "original": processed["original"],
            "case_folding": processed["case_folding"],
            "noise_removal": processed["noise_removal"],
            "tokenization": processed["tokenization"],
            "normalization": processed["normalization"],
            "stopword_removal": processed["stopword_removal"],
            "stemming": processed["stemming"],
            "final_text": processed["final_text"],
            "likes": comment.get("likes", 0),
            "published_at": comment.get("published_at", "")
        })

    return pd.DataFrame(
        hasil,
        columns=columns
    )