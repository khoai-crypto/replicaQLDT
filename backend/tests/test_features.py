from app.entity import Room, Subject
from tests.conftest import login


def _seed_basic_catalog(db_session):
    room = Room(room_code="D9-301", building="D9", capacity=60)
    subject = Subject(subject_code="IT3180", name="Công nghệ phần mềm", credits=3)
    db_session.add_all([room, subject])
    db_session.commit()
    return room, subject


def test_uc002_manage_subjects(client, db_session):
    admin_headers = login(client, "admin", "Admin@123")

    create_res = client.post(
        "/api/subjects",
        json={"subjectCode": "IT3080", "name": "Mạng máy tính", "credits": 3},
        headers=admin_headers,
    )
    assert create_res.status_code == 201
    created_id = create_res.json()["id"]

    dup_res = client.post(
        "/api/subjects",
        json={"subjectCode": "IT3080", "name": "Mạng máy tính trùng", "credits": 3},
        headers=admin_headers,
    )
    assert dup_res.status_code == 409
    assert dup_res.json()["error"] == "DUPLICATE_CODE"

    list_res = client.get("/api/subjects", headers=admin_headers)
    assert list_res.status_code == 200
    assert any(item["subjectCode"] == "IT3080" for item in list_res.json()["items"])

    update_res = client.put(
        f"/api/subjects/{created_id}",
        json={"name": "Mạng máy tính nâng cao", "credits": 4},
        headers=admin_headers,
    )
    assert update_res.status_code == 200
    assert update_res.json()["name"] == "Mạng máy tính nâng cao"


def test_uc002_manage_sections_and_conflicts(client, db_session):
    admin_headers = login(client, "admin", "Admin@123")
    room, subject = _seed_basic_catalog(db_session)

    section1_payload = {
        "sectionCode": "150001",
        "subjectId": subject.id,
        "lecturerId": 1,
        "roomId": room.id,
        "dayOfWeek": 2,
        "startPeriod": 1,
        "endPeriod": 3,
        "startWeek": 1,
        "endWeek": 15,
        "maxCapacity": 50,
    }
    res1 = client.post("/api/sections", json=section1_payload, headers=admin_headers)
    assert res1.status_code == 201

    section2_payload = {
        "sectionCode": "150002",
        "subjectId": subject.id,
        "lecturerId": 1,
        "roomId": room.id,
        "dayOfWeek": 2,
        "startPeriod": 2,
        "endPeriod": 4,
        "startWeek": 5,
        "endWeek": 10,
        "maxCapacity": 50,
    }
    res2 = client.post("/api/sections", json=section2_payload, headers=admin_headers)
    assert res2.status_code == 409
    assert res2.json()["error"] == "SCHEDULE_CONFLICT"


def test_uc005_uc006_student_registration_and_cancel(client, db_session):
    admin_headers = login(client, "admin", "Admin@123")
    student_headers = login(client, "sv1", "Sv@12345")
    room, subject = _seed_basic_catalog(db_session)

    sec_payload = {
        "sectionCode": "150005",
        "subjectId": subject.id,
        "lecturerId": 1,
        "roomId": room.id,
        "dayOfWeek": 3,
        "startPeriod": 1,
        "endPeriod": 3,
        "startWeek": 1,
        "endWeek": 15,
        "maxCapacity": 1,
    }
    sec_res = client.post("/api/sections", json=sec_payload, headers=admin_headers)
    assert sec_res.status_code == 201
    sec_id = sec_res.json()["id"]

    current_sections = client.get("/api/sections", headers=student_headers)
    assert current_sections.status_code == 200
    assert any(item["id"] == sec_id for item in current_sections.json()["items"])

    reg_res = client.post("/api/registrations", json={"sectionId": sec_id}, headers=student_headers)
    assert reg_res.status_code == 201
    reg_id = reg_res.json()["id"]
    assert reg_res.json()["section"]["registeredByMe"] is True

    dup_reg = client.post("/api/registrations", json={"sectionId": sec_id}, headers=student_headers)
    assert dup_reg.status_code == 409
    assert dup_reg.json()["error"] == "ALREADY_REGISTERED"

    current_regs = client.get("/api/registrations/me", headers=student_headers)
    assert current_regs.status_code == 200
    assert len(current_regs.json()["items"]) == 1

    timetable_res = client.get(
        "/api/students/me/timetable",
        params={"week": 2},
        headers=student_headers,
    )
    assert timetable_res.status_code == 200
    assert len(timetable_res.json()["items"]) == 1
    assert timetable_res.json()["items"][0]["sectionCode"] == "150005"

    current_student_timetable = client.get("/api/students/me/timetable", headers=student_headers)
    assert current_student_timetable.status_code == 200
    assert len(current_student_timetable.json()["items"]) == 1

    gv_headers = login(client, "gv1", "Gv@12345")
    roster_res = client.get(f"/api/sections/{sec_id}/students", headers=gv_headers)
    assert roster_res.status_code == 200
    assert roster_res.json()["currentEnrollment"] == 1
    assert roster_res.json()["items"][0]["studentCode"] == "20210001"

    lec_timetable = client.get(
        "/api/lecturers/me/timetable",
        params={"week": 2},
        headers=gv_headers,
    )
    assert lec_timetable.status_code == 200
    assert len(lec_timetable.json()["items"]) == 1

    current_lecturer_timetable = client.get("/api/lecturers/me/timetable", headers=gv_headers)
    assert current_lecturer_timetable.status_code == 200
    assert len(current_lecturer_timetable.json()["items"]) == 1

    current_lecturer_sections = client.get("/api/lecturers/me/sections", headers=gv_headers)
    assert current_lecturer_sections.status_code == 200
    assert len(current_lecturer_sections.json()["items"]) == 1

    del_res = client.delete(f"/api/registrations/{reg_id}", headers=student_headers)
    assert del_res.status_code == 204

    after_cancel = client.get("/api/registrations/me", headers=student_headers)
    assert len(after_cancel.json()["items"]) == 0
