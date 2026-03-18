from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from talentscout.models import CandidateProfile, TechnicalQuestion
from talentscout.prompts import QUESTION_GENERATION_PROMPT, SCREENING_SYSTEM_PROMPT


FALLBACK_QUESTION_BANK = {
    "python": [
        "How would you explain the difference between a list, tuple, and set in Python, and when would you use each one?",
        "What is the difference between deep copy and shallow copy in Python, and where can shallow copy cause bugs?",
        "Describe how you would debug a slow Python API endpoint in production.",
    ],
    "django": [
        "How does Django's ORM help with database abstraction, and when would you still write raw SQL?",
        "Explain the difference between Django middleware and signals with one practical use case for each.",
        "How would you design a Django app to avoid N+1 query problems?",
    ],
    "flask": [
        "How would you structure a medium-sized Flask application to keep routes, configuration, and services maintainable?",
        "What is the role of application context in Flask, and what issues appear when it is misused?",
        "How would you secure a Flask API that is consumed by a frontend application?",
    ],
    "javascript": [
        "Explain the difference between `==` and `===` in JavaScript and why that difference matters in production code.",
        "What problems does the event loop solve in JavaScript, and how does it affect asynchronous code?",
        "How would you diagnose and fix a memory leak in a browser-based JavaScript app?",
    ],
    "typescript": [
        "How do TypeScript interfaces and types differ, and when would you prefer one over the other?",
        "What is the value of discriminated unions in TypeScript, and where do they improve reliability?",
        "How would you gradually introduce TypeScript into a legacy JavaScript codebase?",
    ],
    "react": [
        "How do React state updates affect rendering, and what patterns help avoid unnecessary rerenders?",
        "When would you use `useEffect`, and what are common mistakes that lead to stale or looping effects?",
        "How would you structure data fetching and error handling in a React application?",
    ],
    "node.js": [
        "How does Node.js handle concurrent I/O operations without blocking the main thread?",
        "What strategies would you use to make a Node.js API resilient under sudden traffic spikes?",
        "How would you investigate a Node.js service that has increasing latency but low CPU usage?",
    ],
    "sql": [
        "What is the difference between an inner join and a left join, and when does the distinction matter?",
        "How would you find and optimize a slow SQL query in a production system?",
        "What tradeoffs do you consider when adding indexes to a relational database?",
    ],
    "postgresql": [
        "How would you decide between a B-tree index and a GIN index in PostgreSQL?",
        "What are common causes of query bloat or table bloat in PostgreSQL, and how would you address them?",
        "How would you design a PostgreSQL schema for an audit trail with high write volume?",
    ],
    "mysql": [
        "What factors would you review when a MySQL query performs well in staging but poorly in production?",
        "How do transactions and isolation levels affect data consistency in MySQL?",
        "How would you approach indexing for a high-traffic MySQL table with frequent writes?",
    ],
    "mongodb": [
        "How would you decide whether a MongoDB schema should embed related data or reference it?",
        "What kinds of workloads are a poor fit for MongoDB, and why?",
        "How would you debug a MongoDB query that is scanning far more documents than expected?",
    ],
    "aws": [
        "How would you design a simple, secure deployment pipeline for a web application on AWS?",
        "What is the purpose of IAM least privilege, and how would you apply it to an engineering team?",
        "How would you investigate an AWS-hosted application with intermittent latency spikes?",
    ],
    "docker": [
        "What is the difference between a Docker image and a container, and why does that matter for deployments?",
        "How would you reduce the build time and size of a Docker image for a Python application?",
        "What issues can appear when a container works locally but fails in production?",
    ],
    "kubernetes": [
        "What problems does Kubernetes solve compared with running containers directly on virtual machines?",
        "How would you debug a pod that keeps restarting even though the application seems healthy locally?",
        "What is the role of readiness and liveness probes, and how do they affect reliability?",
    ],
}


class LLMClient:
    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def generate_questions(self, profile: CandidateProfile) -> list[TechnicalQuestion]:
        if self.is_configured:
            generated = self._generate_questions_with_api(profile)
            if generated:
                return generated
        return self._generate_questions_with_fallback(profile)

    def _generate_questions_with_api(self, profile: CandidateProfile) -> list[TechnicalQuestion]:
        body = {
            "model": self.model,
            "temperature": 0.4,
            "messages": [
                {"role": "system", "content": SCREENING_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": QUESTION_GENERATION_PROMPT.format(
                        years_of_experience=profile.years_of_experience or "Not provided",
                        desired_position=profile.desired_position or "Not provided",
                        tech_stack=", ".join(profile.tech_stack) or "Not provided",
                    ),
                },
            ],
        }
        request = urllib.request.Request(
            url=f"{self.base_url}/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            return []

        try:
            content = payload["choices"][0]["message"]["content"]
            parsed = self._extract_json(content)
        except (KeyError, IndexError, TypeError, json.JSONDecodeError):
            return []

        questions = parsed.get("questions", [])
        result: list[TechnicalQuestion] = []
        for item in questions:
            technology = str(item.get("technology", "")).strip()
            question = str(item.get("question", "")).strip()
            if technology and question:
                result.append(TechnicalQuestion(technology=technology, question=question))
        return result

    def _extract_json(self, content: str) -> dict:
        cleaned = content.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        return json.loads(cleaned.strip())

    def _generate_questions_with_fallback(self, profile: CandidateProfile) -> list[TechnicalQuestion]:
        questions: list[TechnicalQuestion] = []
        for technology in profile.tech_stack:
            bank = self._lookup_bank(technology)
            selected = bank[:3]
            if not selected:
                selected = [
                    f"What core concepts would you expect an engineer to know well when working with {technology} in production?",
                    f"Describe a debugging problem you solved using {technology} and the steps you took.",
                    f"What tradeoffs do you usually consider when choosing {technology} for a real project?",
                ]
            for question in selected:
                questions.append(TechnicalQuestion(technology=technology, question=question))
        return questions

    def _lookup_bank(self, technology: str) -> list[str]:
        normalized = technology.lower().strip()
        if normalized in FALLBACK_QUESTION_BANK:
            return FALLBACK_QUESTION_BANK[normalized]

        alias_map = {
            "js": "javascript",
            "ts": "typescript",
            "postgres": "postgresql",
            "node": "node.js",
            "py": "python",
            "k8s": "kubernetes",
        }
        target = alias_map.get(normalized, normalized)
        return FALLBACK_QUESTION_BANK.get(target, [])