# app.py
import streamlit as st
from PIL import Image
import pytesseract
import openai
from pdf2image import convert_from_bytes

# ---- Streamlit App Title ----
st.set_page_config(page_title="AI Study Assistant")
st.title("📚 AI Study Assistant")
st.write("Upload study materials and I will generate flashcards and quizzes for you!")

# ---- OpenAI API Key ----
# Option 1: Using Streamlit Secrets (recommended)
# Add this in Streamlit Secrets: OPENAI_API_KEY="your_api_key_here"
openai.api_key = st.secrets["OPENAI_API_KEY"]

# ---- File Uploader ----
uploaded_file = st.file_uploader(
    "Upload a PDF or image (png, jpg, jpeg)", 
    type=["png","jpg","jpeg","pdf"]
)

# ---- Extract Text Function ----
def extract_text(file):
    if file.type == "application/pdf":
        # Convert PDF to images
        pages = convert_from_bytes(file.read())
        text = ""
        for page in pages:
            text += pytesseract.image_to_string(page)
        return text
    else:
        # Image file
        image = Image.open(file)
        text = pytesseract.image_to_string(image)
        return text

# ---- Flashcard Generation Function ----
def generate_flashcards(text, num=5):
    prompt = f"""
    Generate {num} concise flashcards (question and answer) from the following text.
    Format as:
    Q: question
    A: answer

    Text: {text}
    """
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role":"user", "content":prompt}],
        temperature=0.5,
    )
    return response['choices'][0]['message']['content']

# ---- Quiz Generation Function ----
def generate_quiz(flashcards_text):
    prompt = f"""
    Turn the following flashcards into a multiple-choice quiz with 4 options each. 
    Indicate the correct answer.

    {flashcards_text}
    """
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role":"user", "content":prompt}],
        temperature=0.5,
    )
    return response['choices'][0]['message']['content']

# ---- Main App Logic ----
if uploaded_file:
    st.success("File uploaded successfully!")
    with st.spinner("Extracting text..."):
        extracted_text = extract_text(uploaded_file)
    st.text_area("Extracted Text", extracted_text, height=200)

    if st.button("Generate Flashcards"):
        with st.spinner("Generating flashcards..."):
            flashcards = generate_flashcards(extracted_text)
        st.subheader("Flashcards")
        st.text_area("Flashcards", flashcards, height=300)

        if st.button("Generate Quiz"):
            with st.spinner("Generating quiz..."):
                quiz = generate_quiz(flashcards)
            st.subheader("Quiz")
            st.text_area("Quiz", quiz, height=400)
