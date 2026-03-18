# TalentScout Hiring Assistant

TalentScout Hiring Assistant is a Streamlit-based screening chatbot built for the AI/ML Intern assignment. It collects candidate details, asks for the declared tech stack, and generates technical screening questions tailored to that stack. The app keeps the conversation focused on hiring, supports graceful exit keywords, and offers a downloadable JSON summary of the captured session.

## Features

- Guided candidate intake for full name, email address, phone number, years of experience, desired position, current location, and tech stack
- Technical question generation with exactly three questions per listed technology
- Context-aware conversation flow with validation and fallback prompts
- Exit handling via `exit`, `quit`, `bye`, `stop`, or `end`
- Local-only session storage and JSON export for simulated candidate data
- OpenAI-compatible LLM integration with deterministic offline fallback questions

## Architecture

- `app.py`: Streamlit UI, chat rendering, sidebar summary, and download export
- `talentscout/engine.py`: Conversation state machine and screening workflow
- `talentscout/llm.py`: OpenAI-compatible question generation plus fallback question bank
- `talentscout/prompts.py`: Prompt templates for controlled technical question generation
- `talentscout/validation.py`: Input normalization, validation, and tech stack parsing
- `talentscout/models.py`: Shared dataclasses and conversation stages

## Installation

1. Create and activate a Python virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Optional: configure an OpenAI-compatible endpoint.

```bash
set OPENAI_API_KEY=your_api_key
set OPENAI_BASE_URL=https://api.openai.com/v1
set OPENAI_MODEL=gpt-4o-mini
```

If `OPENAI_API_KEY` is not set, the app still works by using a deterministic fallback question bank.

## Run Locally

```bash
streamlit run app.py
```

## Usage Guide

1. Launch the Streamlit app.
2. Answer the intake questions in sequence.
3. Provide a comma-separated tech stack such as `Python, FastAPI, PostgreSQL, Docker`.
4. Respond to the generated technical screening questions.
5. Download the screening JSON from the sidebar if you need a local record.

## Prompt Design

The prompt design is intentionally narrow:

- The system prompt constrains the assistant to hiring-screening behavior only.
- The generation prompt requests exactly three practical questions per technology.
- The model is instructed to return strict JSON, which reduces parsing failures and keeps output predictable.
- Candidate context such as experience and desired role is passed into the prompt so the generated questions better match seniority and expected responsibilities.

## Data Handling And Privacy

- The app is designed for simulated or anonymized data in line with the assignment.
- Candidate information is stored only in the active Streamlit session unless the user explicitly downloads the JSON summary.
- The README and in-app privacy note align with GDPR-style best practices: minimize retention, collect only needed screening details, and avoid unnecessary sensitive data.

## Challenges And Solutions

- **Challenge:** The assignment expects LLM-driven question generation, but demo environments may not have credentials.  
  **Solution:** The app supports OpenAI-compatible APIs when configured and falls back to a deterministic question bank otherwise.

- **Challenge:** Free-form chat interfaces can drift away from the hiring use case.  
  **Solution:** The app uses an explicit conversation stage machine instead of unconstrained multi-turn generation for the intake flow.

- **Challenge:** Tech stacks can be inconsistent or noisy.  
  **Solution:** The parser normalizes and deduplicates comma-separated inputs before generating questions.

## Technical Notes

- Language: Python
- UI: Streamlit
- Model Integration: OpenAI-compatible chat completions API
- State Management: `st.session_state`
- Storage: In-memory session only

## Suggested Submission Assets

- Public Git repository containing this project
- Short Loom or screen-recorded walkthrough of the flow
- Screenshot of the working UI and example candidate session

## Testing Status

This environment did not include a Python runtime, so the code could not be executed here. The project was written to be self-contained and ready to run once Python and Streamlit are available.