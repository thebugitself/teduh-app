<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/teduh-header-dark.png">
    <img src="assets/brand/teduh-header.png" alt="Teduh" width="260">
  </picture>
</p>

# Teduh: ruang kecil untuk mengecek kabar pikiranmu

Aplikasi klasifikasi risiko depresi mahasiswa. Seperti berteduh sejenak dari panas dan hujan, **Teduh** mengajak mahasiswa berhenti sebentar untuk mengecek kondisi pikirannya.

Aplikasi web ini dibangun dengan **Streamlit**. Tiga model machine learning (**Random Forest**, **Decision Tree**, dan **Logistic Regression**)
memprediksi bersamaan, lalu hasil akhirnya ditentukan dengan **voting mayoritas**:
kalau minimal 2 dari 3 model melihat tanda depresi, hasilnya *terindikasi depresi*.

> Teduh adalah alat bantu skrining, **bukan diagnosis** dan bukan pengganti psikolog.

## Fitur

- **Tes mandiri**: kuis 6 pertanyaan, satu pertanyaan per layar. Hasilnya berupa
  keputusan voting, suara tiap model, probabilitas, dan saran singkat.
- **Prediksi massal**: unggah file CSV/XLSX berisi banyak mahasiswa, lalu unduh
  hasilnya (CSV/Excel). Panduan format dan template tersedia di aplikasi. Kalau file
  memuat kolom `Depression`, akurasi voting dan tiap model dihitung pada file tersebut.
- **Perbandingan model**: akurasi, precision, recall, F1, ROC-AUC, confusion matrix,
  kurva ROC, dan sebaran suara voting, dihitung ulang di aplikasi pada data uji.
- **Konversi mata uang**: pengguna mengisi biaya hidup dalam **Rupiah**. Sebelum masuk
  model, nilainya dikonversi ke **Taka (BDT)** sesuai dataset, memakai kurs terbaru dari
  [open.er-api.com](https://open.er-api.com) (cache 12 jam, dengan kurs cadangan saat offline).

## Hasil evaluasi (data uji, 893 mahasiswa)

| Model | Akurasi | Precision | Recall | F1-score | ROC-AUC |
|---|---|---|---|---|---|
| Random Forest | 98,21% | 95,90% | 97,50% | 96,69% | 0,9968 |
| Decision Tree | 97,54% | 94,67% | 96,25% | 95,45% | 0,9911 |
| Logistic Regression | 96,53% | 91,30% | 96,25% | 93,71% | 0,9933 |
| **Voting mayoritas** (dipakai aplikasi) | 98,10% | 95,88% | 97,08% | 96,48% | 0,9815 |

## Dataset dan metode

- **Dataset**: [*Student Depression Detection Dataset*](https://data.mendeley.com/datasets/xn9cb5zpgg/2), 4.464 mahasiswa, 12 fitur, target
  `Depression` (Yes/No, 26,9% Yes).
- **Fitur terpilih** (mutual information ≥ 0,005): `Cost_without_study`, `CGPA`,
  `Health_condition`, `Relationship_status`, `Marital_status`, `friend_circle`.
- **Pra-pemrosesan**: one-hot encoding (`drop_first`), `StandardScaler` untuk fitur
  numerik, dan SMOTE pada data latih.
- **Pelatihan**: split 80/20 stratified (`random_state=42`), tuning `GridSearchCV`
  5-fold dengan metrik F1.
- **Keputusan akhir**: hard voting dari ketiga model (ambang 50% per model).

## Struktur folder

```
teduh/
├── streamlit_app.py          # entry point & navigasi
├── app_pages/
│   ├── beranda.py            # halaman utama
│   ├── tes.py                # tes mandiri (kuis)
│   ├── batch.py              # prediksi massal CSV/XLSX
│   └── perbandingan.py       # evaluasi & perbandingan model
├── utils/
│   ├── model.py              # preprocessing, prediksi, voting, evaluasi, validasi file
│   ├── currency.py           # kurs & konversi Rupiah ↔ Taka
│   ├── brand.py              # logo & favicon
│   ├── art.py                # ilustrasi SVG (pohon, awan, cuaca) & gaya CSS
│   ├── theme_watch.py        # sinkronkan ilustrasi & logo saat tema terang/gelap diganti
│   └── ui.py                 # komponen tampilan hasil
├── assets/brand/             # logo kit Teduh (logo, favicon, ikon, og-image)
├── models/                   # model terlatih (.joblib), scaler, urutan fitur
├── data/                     # Student_Depression_Dataset (.csv, .xlsx)
├── notebooks/Tubes_ML.ipynb  # EDA, preprocessing, pelatihan, evaluasi
├── .streamlit/config.toml    # tema & batas ukuran upload
├── requirements.txt          # dependensi aplikasi
└── requirements-notebook.txt # dependensi tambahan untuk notebook
```

## Menjalankan aplikasi

Membutuhkan **Python 3.12 atau lebih baru** (dikembangkan dengan Python 3.14).

```bash
git clone <url-repo-ini>
cd teduh
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Aplikasi terbuka di `http://localhost:8501`.

> Versi `scikit-learn` dikunci di `requirements.txt` karena file `.joblib` hanya bisa
> dimuat dengan aman oleh versi scikit-learn yang sama dengan saat pelatihan.

## Melatih ulang model

```bash
pip install -r requirements-notebook.txt
cd notebooks
jupyter nbconvert --to notebook --execute --inplace Tubes_ML.ipynb
```

Notebook membaca `../data/Student_Depression_Dataset.csv` dan menyimpan model ke
`../models/`. Semua `random_state` dikunci, sehingga hasilnya dapat direproduksi.

## Deploy ke Streamlit Community Cloud

1. Push repo ini ke GitHub.
2. Di [share.streamlit.io](https://share.streamlit.io), pilih repo, lalu isi *Main file
   path* dengan `streamlit_app.py`.
3. Dependensi diambil otomatis dari `requirements.txt`.

## Tim

| Nama | NIM |
|---|---|
|Akhdan Arif Prayoga|122140099 |
|Nasrullah Fathul Qoriib|122140162 |
|Annisa Salsabila|123140070 |
|Willy Syifa Luthfia|123140071 |