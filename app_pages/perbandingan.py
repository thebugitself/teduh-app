import altair as alt
import pandas as pd
import streamlit as st

from utils.art import banner, section

from utils.model import (
    ALL_NAMES,
    MODEL_ICONS,
    MODEL_NAMES,
    NEGATIVE,
    POSITIVE,
    VOTING,
    evaluate_test_set,
)
from utils.ui import pct

st.set_page_config(layout="wide")

METRICS = ["Akurasi", "Precision", "Recall", "F1-score", "ROC-AUC"]
CLASS_NAMES = ["Tidak", "Depresi"]

result = evaluate_test_set()
metrics = result["metrics"]
by_model = metrics.set_index("Model")
best = by_model["Akurasi"].idxmax()

st.html(banner('compare'))
st.html(
    '<div class="td-rise" style="margin-top:18px">'
    '<div class="td-eyebrow">Perbandingan model</div>'
    '<div class="td-title" style="font-size:2.2rem;margin:.4rem 0 .2rem">Seberapa bisa dipercaya hasilnya?</div></div>'
)
st.markdown(
    "Sebelum dipakai, tiap model diuji dulu pada mahasiswa yang **belum pernah dilihat** "
    f"saat pelatihan: {result['n_test']} orang, {result['n_pos']} di antaranya mengalami "
    "depresi. Semua angka di halaman ini dihitung ulang langsung di aplikasi, sama "
    "seperti di notebook. Hasil akhir Teduh memakai **voting mayoritas** dari "
    "ketiga model."
)
st.caption(
    "Data uji: 20% dataset, dipisahkan secara stratified dengan `random_state=42`."
)

# ---- Headline cards -------------------------------------------------------- #
cols = st.columns(len(ALL_NAMES))
for col, name in zip(cols, ALL_NAMES):
    row = by_model.loc[name]
    with col.container(border=True, height="stretch"):
        st.markdown(f"**{MODEL_ICONS[name]} {name}**")
        st.metric(
            "Akurasi",
            row["Akurasi"],
            format="percent",
            delta=f"{row['Akurasi'] - by_model.loc[best, 'Akurasi']:+.2%}",
            delta_description="vs model terbaik",
            delta_arrow="off",
            delta_color="off",
        )
        st.caption(
            f"F1 {pct(row['F1-score'], 2)} · Recall {pct(row['Recall'], 2)} · "
            f"ROC-AUC {row['ROC-AUC']:.4f}".replace("0.", "0,")
        )
        if name == best:
            st.badge("Akurasi tertinggi", icon=":material/trophy:", color="green")
        if name == VOTING:
            st.badge("Dipakai di Teduh", icon=":material/check:", color="blue")

