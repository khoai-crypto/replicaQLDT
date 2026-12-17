"""API regression coverage for the student registration portal (UC005/UC006)."""

from sqlalchemy import select

from app.entity import CourseSection, Lecturer, Room, Subject
from tests.conftest import login


def _registration_portal_world(db_session):
    lecturer = db_session.scalars(select(Lecturer)).first()
    assert lecturer is not None

    room = Room(room_code="REG-PORTAL-01", building="TEST", capacity=30)
    subject = Subject(
        subject_code="REGPORTAL",
        name="Kiểm thử cổng đăng ký",
        credits=3,
    )
    db_session.add_all([room, subject])
    db_session.flush()

    section = CourseSection(
        section_code="REG-PORTAL-01",
        subject_id=subject.id,
        lecturer_id=lecturer.id,
        room_id=room.id,
        day_of_week=4,
        start_period=1,
        end_period=3,
        start_week=1,
        end_week=20,
        max_capacity=1,
        current_enrollment=0,
    )
    db_session.add(section)
    db_session.commit()
    return section


def test_registration_portal_register_refresh_and_cancel_regression(client, db_session):
    student_headers = login(client, "sv1", "Sv@12345")
    section = _registration_portal_world(db_session)
    params = {"page": 1, "size": 50}

    catalog_before = client.get("/api/sections", params=params, headers=student_headers)
    assert catalog_before.status_code == 200, catalog_before.text
    catalog_page = catalog_before.json()
    assert {"items", "page", "size", "totalItems", "totalPages"} <= set(catalog_page)
    before = next(item for item in catalog_page["items"] if item["id"] == section.id)
    assert before["currentEnrollment"] == 0
    assert before["remainingSeats"] == 1
    assert before["full"] is False
    assert before["registeredByMe"] is False

    created = client.post(
        "/api/registrations",
        json={"sectionId": section.id},
        headers=student_headers,
    )
    assert created.status_code == 201, created.text
    registration = created.json()
    registration_id = registration["id"]
    assert registration["section"]["id"] == section.id
    assert registration["section"]["registeredByMe"] is True

    duplicate = client.post(
        "/api/registrations",
        json={"sectionId": section.id},
        headers=student_headers,
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["error"] == "ALREADY_REGISTERED"

    mine_after_register = client.get("/api/registrations/me", headers=student_headers)
    assert mine_after_register.status_code == 200, mine_after_register.text
    registered_items = mine_after_register.json()["items"]
    assert [item["id"] for item in registered_items] == [registration_id]

    catalog_after_register = client.get("/api/sections", params=params, headers=student_headers)
    assert catalog_after_register.status_code == 200, catalog_after_register.text
    after_register = next(
        item for item in catalog_after_register.json()["items"] if item["id"] == section.id
    )
    assert after_register["currentEnrollment"] == 1
    assert after_register["remainingSeats"] == 0
    assert after_register["full"] is True
    assert after_register["registeredByMe"] is True

    cancelled = client.delete(
        f"/api/registrations/{registration_id}",
        headers=student_headers,
    )
    assert cancelled.status_code == 204, cancelled.text

    mine_after_cancel = client.get("/api/registrations/me", headers=student_headers)
    assert mine_after_cancel.status_code == 200, mine_after_cancel.text
    assert mine_after_cancel.json()["items"] == []

    catalog_after_cancel = client.get("/api/sections", params=params, headers=student_headers)
    assert catalog_after_cancel.status_code == 200, catalog_after_cancel.text
    after_cancel = next(
        item for item in catalog_after_cancel.json()["items"] if item["id"] == section.id
    )
    assert after_cancel["currentEnrollment"] == 0
    assert after_cancel["remainingSeats"] == 1
    assert after_cancel["full"] is False
    assert after_cancel["registeredByMe"] is False


def test_registration_portal_requires_student_authentication(client):
    assert client.get("/api/registrations/me").status_code == 401
    assert client.post("/api/registrations", json={"sectionId": 1}).status_code == 401

    lecturer_headers = login(client, "gv1", "Gv@12345")
    assert client.get("/api/registrations/me", headers=lecturer_headers).status_code == 403
    assert (
        client.post(
            "/api/registrations",
            json={"sectionId": 1},
            headers=lecturer_headers,
        ).status_code
        == 403
    )
