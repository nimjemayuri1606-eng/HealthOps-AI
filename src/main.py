from fastapi import FastAPI

from src.api.patient_routes import router as patient_router
from src.api.doctor_routes import router as doctor_router
from src.api.appointment_routes import router as appointment_router
from src.api.audit_log_routes import router as audit_log_router


app = FastAPI(
    title="HealthOps AI",
    description="MCP-Powered Healthcare Operations Assistant",
    version="1.0.0"
)


# Register API routers
app.include_router(patient_router)
app.include_router(doctor_router)
app.include_router(appointment_router)
app.include_router(audit_log_router)


@app.get("/")
def home():
    return {
        "project": "HealthOps AI",
        "message": "Healthcare Operations Assistant API is running!",
        "status": "Healthy",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "MySQL",
        "application": "HealthOps AI"
    }