# ---- Metric comparison ----------------------------------------------------- #
section("Metrik evaluasi")
long = metrics.melt("Model", var_name="Metrik", value_name="Nilai")
bars = (
    alt.Chart(long)
    .mark_bar()
    .encode(
        x=alt.X("Metrik:N", sort=METRICS, title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y(
            "Nilai:Q",
            scale=alt.Scale(domain=[0.85, 1.0], clamp=True),
            axis=alt.Axis(format="%"),
            title=None,
        ),
        xOffset=alt.XOffset("Model:N", sort=ALL_NAMES),
        color=alt.Color("Model:N", sort=ALL_NAMES, legend=alt.Legend(orient="top", title=None)),
        tooltip=["Model:N", "Metrik:N", alt.Tooltip("Nilai:Q", format=".2%")],
    )
    .properties(height=340)
)
chart_col, table_col = st.columns([3, 2])
with chart_col:
    st.altair_chart(bars, alt=f"Metrik evaluasi ketiga model dan voting; {best} tertinggi")
    st.caption("Sumbu Y dimulai dari 85% supaya selisih antarmodel terlihat jelas.")
with table_col:
    st.dataframe(
        metrics,
        hide_index=True,
        column_config={
            m: st.column_config.NumberColumn(format="percent") for m in METRICS[:-1]
        }
        | {"ROC-AUC": st.column_config.NumberColumn(format="%.4f")},
        alt="Tabel metrik evaluasi ketiga model dan voting",
    )
    with st.expander("Arti tiap metrik", icon=":material/help:"):
        st.markdown(
            """
- **Akurasi**: persentase prediksi yang benar dari seluruh data uji.
- **Precision**: dari yang diprediksi *Depresi*, berapa persen yang memang depresi.
- **Recall**: dari yang benar-benar depresi, berapa persen yang berhasil terdeteksi.
  Ini penting untuk skrining, karena kasus yang terlewat lebih berbahaya.
- **F1-score**: rata-rata harmonik precision dan recall.
- **ROC-AUC**: kemampuan model membedakan dua kelas di semua ambang (1 = sempurna).
  Untuk voting, skornya adalah porsi suara (0, 1/3, 2/3, 1), jadi kurvanya hanya punya
  beberapa titik dan AUC-nya cenderung lebih rendah.
"""
        )

# ---- Confusion matrices ---------------------------------------------------- #
section("Confusion matrix")
st.caption(
    "Kotak diagonal adalah tebakan yang tepat. *False negative* (mahasiswa yang depresi "
    "tapi tidak terdeteksi) adalah kesalahan yang paling ingin kita hindari."
)
cm_cols = st.columns(len(ALL_NAMES))
for col, name in zip(cm_cols, ALL_NAMES):
    cm = result["confusion"][name]
    cells = pd.DataFrame(
        [
            {"Aktual": CLASS_NAMES[i], "Prediksi": CLASS_NAMES[j], "Jumlah": int(cm[i, j])}
            for i in range(2)
            for j in range(2)
        ]
    )
    cells["Benar"] = cells["Aktual"] == cells["Prediksi"]
    base = alt.Chart(cells).encode(
        x=alt.X("Prediksi:N", sort=CLASS_NAMES, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Aktual:N", sort=CLASS_NAMES),
    )
    heat = base.mark_rect(cornerRadius=6).encode(
        color=alt.Color(
            "Jumlah:Q", scale=alt.Scale(range=["#FFF3E3", "#6E9A74"]), legend=None
        ),
        tooltip=["Aktual:N", "Prediksi:N", "Jumlah:Q"],
    )
    text = base.mark_text(fontSize=20, fontWeight="bold").encode(
        text="Jumlah:Q",
        color=alt.condition(alt.datum.Jumlah > 300, alt.value("white"), alt.value("#3B3A36")),
    )
    with col.container(border=True):
        st.markdown(f"**{MODEL_ICONS[name]} {name}**")
        st.altair_chart(
            (heat + text).properties(height=240),
            alt=f"Confusion matrix {name}: {int(cm[0, 1])} salah positif, "
            f"{int(cm[1, 0])} salah negatif",
        )
        st.caption(
            f"Salah deteksi: **{int(cm[0, 1])}** false positive, "
            f"**{int(cm[1, 0])}** false negative"
        )

# ---- ROC curves ------------------------------------------------------------ #
section("Kurva ROC")
auc = by_model["ROC-AUC"]
roc = result["roc"].assign(
    Label=lambda d: d["Model"].map(lambda m: f"{m} (AUC {auc[m]:.4f})")
)
diagonal = (
    alt.Chart(pd.DataFrame({"FPR": [0, 1], "TPR": [0, 1]}))
    .mark_line(strokeDash=[4, 4], color="gray", opacity=0.6)
    .encode(x="FPR:Q", y="TPR:Q")
)
curves = (
    alt.Chart(roc)
    .mark_line(strokeWidth=2.5, interpolate="step-after")
    .encode(
        x=alt.X("FPR:Q", title="False positive rate (1 - specificity)"),
        y=alt.Y("TPR:Q", title="True positive rate (recall)"),
        color=alt.Color(
            "Label:N",
            sort=[roc.loc[roc.Model == m, "Label"].iloc[0] for m in ALL_NAMES],
            legend=alt.Legend(orient="bottom-right", title=None, labelLimit=320),
        ),
        tooltip=["Model:N", alt.Tooltip("FPR:Q", format=".3f"), alt.Tooltip("TPR:Q", format=".3f")],
    )
)
st.altair_chart(
    (diagonal + curves).properties(height=420),
    alt="Kurva ROC ketiga model dan voting, semuanya mendekati pojok kiri atas",
)

# ---- How the vote splits --------------------------------------------------- #
section("Cara voting bekerja di data uji")
st.markdown(
    "Setiap mahasiswa dinilai oleh ketiga model, lalu hasil akhirnya mengikuti **suara "
    "terbanyak** (minimal 2 dari 3). Begini sebaran suaranya di data uji:"
)
n = len(MODEL_NAMES)
split = result["vote_split"]
split_df = pd.DataFrame(
    {
        "Model yang melihat tanda depresi": [f"{v} dari {n}" for v in split.index],
        "Hasil akhir": [POSITIVE if v * 2 > n else NEGATIVE for v in split.index],
        "Jenis keputusan": ["Bulat" if v in (0, n) else "Mayoritas" for v in split.index],
        "Jumlah mahasiswa": split.to_numpy(),
    }
).iloc[::-1]
st.dataframe(split_df, hide_index=True, alt="Sebaran suara ketiga model di data uji")
disagree = int(split.loc[1 : n - 1].sum())
st.caption(
    f"Dari {result['n_test']} mahasiswa di data uji, ketiga model sepakat bulat pada "
    f"{result['n_test'] - disagree} orang; {disagree} sisanya diputuskan lewat suara "
    "mayoritas."
)

st.caption(
    f"Kesimpulan: model tunggal dengan akurasi tertinggi adalah **{best}** "
    f"({pct(by_model.loc[best, 'Akurasi'], 2)}); **voting mayoritas** mencapai "
    f"{pct(by_model.loc[VOTING, 'Akurasi'], 2)}. Voting dipakai supaya hasil akhir tidak "
    "bergantung pada satu model saja."
)
