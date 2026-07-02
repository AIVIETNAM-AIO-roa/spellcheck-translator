import tempfile
from io import BytesIO

import gtts
import streamlit as st
from deep_translator import GoogleTranslator
from gtts import gTTS

from src.detector import DetectLanguage
from src.spellcorrector import SpellCorrection

# ------------------- CONFIG -------------------
st.set_page_config(
    page_title="Spell Checker & Translator",
    page_icon="🌐",
    layout="centered",
    initial_sidebar_state="expanded",
)


# ------------------- HELPERS -------------------
@st.cache_data(show_spinner=False)
def get_langdict():
    """Cache of language list to avoid recalling API each rerun."""
    return GoogleTranslator().get_supported_languages(as_dict=True)


def run_spellcheck(text):
    with st.spinner("Checking and correcting..."):
        detect_lang = DetectLanguage()
        source_lang = detect_lang.detect_language(text)
        spellchecker = SpellCorrection()
        if source_lang not in spellchecker.languages():
            st.warning(f"Detected language {source_lang} is not supported. Only English is supported")
            return
        else:
            try:
                token_list = spellchecker.word_punct_tokenize(text)
                fixed_tokens = spellchecker.fix_typos(token_list)
                fixed_text = spellchecker.detokenize(fixed_tokens)
            except ValueError as e:
                st.error(f"❌ Error in translating: {e}")
                return
    st.success("Spelling corrected!")
    st.code(fixed_text, language=None)


def run_translation(lang_dict, target_lang, text):
    target_language = lang_dict[target_lang]
    detect_lang = DetectLanguage()

    with st.spinner("Detecting language and translating..."):
        source_language = detect_lang.detect_language(text)

        if source_language == target_language:
            st.warning("⚠️ The text is already in the target language, no need to translate.")
            return

        try:
            translated_text = GoogleTranslator(
                source_language, target_language
            ).translate(text)
        except ValueError as e:
            st.error(f"❌ Error in translating: {e}")
            return

    st.success(f"Translated from **{detect_lang(source_language)}** into **{detect_lang(target_language)}**")
    st.code(translated_text, language=None)
    st.session_state.history.append({
        "src": source_language,
        "tgt": target_language,
        "source_text": text,
        "translated_text": translated_text,
    })


def run_texttospeech(text, lang):
    with st.spinner("Đang tạo giọng đọc..."):
        tts = gTTS(text=text, lang=lang, slow=False)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            tts.save(fp.name)
            st.audio(fp.name, format="audio/mp3")


def _initialize():
    defaults = {
        "history": [],          # lưu lịch sử dịch trong phiên làm việc
        "last_translated": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _render_sidebar():
    with st.sidebar:
        st.header("ℹ️ INFO")
        st.write(
            "Simple translation and spelling correction tool, "
            "supporting multiple languages ​​thanks to Google Translate."
        )
        st.divider()

        st.subheader("📜 Translation history")
        if st.session_state.history:
            for item in reversed(st.session_state.history):
                with st.expander(f"{item['src']} → {item['tgt']}"):
                    st.caption("Original text")
                    st.write(item["source_text"])
                    st.caption("Translation")
                    st.write(item["translated_text"])
            if st.button("🗑️ Delete history", use_container_width=True):
                st.session_state.history = []
                st.rerun()
        else:
            st.caption("There are no translations in this session yet.")


def _spell_tab():
    with st.form("spell_checker_form"):
        text = st.text_area(
            "Enter the text to be checked",
            height=140,
            placeholder="Type or paste text here...",
        )
        submitted1 = st.form_submit_button("🔄 Check and correct", use_container_width=True)

    char_count = len(text) if text else 0
    st.caption(f"{char_count} chars")

    result_box = st.container(height=300, border=True)
    with result_box:
        if not text:
            st.info("✍️ Please enter the corpus to use this tab.")
        elif char_count < 3:
            st.info("✍️ The corpus must have 3 chars at leastast")
        elif submitted1:
            run_spellcheck(text)


def _translate_tab():
    lang_dict = get_langdict()
    lang_names = list(lang_dict)

    with st.form("translate_form"):
        text = st.text_area(
            "Enter the text to be translated:",
            height=140,
            placeholder="Type or paste text here...",
        )

        col1, col2 = st.columns([3, 1], vertical_alignment="bottom")
        with col1:
            target_lang = st.selectbox(
                "Target language",
                lang_names,
                index=lang_names.index("vietnamese") if "vietnamese" in lang_names else 0,
            )
        with col2:
            submitted = st.form_submit_button("🔄 Translate", use_container_width=True)

    char_count = len(text) if text else 0
    st.caption(f"{char_count} chars")

    result_box = st.container(height=220, border=True)
    with result_box:
        if not text:
            st.info("✍️ Please enter the corpus and choose the target language.")
            return
        elif char_count < 3:
            st.info("✍️ The corpus must have 3 chars at least")
        elif submitted:
            run_translation(lang_dict, target_lang, text)


def _texttospeech_tab():
    with st.form("text_to_speech"):
        text = st.text_area(
            "Enter the corpus to transform:",
            height=140,
            placeholder="Type or paste text here...",
        )
        submitted = st.form_submit_button("Generate speech")

    char_count = len(text) if text else 0
    if not text:
        st.warning("Please enter the corpus to use this tab.")
    elif char_count < 3:
        st.warning("The corpus must have 3 chars at least.")
    elif submitted:
        detector = DetectLanguage()
        lang = detector.detect_language(text)
        if lang not in gtts.lang.tts_langs():
            st.warning(f"Your {detector(lang)} corpus is not supported.")
        else:
            run_texttospeech(text, lang)


def _homepage():
    st.title("🌐 Spell Checker & Translator")
    st.caption("Application to correct spelling and translate text")

    tab_spell, tab_translate, tab_texttospeech = st.tabs(
        ["📝 Spell Checker", "🔄 Translation", "🔊 Text to Speech"]
    )

    with tab_spell:
        _spell_tab()

    with tab_translate:
        _translate_tab()

    with tab_texttospeech:
        _texttospeech_tab()


def main():
    _initialize()
    _homepage()
    _render_sidebar()


if __name__ == "__main__":
    main()