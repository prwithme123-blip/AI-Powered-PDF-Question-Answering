# PDF Insight — AI-Powered PDF Question Answering System

## Overview
PDF Insight is a Generative AI application. A user uploads a text-based PDF and asks questions in natural language. The application extracts text from the PDF and sends relevant document context to Google's Gemini model. Gemini generates a natural-language answer grounded in that context.

## Technologies
- Python
- Streamlit
- PyMuPDF (PDF text extraction)
- Google Gen AI Python SDK (`google-genai`)
- Gemini Flash model

## Run the project
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run: `pip install -r requirements.txt`
4. Run: `streamlit run app.py`
5. Open the local address shown in the terminal.
6. Create a Gemini API key at https://aistudio.google.com/app/apikey
7. Enter the API key in the application's left sidebar.
8. Upload a text-based PDF, enter a question and click **Generate AI answer**.

## Files
- `app.py`: complete Streamlit application
- `dataset.json`: sample evaluation questions
- `requirements.txt`: required Python packages
- `Project_Report.pdf`: report draft; replace screenshot placeholders with genuine screenshots after testing

## Important
- Keep your API key private. Do not paste it into source code or commit it to GitHub.
- This prototype extracts selectable PDF text. Scanned image-only PDFs require OCR.
- The app sends extracted PDF text to the Gemini API to generate answers. Avoid uploading confidential documents.
- Answers can be incorrect; verify important details against the original PDF.
