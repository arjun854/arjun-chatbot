import streamlit as st
import pandas as pd
from pathlib import Path
import re

st.set_page_config(page_title="Neera | WCD Helpdesk", page_icon="🤖", layout="centered")

st.markdown("""
<style>
.stApp {background:#f3f6fb;}
[data-testid="stHeader"]{background:transparent;}
.block-container{max-width:430px!important;padding:0!important;margin:18px auto 28px!important;}
section[data-testid="stMain"]{padding:0!important;}
/* Compact, website-style chatbot card */
.neera-shell{background:#fff;border:1px solid #dce5f0;border-radius:18px;overflow:hidden;
 box-shadow:0 12px 32px rgba(24,55,95,.16);}
.neera-head{background:linear-gradient(115deg,#124c91,#176cb5);color:#fff;padding:15px 16px;
 display:flex;align-items:center;gap:12px;}
.neera-logo{height:43px;width:43px;border-radius:50%;background:#fff;color:#145da0;
 display:flex;align-items:center;justify-content:center;font-size:23px;flex-shrink:0;}
.neera-name{font-weight:750;font-size:18px;line-height:1.25;}
.neera-sub{font-size:11px;opacity:.9;margin-top:3px;}
.neera-body{padding:15px 14px 10px;background:#fff;}
.botmsg{display:flex;gap:8px;align-items:flex-start;margin:9px 0 15px;}
.botmini{height:28px;width:28px;border-radius:50%;background:#e8f2fc;display:flex;
 align-items:center;justify-content:center;flex-shrink:0;font-size:15px;}
.bubble{background:#f0f5fa;border:1px solid #e2eaf3;border-radius:4px 13px 13px 13px;
 padding:10px 12px;font-size:13px;line-height:1.5;color:#23374f;}
.userline{display:flex;justify-content:flex-end;margin:10px 0;}
.userbubble{background:#1767b0;color:#fff;border-radius:13px 4px 13px 13px;
 padding:9px 12px;font-size:12px;max-width:85%;}
.wcd-label{font-size:10px;color:#6c7d91;text-transform:uppercase;letter-spacing:.7px;
 font-weight:700;margin:10px 0 7px;}
.neera-foot{background:#f5f8fc;border-top:1px solid #e3eaf3;padding:11px 14px;
 text-align:center;color:#687a91;font-size:10px;}
div[data-testid="stSelectbox"] label,div[data-testid="stTextInput"] label{font-size:12px;color:#435872;}
div.stButton>button{width:100%;text-align:left;border:1px solid #dce6f1;background:#fff;
 color:#23405f;border-radius:11px;padding:9px 11px;font-size:12px;min-height:39px;}
div.stButton>button:hover{border-color:#1767b0;background:#f0f7ff;color:#124c91;}
div[data-testid="stExpander"]{border:1px solid #dce6f1;border-radius:10px;background:white;}
div[data-testid="stExpander"] summary p{font-size:12px!important;}
.stCaption{font-size:10px;}
@media(max-width:500px){.block-container{max-width:100%!important;margin:0!important;}
.neera-shell{border-radius:0;border-left:0;border-right:0;min-height:90vh;}}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="neera-shell">
  <div class="neera-head">
    <div class="neera-logo">🤖</div>
    <div>
      <div class="neera-name">Neera</div>
      <div class="neera-sub">WCD Department · Citizen Helpdesk</div>
      <div class="neera-sub">● Online assistance · 24×7</div>
    </div>
  </div>
  <div class="neera-body">
    <div class="botmsg"><div class="botmini">🤖</div><div class="bubble">
    Namaste! Welcome to the Women &amp; Child Development Department, Delhi.<br>
    How may I assist you today?</div></div>
  </div>
</div>
""", unsafe_allow_html=True)

# Load the uploaded department FAQ file from repository root or csv_files/
possible = [
    Path("Women & Child Development Department.csv"),
    Path("csv_files") / "Women & Child Development Department.csv",
]
csv_path = next((p for p in possible if p.exists()), None)
faq = pd.DataFrame()

if csv_path:
    try:
        faq = pd.read_csv(csv_path)
        faq.columns = [str(c).strip() for c in faq.columns]
    except Exception:
        faq = pd.DataFrame()
else:
    folder = Path("csv_files")
    if folder.exists():
        for p in folder.glob("*.csv"):
            try:
                df = pd.read_csv(p)
                df.columns = [str(c).strip() for c in df.columns]
                if {"Question", "Answer"}.issubset(df.columns):
                    faq, csv_path = df, p
                    break
            except Exception:
                pass

st.markdown('<div class="wcd-label">Choose a service</div>', unsafe_allow_html=True)
service = st.selectbox(
    "Service",
    ["Select a service", "Department Schemes & Benefits", "Women Welfare", "Child Welfare",
     "Eligibility & Required Documents", "Application / Process Information", "General FAQ"],
    label_visibility="collapsed",
)
if service != "Select a service":
    st.markdown(f'<div class="userline"><div class="userbubble">{service}</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="botmsg"><div class="botmini">🤖</div><div class="bubble">Please choose a topic or search your question below.</div></div>', unsafe_allow_html=True)

if not faq.empty and {"Question", "Answer"}.issubset(faq.columns):
    filtered = faq.copy()
    if "Class" in filtered.columns and service not in ["Select a service", "General FAQ"]:
        # Match the selected service against category labels where possible.
        terms = service.lower().split()
        matched = filtered[filtered["Class"].astype(str).str.lower().apply(
            lambda x: any(t in x for t in terms if len(t) > 3))]
        if not matched.empty:
            filtered = matched

    query = st.text_input("Search", placeholder="Type your question or keyword…", label_visibility="collapsed")
    if query.strip():
        q = query.strip()
        mask = filtered["Question"].astype(str).str.contains(q, case=False, regex=False, na=False)
        if not mask.any():
            terms = [x for x in re.split(r"\\s+", q) if len(x) > 2]
            mask = filtered["Question"].astype(str).apply(lambda x: any(t.lower() in x.lower() for t in terms))
        results = filtered[mask].head(8)
        st.markdown('<div class="botmsg"><div class="botmini">🤖</div><div class="bubble">Here are the matching FAQs:</div></div>', unsafe_allow_html=True)
        if results.empty:
            st.info("No matching question found. Try another keyword.")
        else:
            for _, row in results.iterrows():
                with st.expander(str(row["Question"])):
                    st.write(str(row["Answer"]))
    else:
        st.markdown('<div class="wcd-label">Frequently asked questions</div>', unsafe_allow_html=True)
        for _, row in filtered.head(6).iterrows():
            with st.expander(str(row["Question"])):
                st.write(str(row["Answer"]))
else:
    st.warning("WCD FAQ CSV not found. Add it to the project root or csv_files folder. Required columns: Question and Answer.")

st.markdown("""
<div class="neera-foot">
  Women &amp; Child Development Department, GNCTD<br>
  Neera Digital Helpdesk · Information based on departmental FAQs
</div>
""", unsafe_allow_html=True)
