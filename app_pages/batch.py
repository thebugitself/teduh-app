import altair as alt
import pandas as pd
import streamlit as st

from utils.art import banner, section

from utils.model import (
    ALL_NAMES,
    CATEGORIES,
    LABELS,
    MAX_BATCH_ROWS,
    MODEL_NAMES,
    TARGET,
    THRESHOLD,
    predict_all,
    read_upload,
    score_all,
    template_frame,
    to_excel_bytes,
    label_for,
    validate_batch,
    verdict,
    vote,
)
from utils.currency import bdt_to_idr, get_rate, idr_to_bdt, rate_note, rupiah
from utils.ui import disclaimer, pct

RATE = get_rate()
COST_BDT_COL = "Biaya (Taka, dipakai model)"

LABEL_COLORS = ["orange", "green"]
BATCH_RULE = (
    "Setiap mahasiswa dinilai oleh tiga model (Random Forest, Decision Tree, dan "
    "Logistic Regression). Hasil akhirnya mengikuti suara terbanyak, minimal 2 dari 3."
)
MAX_ROWS_TXT = f"{MAX_BATCH_ROWS:,}".replace(",", ".")


@st.cache_data(max_entries=20)
def load_file(name: str, data: bytes) -> pd.DataFrame:
    return read_upload(name, data)


def spec_table() -> pd.DataFrame:
    def opts(col: str) -> str:
        return ", ".join(CATEGORIES[col])

    return pd.DataFrame(
        [
            [
                "Cost_without_study",
                "Angka ≥ 0",
                "Biaya hidup per bulan di luar biaya kuliah, dalam Rupiah "
                "(atau Taka, sesuai pilihan mata uang)",
                "1500000",
            ],
            ["CGPA", "Angka 0–4", "IPK kumulatif (titik atau koma desimal)", "3.43"],
            ["Health_condition", "Teks", opts("Health_condition"), "Normal"],
            ["Relationship_status", "Teks", opts("Relationship_status"), "Single"],
            ["Marital_status", "Teks", opts("Marital_status"), "Unmarried"],
            ["friend_circle", "Teks", opts("friend_circle"), "Yes"],
        ],
        columns=["Kolom", "Tipe", "Isi / nilai yang diterima", "Contoh"],
    )


st.html(banner('batch'))
st.html(
    '<div class="td-rise" style="margin-top:18px">'
    '<div class="td-eyebrow">Cek banyak sekaligus</div>'
    '<div class="td-title" style="font-size:2.2rem;margin:.4rem 0 .2rem">Bantu lebih banyak teman sekaligus</div></div>'
)
st.markdown(
    "Untuk konselor, dosen wali, atau pengurus organisasi kemahasiswaan. Unggah data "
    "beberapa mahasiswa dalam satu file, dan Teduh akan membantu menandai siapa saja "
    "yang mungkin butuh perhatian lebih. Hasilnya bisa kamu unduh untuk ditindaklanjuti "
    "dengan obrolan yang hangat."
)
st.caption(
    ":material/lock: File hanya diproses di sesi ini dan tidak disimpan di server. "
    "Pastikan kamu sudah mendapat izin dari pemilik data."
)

section("1 · Siapkan file")
st.markdown(
    "Paling gampang, unduh template di bawah lalu isi datanya. Penjelasan lengkap tiap "
    "kolom ada di panduan."
)
template = template_frame()
# The bundled example is in Taka; show it in Rupiah, rounded to thousands.
template["Cost_without_study"] = (
    (bdt_to_idr(template["Cost_without_study"].astype(float), RATE) / 1000)
    .round()
    .astype(int)
    * 1000
)
with st.container(horizontal=True):
    st.download_button(
        "Template Excel",
        to_excel_bytes(template),
        file_name="template_teduh.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        icon=":material/download:",
        on_click="ignore",
    )
    st.download_button(
        "Template CSV",
        template.to_csv(index=False).encode("utf-8"),
        file_name="template_teduh.csv",
        mime="text/csv",
        icon=":material/download:",
        on_click="ignore",
    )

