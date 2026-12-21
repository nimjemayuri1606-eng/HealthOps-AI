from datetime import date

import pytest


# Test 1: Create a new patient
def test_create_patient(client):

    patient_data = {
        "patient_name": "Rahul Sharma",
        "email": "rahul@example.com",
        "phone": "9876543210",
        "date_of_birth": "1995-05-15"
    }

    response = client.post(
        "/patients/",
        json=patient_data
    )

    assert response.status_code == 201

    data = response.json()

    assert data["patient_name"] == "Rahul Sharma"
    assert data["email"] == "rahul@example.com"
    assert data["phone"] == "9876543210"
    assert data["patient_id"] is not None


# Test 2: Get all patients
def test_get_all_patients(client):

    patient_data = {
        "patient_name": "Priya Sharma",
        "email": "priya@example.com",
        "phone": "9876543211",
        "date_of_birth": "1998-08-20"
    }

    client.post("/patients/", json=patient_data)

    response = client.get("/patients/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["patient_name"] == "Priya Sharma"


# Test 3: Get patient by ID
def test_get_patient_by_id(client):

    patient_data = {
        "patient_name": "Amit Kumar",
        "email": "amit@example.com",
        "phone": "9876543212",
        "date_of_birth": "1990-03-10"
    }

    create_response = client.post(
        "/patients/",
        json=patient_data
    )

    patient_id = create_response.json()["patient_id"]

    response = client.get(
        f"/patients/{patient_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["patient_id"] == patient_id
    assert data["patient_name"] == "Amit Kumar"


# Test 4: Get nonexistent patient
def test_get_nonexistent_patient(client):

    response = client.get("/patients/99999")

    assert response.status_code == 404

    assert response.json()["detail"] == "Patient not found"


# Test 5: Duplicate patient email
def test_duplicate_patient_email(client):

    patient_data = {
        "patient_name": "Rahul Sharma",
        "email": "duplicate@example.com",
        "phone": "9876543210",
        "date_of_birth": "1995-05-15"
    }

    first_response = client.post(
        "/patients/",
        json=patient_data
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/patients/",
        json=patient_data
    )

    assert second_response.status_code == 409


# Test 6: Missing required fields
def test_create_patient_missing_fields(client):

    patient_data = {
        "patient_name": "Rahul Sharma"
    }

    response = client.post(
        "/patients/",
        json=patient_data
    )

    assert response.status_code == 422


# Test 7: Invalid email format
def test_create_patient_invalid_email(client):

    patient_data = {
        "patient_name": "Rahul Sharma",
        "email": "invalid-email",
        "phone": "9876543210",
        "date_of_birth": "1995-05-15"
    }

    response = client.post(
        "/patients/",
        json=patient_data
    )

    assert response.status_code == 422