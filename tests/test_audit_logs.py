# Helper: Create patient
def create_test_patient(client):

    response = client.post(
        "/patients/",
        json={
            "patient_name": "Rahul Sharma",
            "email": "rahul.audit@example.com",
            "phone": "9876543210",
            "date_of_birth": "1995-05-15"
        }
    )

    assert response.status_code == 201

    return response.json()["patient_id"]


# Helper: Create doctor
def create_test_doctor(client):

    response = client.post(
        "/doctors/",
        json={
            "doctor_name": "Dr. Amit Sharma",
            "specialization": "Cardiology",
            "email": "amit.audit@example.com",
            "available": True
        }
    )

    assert response.status_code == 201

    return response.json()["doctor_id"]


# Helper: Create appointment
def create_test_appointment(client):

    patient_id = create_test_patient(client)
    doctor_id = create_test_doctor(client)

    response = client.post(
        "/appointments/",
        json={
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_datetime": "2030-01-15T10:00:00",
            "duration_minutes": 30,
            "appointment_type": "Regular Checkup"
        }
    )

    assert response.status_code == 201

    return response.json()


# Test 1: Get all audit logs
def test_get_all_audit_logs(client):

    response = client.get("/audit-logs/")

    assert response.status_code == 200

    assert isinstance(response.json(), list)


# Test 2: Verify appointment creation generates audit log
def test_appointment_creation_audit_log(client):

    appointment = create_test_appointment(client)

    response = client.get("/audit-logs/")

    assert response.status_code == 200

    logs = response.json()

    assert len(logs) == 1

    log = logs[0]

    assert log["actor"] == "system"
    assert log["action"] == "APPOINTMENT_CREATED"
    assert log["entity_type"] == "Appointment"
    assert log["entity_id"] == appointment["appointment_id"]


# Test 3: Verify audit log details
def test_appointment_creation_audit_details(client):

    appointment = create_test_appointment(client)

    response = client.get("/audit-logs/")

    log = response.json()[0]

    assert log["details"]["patient_id"] == appointment["patient_id"]
    assert log["details"]["doctor_id"] == appointment["doctor_id"]
    assert log["details"]["appointment_status"] == "Scheduled"


# Test 4: Get audit log by ID
def test_get_audit_log_by_id(client):

    appointment = create_test_appointment(client)

    logs_response = client.get("/audit-logs/")

    log_id = logs_response.json()[0]["log_id"]

    response = client.get(
        f"/audit-logs/{log_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["log_id"] == log_id
    assert data["entity_id"] == appointment["appointment_id"]
    assert data["action"] == "APPOINTMENT_CREATED"


# Test 5: Get nonexistent audit log
def test_get_nonexistent_audit_log(client):

    response = client.get("/audit-logs/99999")

    assert response.status_code == 404

    assert response.json()["detail"] == "Audit log not found"


# Test 6: Verify appointment cancellation generates audit log
def test_appointment_cancellation_audit_log(client):

    appointment = create_test_appointment(client)

    appointment_id = appointment["appointment_id"]

    cancellation_response = client.delete(
        f"/appointments/{appointment_id}"
    )

    assert cancellation_response.status_code == 200

    response = client.get("/audit-logs/")

    logs = response.json()

    assert len(logs) == 2

    cancellation_logs = [
        log for log in logs
        if log["action"] == "APPOINTMENT_CANCELLED"
    ]

    assert len(cancellation_logs) == 1

    log = cancellation_logs[0]

    assert log["actor"] == "system"
    assert log["entity_type"] == "Appointment"
    assert log["entity_id"] == appointment_id
    assert log["details"]["appointment_status"] == "Cancelled"


# Test 7: Verify audit log persistence
def test_audit_log_persistence(client):

    appointment = create_test_appointment(client)

    logs_response = client.get("/audit-logs/")

    log_id = logs_response.json()[0]["log_id"]

    # Retrieve the same log separately
    response = client.get(
        f"/audit-logs/{log_id}"
    )

    assert response.status_code == 200

    assert response.json()["action"] == "APPOINTMENT_CREATED"

    assert response.json()["entity_id"] == appointment["appointment_id"]