"""Streamlit UI pieces shared by several pages."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.currency import bdt_to_idr, rupiah
from utils.model import (
    CATEGORIES,
    COST_TRAIN_RANGE,
    FEATURES,
    MODEL_ICONS,
    MODEL_NAMES,
    POSITIVE,
    THRESHOLD,
    label_for,
    predict_all,
    verdict,
    vote,
)

FEATURE_LABELS = {
    "friend_circle": "Lingkaran pertemanan",
    "Relationship_status": "Status hubungan",
    "Marital_status": "Status pernikahan",
    "Health_condition": "Kondisi kesehatan",
    "CGPA": "IPK",
    "Cost_without_study": "Biaya hidup per bulan",
}

VOTING_RULE = (
    "Jawabanmu dinilai oleh tiga model sekaligus: Random Forest, Decision Tree, dan "
    "Logistic Regression. Masing-masing memberi satu suara, lalu hasil akhirnya "
    "mengikuti **suara terbanyak** (minimal 2 dari 3)."
)


def badge_color(label: str):
    return "orange" if label == POSITIVE else "green"


def render_result(answers: dict) -> None:
    """Show the majority-vote result for one student's answers."""
    raw = pd.DataFrame([answers])[FEATURES]
    probas_df = predict_all(raw)
    probas = probas_df.iloc[0]
    votes = int(vote(probas_df)["Suara depresi"].iloc[0])
    final = verdict(votes)
    n = len(MODEL_NAMES)
    agreeing = votes if final.label == POSITIVE else n - votes

    # ---- The answer, said kindly ------------------------------------------- #
    with st.container(border=True, gap="small"):
        st.caption("Hasil tesmu")
        st.header(final.headline, icon=final.icon)
        with st.container(horizontal=True, gap="small"):
            st.badge(final.label, color=final.color)
            st.badge(
                f"{agreeing} dari {n} model sepakat",
                icon=":material/how_to_vote:",
                color="gray",
            )
        st.markdown(final.message)

    # ---- Small next steps ---------------------------------------------------- #
    st.subheader("Hal kecil yang bisa kamu lakukan", icon=":material/eco:")
    st.markdown("\n".join(f"- {tip}" for tip in final.tips))

    if final.label == POSITIVE:
        st.info(
            "Kalau perasaan berat itu sudah mengganggu tidur, makan, atau kuliahmu, "
            "atau kamu sempat berpikir untuk menyakiti diri sendiri, tolong segera "
            "hubungi konselor kampus, psikolog, atau layanan darurat terdekat. "
            "Kamu berharga, dan kamu pantas dibantu.",
            title="Kamu nggak harus melewatinya sendirian",
            icon=":material/favorite:",
        )

    # ---- How the vote went --------------------------------------------------- #
    st.subheader("Suara dari tiap model", icon=":material/how_to_vote:")
    with st.container(horizontal=True, gap="small"):
        for name in MODEL_NAMES:
            label = label_for(float(probas[name]) > THRESHOLD)
            st.badge(
                f"{name}: {label.lower()}", icon=MODEL_ICONS[name], color=badge_color(label)
            )
    st.caption(VOTING_RULE)

    with st.expander("Lihat angka probabilitas tiap model", icon=":material/percent:"):
        cols = st.columns(n)
        for col, name in zip(cols, MODEL_NAMES):
            prob = float(probas[name])
            col.metric(
                name,
                prob_text(prob),
                border=True,
                help="Seberapa yakin model ini bahwa jawabanmu mirip dengan mahasiswa "
                "yang mengalami depresi. Di atas 50% dihitung sebagai satu suara.",
            )
        st.caption(
            "Angka ini adalah kemungkinan *terindikasi depresi* menurut tiap model. "
            "Wajar kalau angkanya sangat kecil (mendekati 0%) atau sangat besar (mendekati "
            "100%): pola di data latih cukup tegas, jadi model sering sangat yakin. "
            "Decision Tree, misalnya, hanya bisa menghasilkan 0% atau 100% untuk banyak "
            "kombinasi jawaban."
        )

    with st.expander("Ringkasan jawabanmu", icon=":material/checklist:"):
        summary = {FEATURE_LABELS[k]: display_value(k, answers[k]) for k in FEATURE_LABELS}
        cost_label = FEATURE_LABELS["Cost_without_study"]
        bdt = f"{answers['Cost_without_study']:,.0f}".replace(",", ".")
        if "Cost_idr" in answers:
            summary[cost_label] = f"{rupiah(answers['Cost_idr'])} (≈ {bdt} Taka)"
        st.table(
            summary,
            border="horizontal",
            width="stretch",
        )

    if answers["Cost_without_study"] > COST_TRAIN_RANGE[1]:
        st.caption(
            ":material/info: Biaya hidup yang kamu isi lebih tinggi dari data yang "
            f"dipelajari model (maks. ±{rupiah(bdt_to_idr(COST_TRAIN_RANGE[1]))} atau "
            f"{display_value('Cost_without_study', COST_TRAIN_RANGE[1])} Taka), "
            "jadi hasilnya mungkin kurang tepat."
        )


def prob_text(prob: float) -> str:
    """Probability as a readable percentage that never rounds a small value to 0%."""
    if prob < 0.001:
        return "< 0,1%"
    if prob > 0.999:
        return "> 99,9%"
    return pct(prob, 1)


def pct(value: float, digits: int = 1) -> str:
    """Percentage with an Indonesian decimal comma, e.g. 98,1%."""
    return f"{value * 100:.{digits}f}%".replace(".", ",")


def display_value(feature: str, value) -> str:
    if feature in CATEGORIES:
        return CATEGORIES[feature][value]
    if feature == "CGPA":
        return f"{value:.2f}"
    return f"{value:,.0f}".replace(",", ".")


def disclaimer() -> None:
    st.caption(
        ":material/health_and_safety: Teduh adalah alat bantu skrining berbasis "
        "machine learning, **bukan diagnosis** dan bukan pengganti psikolog. Kalau kamu "
        "sedang merasa berat, konselor kampus atau tenaga profesional siap mendengarkan."
    )
