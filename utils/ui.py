"""Streamlit UI pieces shared by several pages."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from utils.art import heart_icon, md_bold, section, weather_name, weather_scene
from utils.currency import bdt_to_idr, rupiah
from utils.model import (
    CATEGORIES,
    COST_TRAIN_RANGE,
    FEATURES,
    MODEL_NAMES,
    POSITIVE,
    THRESHOLD,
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

def render_result(answers: dict) -> None:
    """Show the majority-vote result for one student's answers."""
    raw = pd.DataFrame([answers])[FEATURES]
    probas_df = predict_all(raw)
    probas = probas_df.iloc[0]
    votes = int(vote(probas_df)["Suara depresi"].iloc[0])
    final = verdict(votes)
    n = len(MODEL_NAMES)
    agreeing = votes if final.label == POSITIVE else n - votes

    model_votes = [(name, float(probas[name]) > THRESHOLD) for name in MODEL_NAMES]

    # ---- The weather of your mind ------------------------------------------- #
    st.html(
        '<div class="td-rise" style="text-align:center;margin-bottom:6px">'
        '<div class="td-eyebrow">Cuaca hatimu hari ini</div>'
        f'<div class="td-title" style="font-size:2.2rem;margin:.35rem 0 0">{weather_name(votes)}</div>'
        "</div>"
    )
    st.html(weather_scene(model_votes))
    st.html(
        '<p class="td-sub" style="text-align:center;margin-top:8px">Tiap awan adalah satu '
        "model. Awan yang <b>hujan</b> melihat tanda depresi, awan yang <b>cerah</b> tidak. "
        "Apa pun cuacanya, kamu selalu boleh berteduh di sini.</p>"
    )

    # ---- The answer, said kindly ------------------------------------------- #
    chip = "warm" if final.label == POSITIVE else "leaf"
    st.html(
        '<div class="td-rise" style="margin-top:18px">'
        '<div style="display:flex;gap:.5rem;flex-wrap:wrap">'
        f'<span class="td-chip {chip}">{final.label}</span>'
        f'<span class="td-chip">{votes} dari {n} awan hujan · keputusan {final.agreement}</span>'
        "</div>"
        f'<div class="td-title" style="font-size:1.7rem;margin:.7rem 0 .4rem">{final.headline}</div>'
        f'<p style="margin:0;line-height:1.6">{final.message}</p></div>'
    )

    # ---- Small next steps, pinned like notes --------------------------------- #
    section("Hal kecil yang bisa kamu lakukan")
    st.html(
        '<div class="td-notes">'
        + "".join(f'<div class="td-note">{md_bold(t)}</div>' for t in final.tips)
        + "</div>"
    )

    if final.label == POSITIVE:
        st.html(
            f'<div class="td-callout" style="margin-top:10px">{heart_icon()}<div>'
            "<b>Kamu nggak harus melewatinya sendirian.</b><br>"
            "Kalau perasaan berat itu sudah mengganggu tidur, makan, atau kuliahmu, atau "
            "kamu sempat berpikir untuk menyakiti diri sendiri, tolong segera hubungi "
            "konselor kampus, psikolog, atau layanan darurat terdekat. Kamu berharga, dan "
            "kamu pantas dibantu.</div></div>"
        )

    st.space("small")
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
