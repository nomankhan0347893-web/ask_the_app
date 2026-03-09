# ==============================
# Import Libraries
# ==============================
import streamlit as st
import PyPDF2
import os
from openai import OpenAI

# ==============================
# Page Configuration
# ==============================
st.set_page_config(
    page_title="AI PDF Study Assistant",
    page_icon="📄",
    layout="wide"
)

# ==============================
# Sidebar API Key
# ==============================
st.sidebar.title("🔑 API Configuration")
api_key = st.sidebar.text_input("Enter OpenAI API Key", type="password")

if not api_key:
    st.warning("Please enter your OpenAI API key.")
    st.stop()

client = OpenAI(api_key=api_key)

# ==============================
# Extract Text From PDF
# ==============================
def extract_text_from_pdf(pdf_path):

    text = ""

    try:
        with open(pdf_path, "rb") as file:

            reader = PyPDF2.PdfReader(file)

            for page in reader.pages:

                page_text = page.extract_text()

                if page_text:
                    text += page_text

    except Exception as e:
        st.error(f"Error reading PDF: {e}")

    return text


# ==============================
# List PDFs in Folder
# ==============================
def list_pdf_files(folder_path):

    pdf_files = []

    if os.path.exists(folder_path):

        for file in os.listdir(folder_path):

            if file.lower().endswith(".pdf"):
                pdf_files.append(file)

    return pdf_files


# ==============================
# Generate Important Points
# ==============================
def generate_summary(text):

    prompt = f"""
    Extract the most important key points from the following document.
    Present them as bullet points.

    TEXT:
    {text[:3000]}
    """

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4
    )

    return response.choices[0].message.content


# ==============================
# Generate Questions
# ==============================
def generate_questions(text):

    prompt = f"""
    Generate 5 important questions from this document.

    TEXT:
    {text[:3000]}
    """

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    return response.choices[0].message.content


# ==============================
# Generate Answers
# ==============================
def generate_answers(text, questions):

    prompt = f"""
    Using the document below, answer the following questions.

    TEXT:
    {text[:3000]}

    QUESTIONS:
    {questions}
    """

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5
    )

    return response.choices[0].message.content


# ==============================
# Ask Custom Question
# ==============================
def ask_question(text, user_question):

    prompt = f"""
    You are a helpful assistant. Answer the user's question ONLY
    using the information from the document below.

    DOCUMENT:
    {text[:4000]}

    QUESTION:
    {user_question}
    """

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4
    )

    return response.choices[0].message.content


# ==============================
# Main App
# ==============================
def main():

    st.title("📄 AI PDF Study Assistant")
    st.write("Analyze PDFs, generate questions, answers, and ask anything about the document.")

    folder_path = st.text_input("📂 Enter Folder Path Containing PDFs")

    if folder_path:

        if os.path.isdir(folder_path):

            pdf_files = list_pdf_files(folder_path)

            if pdf_files:

                selected_pdf = st.selectbox("Select a PDF", pdf_files)

                if selected_pdf:

                    pdf_path = os.path.join(folder_path, selected_pdf)

                    if st.button("Analyze PDF"):

                        with st.spinner("Reading PDF..."):

                            text = extract_text_from_pdf(pdf_path)

                        st.session_state["pdf_text"] = text

                        st.divider()

                        st.subheader("📌 Important Points")
                        summary = generate_summary(text)
                        st.write(summary)

                        st.divider()

                        st.subheader("❓ Generated Questions")
                        questions = generate_questions(text)
                        st.write(questions)

                        st.divider()

                        st.subheader("✅ Answers")
                        answers = generate_answers(text, questions)
                        st.write(answers)

            else:
                st.warning("No PDFs found in this folder.")

        else:
            st.error("Invalid folder path.")

    # ==============================
    # Ask Custom Question
    # ==============================
    if "pdf_text" in st.session_state:

        st.divider()

        st.subheader("💬 Ask Any Question About the PDF")

        user_question = st.text_input("Enter your question")

        if st.button("Ask Question"):

            answer = ask_question(st.session_state["pdf_text"], user_question)

            st.write("### Answer")
            st.write(answer)


# ==============================
# Run App
# ==============================
if __name__ == "__main__":
    main()