# Helper function: Create a patient
def create_test_patient(client):

    patient_data = {
        "patient_name": "Rahul Sharma",
        "email": "rahul.appointment@example.com",
        "phone": "9876543210",
        "date_of_birth": "1995-05-15"
    }

    response = client.post(
        "/patients/",
        json=patient_data
    )

    assert response.status_code == 201

    return response.json()["patient_id"]


# Helper function: Create a doctor
def create_test_doctor(client, available=True):

    doctor_data = {
        "doctor_name": "Dr. Amit Sharma",
        "specialization": "Cardiology",
        "email": "amit.appointment@example.com",
        "available": available
    }

    response = client.post(
        "/doctors/",
        json=doctor_data
    )

    assert response.status_code == 201

    return response.json()["doctor_id"]


# Helper function: Prepare appointment data
def create_appointment_data(patient_id, doctor_id, appointment_time="2030-01-15T10:00:00"):

    return {
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "appointment_datetime": appointment_time,
        "duration_minutes": 30,
        "appointment_type": "Regular Checkup"
    }


# Test 1: Successfully create appointment
def test_create_appointment(client):

    patient_id = create_test_patient(client)
    doctor_id = create_test_doctor(client)

    appointment_data = create_appointment_data(
        patient_id,
        doctor_id
    )

    response = client.post(
        "/appointments/",
        json=appointment_data
    )

    assert response.status_code == 201

    data = response.json()

    assert data["patient_id"] == patient_id
    assert data["doctor_id"] == doctor_id
    assert data["appointment_status"] == "Scheduled"
    assert data["duration_minutes"] == 30
    assert data["appointment_id"] is not None


