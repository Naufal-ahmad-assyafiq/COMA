import pandas as pd

from sklearn.feature_extraction.text import (
    CountVectorizer,
    TfidfVectorizer
)


# Ekstraksi fitur Bag of Words
def generate_bow(texts, max_features=50):

    if not any(text.strip() for text in texts):
        return pd.DataFrame()

    vectorizer = CountVectorizer(
        max_features=max_features
    )

    matrix = vectorizer.fit_transform(texts)

    return pd.DataFrame(
        matrix.toarray(),
        columns=vectorizer.get_feature_names_out(),
        index=[
            f"Komentar {i + 1}"
            for i in range(len(texts))
        ]
    )


# Ekstraksi fitur TF-IDF
def generate_tfidf(texts, max_features=50):

    if not any(text.strip() for text in texts):
        return pd.DataFrame()

    vectorizer = TfidfVectorizer(
        max_features=max_features
    )

    matrix = vectorizer.fit_transform(texts)

    return pd.DataFrame(
        matrix.toarray(),
        columns=vectorizer.get_feature_names_out(),
        index=[
            f"Komentar {i + 1}"
            for i in range(len(texts))
        ]
    )


# Menghitung kata dengan total bobot TF-IDF tertinggi
def get_top_tfidf(tfidf_df, top_n=15):

    if tfidf_df.empty:
        return pd.DataFrame(
            columns=["word", "score"]
        )

    scores = tfidf_df.sum(axis=0)

    hasil = pd.DataFrame({
        "word": scores.index,
        "score": scores.values
    })

    return (
        hasil.sort_values(
            "score",
            ascending=False
        )
        .head(top_n)
        .reset_index(drop=True)
    )