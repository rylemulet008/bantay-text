"""Local ML model: TF-IDF (word + char n-grams) + Logistic Regression."""
import json
import re
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import FeatureUnion, Pipeline

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "model" / "bantay_model.joblib"
METRICS_PATH = ROOT / "model" / "metrics.json"
SYN_PATH = ROOT / "data" / "synthetic_investment_sms.csv"
REAL_PATH = ROOT / "data" / "real_labeled.csv"


def normalize(text: str) -> str:
    t = str(text).lower()
    t = re.sub(r"(https?://\S+|www\.\S+|\b[\w-]+\.(?:xyz|top|icu|site|online|link)\S*|\b(?:bit\.ly|tinyurl\.com)/\S+)", " urltoken ", t)
    t = re.sub(r"(₱|php\.?\s?|\bp)(?=\s?\d)", " peso ", t)
    t = re.sub(r"\d", "0", t)
    return re.sub(r"\s+", " ", t).strip()


def build_pipeline() -> Pipeline:
    feats = FeatureUnion([
        ("word", TfidfVectorizer(preprocessor=normalize, ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
        ("char", TfidfVectorizer(preprocessor=normalize, analyzer="char_wb", ngram_range=(2, 5), min_df=3, sublinear_tf=True)),
    ])
    return Pipeline([("tfidf", feats),
                     ("clf", LogisticRegression(C=3.0, max_iter=2000, class_weight="balanced"))])


def load_data() -> pd.DataFrame:
    frames = [pd.read_csv(SYN_PATH)]
    if REAL_PATH.exists():
        real = pd.read_csv(REAL_PATH).dropna(subset=["text", "label"])
        if len(real):
            real["template_id"] = [f"real-{i}" for i in range(len(real))]
            real["source"] = real.get("source", "real")
            frames.append(real)
    df = pd.concat(frames, ignore_index=True)
    df["y"] = (df["label"].str.lower() == "scam").astype(int)
    return df


def train(verbose=True) -> dict:
    df = load_data()
    # Hold out whole TEMPLATES so the score reflects unseen wording, not memorised templates.
    gss = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=7)
    tr, te = next(gss.split(df, df["y"], groups=df["template_id"]))
    pipe = build_pipeline().fit(df.iloc[tr]["text"], df.iloc[tr]["y"])
    pred = pipe.predict(df.iloc[te]["text"])
    metrics = {
        "rows": int(len(df)), "real_rows": int((df["source"] != "synthetic").sum()),
        "heldout_template_f1": round(float(f1_score(df.iloc[te]["y"], pred)), 4),
        "report": classification_report(df.iloc[te]["y"], pred, target_names=["safe", "scam"], output_dict=True),
    }
    if verbose:
        print(classification_report(df.iloc[te]["y"], pred, target_names=["safe", "scam"]))
    final = build_pipeline().fit(df["text"], df["y"])
    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(final, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2))
    return metrics


def load_model() -> Pipeline:
    if MODEL_PATH.exists():
        try:
            return joblib.load(MODEL_PATH)
        except Exception:  # e.g. scikit-learn version differs on the host -> retrain
            MODEL_PATH.unlink(missing_ok=True)
    if True:  # first run on a fresh deploy (or unreadable model file)
        if not SYN_PATH.exists():
            from bantay.data_gen import make_rows
            import csv
            SYN_PATH.parent.mkdir(exist_ok=True)
            rows = make_rows()
            with open(SYN_PATH, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        train(verbose=False)
    return joblib.load(MODEL_PATH)


def scam_probability(model: Pipeline, text: str) -> float:
    return float(model.predict_proba([text])[0][1])
