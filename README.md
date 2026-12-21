# HealthOps-AI
### MCP-Powered Healthcare Operations Assistant

HealthOps-AI is an intelligent healthcare operations assistant built using Generative AI, Multi-Agent Architecture, and the Model Context Protocol (MCP).

The system helps manage healthcare operations such as patient information retrieval, doctor information retrieval, appointment booking, cancellation, rescheduling, and audit logging through a conversational interface.

## Project Overview

HealthOps-AI combines a FastAPI backend, MySQL database, MCP tools, a Multi-Agent system, and a locally hosted Qwen LLM to process healthcare operation requests.

## Key Features

- Patient information retrieval
- Doctor information retrieval
- Appointment booking
- Appointment cancellation
- Appointment rescheduling
- Appointment conflict detection
- User confirmation before appointment operations
- Audit logging for operational activities
- Multi-Agent request orchestration
- MCP server and client integration
- Conversational interface using Streamlit
- REST API using FastAPI
- MySQL database integration
- Automated testing using Pytest

## Architecture

User
↓
Streamlit UI
↓
HealthOps AI Assistant
↓
Qwen 2.5 3B LLM
↓
Supervisor Agent
↓
Specialized Agents
- Patient Agent
- Doctor Agent
- Appointment Agent
- Audit Agent
↓
MCP Client
↓
MCP Server and Tools
↓
FastAPI Services
↓
MySQL Database

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | MySQL |
| ORM | SQLAlchemy |
| LLM | Qwen 2.5 3B |
| LLM Runtime | Ollama |
| AI Architecture | Multi-Agent System |
| Tool Integration | Model Context Protocol (MCP) |
| Testing | Pytest |
| Database Driver | PyMySQL |

## Project Structure

```text
HealthOps-AI/
│
├── src/
│   ├── agents/
│   ├── api/
│   ├── database/
│   ├── genai/
│   ├── mcp_client/
│   ├── mcp_server/
│   ├── models/
│   ├── orchestration/
│   ├── schemas/
│   ├── services/
│   ├── ui/
│   ├── utils/
│   └── main.py
│
├── tests/
│   ├── conftest.py
│   ├── test_appointments.py
│   ├── test_audit_logs.py
│   ├── test_doctors.py
│   ├── test_genai_assistant.py
│   ├── test_orchestrator.py
│   └── test_patients.py
│
├── .gitignore
└── README.md
```

## Database

The application uses MySQL.

Database tables:
- Patients
- Doctors
- Appointments
- Audit Logs

Database credentials are configured through environment variables.

## Testing

Automated tests are implemented using Pytest.

The project has successfully passed 14 automated tests during development.

Manual validation has also been performed for appointment booking, conflict detection, cancellation, rescheduling, audit logging, and patient/doctor information retrieval.

## Local LLM

The application uses Qwen 2.5 3B through Ollama.

Model:

```text
qwen2.5:3b
```

Ollama runs locally and provides structured JSON responses for the assistant.

## Future Enhancements

- Docker containerization
- Cloud deployment using Microsoft Azure or AWS
- CI/CD pipeline using GitHub Actions
- Enhanced monitoring and logging
- Improved user interface
- Role-based access control
- Healthcare analytics dashboard

## Author

Mayuri

## GitHub Repository

[HealthOps-AI](https://github.com/nimjemayuri1606-eng/HealthOps-AI)