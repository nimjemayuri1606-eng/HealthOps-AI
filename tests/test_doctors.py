# Test 1: Create a new doctor
def test_create_doctor(client):

    doctor_data = {
        "doctor_name": "Dr. Amit Sharma",
        "specialization": "Cardiology",
        "email": "amit@example.com",
        "available": True
    }

    response = client.post(
        "/doctors/",
        json=doctor_data
    )

    assert response.status_code == 201

    data = response.json()

    assert data["doctor_name"] == "Dr. Amit Sharma"
    assert data["specialization"] == "Cardiology"
    assert data["email"] == "amit@example.com"
    assert data["available"] is True
    assert data["doctor_id"] is not None


# Test 2: Get all doctors
def test_get_all_doctors(client):

    doctor_data = {
        "doctor_name": "Dr. Priya Sharma",
        "specialization": "Neurology",
        "email": "priya@example.com",
        "available": True
    }

    client.post("/doctors/", json=doctor_data)

    response = client.get("/doctors/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["doctor_name"] == "Dr. Priya Sharma"


# Test 3: Get doctor by ID
def test_get_doctor_by_id(client):

    doctor_data = {
        "doctor_name": "Dr. Rahul Kumar",
        "specialization": "Orthopedics",
        "email": "rahul@example.com",
        "available": True
    }

    create_response = client.post(
        "/doctors/",
        json=doctor_data
    )

    doctor_id = create_response.json()["doctor_id"]

    response = client.get(
        f"/doctors/{doctor_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["doctor_id"] == doctor_id
    assert data["doctor_name"] == "Dr. Rahul Kumar"


# Test 4: Get nonexistent doctor
def test_get_nonexistent_doctor(client):

    response = client.get("/doctors/99999")

    assert response.status_code == 404

    assert response.json()["detail"] == "Doctor not found"


# Test 5: Duplicate doctor email
def test_duplicate_doctor_email(client):

    doctor_data = {
        "doctor_name": "Dr. Amit Sharma",
        "specialization": "Cardiology",
        "email": "duplicate@example.com",
        "available": True
    }

    first_response = client.post(
        "/doctors/",
        json=doctor_data
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/doctors/",
        json=doctor_data
    )

    assert second_response.status_code == 409


# Test 6: Missing required fields
def test_create_doctor_missing_fields(client):

    doctor_data = {
        "doctor_name": "Dr. Amit Sharma"
    }

    response = client.post(
        "/doctors/",
        json=doctor_data
    )

    assert response.status_code == 422


# Test 7: Invalid email
def test_create_doctor_invalid_email(client):

    doctor_data = {
        "doctor_name": "Dr. Amit Sharma",
        "specialization": "Cardiology",
        "email": "invalid-email",
        "available": True
    }

    response = client.post(
        "/doctors/",
        json=doctor_data
    )

    assert response.status_code == 422


# Test 8: Get doctors by specialization
def test_get_doctors_by_specialization(client):

    doctor1 = {
        "doctor_name": "Dr. Amit Sharma",
        "specialization": "Cardiology",
        "email": "amit@example.com",
        "available": True
    }

    doctor2 = {
        "doctor_name": "Dr. Priya Sharma",
        "specialization": "Neurology",
        "email": "priya@example.com",
        "available": True
    }

    client.post("/doctors/", json=doctor1)
    client.post("/doctors/", json=doctor2)

    response = client.get(
        "/doctors/specialization/Cardiology"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["specialization"] == "Cardiology"


# Test 9: Create unavailable doctor
def test_create_unavailable_doctor(client):

    doctor_data = {
        "doctor_name": "Dr. John Mathew",
        "specialization": "Dermatology",
        "email": "john@example.com",
        "available": False
    }

    response = client.post(
        "/doctors/",
        json=doctor_data
    )

    assert response.status_code == 201

    data = response.json()

    assert data["available"] is False