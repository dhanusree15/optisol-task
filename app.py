import streamlit as st
from triage_core import init_db, process_complaint, fetch_complaints, ingest_unread_emails

# Initialize database
init_db()

st.title("🤖 AI-Powered Customer Complaint Triage System")

tab1, tab2, tab3 = st.tabs(["✍️ New Complaint", "📜 View Complaints", "📧 Email Ingestion"])

# --------------------------------------------------------
# TAB 1: New Complaint
# --------------------------------------------------------
with tab1:
    st.subheader("Enter a new complaint")
    complaint_text = st.text_area("Complaint Text", height=150)

    if st.button("Analyze Complaint"):
        if complaint_text.strip():
            result = process_complaint(complaint_text)
            st.success("✅ Complaint categorized successfully!")
            st.json(result)
        else:
            st.warning("Please enter a complaint before submitting.")

# --------------------------------------------------------
# TAB 2: View Complaints
# --------------------------------------------------------
with tab2:
    st.subheader("All Stored Complaints")
    complaints = fetch_complaints()
    if complaints:
        for cid, text, category, severity, summary, timestamp in complaints:
            st.markdown(f"**🆔 ID:** {cid} | **📅 {timestamp}**")
            st.markdown(f"**🗂️ Category:** {category} | **⚠️ Severity:** {severity}")
            st.markdown(f"**📝 Summary:** {summary}")
            with st.expander("View Full Complaint"):
                st.write(text)
            st.divider()
    else:
        st.info("No complaints found in the database.")

# --------------------------------------------------------
# TAB 3: Email Ingestion
# --------------------------------------------------------
with tab3:
    st.subheader("Fetch unread complaints from email inbox (IMAP)")
    if st.button("Ingest Emails"):
        st.info("Fetching unread emails...")
        complaints = ingest_unread_emails()
        if complaints:
            st.success(f"Ingested {len(complaints)} new complaints.")
            for c in complaints:
                st.write("📩", c[:200], "...")
        else:
            st.warning("No unread complaint emails found or IMAP not configured.")
