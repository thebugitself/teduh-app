"""Model loading, preprocessing, prediction, and evaluation helpers.

The preprocessing here mirrors Tubes_ML.ipynb exactly:
  - 6 selected features (mutual information >= 0.005)
  - one-hot encoding with drop_first=True
  - StandardScaler on the two numeric columns
"""

from __future__ import annotations

import io
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import joblib
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = ROOT / "data" / "Student_Depression_Dataset.csv"
MODELS_DIR = ROOT / "models"
TARGET = "Depression"

MODEL_FILES = {
    "Random Forest": "random_forest_model.joblib",
    "Decision Tree": "decision_tree_model.joblib",
    "Logistic Regression": "logistic_regression_model.joblib",
}
MODEL_NAMES = list(MODEL_FILES)
VOTING = "Voting mayoritas"
ALL_NAMES = [*MODEL_NAMES, VOTING]
MODEL_ICONS = {
    "Random Forest": ":material/forest:",
    "Decision Tree": ":material/account_tree:",
    "Logistic Regression": ":material/show_chart:",
    VOTING: ":material/how_to_vote:",
}

NUM_COLS = ["Cost_without_study", "CGPA"]
CAT_COLS = ["Health_condition", "Relationship_status", "Marital_status", "friend_circle"]
FEATURES = NUM_COLS + CAT_COLS

# Canonical category values (as in the dataset) -> Indonesian display label.
CATEGORIES: dict[str, dict[str, str]] = {
    "Health_condition": {
        "Good": "Baik",
        "Normal": "Normal",
        "Abnormal": "Kurang baik",
        "Critical": "Kritis",
    },
    "Relationship_status": {
        "Single": "Tidak berpacaran (single)",
        "In a Relationship": "Sedang berpacaran",
        "Complicated": "Rumit (complicated)",
    },
    "Marital_status": {
        "Unmarried": "Belum menikah",
        "Married": "Menikah",
        "Separated": "Berpisah / bercerai",
    },
    "friend_circle": {
        "Yes": "Ya, punya",
        "No": "Tidak punya",
    },
}

# Extra spellings accepted in uploaded files (lower-case key -> canonical value).
_ALIASES: dict[str, dict[str, str]] = {
    "Health_condition": {"baik": "Good", "kurang baik": "Abnormal", "kritis": "Critical"},
    "Relationship_status": {
        "in relationship": "In a Relationship",
        "relationship": "In a Relationship",
        "pacaran": "In a Relationship",
        "rumit": "Complicated",
        "lajang": "Single",
    },
    "Marital_status": {
        "single": "Unmarried",
        "belum menikah": "Unmarried",
        "menikah": "Married",
        "berpisah": "Separated",
        "cerai": "Separated",
        "divorced": "Separated",
    },
    "friend_circle": {"ya": "Yes", "tidak": "No", "y": "Yes", "n": "No", "1": "Yes", "0": "No"},
}

CGPA_RANGE = (0.0, 4.0)
CGPA_TRAIN_RANGE = (2.25, 4.0)
COST_TRAIN_RANGE = (0, 32_000)

MAX_BATCH_ROWS = 10_000
# Same rule as sklearn predict(): a 0.5 tie goes to class 0 ("Tidak depresi").
THRESHOLD = 0.5


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #
@st.cache_resource
def load_artifacts() -> tuple[dict[str, Any], Any, list[str]]:
    """Load the three models, the scaler, and the trained feature order."""
    models = {name: joblib.load(MODELS_DIR / fname) for name, fname in MODEL_FILES.items()}
    scaler = joblib.load(MODELS_DIR / "scaler.joblib")
    columns = json.loads((MODELS_DIR / "feature_columns.json").read_text(encoding="utf-8"))
    return models, scaler, columns


# --------------------------------------------------------------------------- #
# Preprocessing and prediction
# --------------------------------------------------------------------------- #
def transform(raw: pd.DataFrame) -> pd.DataFrame:
    """Turn raw rows (6 canonical feature columns) into the model matrix."""
    _, scaler, columns = load_artifacts()
    X = pd.get_dummies(raw[FEATURES], columns=CAT_COLS, dtype=int)
    X = X.reindex(columns=columns, fill_value=0)
    X[NUM_COLS] = scaler.transform(raw[NUM_COLS].astype(float))
    return X


