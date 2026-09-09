"""Train-only text vectorisation utilities."""
from __future__ import annotations
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import hstack
def fit_tfidf(train: list[str]) -> tuple[TfidfVectorizer,TfidfVectorizer]:
    """Fit vocabularies exclusively on past training prose."""
    word=TfidfVectorizer(ngram_range=(1,2),min_df=2,sublinear_tf=True); char=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),min_df=2,sublinear_tf=True); word.fit(train); char.fit(train); return word,char
def transform_tfidf(vectorizers: tuple[TfidfVectorizer,TfidfVectorizer], texts: list[str]):
    """Combine lexical and typo-robust character evidence."""
    return hstack([v.transform(texts) for v in vectorizers])
