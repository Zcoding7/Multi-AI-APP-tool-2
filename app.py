import html
import io
import streamlit as st
from groq_vision import explain_image, is_safe

CHAT_CSS = """
<style>
.wrap {
    max-height: 450px;
    overflow-y: auto;
    padding-right: 6px;
}
.card {
    border: 1px solid #e6e6e6;
    background: white;
    border-radius: 10px;
    padding: 14px 16px;
    margin: 10px 0;
}
.q {
    font-weight: 700;
    color: #0a6ebd;
    margin-bottom: 8px;
}
.a {
    white-space: pre-wrap;
    color: #333;
    line-height: 1.5;
}
</style>
"""

def export_txt(history) -> io.BytesIO:
    lines = []
    for i, qa in enumerate(history, 1):
        lines.append(f"Q{i}: {qa['question']}\nA{i}: {qa['answer']}")
    return io.BytesIO("\n\n".join(lines).encode("utf-8"))

def run_snap_and_explain():
    st.set_page_config(page_title="Snap & Explain", page_icon="📸", layout="centered")

    st.sidebar.header("⚙️ Settings")
    default_key = ""
    try:
        default_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        default_key = ""

    user_api_key = st.sidebar.text_input(
        "Groq API Key",
        value=default_key,
        type="password"
    )

    st.title("📸 Snap & Explain")
    st.write("Upload a photo of your homework, diagram, or object, and get a friendly step-by-step explanation.")

    st.session_state.setdefault("history_se", [])

    c1, c2 = st.columns([1, 2])
    if c1.button("🧹 Clear", key="c_se"):
        st.session_state.history_se = []
        st.rerun()

    if st.session_state.history_se:
        c2.download_button(
            "📄 Export",
            export_txt(st.session_state.history_se),
            "Snap_and_Explain_Answers.txt",
            "text/plain"
        )

    with st.form("se_form"):
        photo = st.file_uploader("Upload a photo (homework, diagram or object):", type=["png", "jpg", "jpeg"])
        q = st.text_area("Your question:", height=100, placeholder="Example: Solve this step by step.")
        go = st.form_submit_button("Explain", type="primary", use_container_width=True)

    if go:
        if photo is None:
            st.warning("⚠️ Upload a photo first.")
        elif not q.strip():
            st.warning("⚠️ Type a question about your photo.")
        else:
            ok, reason = is_safe(q.strip(), custom_key=user_api_key)
            if not ok:
                st.error(f"⚠️ Question blocked by the safety check ({reason}). Ask about homework, a diagram or an object.")
            else:
                with st.spinner("Looking at your photo..."):
                    ans, err = explain_image(photo.getvalue(), q.strip(), custom_key=user_api_key)
                if err:
                    st.error(err)
                else:
                    st.session_state.history_se.insert(0, {
                        "question": q.strip(),
                        "answer": ans,
                        "photo": photo.getvalue()
                    })
                    st.rerun()

    if not st.session_state.history_se:
        return

    st.image(st.session_state.history_se[0]["photo"], caption="Latest photo", width=300)
    st.markdown(CHAT_CSS, unsafe_allow_html=True)

    cards = []
    for i, qa in enumerate(st.session_state.history_se, 1):
        safe_q = html.escape(qa["question"])
        safe_a = html.escape(qa["answer"])
        cards.append(f'<div class="card"><div class="q">Q{i}: {safe_q}</div><div class="a">{safe_a}</div></div>')

    st.markdown('<div class="wrap">' + "".join(cards) + "</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    run_snap_and_explain()