def predict_all(raw: pd.DataFrame) -> pd.DataFrame:
    """Depression probability from every model, one column per model."""
    X = transform(raw)
    models, _, _ = load_artifacts()
    return pd.DataFrame(
        {name: m.predict_proba(X)[:, 1] for name, m in models.items()}, index=raw.index
    )


def vote(probas: pd.DataFrame) -> pd.DataFrame:
    """Majority (hard) vote of the three models.

    Each model votes "Depresi" when its probability is above the threshold; the
    final label is "Depresi" when at least 2 of the 3 models agree. With an odd
    number of models there is never a tie.
    """
    preds = (probas[MODEL_NAMES] > THRESHOLD).astype(int)
    votes = preds.sum(axis=1)
    return pd.DataFrame(
        {"Suara depresi": votes, "Hasil": (votes * 2 > len(MODEL_NAMES)).astype(int)},
        index=probas.index,
    )


POSITIVE = "Terindikasi depresi"
NEGATIVE = "Tidak terindikasi"
LABELS = [POSITIVE, NEGATIVE]


def label_for(is_positive: bool) -> str:
    return POSITIVE if is_positive else NEGATIVE


@dataclass(frozen=True)
class Verdict:
    label: str  # POSITIVE / NEGATIVE
    agreement: str  # "bulat" (3/3) or "mayoritas" (2/3)
    color: Literal["green", "orange", "red"]
    icon: str
    headline: str
    message: str
    tips: tuple[str, ...]


_TIPS_CARE = (
    "**Cerita ke satu orang yang kamu percaya.** Teman, keluarga, atau dosen wali. "
    "Kamu nggak harus menanggungnya sendirian.",
    "**Datangi layanan konseling kampus.** Gratis untuk mahasiswa, dan ngobrol dengan "
    "konselor bukan tanda lemah.",
    "**Pelan-pelan dulu.** Tidur cukup, makan teratur, dan beri dirimu jeda dari tugas "
    "kalau sudah terasa berat.",
)
_TIPS_KEEP = (
    "**Jaga ritme harianmu.** Tidur, makan, dan gerak badan yang cukup itu fondasi "
    "suasana hati yang stabil.",
    "**Rawat pertemananmu.** Sesekali sapa teman yang lama nggak kamu hubungi.",
    "**Tetap peka sama dirimu.** Kalau suatu saat rasanya berat, nggak apa-apa minta "
    "bantuan.",
)


def verdict(depression_votes: int) -> Verdict:
    """Final label plus warm copy, based on how many models voted "Depresi"."""
    n = len(MODEL_NAMES)
    if depression_votes == n:
        return Verdict(
            POSITIVE, "bulat", "red", ":material/volunteer_activism:",
            "Sepertinya kamu sedang memikul beban yang cukup berat",
            "Ketiga model sepakat bahwa jawabanmu mirip dengan mahasiswa yang mengalami "
            "depresi. Ini bukan vonis, tapi sinyal yang layak kamu dengarkan. "
            "Kamu nggak sendirian, dan bantuan itu ada.",
            _TIPS_CARE,
        )
    if depression_votes * 2 > n:
        return Verdict(
            POSITIVE, "mayoritas", "orange", ":material/self_care:",
            "Ada beberapa tanda yang perlu kamu perhatikan",
            "Sebagian besar model melihat jawabanmu mirip dengan mahasiswa yang mengalami "
            "depresi. Mungkin belakangan ini terasa lebih berat dari biasanya. "
            "Nggak ada salahnya mulai cerita ke seseorang.",
            _TIPS_CARE,
        )
    if depression_votes > 0:
        return Verdict(
            NEGATIVE, "mayoritas", "green", ":material/spa:",
            "Secara umum kamu tampak baik-baik saja",
            "Sebagian besar model tidak melihat tanda depresi dari jawabanmu, walau ada "
            "satu model yang menangkap sedikit sinyal. Tetap jaga dirimu baik-baik, ya.",
            _TIPS_KEEP,
        )
    return Verdict(
        NEGATIVE, "bulat", "green", ":material/sentiment_very_satisfied:",
        "Kamu tampak baik-baik saja",
        "Ketiga model sepakat jawabanmu mirip dengan mahasiswa yang tidak mengalami "
        "depresi. Senang mendengarnya! Terus jaga kebiasaan baikmu.",
        _TIPS_KEEP,
    )


