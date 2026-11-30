LLM Output Arbitration System

Project Overview

The LLM Output Arbitration System is a framework designed to evaluate AI-generated responses using multiple specialized critics and an adjudication mechanism.

It aims to improve the reliability, quality, and trustworthiness of AI-generated outputs by identifying factual errors, logical inconsistencies, and incomplete information.

Key Features

- Factual Accuracy Critic: Evaluates factual correctness.
- Logical Consistency Critic: Identifies contradictions and reasoning errors.
- Completeness Critic: Checks whether responses adequately address the question.
- Disagreement Detection: Identifies differences in critic assessments.
- AI Adjudication: Produces a final verdict based on critic reports.
- Retry and Fallback: Handles model failures and unavailable providers.
- Perfect Agreement Short Circuit: Avoids unnecessary adjudication when critics agree.
- Degraded Evaluation: Supports evaluation when some model providers are unavailable.
- Single Evaluation: Evaluates individual AI-generated responses.
- Batch Evaluation: Evaluates multiple responses from CSV files.
- REST API: Provides endpoints for external integration.
- SQLite Storage: Stores arbitration results and evaluation history.
- Analytics: Calculates quality scores, confidence, confirmed issues, and quality distribution.

System Architecture

1. User submits a question and AI-generated response.
2. Specialized critics evaluate the response.
3. Critic reports are collected.
4. Disagreements are identified.
5. The adjudication mechanism analyses the reports.
6. A final verdict is generated.
7. Results are displayed through the Streamlit interface.
8. Evaluation records are stored in SQLite.
9. FastAPI provides access to arbitration and analytics endpoints.

Technology Stack

Component| Technology
Programming Language| Python
AI Workflow| LangGraph
Local LLM| Ollama (Llama 3.2)
Data Validation| Pydantic
User Interface| Streamlit
Backend API| FastAPI
Database| SQLite
Data Processing| Pandas
Testing| Pytest

Project Structure

LLM_Output_Arbitration_System/
│
├── app.py
├── app/
│   ├── schemas/
│   ├── critics/
│   ├── prompts/
│   ├── utils/
│   ├── graph/
│   └── api/
│       └── main.py
│
├── tests/
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env
├── .gitignore
└── README.md

Installation and Setup

1. Clone the repository

git clone <your-repository-url>
cd LLM_Output_Arbitration_System

2. Create a virtual environment

python -m venv venv

3. Activate the environment

Windows:

venv\Scripts\activate

4. Install dependencies

pip install -r requirements.txt

5. Install and configure Ollama

Download Ollama and pull the local model:

ollama pull llama3.2

Ensure the Ollama service is running.

Running the Application

Streamlit Interface

python -m streamlit run app.py

FastAPI Server

python -m uvicorn app.api.main:app --reload

API Documentation

Open:

http://127.0.0.1:8000/docs

API Endpoints

Method| Endpoint| Description
GET| "/"| API health check
POST| "/v1/arbitrate"| Evaluate a single response
POST| "/v1/arbitrate/batch"| Evaluate multiple responses
GET| "/v1/arbitrations/{id}"| Retrieve a saved evaluation
GET| "/v1/analytics"| View evaluation analytics

Database

The system uses SQLite to persist:

- Arbitration IDs
- Questions and AI-generated responses
- Final verdicts
- Critic reports
- Disagreement information
- Degraded evaluation status
- Evaluation timestamps

Database file: "arbitrations.db"

Testing

Run the automated API tests:

python -m pytest tests/test_api.py -v

The API test suite currently contains five passing tests covering the home endpoint, analytics, saved-record retrieval, and missing-record handling.

Current Implementation Status

- Three specialized critic components implemented.
- LangGraph arbitration workflow implemented.
- Local Ollama fallback integration implemented.
- Streamlit single and batch evaluation implemented.
- FastAPI endpoints implemented and manually verified.
- SQLite persistence implemented.
- Analytics endpoint implemented and verified.
- Five automated API tests passing.
- Docker configuration files prepared; container execution is not yet verified.

Future Enhancements

- Improve factual evidence validation.
- Integrate live external LLM providers when available.
- Improve critic disagreement analysis.
- Expand automated workflow testing.
- Complete and validate Docker deployment.
- Improve evaluation accuracy and confidence calibration.

Project Objective

To develop a structured, multi-critic arbitration framework that helps identify unreliable AI-generated content and produces more transparent, evidence-based evaluation results.
