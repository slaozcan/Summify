import streamlit as st
import fitz  # PyMuPDF
from openai import OpenAI
from gtts import gTTS
from io import BytesIO
from fpdf import FPDF


# --- 1. PDF OLUŞTURMA FONKSİYONU (En Başta Olmalı) ---
def create_summary_pdf(text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    # Türkçe karakter temizliği
    clean_text = text.replace('İ', 'I').replace('ı', 'i').replace('ş', 's').replace('Ş', 'S').replace('ğ', 'g').replace(
        'Ğ', 'G').replace('ü', 'u').replace('Ü', 'U').replace('ö', 'o').replace('Ö', 'O').replace('ç', 'c').replace('Ç',
                                                                                                                    'C')
    pdf.multi_cell(0, 10, txt=clean_text)
    return pdf.output(dest='S').encode('latin-1')


# --- 2. SAYFA AYARLARI VE BELLEK ---
st.set_page_config(page_title="Summify PRO", page_icon="📄", layout="wide")

if 'step' not in st.session_state: st.session_state.step = 1
if 'summary' not in st.session_state: st.session_state.summary = ""
if 'lang_code' not in st.session_state: st.session_state.lang_code = "tr"
if 'full_text' not in st.session_state: st.session_state.full_text = ""

# --- 3. SIDEBAR (DETAYLI AÇIKLAMA VE REHBER) ---
with st.sidebar:
    st.title("Summify Guide 📘")
    with st.expander("How to get API Key? / Nasıl Key Alınır?"):
        st.markdown("""
        1. [OpenAI Platform](https://platform.openai.com/) adresine git.
        2. Billing'e 5$ yükle.
        3. API Keys kısmından key oluştur ve buraya yapıştır.
        """)

    st.markdown("---")
    user_api_key = st.text_input("Enter OpenAI API Key:", type="password")

    # Sevdiğin Vizyon Notu
    st.info("""
    **Developer's Note / Geliştirici Notu:**

    BYOK (Bring Your Own Key) modeli teknik bir eşik gerektirse de sürdürülebilirlik ve veri gizliliği açısından maliyet şeffaflığı sağlar. İleride bunu bir üyelik sistemiyle (SaaS) kolaylaştırmayı planlıyorum.

    *While the BYOK model requires a technical threshold, it ensures cost transparency in terms of sustainability and data privacy. I plan to facilitate this with a membership system (SaaS) in the future.*
    """)

    if st.button("Reset Application 🔄"):
        st.session_state.clear()
        st.rerun()

# --- 4. GÖRSEL TASARIM (CSS) ---
st.markdown("""
    <style>
    .stApp { background: linear-gradient(135deg, #d1e9ff 0%, #f9e1f9 50%, #e0f7fa 100%); }
    .stButton>button { background-color: white; border-radius: 50px; font-weight: bold; width: 100%; border: 1px solid #ddd; color: black; }
    .window-popup { border: 2px solid #000; background-color: #f3ebf3; box-shadow: 8px 8px 0px rgba(0,0,0,0.2); margin: 20px auto; }
    .window-header { background-color: #7b8db1; height: 25px; border-bottom: 2px solid #000; }
    .window-content { padding: 40px; text-align: center; color: #000 !important; font-family: 'Courier New', Courier, monospace; font-size: 20px; font-weight: 900; }
    </style>
    """, unsafe_allow_html=True)


def show_popup(message):
    st.markdown(
        f"""<div class="window-popup"><div class="window-header"></div><div class="window-content">{message}</div></div>""",
        unsafe_allow_html=True)


# --- 5. UYGULAMA AKIŞI ---

if st.session_state.step == 1:
    st.markdown("<h2 style='text-align: center; color: black; margin-top: 50px;'>Add your file here 🖱️</h2>",
                unsafe_allow_html=True)
    uploaded_file = st.file_uploader("", type="pdf")
    if uploaded_file:
        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        st.session_state.full_text = "".join([page.get_text() for page in doc])
        st.session_state.step = 2
        st.rerun()

    # LOGO GERİ GELDİ
    st.markdown("""
        <div style='text-align: center; margin-top: 100px; color: black;'>
            <p style='letter-spacing: 2px;'>2026</p>
            <h1><b>SUMMIFY</b></h1>
            <p><b>YOUR SUMMARIZE TOOL</b></p>
        </div>
    """, unsafe_allow_html=True)

elif st.session_state.step == 2:
    target_lang = st.selectbox("Select Language:", ["Türkçe", "İngilizce", "Almanca"])
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Generate Audio 🎧"):
            if user_api_key:
                try:
                    client = OpenAI(api_key=user_api_key)
                    res = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role": "user",
                                                                                         "content": f"Summarize in {target_lang}: {st.session_state.full_text[:4000]}"}])
                    st.session_state.summary = res.choices[0].message.content
                    st.session_state.lang_code = {"Türkçe": "tr", "İngilizce": "en", "Almanca": "de"}[target_lang]
                    st.session_state.step = 3
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
            else:
                st.error("API Key required!")
    with col2:
        if st.button("Skip to get your pdf 📄"):
            st.session_state.summary = "Dokuman ozetlenmeden goruntuleniyor. (AI ozeti icin key giriniz.)"
            st.session_state.step = 3
            st.rerun()

elif st.session_state.step == 3:
    st.markdown("<h2 style='text-align: center;'>Your summary is ready!</h2>", unsafe_allow_html=True)
    st.info(st.session_state.summary)

    # PDF İNDİRME BUTONU
    if st.session_state.summary:
        pdf_data = create_summary_pdf(st.session_state.summary)
        st.download_button(label="Download Summary as PDF 📄", data=pdf_data, file_name="summify_summary.pdf",
                           mime="application/pdf")

    if "ozetlenmeden" not in st.session_state.summary:
        tts = gTTS(text=st.session_state.summary, lang=st.session_state.lang_code)
        audio_bytes = BytesIO()
        tts.write_to_fp(audio_bytes)
        st.audio(audio_bytes)

    if st.button("Download & Finish 📥"):
        show_popup("Your download is done successfully, good luck")
        st.balloons()

    if st.button("Back to Start 🔄"):
        st.session_state.step = 1
        st.session_state.summary = ""
        st.rerun()