# --------------------------------------------------------------------------- #
# Evaluation on the notebook's held-out test set
# --------------------------------------------------------------------------- #
@st.cache_data
def load_dataset() -> pd.DataFrame:
    return pd.read_csv(DATASET_PATH, encoding="utf-8-sig")


@st.cache_data
def test_split() -> tuple[pd.DataFrame, pd.Series]:
    """Reproduce the notebook's 80/20 stratified split (random_state=42)."""
    df = load_dataset()
    y = df[TARGET].str.strip().str.lower().map({"yes": 1, "no": 0})
    _, X_test, _, y_test = train_test_split(
        df[FEATURES], y, test_size=0.2, random_state=42, stratify=y
    )
    return X_test, y_test


def score(
    y_true: pd.Series | np.ndarray, y_pred: np.ndarray, y_score: np.ndarray
) -> dict[str, float]:
    """Classification metrics; y_score ranks rows for ROC-AUC."""
    out = {
        "Akurasi": accuracy_score(y_true, y_pred),
        "Precision": precision_score(y_true, y_pred, zero_division=0),
        "Recall": recall_score(y_true, y_pred, zero_division=0),
        "F1-score": f1_score(y_true, y_pred, zero_division=0),
    }
    out["ROC-AUC"] = (
        roc_auc_score(y_true, y_score) if len(np.unique(y_true)) == 2 else float("nan")
    )
    return out


def score_all(y_true: pd.Series, probas: pd.DataFrame) -> pd.DataFrame:
    """Metrics for each model and for the majority vote."""
    voted = vote(probas)
    rows = [
        {
            "Model": name,
            **score(y_true, (probas[name] > THRESHOLD).astype(int).to_numpy(), probas[name].to_numpy()),
        }
        for name in MODEL_NAMES
    ]
    # Vote share (0, 1/3, 2/3, 1) is the voting ensemble's ranking score.
    rows.append(
        {
            "Model": VOTING,
            **score(
                y_true,
                voted["Hasil"].to_numpy(),
                (voted["Suara depresi"] / len(MODEL_NAMES)).to_numpy(),
            ),
        }
    )
    return pd.DataFrame(rows)


@st.cache_data
def evaluate_test_set() -> dict:
    """Metrics, confusion matrices, and ROC curves for every model and the vote."""
    X_test, y_test = test_split()
    probas = predict_all(X_test)
    voted = vote(probas)
    preds = {n: (probas[n] > THRESHOLD).astype(int) for n in MODEL_NAMES}
    preds[VOTING] = voted["Hasil"]
    scores = {n: probas[n] for n in MODEL_NAMES}
    scores[VOTING] = voted["Suara depresi"] / len(MODEL_NAMES)
    cms, rocs = {}, []
    for name in ALL_NAMES:
        cms[name] = confusion_matrix(y_test, preds[name], labels=[0, 1])
        fpr, tpr, _ = roc_curve(y_test, scores[name])
        rocs.append(pd.DataFrame({"Model": name, "FPR": fpr, "TPR": tpr}))
    # How the 3 models split on the test set (3-0, 2-1, ...).
    split = voted["Suara depresi"].value_counts().reindex(range(len(MODEL_NAMES) + 1), fill_value=0)
    return {
        "metrics": score_all(y_test, probas),
        "confusion": cms,
        "roc": pd.concat(rocs, ignore_index=True),
        "vote_split": split,
        "n_test": len(y_test),
        "n_pos": int(y_test.sum()),
    }


# --------------------------------------------------------------------------- #
# Batch file handling
# --------------------------------------------------------------------------- #
def _norm(name: str) -> str:
    return "".join(ch for ch in str(name).lower() if ch.isalnum())


_COLUMN_LOOKUP = {_norm(c): c for c in [*FEATURES, TARGET]}


