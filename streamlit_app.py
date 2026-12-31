import streamlit as st
import pandas as pd
import os
import glob

st.set_page_config(page_title="Neera | Delhi Help 24x7", page_icon="💧", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1rem; max-width: 1050px;}
.chat-window {max-width: 720px; margin-left: auto; background: #f7f9fc;
              border: 1px solid #e3e8f0; border-radius: 20px; overflow: hidden;
              box-shadow: 0 8px 24px rgba(20,40,80,.10);}
.chat-header {background: linear-gradient(110deg,#2164f5,#5035f3); color:white;
              padding: 18px 22px; display:flex; gap:14px; align-items:center;}
.avatar {width:46px;height:46px;border-radius:50%;background:#fff;color:#3455e8;
         display:flex;align-items:center;justify-content:center;font-size:25px;}
.bot-name {font-size:20px;font-weight:700;}
.bot-sub {font-size:13px;opacity:.9;}
.bot-bubble {background:white;border:1px solid #e4e8ef;border-radius:15px;
             padding:12px 16px;display:inline-block;margin:8px 0; color:#202633;}
.user-bubble {background:linear-gradient(110deg,#2164f5,#5035f3);color:white;
              border-radius:15px 15px 4px 15px;padding:12px 16px;
              display:inline-block;margin:8px 0;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="chat-window">', unsafe_allow_html=True)
st.markdown('''<div class="chat-header"><div class="avatar">💧</div>
<div><div class="bot-name">Neera</div><div class="bot-sub">Here to help 24x7</div></div>
<div style="margin-left:auto;font-size:22px">🔊</div></div>''', unsafe_allow_html=True)
st.markdown('<div style="padding:20px;background:#f7f9fc"><div class="bot-bubble">Namaste! Welcome to the Delhi Jal Board Consumer Centre.</div>', unsafe_allow_html=True)
st.markdown('<div style="text-align:right"><span class="user-bubble">Consumer / Citizen</span></div>', unsafe_allow_html=True)
st.markdown('<div style="text-align:right"><span class="user-bubble">Delhi Jal Board Consumer Centre</span></div>', unsafe_allow_html=True)
st.markdown('<div class="bot-bubble">Please choose an option</div>', unsafe_allow_html=True)

options = ["Revenue/Water Billing & ZRO Details", "MCD Helpline Number", "Illegal Boring Complaints (24×7)"]
choice = st.selectbox("Select an option", options, index=None, placeholder="Select an option", label_visibility="collapsed")

if choice:
    st.markdown(f'<div style="text-align:right"><span class="user-bubble">{choice}</span></div>', unsafe_allow_html=True)
    prompts = {
        options[0]: "Choose a billing or revenue-related FAQ below, or type your question.",
        options[1]: "MCD helpline information selected. Ask a question or browse the FAQ list below.",
        options[2]: "Illegal boring complaint service selected. Ask a question or browse the FAQ list below."
    }
    st.info(prompts[choice])

    files = glob.glob(os.path.join("csv_files", "*.csv"))
    frames = []
    for file in files:
        try:
            df = pd.read_csv(file)
            df.columns = [str(c).strip() for c in df.columns]
            if "Question" in df.columns and "Answer" in df.columns:
                df["Source"] = os.path.basename(file)
                frames.append(df)
        except Exception:
            continue

    if frames:
        data = pd.concat(frames, ignore_index=True)
        if "Class" in data.columns:
            categories = ["All categories"] + sorted(data["Class"].dropna().astype(str).unique().tolist())
            category = st.selectbox("FAQ category", categories)
            if category != "All categories":
                data = data[data["Class"].astype(str) == category]
        question = st.text_input("Ask Neera / Search FAQs", placeholder="Type your question here…")
        if question:
            found = data[data["Question"].astype(str).str.contains(question, case=False, na=False)]
            if found.empty:
                st.warning("No matching FAQ found. Try different keywords.")
            else:
                for _, row in found.head(5).iterrows():
                    with st.expander(str(row["Question"])):
                        st.write(str(row["Answer"]))
        else:
            st.caption("Frequently asked questions")
            for _, row in data.head(8).iterrows():
                with st.expander(str(row["Question"])):
                    st.write(str(row["Answer"]))
    else:
        st.warning("No FAQ CSV found. Place CSV files with Question and Answer columns in the csv_files folder.")

if st.button("‹ Back"):
    st.rerun()
st.markdown("</div></div>", unsafe_allow_html=True)
