import streamlit as st

from utils.model import VOTING, evaluate_test_set
from utils.brand import mark
from utils.ui import disclaimer, pct

result = evaluate_test_set()
accuracy = result["metrics"].set_index("Model").loc[VOTING, "Akurasi"]

# ---- Hero --------------------------------------------------------------------- #
mark(72)
st.title("Ruang kecil untuk mengecek kabar pikiranmu")
st.markdown(
    "Tugas numpuk, uang saku tipis, hubungan yang naik-turun... semuanya bisa diam-diam "
    "bikin lelah. Teduh membantumu melihat apakah ada **tanda-tanda depresi** yang "
    "perlu kamu perhatikan, cukup dengan menjawab 6 pertanyaan ringan."
)
with st.container(horizontal=True, vertical_alignment="center"):
    if st.button(
        "Mulai tes, cuma ±1 menit",
        type="primary",
        icon=":material/arrow_forward:",
        icon_position="right",
        key="home_start",
    ):
        st.switch_page("app_pages/tes.py")
    st.caption(":material/lock: Jawabanmu tidak disimpan")

st.space("medium")

# ---- What you can do here ------------------------------------------------------- #
st.subheader("Ada apa saja di sini?")
c1, c2, c3 = st.columns(3)
with c1.container(border=True, height="stretch"):
    st.markdown(":material/self_improvement: **Tes mandiri**")
    st.caption(
        "Untuk kamu yang ingin mengecek kondisi diri sendiri. Satu pertanyaan per "
        "layar, hasilnya langsung keluar beserta saran kecil."
    )
    st.space("stretch")
    st.page_link("app_pages/tes.py", label="Coba sekarang", icon=":material/arrow_forward:")
with c2.container(border=True, height="stretch"):
    st.markdown(":material/groups: **Cek banyak sekaligus**")
    st.caption(
        "Untuk konselor, dosen wali, atau pengurus organisasi. Unggah file CSV/Excel, "
        "unduh hasilnya untuk ditindaklanjuti."
    )
    st.space("stretch")
    st.page_link("app_pages/batch.py", label="Unggah file", icon=":material/arrow_forward:")
with c3.container(border=True, height="stretch"):
    st.markdown(":material/insights: **Seberapa akurat?**")
    st.caption(
        f"Diuji pada {result['n_test']} mahasiswa yang belum pernah dilihat model, "
        f"dan {pct(accuracy)} hasilnya tepat."
    )
    st.space("stretch")
    st.page_link(
        "app_pages/perbandingan.py", label="Lihat detailnya", icon=":material/arrow_forward:"
    )

st.space("medium")

# ---- How it works, in plain words ------------------------------------------------ #
st.subheader("Gimana cara kerjanya?")
s1, s2, s3 = st.columns(3)
s1.markdown(
    "**1 · Kamu menjawab**  \n"
    ":gray[Tentang pertemanan, hubungan, kesehatan, IPK, dan biaya hidup.]"
)
s2.markdown(
    "**2 · Tiga model menilai**  \n"
    ":gray[Random Forest, Decision Tree, dan Logistic Regression masing-masing "
    "memberi satu suara.]"
)
s3.markdown(
    "**3 · Suara terbanyak menang**  \n"
    ":gray[Kalau minimal 2 dari 3 model melihat tanda depresi, hasilnya "
    "*terindikasi depresi*.]"
)

with st.expander("Detail teknis untuk yang penasaran", icon=":material/science:"):
    st.markdown(
        """
- **Data:** *Student Depression Dataset*, 4.464 mahasiswa (26,9% mengalami depresi).
- **Fitur:** 6 dari 12 fitur dipilih dengan *mutual information*: biaya hidup per
  bulan, IPK, kondisi kesehatan, status hubungan, status pernikahan, dan lingkaran
  pertemanan.
- **Pra-pemrosesan:** *one-hot encoding* untuk fitur kategorik, *StandardScaler* untuk
  fitur numerik, dan **SMOTE** untuk menyeimbangkan kelas di data latih.
- **Pelatihan:** tiap model di-*tuning* dengan *GridSearchCV* 5-fold, lalu diuji pada
  20% data yang dipisahkan sejak awal.
- **Keputusan akhir:** *hard voting*. Tiap model memilih *Depresi* jika probabilitasnya
  di atas 50%, dan hasil akhir mengikuti mayoritas (2 dari 3).
"""
    )

st.space("small")
disclaimer()
