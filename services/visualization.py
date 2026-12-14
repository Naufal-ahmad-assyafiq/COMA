import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from wordcloud import WordCloud
from collections import Counter
from io import BytesIO
import base64


# Menghitung frekuensi kata
def get_word_frequency(texts):

    words = " ".join(texts).split()

    counter = Counter(words)

    return pd.DataFrame(
        counter.most_common(),
        columns=["word", "frequency"]
    )


# Membuat Word Cloud
def generate_wordcloud(texts):

    text = " ".join(texts).strip()

    if not text:
        return None

    wordcloud = WordCloud(
        width=1600,
        height=800,
        background_color="#0f172a",
        colormap="viridis",
        max_words=150,
        collocations=False,
        random_state=42
    ).generate(text)

    buffer = BytesIO()

    wordcloud.to_image().save(
        buffer,
        format="PNG"
    )

    return base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")


# Membuat grafik frekuensi kata
def generate_frequency_chart(texts, top_n=15):

    df = get_word_frequency(texts).head(top_n)

    if df.empty:
        return None

    df = df.sort_values("frequency")

    fig, ax = plt.subplots(figsize=(12, 7))

    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#0f172a")

    ax.barh(
        df["word"],
        df["frequency"],
        color="#38bdf8"
    )

    ax.set_title(
        f"Top {len(df)} Kata Paling Sering Muncul",
        color="white",
        fontsize=16,
        pad=20
    )

    ax.set_xlabel(
        "Frekuensi",
        color="white"
    )

    ax.tick_params(colors="white")

    for spine in ax.spines.values():
        spine.set_visible(False)

    plt.tight_layout()

    buffer = BytesIO()

    fig.savefig(
        buffer,
        format="png",
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    return base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")