def read_upload(file_name: str, data: bytes) -> pd.DataFrame:
    """Read an uploaded CSV or XLSX into a dataframe of strings/numbers."""
    if file_name.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(data), engine="openpyxl")
    text = data.decode("utf-8-sig", errors="replace")
    return pd.read_csv(io.StringIO(text), sep=None, engine="python")


def _to_number(series: pd.Series) -> pd.Series:
    as_text = series.astype(str).str.strip().str.replace(",", ".", regex=False)
    return pd.to_numeric(as_text.where(series.notna()), errors="coerce")


def _to_category(series: pd.Series, column: str) -> pd.Series:
    lookup = {k.lower(): k for k in CATEGORIES[column]}
    lookup.update(_ALIASES.get(column, {}))
    cleaned = series.astype(str).str.strip().str.lower()
    return cleaned.map(lookup).where(series.notna())


@dataclass
class BatchResult:
    data: pd.DataFrame  # original columns + canonical features, valid rows only
    errors: pd.DataFrame  # row number + message for rejected rows
    missing_columns: list[str]
    has_label: bool
    labels: pd.Series | None


def validate_batch(df: pd.DataFrame) -> BatchResult:
    """Map column names, normalise values, and split valid from invalid rows."""
    rename = {}
    for col in df.columns:
        canonical = _COLUMN_LOOKUP.get(_norm(col))
        if canonical and canonical not in rename.values():
            rename[col] = canonical
    df = df.rename(columns=rename)

    missing = [c for c in FEATURES if c not in df.columns]
    if missing:
        return BatchResult(df, pd.DataFrame(), missing, False, None)

    df = df.copy()
    problems: dict[int, list[str]] = {}

    def flag(mask: pd.Series, message: str) -> None:
        for idx in mask[mask].index:
            problems.setdefault(idx, []).append(message)

    df["CGPA"] = _to_number(df["CGPA"])
    flag(df["CGPA"].isna(), "CGPA kosong / bukan angka")
    flag(~df["CGPA"].between(*CGPA_RANGE) & df["CGPA"].notna(), "CGPA di luar 0–4")

    df["Cost_without_study"] = _to_number(df["Cost_without_study"])
    flag(df["Cost_without_study"].isna(), "Cost_without_study kosong / bukan angka")
    flag(df["Cost_without_study"] < 0, "Cost_without_study negatif")

    for col in CAT_COLS:
        original = df[col]
        df[col] = _to_category(original, col)
        allowed = ", ".join(CATEGORIES[col])
        flag(df[col].isna(), f"{col} tidak valid (pilihan: {allowed})")

    has_label = TARGET in df.columns
    labels = None
    if has_label:
        labels = (
            df[TARGET].astype(str).str.strip().str.lower()
            .map({"yes": 1, "no": 0, "ya": 1, "tidak": 0, "1": 1, "0": 0})
        )
        # A bad label doesn't block prediction; it is only skipped in evaluation.
        has_label = bool(labels.notna().any())

    errors = pd.DataFrame(
        [
            {"Baris": int(i) + 2, "Masalah": "; ".join(msgs)}  # +2 = header + 1-based
            for i, msgs in sorted(problems.items())
        ],
        columns=["Baris", "Masalah"],
    )
    valid = df.drop(index=list(problems))
    return BatchResult(
        valid,
        errors,
        [],
        has_label,
        labels.loc[valid.index] if labels is not None else None,
    )


def template_frame() -> pd.DataFrame:
    """A small example file users can download and fill in."""
    return pd.DataFrame(
        {
            "Student_ID": ["MHS001", "MHS002", "MHS003", "MHS004"],
            "Cost_without_study": [10113, 13815, 6000, 20500],
            "CGPA": [3.43, 3.70, 2.85, 3.95],
            "Health_condition": ["Critical", "Abnormal", "Normal", "Good"],
            "Relationship_status": ["Single", "Single", "In a Relationship", "Complicated"],
            "Marital_status": ["Unmarried", "Unmarried", "Married", "Separated"],
            "friend_circle": ["Yes", "Yes", "No", "Yes"],
        }
    )


def to_excel_bytes(df: pd.DataFrame, sheet: str = "Data") -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet)
    return buffer.getvalue()
