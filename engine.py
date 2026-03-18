from __future__ import annotations

from talentscout.llm import LLMClient
from talentscout.models import ConversationStage, SessionState
from talentscout.validation import (
    normalize_whitespace,
    parse_tech_stack,
    validate_email,
    validate_experience,
    validate_non_empty,
    validate_phone,
)


EXIT_KEYWORDS = {"exit", "quit", "bye", "stop", "end"}


class ConversationEngine:
    def __init__(self) -> None:
        self.llm = LLMClient()

    def opening_message(self) -> str:
        return (
            "Hello, I am TalentScout's hiring assistant. I will collect your basic details, "
            "ask about your tech stack, and then generate technical screening questions "
            "tailored to your background.\n\n"
            "You can type `exit` at any time to end the conversation.\n\n"
            "Let's begin with your full name."
        )

    def handle_message(self, user_input: str, session: SessionState) -> str:
        cleaned = normalize_whitespace(user_input)
        if cleaned.lower() in EXIT_KEYWORDS:
            session.stage = ConversationStage.COMPLETED
            return (
                "Thanks for your time. The TalentScout screening session has been closed. "
                "Our team will review the captured information and follow up on next steps."
            )

        if session.stage == ConversationStage.GREETING:
            session.stage = ConversationStage.FULL_NAME

        if session.stage == ConversationStage.FULL_NAME:
            return self._handle_name(cleaned, session)
        if session.stage == ConversationStage.EMAIL:
            return self._handle_email(cleaned, session)
        if session.stage == ConversationStage.PHONE:
            return self._handle_phone(cleaned, session)
        if session.stage == ConversationStage.EXPERIENCE:
            return self._handle_experience(cleaned, session)
        if session.stage == ConversationStage.POSITION:
            return self._handle_position(cleaned, session)
        if session.stage == ConversationStage.LOCATION:
            return self._handle_location(cleaned, session)
        if session.stage == ConversationStage.TECH_STACK:
            return self._handle_tech_stack(cleaned, session)
        if session.stage == ConversationStage.TECHNICAL_QUESTIONS:
            return self._handle_question_answer(cleaned, session)
        if session.stage == ConversationStage.WRAP_UP:
            session.stage = ConversationStage.COMPLETED
            return (
                "Thank you. Your screening responses have been recorded. TalentScout will "
                "review them and contact you about the next stage."
            )

        return (
            "I am here to help with the candidate screening flow only. Please answer the "
            "current screening question, or type `exit` to stop."
        )

    def _handle_name(self, cleaned: str, session: SessionState) -> str:
        if not validate_non_empty(cleaned):
            return "Please share your full name so I can continue the screening."

        session.profile.full_name = cleaned
        session.stage = ConversationStage.EMAIL
        return f"Thanks, {cleaned}. What is your email address?"

    def _handle_email(self, cleaned: str, session: SessionState) -> str:
        if not validate_email(cleaned):
            return "Please enter a valid email address in the format `name@example.com`."

        session.profile.email = cleaned
        session.stage = ConversationStage.PHONE
        return "Noted. What phone number should TalentScout use to reach you?"

    def _handle_phone(self, cleaned: str, session: SessionState) -> str:
        if not validate_phone(cleaned):
            return "Please enter a valid phone number, including country code if applicable."

        session.profile.phone = cleaned
        session.stage = ConversationStage.EXPERIENCE
        return "How many years of professional experience do you have? Please answer with a number, for example `3` or `4.5`."

    def _handle_experience(self, cleaned: str, session: SessionState) -> str:
        if not validate_experience(cleaned):
            return "Please share your years of experience as a number, such as `2`, `5`, or `7.5`."

        session.profile.years_of_experience = cleaned
        session.stage = ConversationStage.POSITION
        return "Which role or position are you targeting?"

    def _handle_position(self, cleaned: str, session: SessionState) -> str:
        if not validate_non_empty(cleaned):
            return "Please share the position you want to apply for."

        session.profile.desired_position = cleaned
        session.stage = ConversationStage.LOCATION
        return "What is your current location?"

    def _handle_location(self, cleaned: str, session: SessionState) -> str:
        if not validate_non_empty(cleaned):
            return "Please share your current city or location."

        session.profile.current_location = cleaned
        session.stage = ConversationStage.TECH_STACK
        return (
            "Please list your tech stack, separated by commas. Include languages, frameworks, "
            "databases, and tools you are confident using."
        )

    def _handle_tech_stack(self, cleaned: str, session: SessionState) -> str:
        tech_stack = parse_tech_stack(cleaned)
        if not tech_stack:
            return (
                "I need at least one technology to continue. Please list your tech stack, "
                "for example `Python, Django, PostgreSQL, Docker`."
            )

        session.profile.tech_stack = tech_stack
        session.technical_questions = self.llm.generate_questions(session.profile)
        session.current_question_index = 0
        session.stage = ConversationStage.TECHNICAL_QUESTIONS

        intro = (
            "Thanks. I have prepared technical screening questions based on your stack: "
            f"{', '.join(tech_stack)}.\n\n"
            "Please answer each question briefly but concretely."
        )
        return f"{intro}\n\n{self._current_question_prompt(session)}"

    def _handle_question_answer(self, cleaned: str, session: SessionState) -> str:
        if not validate_non_empty(cleaned):
            return "Please share your answer to the current technical question."

        current_question = session.technical_questions[session.current_question_index]
        session.answers.append(
            {
                "technology": current_question.technology,
                "question": current_question.question,
                "answer": cleaned,
            }
        )
        session.current_question_index += 1

        if session.current_question_index < len(session.technical_questions):
            return self._current_question_prompt(session)

        session.stage = ConversationStage.COMPLETED
        return (
            "That completes the technical screening.\n\n"
            f"Summary captured for **{session.profile.full_name}**:\n"
            f"- Email: {session.profile.email}\n"
            f"- Phone: {session.profile.phone}\n"
            f"- Experience: {session.profile.years_of_experience} years\n"
            f"- Desired role: {session.profile.desired_position}\n"
            f"- Location: {session.profile.current_location}\n"
            f"- Tech stack: {', '.join(session.profile.tech_stack)}\n\n"
            "Thank you for your time. TalentScout will review your responses and contact you "
            "regarding next steps."
        )

    def _current_question_prompt(self, session: SessionState) -> str:
        index = session.current_question_index + 1
        total = len(session.technical_questions)
        question = session.technical_questions[session.current_question_index]
        return (
            f"**Question {index} of {total}**  \n"
            f"**Technology:** {question.technology}  \n"
            f"{question.question}"
        )