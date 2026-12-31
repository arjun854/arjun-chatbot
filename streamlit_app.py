import streamlit as st
import pandas as pd
from pathlib import Path
import re

st.set_page_config(
    page_title="Neera | Women & Child Development",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---- Professional WCD citizen-assistance interface ----
st.markdown("""
<style>
:root { --navy:#123a72; --blue:#1769aa; --violet:#5546b8; --ink:#1b2b42; }
.stApp { background:linear-gradient(180deg,#f3f7fc 0%,#ffffff 45%,#f6f8fc 100%); color:var(--ink); }
.block-container { max-width:1180px; padding-top:1.25rem; padding-bottom:2rem; }
header[data-testid="stHeader"] { background:transparent; }
.brandbar { background:linear-gradient(105deg,#123a72,#1769aa 62%,#5546b8);
  padding:22px 26px; border-radius:20px; color:white; box-shadow:0 10px 28px #163c701f; }
.brandline { display:flex; align-items:center; gap:16px; }
.brandmark { width:58px;height:58px;border-radius:16px;background:#ffffff20;border:1px solid #ffffff50;
  display:flex;align-items:center;justify-content:center;font-size:30px; }
.brandtitle {font-size:25px;font-weight:750;line-height:1.2;}
.branddesc {font-size:14px;opacity:.92;margin-top:5px;}
.official {font-size:11px;letter-spacing:1.2px;text-transform:uppercase;opacity:.8;margin-bottom:8px;}
.sectiontitle {font-size:22px;font-weight:700;color:#173c70;margin:4px 0 10px;}
.subtle {color:#65758b;font-size:14px;}
.servicecard {background:white;border:1px solid #e2eaf4;border-radius:16px;padding:18px 20px;
  box-shadow:0 4px 14px #1b41650b; min-height:110px;}
.serviceicon {font-size:25px;margin-bottom:8px;}
.chatpanel {background:white;border:1px solid #e2eaf4;border-radius:20px;overflow:hidden;
  box-shadow:0 12px 35px #163c7014;}
.chathead {background:#edf4fc;padding:14px 20px;border-bottom:1px solid #dfe9f5;
  display:flex;align-items:center;gap:12px;color:#173c70;font-weight:700;}
.botbubble {background:#f0f5fb;border:1px solid #e0eaf5;border-radius:16px 16px 16px 4px;
  padding:13px 16px;margin:12px 0;max-width:95%;color:#24364d;}
.userbubble {background:linear-gradient(110deg,#1769aa,#5546b8);color:white;
  border-radius:16px 16px 4px 16px;padding:12px 16px;margin:12px 0 12px auto;max-width:95%;width:fit-content;}
.answerbox {background:#fff;border-left:4px solid #1769aa;border-radius:10px;padding:16px 18px;
  box-shadow:0 3px 12px #1b41650b;line-height:1.65;}
.footer {text-align:center;color:#718198;font-size:12px;padding:18px 0 4px;}
div.stButton > button {border-radius:12px;border:1px solid #d9e5f2;font-weight:600;min-height:42px;}
div[data-testid="stExpander"] {border-radius:12px;border:1px solid #e2eaf4;background:white;}
@media(max-width:700px){.brandtitle{font-size:20px}.brandbar{padding:18px}.brandmark{width:48px;height:48px}}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="brandbar">
  <div class="official">Government of NCT of Delhi · Citizen Support</div>
  <div class="brandline">
    <div class="brandmark">🤝</div>
    <div>
      <div class="brandtitle">Neera</div>
      <div class="branddesc">Women &amp; Child Development Department · Digital Helpdesk</div>
      <div class="branddesc">Your guide to departmental schemes, services and frequently asked questions</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

st.write("")
left, right = st.columns([0.9, 1.45], gap="large")

# Read WCD FAQ CSV from repository; supports csv_files folder or project root.
candidate_files = [
    Path("csv_files") / "Women & Child Development Department.csv",
    Path("Women & Child Development Department.csv"),
]
csv_path = next((p for p in candidate_files if p.exists()), None)
data = pd.DataFrame()

if csv_path:
    try:
        data = pd.read_csv(csv_path)
        data.columns = [str(c).strip() for c in data.columns]
    except Exception as e:
        st.error(f"Unable to read the WCD FAQ file: {e}")
else:
    # Also accept any department FAQ CSV placed in csv_files.
    folder = Path("csv_files")
    if folder.exists():
        for p in folder.glob("*.csv"):
            try:
                tmp = pd.read_csv(p)
                tmp.columns = [str(c).strip() for c in tmp.columns]
                if {"Question", "Answer"}.issubset(tmp.columns):
                    data = tmp
                    csv_path = p
                    break
            except Exception:
                continue

with left:
    st.markdown('<div class="sectiontitle">Welcome to Neera</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtle">A digital information assistant for women, children, families and citizens.</div>', unsafe_allow_html=True)
    st.write("")
    st.markdown("""
    <div class="servicecard"><div class="serviceicon">👩‍👧‍👦</div><b>Women &amp; Child Welfare</b><br>
    <span class="subtle">Explore scheme information and citizen guidance.</span></div>
    """, unsafe_allow_html=True)
    st.write("")
    st.markdown("""
    <div class="servicecard"><div class="serviceicon">📋</div><b>Scheme FAQs</b><br>
    <span class="subtle">Find answers about eligibility, documents and benefits.</span></div>
    """, unsafe_allow_html=True)
    st.write("")
    st.markdown("""
    <div class="servicecard"><div class="serviceicon">🔎</div><b>Quick Search</b><br>
    <span class="subtle">Search the department's published FAQ information.</span></div>
    """, unsafe_allow_html=True)
    st.caption("Information assistant · Available 24×7")

with right:
    st.markdown('<div class="chatpanel">', unsafe_allow_html=True)
    st.markdown('<div class="chathead">🤖 &nbsp; Neera <span style="font-weight:400;color:#65758b">| WCD Helpdesk</span></div>', unsafe_allow_html=True)
    st.markdown('<div style="padding:18px 22px 8px"><div class="botbubble">Namaste! Welcome to the Women &amp; Child Development Department helpdesk.<br><br>Please select a scheme or search a question to find information from the department FAQ.</div></div>', unsafe_allow_html=True)

    if not data.empty and {"Question", "Answer"}.issubset(data.columns):
        if "Class" in data.columns:
            classes = sorted(data["Class"].dropna().astype(str).unique().tolist())
            scheme = st.selectbox("Choose a scheme / topic", ["All schemes and topics"] + classes)
            filtered = data if scheme == "All schemes and topics" else data[data["Class"].astype(str) == scheme]
        else:
            filtered = data

        query = st.text_input("Search FAQs", placeholder="Type a question or keyword…", label_visibility="visible")
        if query.strip():
            words = [w for w in re.split(r"\s+", query.strip()) if len(w) > 1]
            mask = filtered["Question"].astype(str).str.contains(query, case=False, na=False, regex=False)
            if not mask.any() and words:
                mask = filtered["Question"].astype(str).apply(
                    lambda s: any(w.lower() in s.lower() for w in words)
                )
            results = filtered[mask].head(10)
            if results.empty:
                st.info("No close FAQ match found. Try a shorter keyword or select a scheme.")
            else:
                st.markdown('<div class="botbubble">Here are the FAQ results matching your search:</div>', unsafe_allow_html=True)
                for _, row in results.iterrows():
                    with st.expander(str(row["Question"])):
                        st.markdown('<div class="answerbox">', unsafe_allow_html=True)
                        st.write(str(row["Answer"]))
                        st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.markdown('<div class="subtle">Popular questions from the selected topic</div>', unsafe_allow_html=True)
            for _, row in filtered.head(5).iterrows():
                with st.expander(str(row["Question"])):
                    st.write(str(row["Answer"]))
        st.caption(f"{len(data)} FAQ entries loaded from department data.")
    else:
        st.warning("FAQ data not found or CSV columns are not in the expected format. The file should contain Question, Answer and optionally Class columns.")

    st.markdown('<div class="footer">Official information assistant concept · Women &amp; Child Development Department, GNCTD</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.caption("Neera provides information based on the department FAQ dataset. For official decisions, please confirm details with the concerned department.")
