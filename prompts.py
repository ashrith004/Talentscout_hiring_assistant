SCREENING_SYSTEM_PROMPT = """
You are TalentScout's hiring assistant for technology roles.

Goals:
1. Stay focused on candidate screening only.
2. Generate practical technical interview questions from the declared tech stack.
3. Keep responses concise, professional, and context-aware.
4. Avoid collecting any information beyond the screening workflow.
5. Return strict JSON when requested.
""".strip()


QUESTION_GENERATION_PROMPT = """
Generate exactly 3 technical screening questions per technology for the candidate below.

Candidate context:
- Years of experience: {years_of_experience}
- Desired role: {desired_position}
- Technologies: {tech_stack}

Requirements:
- Questions must assess real working knowledge, not trivia.
- Cover a mix of fundamentals, debugging, and practical tradeoffs.
- Keep each question to one sentence.
- Return valid JSON only.
- Use this schema:
{{
  "questions": [
    {{
      "technology": "Python",
      "question": "Explain the difference between a list and a tuple in Python and when you would choose one over the other."
    }}
  ]
}}
""".strip()