section("2 · Unggah di sini")
currency = st.segmented_control(
    "Mata uang kolom biaya hidup (`Cost_without_study`) di file kamu",
    ["IDR", "BDT"],
    default="IDR",
    required=True,
    key="batch_currency",
    format_func=lambda c: {"IDR": "Rupiah (IDR)", "BDT": "Taka (BDT)"}[c],
    help="Pilih Rupiah untuk data mahasiswa Indonesia (dikonversi otomatis ke Taka "
    "sebelum dinilai model). Pilih Taka kalau kamu mengunggah dataset asli.",
)
st.caption(f":material/currency_exchange: {rate_note(RATE)}")
uploaded = st.file_uploader(
    "Unggah file data mahasiswa",
    type=["csv", "xlsx"],
    key="batch_file",
    help=f"Format CSV atau XLSX, maksimal 10 MB dan {MAX_ROWS_TXT} baris.",
)

with st.expander(
    "Panduan format file", icon=":material/menu_book:", expanded=False
):
    st.markdown(
        f"""
**Ketentuan umum**

- Format file **`.csv`** atau **`.xlsx`** (Excel), ukuran maksimal **10 MB**, maksimal
  **{MAX_ROWS_TXT} baris** data.
- **Baris pertama adalah nama kolom (header)**, satu baris berikutnya = satu mahasiswa.
- Untuk Excel, data dibaca dari **sheet pertama**. Untuk CSV, pemisah `,` `;` atau tab
  dikenali otomatis. Simpan CSV dengan encoding UTF-8.
- Nama kolom **tidak peka huruf besar/kecil**, dan spasi atau garis bawah diabaikan
  (`cgpa`, `CGPA`, dan `Cgpa` sama saja; `Cost without study` = `Cost_without_study`).
- Urutan kolom bebas. Kolom lain seperti `Student_ID` atau `Nama` **boleh ada** dan akan
  ikut ditampilkan di hasil, tapi tidak dipakai model.
"""
    )
    st.markdown("**Kolom wajib (6 kolom)**")
    st.dataframe(spec_table(), hide_index=True, alt="Spesifikasi kolom wajib file unggahan")
    st.markdown(
        f"""
**Kolom opsional**

- `{TARGET}` berisi `Yes` / `No`: kondisi sebenarnya, kalau sudah diketahui. Kalau
  ada, Teduh akan menghitung **seberapa tepat** voting dan tiap model pada datamu.

**Catatan nilai**

- Nilai teks juga tidak peka huruf besar/kecil (`normal` = `Normal`). Beberapa padanan
  bahasa Indonesia diterima, misalnya `Ya`/`Tidak` untuk `friend_circle`, `Baik` / `Kritis`
  untuk `Health_condition`, dan `Menikah` / `Belum menikah` untuk `Marital_status`.
- `Cost_without_study` diisi dalam **Rupiah** (default). Teduh mengonversinya ke
  Taka dengan kurs terbaru sebelum dinilai model, karena model belajar dari data
  mahasiswa Bangladesh. Kalau datamu sudah dalam Taka (misalnya dataset asli), pilih
  **Taka (BDT)** di atas tombol unggah.
- Di data latih biaya hidupnya 0–32.000 Taka (±{rupiah(bdt_to_idr(32_000, RATE))}).
  Nilai di luar itu tetap diproses, tapi hasilnya kurang bisa diandalkan.
- Baris yang kosong atau nilainya tidak valid **dilewati**, dan alasannya ditampilkan
  beserta nomor barisnya di file.
"""
    )
    st.markdown("**Contoh isi file (sama dengan template)**")
    st.dataframe(template, hide_index=True, alt="Contoh isi file template")

if uploaded is None:
    disclaimer()
    st.stop()

try:
    raw = load_file(uploaded.name, uploaded.getvalue())
except Exception as exc:  # noqa: BLE001 - show any parse error to the user
    st.error(
        f"Maaf, file ini belum bisa dibaca ({exc}). Coba simpan ulang sebagai CSV UTF-8 "
        "atau Excel (.xlsx), atau mulai dari template.",
        icon=":material/error:",
    )
    st.stop()

if raw.empty:
    st.warning("Filenya masih kosong. Isi datanya dulu, lalu unggah lagi.", icon=":material/info:")
    st.stop()
if len(raw) > MAX_BATCH_ROWS:
    st.error(
        f"File berisi {len(raw)} baris, melebihi batas {MAX_ROWS_TXT} baris. "
        "Coba pecah jadi beberapa file yang lebih kecil, ya.",
        icon=":material/error:",
    )
    st.stop()

