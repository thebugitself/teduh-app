import streamlit as st

from utils.art import hero_scene, section, voting_explainer
from utils.model import VOTING, evaluate_test_set
from utils.ui import disclaimer, pct

result = evaluate_test_set()
accuracy = result["metrics"].set_index("Model").loc[VOTING, "Akurasi"]

# ---- Hero: a quiet hill and a tree to rest under ------------------------------ #
st.html(
    hero_scene(
        "Teduh · cek kabar pikiranmu",
        "Berhenti sebentar, berteduh dulu.",
        "Tugas numpuk, uang saku tipis, hubungan naik-turun... kadang semuanya "
        "diam-diam bikin lelah. Jawab **6 pertanyaan ringan**, lalu lihat seperti apa "
        "cuaca hatimu hari ini.",
    )
)
with st.container(horizontal=True, vertical_alignment="center", gap="medium"):
    if st.button(
        "Mulai berteduh, ±1 menit",
        type="primary",
        icon=":material/arrow_forward:",
        icon_position="right",
        key="home_start",
    ):
        st.switch_page("app_pages/tes.py")
    st.html(
        '<span class="td-chip leaf">Jawabanmu tidak disimpan</span>'
        '<span class="td-chip warm" style="margin-left:.4rem">Dinilai 3 model sekaligus</span>'
    )

st.space("medium")

# ---- Three pinned notes --------------------------------------------------------- #
section("Ada apa saja di sini?")
st.space("small")
c1, c2, c3 = st.columns(3, gap="medium")
with c1.container(key="pin-tes", height="stretch"):
    st.markdown("### :material/potted_plant: Tes mandiri")
    st.markdown("Satu pertanyaan per layar. Tiap jawaban menumbuhkan satu daun di pohonmu.")
    st.space("stretch")
    st.page_link("app_pages/tes.py", label="Coba sekarang", icon=":material/arrow_forward:")
with c2.container(key="pin-batch", height="stretch"):
    st.markdown("### :material/forest: Untuk banyak teman")
    st.markdown("Konselor atau dosen wali bisa unggah CSV/Excel dan unduh hasilnya.")
    st.space("stretch")
    st.page_link("app_pages/batch.py", label="Unggah file", icon=":material/arrow_forward:")
with c3.container(key="pin-akurat", height="stretch"):
    st.markdown(f"### :material/target: {pct(accuracy)} tepat")
    st.markdown(
        f"Diuji pada {result['n_test']} mahasiswa yang belum pernah dilihat model."
    )
    st.space("stretch")
    st.page_link(
        "app_pages/perbandingan.py", label="Lihat detailnya", icon=":material/arrow_forward:"
    )

st.space("large")

# ---- How it works: clouds that vote --------------------------------------------- #
section("Gimana cara kerjanya?")
st.html(
    '<div class="td-steps">'
    '<div class="td-step"><div class="n">1</div><b>Kamu bercerita</b>'
    "<span>Tentang pertemanan, hubungan, kesehatan, IPK, dan biaya hidup.</span></div>"
    '<div class="td-step"><div class="n">2</div><b>Tiga awan menilai</b>'
    "<span>Tiap model jadi satu awan: hujan kalau melihat tanda depresi, cerah kalau tidak.</span></div>"
    '<div class="td-step"><div class="n">3</div><b>Suara terbanyak</b>'
    "<span>Kalau minimal 2 dari 3 awan hujan, hasilnya <i>terindikasi depresi</i>.</span></div>"
    "</div>"
)
st.html(f'<div style="margin-top:14px">{voting_explainer()}</div>')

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
