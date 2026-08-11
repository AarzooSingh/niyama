import streamlit as st
from reader import read_circular
import pdfplumber

st.set_page_config(page_title="NIYAMA", page_icon="⚖️", layout="wide")

# Header
st.title("⚖️ NIYAMA — The Regulatory Compiler")
st.markdown("**Turning SEBI circulars into live, trackable compliance rules.**")
st.markdown("*AI interprets. Code enforces. Humans approve.*")
st.divider()

# Sidebar
st.sidebar.title("NIYAMA")
st.sidebar.markdown("SEBI Compliance for Stock Brokers")
st.sidebar.info("Upload a SEBI circular and watch the AI extract every obligation.")

# Main area
st.header("📄 Read a SEBI Circular")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Input")
    uploaded = st.file_uploader("Upload a SEBI circular (PDF)", type=["pdf"])
    
    default_text = """4.2 Stock brokers shall submit a net-worth certificate to the stock exchange on an annual basis.
5.3 Brokers shall reconcile client funds and securities on a weekly basis.
6.1 Every broker shall conduct an annual system audit through a CERT-In empanelled auditor.
7.4 Brokers shall report client complaints to the exchange on a monthly basis."""
    
    text = ""
    if uploaded:
        with pdfplumber.open(uploaded) as pdf:
            for page in pdf.pages:
                text += (page.extract_text() or "") + "\n"
        st.success("PDF loaded!")
    
    text = st.text_area("Or paste circular text:", value=text if text else default_text, height=250)

with col2:
    st.subheader("Extracted Rules")
    if st.button("🔍 Read & Extract Rules", type="primary"):
        if len(text.strip()) < 20:
            st.warning("Please add some circular text.")
        else:
            with st.spinner("AI is reading the circular..."):
                rules = read_circular(text)
            st.success(f"✅ Found {len(rules)} compliance obligations!")
            for r in rules:
                confidence = r.get("confidence", 80)
                flag = "🟢" if confidence >= 85 else "🟡 NEEDS REVIEW"
                st.markdown(f"""
                **Clause {r['clause']}** {flag}  
                **Who:** {r['who']}  
                **What:** {r['what']}  
                **How often:** {r['how_often']}  
                **AI confidence:** {confidence}%
                """)
                st.divider()

st.markdown("---")
st.caption("NIYAMA · SEBI Securities Market TechSprint 2026 · Built with AI + deterministic compliance logic")