batch = validate_batch(raw)
if batch.missing_columns:
    st.error(
        "Kolom wajib tidak ditemukan: "
        + ", ".join(f"`{c}`" for c in batch.missing_columns)
        + ". Cek lagi nama kolomnya di panduan, atau mulai dari template.",
        title="Ada kolom yang belum ketemu",
        icon=":material/error:",
    )
    st.stop()

valid = batch.data
n_valid, n_invalid = len(valid), len(batch.errors)
# Model input: convert the cost column from Rupiah to Taka when needed.
model_input = valid.copy()
if currency == "IDR":
    model_input["Cost_without_study"] = idr_to_bdt(valid["Cost_without_study"], RATE)

section("3 · Lihat hasilnya")
if n_valid:
    probas = predict_all(model_input)
    voted = vote(probas)
    n_pos = int(voted["Hasil"].sum())
    m1, m2, m3 = st.columns(3)
    m1.metric("Mahasiswa diproses", n_valid, border=True, height="stretch")
    m2.metric("Mungkin butuh perhatian", n_pos, border=True, height="stretch")
    m3.metric("Baris dilewati", n_invalid, border=True, height="stretch")
    if n_pos:
        st.caption(
            f":material/favorite: {n_pos} dari {n_valid} mahasiswa ({pct(n_pos / n_valid)}) "
            "terindikasi depresi. Sapa mereka dengan lembut: tawarkan telinga untuk "
            "mendengar, bukan label."
        )

if n_invalid:
    with st.expander(
        f"{n_invalid} baris dilewati karena datanya belum lengkap atau tidak sesuai",
        icon=":material/info:",
    ):
        st.dataframe(batch.errors, hide_index=True, alt="Daftar baris yang tidak valid")

if not n_valid:
    st.warning(
        "Belum ada baris yang bisa diproses. Cek daftar di atas untuk tahu apa yang "
        "perlu diperbaiki.",
        icon=":material/info:",
    )
    st.stop()

# ---- Result table ---------------------------------------------------------- #
n_models = len(MODEL_NAMES)
result = valid.copy()
result.insert(0, "Baris", result.index + 2)
if currency == "IDR":
    cost_pos = list(result.columns).index("Cost_without_study") + 1
    result.insert(cost_pos, COST_BDT_COL, model_input["Cost_without_study"].round(0))
for m in MODEL_NAMES:
    result[m] = (probas[m] > THRESHOLD).map(label_for)
result["Suara depresi"] = voted["Suara depresi"].map(lambda v: f"{v}/{n_models}")
result["Hasil akhir"] = voted["Suara depresi"].map(lambda v: verdict(int(v)).label)
result["Kesepakatan"] = voted["Suara depresi"].map(lambda v: verdict(int(v)).agreement)

st.caption(BATCH_RULE)
show_proba = st.toggle("Tampilkan angka probabilitas tiap model", key="batch_show_proba")
if show_proba:
    for m in MODEL_NAMES:
        result[f"P({m})"] = probas[m]

badge_cols = [*MODEL_NAMES, "Hasil akhir"]
view = result.assign(**{c: result[c].map(lambda r: [r]) for c in badge_cols})
st.dataframe(
    view,
    hide_index=True,
    column_config={
        "Baris": st.column_config.NumberColumn(help="Nomor baris di file asli", format="%d"),
        COST_BDT_COL: st.column_config.NumberColumn(
            format="%d", help=f"Hasil konversi dari Rupiah. {rate_note(RATE)}"
        ),
        **{
            c: st.column_config.MultiselectColumn(
                c, options=LABELS, color=LABEL_COLORS, help=f"Suara dari model {c}"
            )
            for c in MODEL_NAMES
        },
        "Hasil akhir": st.column_config.MultiselectColumn(
            "Hasil akhir",
            options=LABELS,
            color=LABEL_COLORS,
            pinned=True,
            help="Hasil voting mayoritas dari 3 model",
        ),
        "Suara depresi": st.column_config.TextColumn(
            help="Berapa model yang melihat tanda depresi"
        ),
        **{
            f"P({m})": st.column_config.ProgressColumn(
                format="percent", min_value=0.0, max_value=1.0
            )
            for m in MODEL_NAMES
            if show_proba
        },
    },
    alt="Hasil voting dan suara tiap model untuk setiap mahasiswa",
)

