from typing import Any

import streamlit as st

from utils.currency import bdt_to_idr, get_rate, idr_to_bdt, rate_note, rupiah
from utils.model import CATEGORIES, CGPA_RANGE, COST_TRAIN_RANGE
from utils.art import growth_tree, md_bold
from utils.ui import disclaimer, render_result

RATE = get_rate()

# Each question maps to one model feature. Choice questions use the dataset's
# canonical values as options, shown with Indonesian labels and a short hint.
QUESTIONS: list[dict[str, Any]] = [
    {
        "feature": "friend_circle",
        "icon": ":material/diversity_3:",
        "title": "Kamu punya teman dekat yang bisa diajak cerita?",
        "hint": "Teman yang bisa kamu ajak ngobrol, nongkrong, atau mintai tolong saat butuh.",
        "captions": {
            "Yes": "Ada, dan kami cukup sering ketemu atau saling kabar",
            "No": "Belum ada, aku lebih sering sendirian",
        },
    },
    {
        "feature": "Relationship_status",
        "icon": ":material/favorite:",
        "title": "Gimana kisah asmaramu sekarang?",
        "hint": "Pilih saja yang paling mendekati, nggak perlu terlalu dipikirkan.",
        "captions": {
            "Single": "Lagi nggak pacaran, dan itu nggak apa-apa",
            "In a Relationship": "Lagi menjalin hubungan dengan seseorang",
            "Complicated": "Hubungannya sedang naik-turun atau belum jelas",
        },
    },
    {
        "feature": "Marital_status",
        "icon": ":material/home_work:",
        "title": "Apa status pernikahanmu?",
        "hint": "Yang tercatat secara resmi saat ini.",
        "captions": {
            "Unmarried": "Belum pernah menikah",
            "Married": "Sudah menikah dan masih bersama pasangan",
            "Separated": "Pernah menikah, sekarang sudah berpisah",
        },
    },
    {
        "feature": "Health_condition",
        "icon": ":material/health_metrics:",
        "title": "Gimana kondisi badanmu akhir-akhir ini?",
        "hint": "Coba ingat-ingat beberapa bulan terakhir.",
        "captions": {
            "Good": "Fit, jarang sakit, dan energiku cukup buat kuliah",
            "Normal": "Sesekali kurang fit, tapi aktivitas tetap jalan",
            "Abnormal": "Lumayan sering sakit atau ada keluhan yang mengganggu",
            "Critical": "Sedang punya kondisi kesehatan serius atau penyakit kronis",
        },
    },
    {
        "feature": "CGPA",
        "icon": ":material/school:",
        "title": "Berapa IPK kamu sekarang?",
        "hint": "Skala 0,00–4,00. Ingat, angka ini bukan ukuran nilai dirimu. Mahasiswa baru "
        "boleh isi IP semester pertama.",
    },
    {
        "feature": "Cost_without_study",
        "icon": ":material/savings:",
        "title": "Kira-kira berapa biaya hidupmu sebulan?",
        "hint": (
            "Isi dalam **Rupiah**, di luar biaya kuliah: makan, kos, transport, dan "
            "kebutuhan rutin lain. Karena model belajar dari data mahasiswa Bangladesh, "
            f"angkanya otomatis dikonversi ke Taka ({rate_note(RATE)})."
        ),
    },
]
N = len(QUESTIONS)

# Step 0 is the welcome screen, steps 1..N are questions, N+1 is the result.
st.session_state.setdefault("quiz_step", 0)
st.session_state.setdefault("answers", None)


def key_for(feature: str) -> str:
    return f"q_{feature}"


def go(step: int) -> None:
    st.session_state.quiz_step = step


def finish() -> None:
    answers = {q["feature"]: st.session_state[key_for(q["feature"])] for q in QUESTIONS}
    # The user typed Rupiah; the model expects Taka like the training data.
    answers["Cost_idr"] = answers["Cost_without_study"]
    answers["Cost_without_study"] = idr_to_bdt(answers["Cost_idr"], RATE)
    st.session_state.answers = answers
    st.session_state.quiz_step = N + 1


def restart() -> None:
    for q in QUESTIONS:
        st.session_state.pop(key_for(q["feature"]), None)
    st.session_state.answers = None
    st.session_state.quiz_step = 1


def question_widget(q: dict, key: str):
    """Render the input for one question and return its current value."""
    feature = q["feature"]
    if feature in CATEGORIES:
        options = list(CATEGORIES[feature])
        return st.radio(
            q["title"],
            options,
            index=None,
            key=key,
            format_func=lambda o: CATEGORIES[feature][o],
            captions=[q["captions"][o] for o in options],
            label_visibility="collapsed",
            persist_state="session",
        )
    if feature == "CGPA":
        return st.number_input(
            q["title"],
            min_value=CGPA_RANGE[0],
            max_value=CGPA_RANGE[1],
            value=None,
            step=0.01,
            format="%.2f",
            placeholder="Misalnya 3,45",
            key=key,
            icon=":material/school:",
            label_visibility="collapsed",
            persist_state="session",
        )
    return st.number_input(
        q["title"],
        min_value=0,
        max_value=1_000_000_000,
        value=None,
        step=100_000,
        placeholder="Misalnya 1500000",
        key=key,
        icon=":material/payments:",
        label_visibility="collapsed",
        persist_state="session",
    )


