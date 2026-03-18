from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class ConversationStage(str, Enum):
    GREETING = "greeting"
    FULL_NAME = "full_name"
    EMAIL = "email"
    PHONE = "phone"
    EXPERIENCE = "experience"
    POSITION = "position"
    LOCATION = "location"
    TECH_STACK = "tech_stack"
    TECHNICAL_QUESTIONS = "technical_questions"
    WRAP_UP = "wrap_up"
    COMPLETED = "completed"


@dataclass
class CandidateProfile:
    full_name: str = ""
    email: str = ""
    phone: str = ""
    years_of_experience: str = ""
    desired_position: str = ""
    current_location: str = ""
    tech_stack: list[str] = field(default_factory=list)


@dataclass
class TechnicalQuestion:
    technology: str
    question: str


@dataclass
class SessionState:
    stage: ConversationStage = ConversationStage.GREETING
    profile: CandidateProfile = field(default_factory=CandidateProfile)
    messages: list[dict[str, str]] = field(default_factory=list)
    technical_questions: list[TechnicalQuestion] = field(default_factory=list)
    current_question_index: int = 0
    answers: list[dict[str, str]] = field(default_factory=list)