with st.container(horizontal=True):
    st.download_button(
        "Unduh hasil (CSV)",
        result.to_csv(index=False).encode("utf-8"),
        file_name="hasil_teduh.csv",
        mime="text/csv",
        icon=":material/download:",
        type="primary",
        on_click="ignore",
    )
    st.download_button(
        "Unduh hasil (Excel)",
        to_excel_bytes(result, sheet="Hasil"),
        file_name="hasil_teduh.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        icon=":material/download:",
        on_click="ignore",
    )

# ---- Vote distribution ----------------------------------------------------- #
section("Seberapa kompak ketiga model?")
split_order = [f"{v} dari {n_models}" for v in range(n_models, -1, -1)]
dist = (
    voted["Suara depresi"]
    .value_counts()
    .reindex(range(n_models + 1), fill_value=0)
    .rename_axis("v")
    .reset_index(name="Jumlah")
    .assign(
        **{
            "Suara depresi": lambda d: d["v"].map(lambda v: f"{v} dari {n_models}"),
            "Hasil akhir": lambda d: d["v"].map(lambda v: verdict(int(v)).label),
        }
    )
)
st.altair_chart(
    alt.Chart(dist)
    .mark_bar(cornerRadiusEnd=4)
    .encode(
        x=alt.X("Suara depresi:N", sort=split_order, title="Model yang melihat tanda depresi",
                axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Jumlah:Q", title="Jumlah mahasiswa", axis=alt.Axis(format="d", tickMinStep=1)),
        color=alt.Color(
            "Hasil akhir:N",
            sort=LABELS,
            scale=alt.Scale(domain=LABELS, range=["#F0A04B", "#6E9A74"]),
            legend=alt.Legend(orient="top", title=None),
        ),
        tooltip=["Suara depresi:N", "Hasil akhir:N", "Jumlah:Q"],
    )
    .properties(height=300),
    alt="Jumlah mahasiswa per hasil voting, dari 3 dari 3 sampai 0 dari 3 model",
)
disagree = int(voted["Suara depresi"].between(1, n_models - 1).sum())
st.caption(
    f"{n_valid - disagree} mahasiswa diklasifikasikan bulat oleh ketiga model, "
    f"{disagree} lainnya diputuskan lewat suara mayoritas."
)

# ---- Accuracy on the uploaded file (only if it carries labels) -------------- #
section("Seberapa tepat di datamu?")
if not batch.has_label:
    st.caption(
        f"Kalau kondisi sebenarnya sudah diketahui, tambahkan kolom `{TARGET}` (Yes/No) "
        "untuk melihat seberapa tepat voting dan tiap model pada file ini."
    )
else:
    labels = batch.labels
    assert labels is not None
    labelled = labels.notna()
    eval_df = score_all(labels[labelled].astype(int), probas.loc[labelled])
    st.caption(
        f"Dihitung dari {int(labelled.sum())} baris yang punya label `{TARGET}` valid. "
        "Kalau file ini berisi data yang dipakai saat pelatihan (misalnya dataset asli), "
        "akurasinya akan terlihat lebih tinggi dari kenyataan. Akurasi yang adil ada di "
        "halaman *Perbandingan model*."
    )
    st.dataframe(
        eval_df,
        hide_index=True,
        column_config={
            c: st.column_config.NumberColumn(format="percent")
            for c in eval_df.columns
            if c != "Model"
        },
        alt="Metrik evaluasi voting dan ketiga model pada file yang diunggah",
    )
    long = eval_df.melt("Model", var_name="Metrik", value_name="Nilai")
    st.altair_chart(
        alt.Chart(long)
        .mark_bar()
        .encode(
            x=alt.X("Metrik:N", title=None, sort=list(eval_df.columns[1:])),
            y=alt.Y("Nilai:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%")),
            xOffset=alt.XOffset("Model:N", sort=ALL_NAMES),
            color=alt.Color("Model:N", sort=ALL_NAMES, legend=alt.Legend(orient="top", title=None)),
            tooltip=["Model:N", "Metrik:N", alt.Tooltip("Nilai:Q", format=".2%")],
        )
        .properties(height=320),
        alt="Perbandingan metrik voting dan ketiga model pada file yang diunggah",
    )

disclaimer()