# Test 2: Get appointment by ID
def test_get_appointment_by_id(client):

    patient_id = create_test_patient(client)
    doctor_id = create_test_doctor(client)

    appointment_data = create_appointment_data(
        patient_id,
        doctor_id
    )

    create_response = client.post(
        "/appointments/",
        json=appointment_data
    )

    appointment_id = create_response.json()["appointment_id"]

    response = client.get(
        f"/appointments/{appointment_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["appointment_id"] == appointment_id
    assert data["appointment_status"] == "Scheduled"


# Test 3: Get appointments by patient ID
def test_get_patient_appointments(client):

    patient_id = create_test_patient(client)
    doctor_id = create_test_doctor(client)

    appointment_data = create_appointment_data(
        patient_id,
        doctor_id
    )

    client.post(
        "/appointments/",
        json=appointment_data
    )

    response = client.get(
        f"/appointments/patient/{patient_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["patient_id"] == patient_id


# Test 4: Get nonexistent appointment
def test_get_nonexistent_appointment(client):

    response = client.get("/appointments/99999")

    assert response.status_code == 404

    assert response.json()["detail"] == "Appointment not found"


# Test 5: Appointment with nonexistent patient
def test_appointment_invalid_patient(client):

    doctor_id = create_test_doctor(client)

    appointment_data = create_appointment_data(
        99999,
        doctor_id
    )

    response = client.post(
        "/appointments/",
        json=appointment_data
    )

    assert response.status_code == 400

    assert response.json()["detail"] == "Patient not found."


# Test 6: Appointment with nonexistent doctor
def test_appointment_invalid_doctor(client):

    patient_id = create_test_patient(client)

    appointment_data = create_appointment_data(
        patient_id,
        99999
    )

    response = client.post(
        "/appointments/",
        json=appointment_data
    )

    assert response.status_code == 400

    assert response.json()["detail"] == "Doctor not found."


# Test 7: Appointment with unavailable doctor
def test_appointment_unavailable_doctor(client):

    patient_id = create_test_patient(client)

    doctor_id = create_test_doctor(
        client,
        available=False
    )

    appointment_data = create_appointment_data(
        patient_id,
        doctor_id
    )

    response = client.post(
        "/appointments/",
        json=appointment_data
    )

    assert response.status_code == 400

    assert response.json()["detail"] == "Doctor is currently unavailable."


# Test 8: Prevent doctor double booking
def test_doctor_double_booking(client):

    patient_id = create_test_patient(client)
    doctor_id = create_test_doctor(client)

    first_appointment = create_appointment_data(
        patient_id,
        doctor_id,
        "2030-01-15T10:00:00"
    )

    first_response = client.post(
        "/appointments/",
        json=first_appointment
    )

    assert first_response.status_code == 201

    # Create another patient
    second_patient = client.post(
        "/patients/",
        json={
            "patient_name": "Priya Sharma",
            "email": "priya.appointment@example.com"
        }
    )

    second_patient_id = second_patient.json()["patient_id"]

    second_appointment = create_appointment_data(
        second_patient_id,
        doctor_id,
        "2030-01-15T10:15:00"
    )

    response = client.post(
        "/appointments/",
        json=second_appointment
    )

    assert response.status_code == 400

    assert "conflicts" in response.json()["detail"]


# Test 9: Prevent patient double booking
def test_patient_double_booking(client):

    patient_id = create_test_patient(client)

    first_doctor = create_test_doctor(client)

    first_appointment = create_appointment_data(
        patient_id,
        first_doctor,
        "2030-01-15T10:00:00"
    )

    first_response = client.post(
        "/appointments/",
        json=first_appointment
    )

    assert first_response.status_code == 201

    second_doctor = client.post(
        "/doctors/",
        json={
            "doctor_name": "Dr. Priya",
            "specialization": "Neurology",
            "email": "priya.neuro@example.com",
            "available": True
        }
    )

    second_doctor_id = second_doctor.json()["doctor_id"]

    second_appointment = create_appointment_data(
        patient_id,
        second_doctor_id,
        "2030-01-15T10:15:00"
    )

    response = client.post(
        "/appointments/",
        json=second_appointment
    )

    assert response.status_code == 400

    assert "conflicts" in response.json()["detail"]


# Test 10: Allow non-overlapping appointments
def test_non_overlapping_appointments(client):

    patient_id = create_test_patient(client)
    doctor_id = create_test_doctor(client)

    first_appointment = create_appointment_data(
        patient_id,
        doctor_id,
        "2030-01-15T10:00:00"
    )

    first_response = client.post(
        "/appointments/",
        json=first_appointment
    )

    assert first_response.status_code == 201

    second_patient = client.post(
        "/patients/",
        json={
            "patient_name": "Priya Sharma",
            "email": "priya.nonoverlap@example.com"
        }
    )

    second_patient_id = second_patient.json()["patient_id"]

    second_appointment = create_appointment_data(
        second_patient_id,
        doctor_id,
        "2030-01-15T10:30:00"
    )

    response = client.post(
        "/appointments/",
        json=second_appointment
    )

    assert response.status_code == 201


# Test 11: Cancel appointment
def test_cancel_appointment(client):

    patient_id = create_test_patient(client)
    doctor_id = create_test_doctor(client)

    appointment_data = create_appointment_data(
        patient_id,
        doctor_id
    )

    create_response = client.post(
        "/appointments/",
        json=appointment_data
    )

    appointment_id = create_response.json()["appointment_id"]

    response = client.delete(
        f"/appointments/{appointment_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["appointment_status"] == "Cancelled"


# Test 12: Cancel nonexistent appointment
def test_cancel_nonexistent_appointment(client):

    response = client.delete(
        "/appointments/99999"
    )

    assert response.status_code == 400

    assert response.json()["detail"] == "Appointment not found."


# Test 13: Prevent cancelling an appointment twice
def test_cancel_appointment_twice(client):

    patient_id = create_test_patient(client)
    doctor_id = create_test_doctor(client)

    appointment_data = create_appointment_data(
        patient_id,
        doctor_id
    )

    create_response = client.post(
        "/appointments/",
        json=appointment_data
    )

    appointment_id = create_response.json()["appointment_id"]

    first_response = client.delete(
        f"/appointments/{appointment_id}"
    )

    assert first_response.status_code == 200

    second_response = client.delete(
        f"/appointments/{appointment_id}"
    )

    assert second_response.status_code == 400

    assert "Only scheduled appointments" in second_response.json()["detail"]


# Test 14: Reject zero appointment duration
def test_invalid_appointment_duration(client):

    patient_id = create_test_patient(client)
    doctor_id = create_test_doctor(client)

    appointment_data = create_appointment_data(
        patient_id,
        doctor_id
    )

    appointment_data["duration_minutes"] = 0

    response = client.post(
        "/appointments/",
        json=appointment_data
    )

    assert response.status_code == 422