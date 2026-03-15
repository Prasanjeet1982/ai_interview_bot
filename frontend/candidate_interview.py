import requests
import streamlit as st


API_BASE = "http://localhost:8000"


def main():
    st.set_page_config(page_title="Candidate Interview", page_icon="🤖")
    st.title("AI Interview Platform - Candidate")

    st.header("1. Candidate Details")
    name = st.text_input("Name")
    email = st.text_input("Email")
    role = st.text_input("Role (e.g., Backend Engineer)")
    skills = st.text_input("Key skills (comma separated)")

    # Initialize high-level session state containers for interview flow.
    if "candidate_id" not in st.session_state:
        st.session_state.candidate_id = None
    if "interview" not in st.session_state:
        # Single object to track interview lifecycle and answers.
        st.session_state.interview = {
            "interview_id": None,
            "current_question": "",
            "answers": [],
            "finished": False,
        }
    if "evaluation_output" not in st.session_state:
        # Stores raw evaluation response from the backend.
        st.session_state.evaluation_output = None
    if "final_result" not in st.session_state:
        # Persisted result object for later reuse (reports, exports, ranking, etc.).
        st.session_state.final_result = None

    st.header("2. Resume Upload (optional but recommended)")
    resume_file = st.file_uploader("Upload resume (PDF or TXT)", type=["pdf", "txt"])

    if st.button("Register / Update Candidate"):
        if not (name and email and role):
            st.error("Name, email and role are required.")
        else:
            resp = requests.post(
                f"{API_BASE}/candidate/",
                json={"name": name, "email": email, "role": role, "skills": skills},
            )
            if resp.status_code != 200:
                st.error(f"Error creating candidate: {resp.text}")
            else:
                cand = resp.json()
                st.session_state.candidate_id = cand["id"]
                st.success(f"Candidate ID: {cand['id']}")

                if resume_file is not None:
                    files = {"file": (resume_file.name, resume_file.getvalue())}
                    r2 = requests.post(
                        f"{API_BASE}/candidate/resume/upload/{cand['id']}", files=files
                    )
                    if r2.status_code == 200:
                        st.success("Resume uploaded; AI will analyze in background.")
                    else:
                        st.warning(f"Resume upload issue: {r2.text}")

    st.header("3. Interview")
    if st.session_state.candidate_id and not st.session_state.interview["interview_id"]:
        if st.button("Start Interview"):
            resp = requests.post(
                f"{API_BASE}/interview/start",
                json={"candidate_id": st.session_state.candidate_id},
            )
            if resp.status_code != 200:
                st.error(f"Failed to start interview: {resp.text}")
            else:
                data = resp.json()
                # Save interview ID and first question into the structured session object.
                st.session_state.interview["interview_id"] = data["interview_id"]
                st.session_state.interview["current_question"] = data["first_question"]
                st.session_state.interview["answers"] = []
                st.session_state.interview["finished"] = False
                st.session_state.evaluation_output = None
                st.session_state.final_result = None

    if st.session_state.interview["interview_id"]:
        st.subheader("Current Question")
        st.write(st.session_state.interview["current_question"] or "(No question)")

        # Let Streamlit manage the widget state; no manual overrides of this key.
        answer = st.text_area("Your answer")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Submit Answer"):
                if not answer.strip():
                    st.warning("Please type an answer.")
                else:
                    # Track answer locally before sending to backend.
                    st.session_state.interview["answers"].append(answer)
                    resp = requests.post(
                        f"{API_BASE}/interview/answer",
                        json={
                            "interview_id": st.session_state.interview["interview_id"],
                            "answer": answer,
                        },
                    )
                    if resp.status_code != 200:
                        st.error(f"Error submitting answer: {resp.text}")
                    else:
                        data = resp.json()
                        # Update finished flag and next question from backend response.
                        st.session_state.interview["finished"] = data.get("finished", False)
                        st.session_state.interview["current_question"] = (
                            data.get("next_question") or ""
                        )

        with col2:
            if st.button("End Interview"):
                resp = requests.post(
                    f"{API_BASE}/interview/end",
                    json={"interview_id": st.session_state.interview["interview_id"]},
                )
                if resp.status_code != 200:
                    st.error(f"Error ending interview: {resp.text}")
                else:
                    # Store evaluation output for current session.
                    evaluation_output = resp.json()
                    st.session_state.evaluation_output = evaluation_output

                    # Persist final result for later use (reports, export, ranking).
                    st.session_state.final_result = {
                        "interview_id": evaluation_output.get("interview_id"),
                        "evaluation": evaluation_output.get("evaluation"),
                    }

                    st.session_state.interview["finished"] = True

    # Render evaluation summary when available.
    if st.session_state.interview["finished"] and st.session_state.evaluation_output:
        st.header("4. AI Evaluation Report")
        evaluation = st.session_state.evaluation_output.get("evaluation", {})

        overall_score = evaluation.get("overall_score")
        if overall_score is not None:
            st.subheader(f"Overall Score: {overall_score}")

        cols = st.columns(3)
        with cols[0]:
            st.markdown("**Technical Knowledge:** " + str(evaluation.get("technical_knowledge")))
            st.markdown("**Problem Solving:** " + str(evaluation.get("problem_solving")))
        with cols[1]:
            st.markdown("**Communication:** " + str(evaluation.get("communication")))
            st.markdown("**System Design:** " + str(evaluation.get("system_design")))
        with cols[2]:
            st.markdown("**Coding Ability:** " + str(evaluation.get("coding_ability")))
            st.markdown("**Confidence:** " + str(evaluation.get("confidence")))

        strengths = evaluation.get("strengths") or []
        weaknesses = evaluation.get("weaknesses") or []
        risk_flags = evaluation.get("risk_flags") or []

        st.markdown("**Strengths:**")
        if strengths:
            for s_item in strengths:
                st.markdown(f"- {s_item}")
        else:
            st.write("None listed.")

        st.markdown("**Weaknesses:**")
        if weaknesses:
            for w_item in weaknesses:
                st.markdown(f"- {w_item}")
        else:
            st.write("None listed.")

        st.markdown("**Risk Flags:**")
        if risk_flags:
            for r_item in risk_flags:
                st.markdown(f"- {r_item}")
        else:
            st.write("None listed.")


if __name__ == "__main__":
    main()

