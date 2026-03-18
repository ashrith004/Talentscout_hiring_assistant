from __future__ import annotations

import json
from dataclasses import asdict

import streamlit as st

from talentscout.engine import ConversationEngine
from talentscout.models import ConversationStage, SessionState


st.set_page_config(
    page_title="TalentScout Hiring Assistant",
    page_icon=":robot_face:",
    layout="wide",
)


def initialize_session() -> None:
    if "conversation" in st.session_state:
        return

    engine = ConversationEngine()
    session = SessionState()
    session.messages.append({"role": "assistant", "content": engine.opening_message()})
    st.session_state.conversation = session
    st.session_state.engine = engine


def render_sidebar(session: SessionState) -> None:
    st.sidebar.title("TalentScout")
    st.sidebar.caption("AI/ML Intern Assignment Submission")

    profile = asdict(session.profile)
    collected = sum(1 for value in profile.values() if value)
    progress = collected / len(profile)
    st.sidebar.progress(progress, text=f"Profile completion: {int(progress * 100)}%")

    st.sidebar.subheader("Candidate Snapshot")
    for label, value in (
        ("Name", session.profile.full_name),
        ("Email", session.profile.email),
        ("Phone", session.profile.phone),
        ("Experience", session.profile.years_of_experience),
        ("Desired Role", session.profile.desired_position),
        ("Location", session.profile.current_location),
        ("Tech Stack", ", ".join(session.profile.tech_stack)),
    ):
        st.sidebar.write(f"**{label}:** {value or 'Pending'}")

    st.sidebar.subheader("Conversation Controls")
    st.sidebar.info(
        "Type `exit`, `quit`, `bye`, `stop`, or `end` at any point to finish the screening."
    )
    st.sidebar.write(
        f"**Status:** {'Completed' if session.stage == ConversationStage.COMPLETED else 'In progress'}"
    )

    if session.answers:
        export_payload = {
            "candidate_profile": asdict(session.profile),
            "technical_questions": [
                {"technology": question.technology, "question": question.question}
                for question in session.technical_questions
            ],
            "answers": session.answers,
        }
        st.sidebar.download_button(
            "Download Screening JSON",
            data=json.dumps(export_payload, indent=2),
            file_name="talentscout_screening.json",
            mime="application/json",
        )

    st.sidebar.subheader("Privacy Note")
    st.sidebar.caption(
        "This demo stores information only in the current Streamlit session. Use anonymized or simulated data for testing."
    )


def render_chat(session: SessionState) -> None:
    for message in session.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def main() -> None:
    initialize_session()
    session: SessionState = st.session_state.conversation
    engine: ConversationEngine = st.session_state.engine

    st.title("TalentScout Hiring Assistant")
    st.caption(
        "A context-aware screening chatbot that collects candidate details and generates technical questions from the declared tech stack."
    )

    render_sidebar(session)
    render_chat(session)

    if session.stage == ConversationStage.COMPLETED:
        st.success("The screening flow has ended. Refresh the page to start a new session.")
        return

    user_input = st.chat_input("Share your response")
    if not user_input:
        return

    session.messages.append({"role": "user", "content": user_input})
    reply = engine.handle_message(user_input, session)
    session.messages.append({"role": "assistant", "content": reply})
    st.rerun()


if __name__ == "__main__":
    main()