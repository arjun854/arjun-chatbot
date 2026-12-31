import streamlit as st
import pandas as pd
import re
from pathlib import Path

st.set_page_config(page_title="Neera | WCD Delhi", page_icon="🤖", layout="centered")

st.markdown("""
<style>
.stApp{background:#f3f6fb;}
.block-container{max-width:420px!important;padding:0!important;margin:16px auto!important;}
.neera{background:#fff;border:1px solid #dce5f0;border-radius:18px;overflow:hidden;
 box-shadow:0 12px 30px rgba(20,50,90,.15);}
.head{background:linear-gradient(115deg,#124c91,#176cb5);color:white;padding:15px;
 display:flex;gap:11px;align-items:center;}
.avatar{width:42px;height:42px;background:#fff;color:#145da0;border-radius:50%;
 display:flex;align-items:center;justify-content:center;font-size:22px;}
.name{font-size:18px;font-weight:750;line-height:1.2;}
.sub{font-size:11px;opacity:.9;margin-top:3px;}
.body{padding:14px;background:white;}
.bot{display:flex;gap:8px;margin:8px 0 14px;align-items:flex-start;}
.mini{height:27px;width:27px;background:#e8f2fc;border-radius:50%;display:flex;
 align-items:center;justify-content:center;flex-shrink:0;font-size:14px;}
.bubble{background:#f0f5fa;border:1px solid #e2eaf3;border-radius:4px 13px 13px 13px;
 padding:10px 12px;font-size:13px;line-height:1.5;color:#23374f;}
.user{display:flex;justify-content:flex-end;margin:10px 0;}
.userbubble{background:#1767b0;color:white;border-radius:13px 4px 13px 13px;
 padding:9px 12px;font-size:12px;max-width:85%;}
.label{font-size:10px;color:#6c7d91;text-transform:uppercase;letter-spacing:.7px;
 font-weight:700;margin:10px 0 7px;}
.foot{background:#f5f8fc;border-top:1px solid #e3eaf3;padding:11px;text-align:center;
 color:#687a91;font-size:10px;}
div.stButton>button{width:100%;text-align:left;border:1px solid #dce6f1;background:#fff;
 color:#23405f;border-radius:11px;padding:8px 10px;font-size:12px;min-height:38px;}
div.stButton>button:hover{border-color:#1767b0;background:#f0f7ff;color:#124c91;}
div[data-testid="stExpander"]{border:1px solid #dce6f1;border-radius:10px;background:white;}
div[data-testid="stExpander"] summary p{font-size:12px!important;}
@media(max-width:500px){.block-container{max-width:100%!important;margin:0!important;}
.neera{border-radius:0;min-height:95vh;}}
</style>
""", unsafe_allow_html=True)

# This app uses only the uploaded WCD CSV data file.
CSV_FILE = "csv_files/Women & Child Development Department(1).csv"
if not Path(CSV_FILE).exists():
    CSV_FILE = "csv_files/Women & Child Development Department.csv"

try:
    data = pd.read_csv(CSV_FILE)
    data.columns = [str(c).strip() for c in data.columns]
except Exception as exc:
    st.error(f"Could not load the WCD FAQ CSV: {exc}")
    st.stop()

required = {"Question", "Answer", "Class"}
if not required.issubset(data.columns):
    st.error("CSV must contain Question, Answer and Class columns.")
    st.stop()

data = data.dropna(subset=["Question", "Answer"]).copy()
data["Question"] = data["Question"].astype(str).str.strip()
data["Answer"] = data["Answer"].astype(str).str.strip()
data["Class"] = data["Class"].astype(str).str.strip()
schemes = data["Class"].drop_duplicates().tolist()

st.markdown("""
<div class="neera">
 <div class="head">
  <div class="avatar">🤖</div>
  <div><div class="name">Neera</div>
  <div class="sub">Women &amp; Child Development Department, Delhi</div>
  <div class="sub">Citizen FAQ Helpdesk · 24×7</div></div>
 </div>
 <div class="body">
  <div class="bot"><div class="mini">🤖</div><div class="bubble">
  Namaste! Welcome to WCD Delhi.<br>Choose a scheme or enter a keyword to find answers from the department FAQ.</div></div>
 </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="label">Select a scheme</div>', unsafe_allow_html=True)
scheme = st.selectbox("Scheme", ["All schemes"] + schemes, label_visibility="collapsed")
filtered = data if scheme == "All schemes" else data[data["Class"] == scheme]

if scheme != "All schemes":
    st.markdown(f'<div class="user"><div class="userbubble">{scheme}</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="bot"><div class="mini">🤖</div><div class="bubble">Please select a question or search within this scheme.</div></div>', unsafe_allow_html=True)

search = st.text_input("Search FAQ", placeholder="Type a question or keyword…", label_visibility="collapsed")
if search.strip():
    terms = [t for t in re.split(r"\\s+", search.strip()) if len(t) > 1]
    qmask = filtered["Question"].str.contains(search.strip(), case=False, regex=False, na=False)
    if not qmask.any():
        qmask = filtered["Question"].apply(lambda q: any(t.lower() in q.lower() for t in terms))
    results = filtered[qmask]
    if results.empty:
        st.markdown('<div class="bot"><div class="mini">🤖</div><div class="bubble">I could not find a matching FAQ. Try another keyword or scheme.</div></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="bot"><div class="mini">🤖</div><div class="bubble">Here are the matching questions:</div></div>', unsafe_allow_html=True)
        for _, row in results.iterrows():
            with st.expander(row["Question"]):
                st.write(row["Answer"])
                st.caption("Scheme: " + row["Class"])
else:
    st.markdown('<div class="label">Frequently asked questions</div>', unsafe_allow_html=True)
    for _, row in filtered.head(7).iterrows():
        with st.expander(row["Question"]):
            st.write(row["Answer"])
            st.caption("Scheme: " + row["Class"])

st.markdown("""
<div class="foot">
Women &amp; Child Development Department · Government of NCT of Delhi<br>
Neera FAQ assistant · Answers are shown from the uploaded department CSV
</div>
""", unsafe_allow_html=True)