step = st.session_state.quiz_step

# ---- Welcome ---------------------------------------------------------------- #
if step == 0:
    st.html(
        '<div class="td-rise" style="text-align:center">'
        '<div class="td-eyebrow">Tes mandiri</div>'
        '<div class="td-title" style="font-size:2.3rem;margin:.5rem 0 .4rem">'
        "Hai, gimana kabarmu hari ini?</div>"
        '<p class="td-sub" style="max-width:560px;margin:0 auto">Kuliah itu seru, tapi '
        "kadang juga bikin capek. Jawab beberapa pertanyaan singkat. Tiap jawaban "
        "menumbuhkan satu daun, dan di akhir kamu akan melihat <b>cuaca hatimu</b>.</p></div>"
    )
    st.html(growth_tree(0, -1, N))
    st.html(
        '<div style="display:flex;flex-wrap:wrap;gap:.5rem;justify-content:center">'
        f'<span class="td-chip leaf">Cuma ±1 menit, {N} pertanyaan</span>'
        '<span class="td-chip warm">Tidak disimpan</span>'
        '<span class="td-chip">Tanpa benar-salah</span></div>'
    )
    st.space("small")
    with st.container(horizontal_alignment="center"):
        st.button(
            "Yuk, tanam daun pertama",
            type="primary",
            icon=":material/arrow_forward:",
            icon_position="right",
            on_click=go,
            args=(1,),
            key="start",
        )
    st.space("medium")
    disclaimer()
    st.stop()

# ---- Result ------------------------------------------------------------------ #
if step > N and st.session_state.answers:
    render_result(st.session_state.answers)
    with st.container(horizontal=True, vertical_alignment="center"):
        st.button(
            "Ulangi tes", icon=":material/restart_alt:", on_click=restart, key="restart"
        )
        st.page_link(
            "app_pages/beranda.py", label="Kembali ke beranda", icon=":material/home:"
        )
    st.space("small")
    disclaimer()
    st.stop()

# ---- One question per screen --------------------------------------------------- #
step = min(max(step, 1), N)
q = QUESTIONS[step - 1]
answered = sum(st.session_state.get(key_for(x["feature"])) is not None for x in QUESTIONS)
CHEERS = [
    "Pelan-pelan saja, ya.",
    "Daun pertama sudah tumbuh.",
    "Pohonmu mulai rimbun.",
    "Sudah setengah jalan, kamu hebat.",
    "Tinggal sedikit lagi.",
    "Satu daun terakhir!",
]

st.html(growth_tree(answered, step - 1, N))
st.html(
    f'<p class="td-sub" style="text-align:center;margin-top:-4px">{CHEERS[step - 1]}</p>'
)

with st.container(key="qcard"):
    st.html(
        '<div style="display:flex;gap:16px;align-items:flex-start">'
        f'<div class="td-qnum" aria-hidden="true">{step:02d}</div><div>'
        f'<div class="td-eyebrow">Pertanyaan {step} dari {N}</div>'
        f'<div class="td-title">{q["title"]}</div>'
        f'<p class="td-sub">{md_bold(q["hint"])}</p></div></div>'
    )
    value = question_widget(q, key_for(q["feature"]))
    if q["feature"] == "Cost_without_study" and value is not None:
        bdt = idr_to_bdt(value, RATE)
        note = f"{rupiah(value)} ≈ {bdt:,.0f} Taka".replace(",", ".")
        if bdt > COST_TRAIN_RANGE[1]:
            note += (
                f". Angka ini di atas kisaran data latih (sampai ±"
                f"{rupiah(bdt_to_idr(COST_TRAIN_RANGE[1], RATE))}), jadi hasilnya bisa "
                "kurang tepat."
            )
        st.caption(f":material/currency_exchange: {note}")

with st.container(
    horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"
):
    st.button(
        "Kembali",
        icon=":material/arrow_back:",
        type="tertiary",
        on_click=go,
        args=(step - 1,),
        key="prev",
    )
    if value is None:
        st.caption("Pilih jawabanmu dulu, ya")
    if step < N:
        st.button(
            "Lanjut",
            icon=":material/arrow_forward:",
            icon_position="right",
            type="primary",
            on_click=go,
            args=(step + 1,),
            disabled=value is None,
            key="next",
        )
    else:
        st.button(
            "Lihat cuaca hatiku",
            icon=":material/partly_cloudy_day:",
            icon_position="right",
            type="primary",
            on_click=finish,
            disabled=value is None,
            key="finish",
        )
