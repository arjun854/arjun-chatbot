import os
import pandas as pd
import streamlit as st

# CSV files are loaded from the csv_files folder in the GitHub repository.
CSV_DIR = "csv_files"

@st.cache_data
def load_csv_files():
    if not os.path.isdir(CSV_DIR):
        return {}
    files = {}
    for filename in os.listdir(CSV_DIR):
        if filename.lower().endswith(".csv"):
            path = os.path.join(CSV_DIR, filename)
            try:
                df = pd.read_csv(path)
                if "Question" in df.columns and "Answer" in df.columns:
                    files[os.path.splitext(filename)[0]] = df
            except Exception as exc:
                st.warning(f"Could not load {filename}: {exc}")
    return files

def normalize_text(value):
    return str(value).strip().lower()

st.set_page_config(page_title="FAQ Chatbot", page_icon="💬", layout="centered")
st.title("💬 FAQ Chatbot")
st.write("Select a FAQ dataset, choose a category, and browse questions to find answers.")

datasets = load_csv_files()

if not datasets:
    st.error("No valid CSV datasets found. Please add CSV files containing Question and Answer columns to the csv_files/ folder.")
    st.stop()

dataset_name = st.selectbox("Choose a FAQ dataset", list(datasets.keys()))
df = datasets[dataset_name]

if "Class" in df.columns and df["Class"].dropna().nunique() > 0:
    categories = df["Class"].dropna().astype(str).unique().tolist()
    category = st.selectbox("Choose a category", categories)
    filtered_df = df[df["Class"].astype(str).apply(normalize_text) == normalize_text(category)]
else:
    filtered_df = df

questions = filtered_df["Question"].dropna().astype(str).tolist()

if not questions:
    st.info("No questions are available in this dataset/category.")
    st.stop()

page_size = 5
max_page = max(0, (len(questions) - 1) // page_size)
page = st.number_input("Question page", min_value=0, max_value=max_page, value=0, step=1)
start = int(page) * page_size
current_questions = questions[start:start + page_size]

st.subheader("Frequently Asked Questions")
for idx, question in enumerate(current_questions, start=1):
    st.markdown(f"**{idx}. {question}**")
    if st.button("Show answer", key=f"answer_{dataset_name}_{category if 'Class' in df.columns else 'all'}_{start}_{idx}"):
        answer_rows = filtered_df[filtered_df["Question"].astype(str) == question]
        if not answer_rows.empty:
            st.success(str(answer_rows.iloc[0]["Answer"]))
        else:
            st.warning("Answer not found for this question.")

st.caption(f"Showing questions {start + 1}–{min(start + page_size, len(questions))} of {len(questions)}.")
