import streamlit as st
from deep_translator import GoogleTranslator
from src.translator import Translator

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

        st.subheader("📜 History")
        if st.session_state.history:
            for item in reversed(st.session_state.history[-5:]):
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
            target_language_name = st.selectbox(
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
        elif submitted:
            target_language = lang_dict[target_language_name]
            translator = Translator()

            with st.spinner("Detecting language and translating..."):
                source_language = translator.detect_language(text)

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

            st.success(f"Đã dịch từ **{source_language}** sang **{target_language_name}**")
            st.code(translated_text, language=None)
            st.session_state.history.append({
                "src": source_language,
                "tgt": target_language_name,
                "source_text": text,
                "translated_text": translated_text,
            })


def _homepage():
    st.title("🌐 Spell Checker & Translator")
    st.caption("Application to correct spelling and translate text")

    tab_spell, tab_translate = st.tabs(["📝 Spell Checker", "🔄 Translation"])

    with tab_spell:
        st.info("🚧 Tính năng đang được cập nhật, vui lòng quay lại sau.")

    with tab_translate:
        _translate_tab()


def main():
    _initialize()
    _homepage()
    _render_sidebar()


if __name__ == "__main__":
    main()