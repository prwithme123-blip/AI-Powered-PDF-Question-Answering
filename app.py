import streamlit as st
import fitz
from google import genai
import os

st.set_page_config(page_title="PDF Insight | AI Document Assistant", page_icon="📄", layout="wide")

st.markdown("""
<style>
.main {background:#f7f8fc;}
.block-container {padding-top:2rem;max-width:1150px;}
.hero {padding:24px 28px;border-radius:18px;background:linear-gradient(120deg,#14213d,#315c9b);color:white;margin-bottom:20px;}
.hero h1 {color:white;margin:0;font-size:2rem;}
.hero p {color:#e5edff;margin:8px 0 0;}
.answer {background:#eef5ff;padding:18px;border-left:4px solid #356ac3;border-radius:10px;}
</style>
<div class="hero"><h1>📄 PDF Insight</h1><p>Your AI-powered document question answering assistant</p></div>
""", unsafe_allow_html=True)

def extract_pdf(uploaded_file):
    doc = fitz.open(stream=uploaded_file.getvalue(), filetype="pdf")
    pages = []
    for page_number, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            pages.append({"page": page_number, "text": text})
    return pages

def build_context(pages, question, limit=12000):
    # Keep page labels so the model can cite where information came from.
    sections = []
    used = 0
    for item in pages:
        section = f"[Page {item['page']}]\n{item['text']}"
        if used + len(section) > limit:
            section = section[:max(0, limit-used)]
        if section:
            sections.append(section)
            used += len(section)
        if used >= limit:
            break
    return "\n\n".join(sections)

def ask_gemini(api_key, question, context, history):
    client = genai.Client(api_key=api_key)
    previous = ""
    for turn in history[-4:]:
        previous += f"\nPrevious question: {turn['question']}\nPrevious answer: {turn['answer']}\n"
    prompt = f"""You are PDF Insight, a careful document question-answering assistant.
Answer the user's question using ONLY the supplied PDF context.
If the answer is not present in the context, clearly say: "I couldn't find this information in the uploaded PDF."
Do not invent facts. Be clear and concise. When possible, mention the page number(s).
For follow-up questions, use the previous conversation only to understand references; the PDF context remains the source of truth.

Previous conversation:
{previous}

PDF context:
{context}

User question: {question}

Answer:"""
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )
    return response.text or "The AI model returned an empty response."

if "pages" not in st.session_state:
    st.session_state.pages = []
    st.session_state.history = []
    st.session_state.file_name = ""

with st.sidebar:
    st.header("⚙️ AI settings")
    api_key = st.text_input("Gemini API key", type="password", help="Your key is used for this session. Do not share it or upload it to GitHub.")
    st.caption("Create a key in Google AI Studio. Keep it private.")
    st.divider()
    st.caption("Powered by Google Gemini and PyMuPDF.")

left, right = st.columns([1, 1.7], gap="large")
with left:
    st.subheader("1. Upload a PDF")
    uploaded = st.file_uploader("Choose a text-based PDF", type=["pdf"])
    if uploaded:
        try:
            pages = extract_pdf(uploaded)
            if not pages:
                st.error("No selectable text found. Scanned image-only PDFs need OCR.")
            else:
                if uploaded.name != st.session_state.file_name:
                    st.session_state.history = []
                st.session_state.pages = pages
                st.session_state.file_name = uploaded.name
                st.success(f"Ready: {uploaded.name}")
                st.metric("Pages containing text", len(pages))
                st.metric("Extracted characters", sum(len(p["text"]) for p in pages))
                with st.expander("Preview extracted text"):
                    st.write(pages[0]["text"][:1800])
        except Exception as exc:
            st.error(f"Could not read PDF: {exc}")

with right:
    st.subheader("2. Ask the AI about your PDF")
    if st.session_state.pages:
        question = st.text_input("Your question", placeholder="Summarize the main points of this document.")
        ask = st.button("✨ Generate AI answer", type="primary", use_container_width=True)
        if ask:
            if not api_key.strip():
                st.warning("Enter your Gemini API key in the left sidebar first.")
            elif not question.strip():
                st.warning("Enter a question first.")
            else:
                try:
                    context = build_context(st.session_state.pages, question)
                    with st.spinner("Gemini is reading the PDF context and preparing an answer..."):
                        answer = ask_gemini(api_key.strip(), question.strip(), context, st.session_state.history)
                    st.session_state.history.append({"question": question.strip(), "answer": answer})
                except Exception as exc:
                    st.error(f"Gemini request failed: {exc}")
                    st.info("Check your API key, internet connection, API access and usage limits.")
        if st.session_state.history:
            for index, turn in enumerate(reversed(st.session_state.history), start=1):
                st.markdown(f"**Q{len(st.session_state.history)-index+1}. {turn['question']}**")
                st.markdown(f'<div class="answer">{turn["answer"]}</div>', unsafe_allow_html=True)
                st.divider()
            if st.button("Clear conversation"):
                st.session_state.history = []
                st.rerun()
    else:
        st.info("Upload a PDF to begin asking questions.")

st.markdown("---")
st.caption("PDF Insight uses Google Gemini for generative answers grounded in extracted PDF text. Always verify important details against the original document.")
