import requests
import streamlit as st


API_BASE = "http://localhost:8000"


def main():
    st.set_page_config(page_title="Recruiter Dashboard", page_icon="📊", layout="wide")
    st.title("AI Interview Platform - Recruiter Dashboard")

    st.sidebar.header("Controls")
    if st.sidebar.button("Refresh Candidates"):
        st.experimental_rerun()

    st.header("Candidate Ranking")
    resp = requests.get(f"{API_BASE}/candidate/ranking")
    if resp.status_code != 200:
        st.error(f"Error fetching ranking: {resp.text}")
        return
    ranking = resp.json()
    if not ranking:
        st.info("No candidates yet.")
        return

    import pandas as pd

    df = pd.DataFrame(ranking)
    df_display = df[["name", "role", "resume_score", "interview_score", "coding_score", "overall_score"]]
    st.dataframe(df_display.sort_values("overall_score", ascending=False), use_container_width=True)

    st.header("Candidate Details")
    candidate_names = {row["name"]: row["id"] for row in ranking}
    selected_name = st.selectbox("Select candidate", list(candidate_names.keys()))
    candidate_id = candidate_names[selected_name]

    resp2 = requests.get(f"{API_BASE}/candidate/report/{candidate_id}")
    if resp2.status_code != 200:
        st.error(f"Error fetching candidate report: {resp2.text}")
        return
    report = resp2.json()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Profile")
        cand = report["candidate"]
        st.write(f"**Name:** {cand['name']}")
        st.write(f"**Email:** {cand['email']}")
        st.write(f"**Role:** {cand['role']}")
        st.write(f"**Skills:** {cand.get('skills')}")
        st.write(f"**Resume Score:** {cand.get('resume_score')}")

    with col2:
        st.subheader("Latest Interview")
        latest = report.get("latest_interview")
        if not latest:
            st.info("No interviews yet.")
        else:
            st.write(f"**Interview ID:** {latest['id']}")
            st.write(f"**Date:** {latest['date']}")
            st.write(f"**Interview Score:** {latest.get('interview_score')}")
            if latest.get("evaluation_json"):
                st.code(latest["evaluation_json"], language="json")

    st.header("Coding Tests")
    coding_tests = report.get("coding_tests") or []
    if not coding_tests:
        st.info("No coding tests recorded.")
    else:
        for ct in coding_tests:
            with st.expander(f"Coding Test #{ct['id']}"):
                st.write("**Problem:**")
                st.code(ct["problem"])
                st.write("**Submitted Code:**")
                st.code(ct.get("submitted_code") or "", language="python")
                st.write("**Evaluation:**")
                st.code(ct.get("evaluation") or "", language="json")


if __name__ == "__main__":
    main()

