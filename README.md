# MedConnect – AI Alert Assistant

An AI-powered CRM alert analysis application designed to help pharmaceutical medical representatives understand CRM alerts, identify supporting evidence, and plan appropriate business follow-up actions.

## Overview

MedConnect is a Streamlit-based application that integrates a CRM database with Generative AI to analyze pharmaceutical sales and customer engagement alerts.

The application uses LangGraph to orchestrate the AI analysis workflow, OpenRouter to access GPT-4o-mini, and Pydantic to validate structured AI responses.

It helps representatives understand why an alert appeared, review supporting CRM evidence, evaluate confidence levels, and identify suggested follow-up actions.

## Key Features

- **CRM Dashboard:** View total alerts, open alerts, completed alerts, and doctors.
- **Alert Management:** Search and filter alerts by doctor, account, brand, alert type, and status.
- **AI Alert Explanation:** Generate AI-powered explanations for individual CRM alerts.
- **Evidence Analysis:** Display supporting CRM records used during alert analysis.
- **Confidence Assessment:** Assign High, Medium, or Low confidence based on evidence availability, recency, and consistency.
- **Evidence Recency:** Identify recent and historical evidence using a 90-day evaluation window.
- **Suggested Actions:** Generate structured business follow-up recommendations.
- **Follow-up Chat:** Ask questions about an alert and its AI-generated analysis.
- **Doctor Directory:** Browse doctor information and associated CRM alerts.
- **Doctor Profiles:** View doctor details and related alert history.
- **Alert Completion:** Mark alerts as completed and persist their status in the database.
- **Error Handling:** Handle AI generation failures and provide a retry option.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Programming Language | Python |
| Database | SQLite |
| ORM | SQLAlchemy |
| AI Gateway | OpenRouter |
| Language Model | GPT-4o-mini |
| AI Workflow | LangGraph |
| Data Validation | Pydantic |
| Environment Configuration | python-dotenv |
| Testing | Pytest |

## System Architecture

MedConnect follows a modular architecture that separates the frontend, database operations, and AI processing.

```text
                MedConnect
                     |
              Streamlit UI
                     |
          +----------+----------+
          |                     |
     CRM Dashboard          Doctor Profiles
          |
      Alert Selection
          |
     AI Alert Assistant
          |
      LangGraph Workflow
          |
   +------+------+------+------+
   |             |      |      |
Retrieve      Build   Generate Validate
Context       Prompt  Response Response
   |             |      |      |
   +-------------+------+------+
                     |
                  OpenRouter
                     |
                 GPT-4o-mini
                     |
              Pydantic Validation
                     |
           Confidence Calculation
                     |
             Structured Response
                     |
          AI Explanation & Chat UI
```

## AI Workflow

The application implements a LangGraph workflow with four main nodes:

1. **retrieve_alert_context:** Retrieves alert information, doctor details, account information, brand information, and supporting CRM evidence.
2. **build_prompt:** Constructs the AI prompt using the available CRM context.
3. **generate_ai_response:** Sends the prompt to GPT-4o-mini through OpenRouter.
4. **validate_response:** Validates and normalizes the generated response using Pydantic.

The validated response contains:

- `why_alert_appeared`
- `summary`
- `supporting_evidence`
- `suggested_actions`
- `confidence`
- `confidence_reason`

### Confidence Assessment

Confidence is calculated using Python logic rather than relying on the language model to assign a confidence level.

| Confidence | Evaluation |
|---|---|
| High | At least two recent supporting evidence records without detected contradictory trends. |
| Medium | One recent supporting evidence record, but additional context is needed. |
| Low | No recent supporting evidence, outdated evidence, or conflicting evidence. |

The application uses a rolling 90-day Evidence Recency window.

Historical evidence remains visible to the representative but does not qualify as recent supporting evidence.

## Project Structure

```text
MedConnect/
│
├── app.py
│
├── frontend/
│   ├── dashboard.py
│   ├── alert_panel.py
│   ├── hcp_profile.py
│   └── styles.py
│
├── database/
│   ├── connection.py
│   ├── models.py
│   └── seed_data.py
│
├── ai/
│   ├── llm_client.py
│   ├── prompts.py
│   ├── schemas.py
│   ├── confidence.py
│   ├── workflow.py
│   └── chat.py
│
├── tests/
│   └── test_medconnect.py
│
├── screenshots/
│   └── Application screenshots
│
├── .env.example
├── .gitignore
├── requirements.txt
├── test_report.txt
└── README.md
```

Local files such as `.env`, `crm.db`, and `.venv/` are excluded from version control.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/TamilSelvan177/MedConnect-AI-Alert-Assistant
```

Navigate into the project directory:

```bash
cd MedConnect-AI-Alert-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Add the following configuration:

```dotenv
OPENROUTER_API_KEY=your_actual_openrouter_api_key
OPENROUTER_MODEL=openai/gpt-4o-mini
```

Replace the placeholder with your OpenRouter API key.

Never commit your actual `.env` file to GitHub.

### 5. Initialize the database

Run the database initialization and seed process:

```bash
python -m database.seed_data
```

**Note:** The seed script resets and repopulates the development database. Do not run it against a database containing records you need to preserve.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## Running Tests

MedConnect includes automated tests for its AI workflow, confidence assessment, response validation, database operations, and follow-up chat.

Run the test suite:

```bash
python -m pytest tests/test_medconnect.py -v
```

### Test Coverage

The current test suite contains 17 tests covering:

- High, Medium, and Low confidence assessment.
- Missing and historical evidence.
- Conflicting evidence.
- Valid and malformed AI responses.
- Pydantic validation and normalization.
- Alert workflow execution.
- Multiple alert processing.
- API timeout handling.
- Malformed JSON handling.
- Follow-up chat.
- Marking alerts as completed.
- Structured suggested actions.
- Historical evidence recency explanations.

**Latest test result:** 17 passed.

### Test Report

The file `test_report.txt` contains the saved Pytest execution output.

To regenerate the report:

```powershell
python -m pytest -v 2>&1 | Tee-Object -FilePath test_report.txt
```

## Application Screenshots

The `screenshots/` directory contains screenshots demonstrating the application's interface and major features, including:

- CRM dashboard and KPI metrics.
- Alert listing and filtering.
- AI alert explanation popup.
- AI-generated summary and supporting evidence.
- Suggested follow-up actions.
- Confidence assessment and evidence recency.
- Follow-up conversation with the AI assistant.
- Doctor directory and doctor profiles.

## Security and Data Handling

- API credentials are stored in environment variables.
- The `.env` file is excluded from version control.
- SQLite database files are excluded from version control.
- Development data is intended for demonstration and testing.
- AI explanations are grounded in the available CRM context.

## Important Disclaimer

MedConnect is a CRM alert analysis and business follow-up assistance application. It is not intended to provide medical diagnoses, prescribe treatments, or replace professional medical judgment.

## Author

**Tamil Selvan**

B.Tech – Computer Science and Engineering  
Specialization: Artificial Intelligence and Machine Learning

## Project Information

Developed as part of the Greens Technologies project program.

**Project Title:** MedConnect – AI Alert Assistant

**Primary Objective:** Applying Generative AI and workflow orchestration to improve CRM alert understanding and business follow-up processes.
