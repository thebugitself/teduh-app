import streamlit as st

from utils.art import inject_css
from utils.brand import FAVICON, header_logo
from utils.model import load_artifacts
from utils.theme_watch import theme_watcher

st.set_page_config(
    page_title="Teduh: cek kabar pikiranmu",
    page_icon=str(FAVICON),
    layout="centered",
)
header_logo()
inject_css()
theme_watcher()

load_artifacts()

page = st.navigation(
    [
        st.Page(
            "app_pages/beranda.py",
            title="Beranda",
            icon=":material/home:",
            default=True,
            help="Penjelasan singkat aplikasi, cara kerja model, dan menu yang tersedia.",
        ),
        st.Page(
            "app_pages/tes.py",
            title="Tes mandiri",
            icon=":material/quiz:",
            help="Jawab 6 pertanyaan singkat. Ketiga model memprediksi, lalu hasil "
            "akhirnya ditentukan lewat voting mayoritas.",
        ),
        st.Page(
            "app_pages/batch.py",
            title="Prediksi massal",
            icon=":material/upload_file:",
            help="Unggah file CSV/XLSX berisi banyak mahasiswa sekaligus, lalu unduh "
            "hasil klasifikasinya. Panduan format file ada di halaman ini.",
        ),
        st.Page(
            "app_pages/perbandingan.py",
            title="Perbandingan model",
            icon=":material/leaderboard:",
            help="Akurasi, precision, recall, F1, ROC-AUC, confusion matrix, dan kurva "
            "ROC ketiga model serta hasil voting-nya, dihitung ulang pada data uji.",
        ),
    ],
    position="top",
)
page.run()
