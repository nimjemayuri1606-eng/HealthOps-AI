import os
import pytest

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from src.database.connection import Base, get_db
from src.main import app

# Import all models to register them with Base.metadata
from src.models.patient import Patient
from src.models.doctor import Doctor
from src.models.appointment import Appointment
from src.models.audit_log import AuditLog


# Load environment variables
load_dotenv()


# Read testing database configuration
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

TEST_DB_NAME = os.getenv("TEST_DB_NAME")
DB_NAME = os.getenv("DB_NAME")


# Validate configuration
if not all([
    DB_HOST,
    DB_USER,
    DB_PASSWORD,
    TEST_DB_NAME
]):
    raise ValueError(
        "Testing database configuration is incomplete."
    )


# Safety check: Never allow tests to use production database
if TEST_DB_NAME == DB_NAME:
    raise ValueError(
        "Testing database cannot be the main application database."
    )


# Create testing database URL
TEST_DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=TEST_DB_NAME,
)


# Create testing engine
test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True,
    echo=False,
)


# Create testing session factory
TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


# Database fixture
@pytest.fixture()
def db():

    # Reset tables before each test
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    database = TestingSessionLocal()

    try:
        yield database

    finally:
        database.close()


# FastAPI client fixture
@pytest.fixture()
def client(db):

    def override_get_db():

        try:
            yield db

        finally:
            pass

    # Override application database dependency
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    # Restore original dependencies
    app.dependency_overrides.pop(get_db, None)