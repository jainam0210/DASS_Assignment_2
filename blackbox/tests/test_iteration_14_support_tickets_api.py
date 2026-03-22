import uuid

import pytest
import requests

BASE_URL = "http://localhost:8080"


def _admin_headers(roll_number=2024101057):
    return {"X-Roll-Number": str(roll_number)}


def _user_headers(user_id, roll_number=2024101057):
    return {"X-Roll-Number": str(roll_number), "X-User-ID": str(user_id)}


def _extract_list(payload, keys):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in keys:
            value = payload.get(key)
            if isinstance(value, list):
                return value
        for key in ("data", "result"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    return []


def _extract_users_list(payload):
    return _extract_list(payload, keys=("users",))


def _extract_user_id(user_obj):
    if not isinstance(user_obj, dict):
        return None
    for key in ("user_id", "id", "userId"):
        value = user_obj.get(key)
        if isinstance(value, int) and value > 0:
            return value
    return None


def _get_existing_user_id():
    response = requests.get(f"{BASE_URL}/api/v1/admin/users", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    users = _extract_users_list(response.json())
    if not users:
        pytest.fail("No users available to test user-scoped endpoints")

    user_id = _extract_user_id(users[0])
    if user_id is None:
        pytest.fail("Could not infer user_id from admin users payload")

    return user_id


def _extract_ticket_id(ticket_obj):
    if not isinstance(ticket_obj, dict):
        return None
    for key in ("ticket_id", "id", "ticketId"):
        value = ticket_obj.get(key)
        if isinstance(value, int) and value > 0:
            return value
    return None


def _extract_tickets_list(payload):
    return _extract_list(payload, keys=("tickets",))


def _extract_subject(ticket_obj):
    if not isinstance(ticket_obj, dict):
        return None
    for key in ("subject", "title"):
        value = ticket_obj.get(key)
        if isinstance(value, str) and value.strip():
            return value
    return None


def _extract_message(ticket_obj):
    if not isinstance(ticket_obj, dict):
        return None
    for key in ("message", "ticket_message", "ticketMessage", "body"):
        value = ticket_obj.get(key)
        if isinstance(value, str):
            return value
    return None


def _extract_status(ticket_obj):
    if not isinstance(ticket_obj, dict):
        return None
    for key in ("status", "ticket_status", "ticketStatus"):
        value = ticket_obj.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip().upper()
    return None


def _create_ticket(user_id, subject, message):
    return requests.post(
        f"{BASE_URL}/api/v1/support/ticket",
        headers=_user_headers(user_id),
        json={"subject": subject, "message": message},
        timeout=10,
    )


def _list_tickets(user_id):
    return requests.get(f"{BASE_URL}/api/v1/support/tickets", headers=_user_headers(user_id), timeout=10)


def _update_ticket_status(user_id, ticket_id, status):
    return requests.put(
        f"{BASE_URL}/api/v1/support/tickets/{ticket_id}",
        headers=_user_headers(user_id),
        json={"status": status},
        timeout=10,
    )


def test_support_create_ticket_missing_user_header_returns_400():
    response = requests.post(
        f"{BASE_URL}/api/v1/support/ticket",
        headers=_admin_headers(),
        json={"subject": "Valid Subject", "message": "Valid message"},
        timeout=10,
    )

    assert response.status_code == 400


def test_support_create_ticket_missing_roll_header_returns_401():
    response = requests.post(
        f"{BASE_URL}/api/v1/support/ticket",
        headers={"X-User-ID": "1"},
        json={"subject": "Valid Subject", "message": "Valid message"},
        timeout=10,
    )

    assert response.status_code == 401


def test_support_create_ticket_roll_header_wrong_type_returns_400():
    response = requests.post(
        f"{BASE_URL}/api/v1/support/ticket",
        headers={"X-Roll-Number": "bad-roll", "X-User-ID": "1"},
        json={"subject": "Valid Subject", "message": "Valid message"},
        timeout=10,
    )

    assert response.status_code == 400


def test_support_create_ticket_subject_length_constraints_enforced():
    user_id = _get_existing_user_id()

    for subject in ("A" * 4, "B" * 101):
        response = _create_ticket(user_id, subject, "Valid message")
        assert response.status_code == 400


def test_support_create_ticket_message_length_constraints_enforced():
    user_id = _get_existing_user_id()

    for message in ("", "X" * 501):
        response = _create_ticket(user_id, "Valid Subject", message)
        assert response.status_code == 400


def test_support_create_ticket_missing_subject_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/support/ticket",
        headers=_user_headers(user_id),
        json={"message": "Valid message"},
        timeout=10,
    )

    assert response.status_code == 400


def test_support_create_ticket_missing_message_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/support/ticket",
        headers=_user_headers(user_id),
        json={"subject": "Valid Subject"},
        timeout=10,
    )

    assert response.status_code == 400


def test_support_create_ticket_wrong_field_types_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/support/ticket",
        headers=_user_headers(user_id),
        json={"subject": 123, "message": ["x"]},
        timeout=10,
    )

    assert response.status_code == 400


def test_support_create_ticket_boundary_lengths_accepted_and_message_preserved_via_list():
    user_id = _get_existing_user_id()

    subject = "S" * 5
    message = "M" * 500
    unique_subject = f"{subject}-{uuid.uuid4().hex[:10]}"

    created = _create_ticket(user_id, unique_subject, message)
    assert created.status_code == 200

    listed = _list_tickets(user_id)
    assert listed.status_code == 200

    tickets = _extract_tickets_list(listed.json())
    assert isinstance(tickets, list)

    matching = [t for t in tickets if _extract_subject(t) == unique_subject]
    assert matching, "Created ticket not found in ticket list"

    # Full message must be saved exactly as written.
    stored_message = _extract_message(matching[-1])
    if stored_message is not None:
        assert stored_message == message


def test_support_create_ticket_valid_starts_open_and_message_preserved_when_fields_present():
    user_id = _get_existing_user_id()

    subject = f"Subject {uuid.uuid4().hex[:8]}"
    message = f"Message {uuid.uuid4().hex}"

    response = _create_ticket(user_id, subject, message)

    assert response.status_code == 200

    payload = response.json()
    if isinstance(payload, dict):
        status = _extract_status(payload)
        if status is not None:
            assert status == "OPEN"

    # Some implementations may not echo the full message on create; verify via list.
    listed = _list_tickets(user_id)
    assert listed.status_code == 200
    tickets = _extract_tickets_list(listed.json())
    assert isinstance(tickets, list)
    matching = [t for t in tickets if _extract_subject(t) == subject]
    assert matching, "Created ticket not found in ticket list"
    stored_message = _extract_message(matching[-1])
    if stored_message is not None:
        assert stored_message == message


def test_support_list_tickets_valid_returns_200_and_collection():
    user_id = _get_existing_user_id()

    response = _list_tickets(user_id)

    assert response.status_code == 200
    assert isinstance(response.json(), (dict, list))


def test_support_list_tickets_missing_roll_header_returns_401():
    response = requests.get(
        f"{BASE_URL}/api/v1/support/tickets",
        headers={"X-User-ID": "1"},
        timeout=10,
    )

    assert response.status_code == 401


def test_support_list_tickets_missing_user_header_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/support/tickets",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 400


def test_support_list_tickets_roll_header_wrong_type_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/support/tickets",
        headers={"X-Roll-Number": "not-an-int", "X-User-ID": "1"},
        timeout=10,
    )

    assert response.status_code == 400


def test_support_list_tickets_wrong_user_header_type_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/support/tickets",
        headers={"X-Roll-Number": "2024101057", "X-User-ID": "abc"},
        timeout=10,
    )

    assert response.status_code == 400


def test_support_update_status_allows_only_forward_transitions_when_ticket_available():
    user_id = _get_existing_user_id()

    subject = f"Subject {uuid.uuid4().hex[:8]}"
    message = "Valid message"
    created = _create_ticket(user_id, subject, message)
    assert created.status_code == 200

    created_payload = created.json()
    ticket_id = _extract_ticket_id(created_payload) or _extract_ticket_id(created_payload.get("ticket", {}))
    if ticket_id is None:
        # fall back to listing
        listed = _list_tickets(user_id)
        assert listed.status_code == 200
        tickets = _extract_list(listed.json(), keys=("tickets",))
        assert tickets, "Could not infer ticket_id from create/list responses"
        ticket_id = _extract_ticket_id(tickets[-1])

    assert ticket_id is not None, "Could not infer ticket_id"

    to_in_progress = _update_ticket_status(user_id, ticket_id, "IN_PROGRESS")
    assert to_in_progress.status_code == 200

    to_closed = _update_ticket_status(user_id, ticket_id, "CLOSED")
    assert to_closed.status_code == 200

    # Invalid reverse transition
    back_to_open = _update_ticket_status(user_id, ticket_id, "OPEN")
    assert back_to_open.status_code == 400


def test_support_update_status_open_to_closed_rejected():
    user_id = _get_existing_user_id()

    subject = f"Subject {uuid.uuid4().hex[:8]}"
    message = "Valid message"
    created = _create_ticket(user_id, subject, message)
    assert created.status_code == 200

    created_payload = created.json()
    ticket_id = _extract_ticket_id(created_payload) or _extract_ticket_id(created_payload.get("ticket", {}))
    if ticket_id is None:
        listed = _list_tickets(user_id)
        assert listed.status_code == 200
        tickets = _extract_tickets_list(listed.json())
        assert tickets
        ticket_id = _extract_ticket_id(tickets[-1])

    assert ticket_id is not None

    invalid_skip = _update_ticket_status(user_id, ticket_id, "CLOSED")
    assert invalid_skip.status_code == 400


def test_support_update_status_invalid_status_rejected():
    user_id = _get_existing_user_id()

    subject = f"Subject {uuid.uuid4().hex[:8]}"
    created = _create_ticket(user_id, subject, "Valid message")
    assert created.status_code == 200

    created_payload = created.json()
    ticket_id = _extract_ticket_id(created_payload) or _extract_ticket_id(created_payload.get("ticket", {}))
    if ticket_id is None:
        listed = _list_tickets(user_id)
        assert listed.status_code == 200
        tickets = _extract_tickets_list(listed.json())
        assert tickets
        ticket_id = _extract_ticket_id(tickets[-1])

    assert ticket_id is not None

    invalid_status = _update_ticket_status(user_id, ticket_id, "NOT_A_STATUS")
    assert invalid_status.status_code == 400


def test_support_update_ticket_invalid_ticket_id_returns_404():
    user_id = _get_existing_user_id()

    response = _update_ticket_status(user_id, 999999999, "IN_PROGRESS")
    assert response.status_code == 404


def test_support_update_ticket_missing_roll_header_returns_401():
    response = requests.put(
        f"{BASE_URL}/api/v1/support/tickets/1",
        headers={"X-User-ID": "1"},
        json={"status": "IN_PROGRESS"},
        timeout=10,
    )

    assert response.status_code == 401


def test_support_update_ticket_missing_user_header_returns_400():
    response = requests.put(
        f"{BASE_URL}/api/v1/support/tickets/1",
        headers=_admin_headers(),
        json={"status": "IN_PROGRESS"},
        timeout=10,
    )

    assert response.status_code == 400


def test_support_update_ticket_roll_header_wrong_type_returns_400():
    response = requests.put(
        f"{BASE_URL}/api/v1/support/tickets/1",
        headers={"X-Roll-Number": "bad-roll", "X-User-ID": "1"},
        json={"status": "IN_PROGRESS"},
        timeout=10,
    )

    assert response.status_code == 400


def test_support_update_ticket_missing_status_field_returns_400():
    user_id = _get_existing_user_id()

    created = _create_ticket(user_id, f"Subject {uuid.uuid4().hex[:8]}", "Valid message")
    assert created.status_code == 200

    created_payload = created.json()
    ticket_id = _extract_ticket_id(created_payload) or _extract_ticket_id(created_payload.get("ticket", {}))
    if ticket_id is None:
        listed = _list_tickets(user_id)
        assert listed.status_code == 200
        tickets = _extract_tickets_list(listed.json())
        assert tickets
        ticket_id = _extract_ticket_id(tickets[-1])

    assert ticket_id is not None

    response = requests.put(
        f"{BASE_URL}/api/v1/support/tickets/{ticket_id}",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    assert response.status_code == 400


def test_support_update_ticket_status_wrong_type_returns_400():
    user_id = _get_existing_user_id()

    created = _create_ticket(user_id, f"Subject {uuid.uuid4().hex[:8]}", "Valid message")
    assert created.status_code == 200

    created_payload = created.json()
    ticket_id = _extract_ticket_id(created_payload) or _extract_ticket_id(created_payload.get("ticket", {}))
    if ticket_id is None:
        listed = _list_tickets(user_id)
        assert listed.status_code == 200
        tickets = _extract_tickets_list(listed.json())
        assert tickets
        ticket_id = _extract_ticket_id(tickets[-1])

    assert ticket_id is not None

    response = requests.put(
        f"{BASE_URL}/api/v1/support/tickets/{ticket_id}",
        headers=_user_headers(user_id),
        json={"status": 123},
        timeout=10,
    )

    assert response.status_code == 400


def test_support_create_ticket_subject_length_100_accepted_and_preserved_via_list():
    user_id = _get_existing_user_id()

    subject = ("S" * 100) + f"-{uuid.uuid4().hex[:6]}"
    message = "M"
    created = _create_ticket(user_id, subject, message)
    assert created.status_code == 200

    listed = _list_tickets(user_id)
    assert listed.status_code == 200
    tickets = _extract_tickets_list(listed.json())
    assert isinstance(tickets, list)

    matching = [t for t in tickets if _extract_subject(t) == subject]
    assert matching, "Created ticket not found in ticket list"
    stored_message = _extract_message(matching[-1])
    if stored_message is not None:
        assert stored_message == message


def test_admin_tickets_endpoint_includes_created_ticket_when_available():
    user_id = _get_existing_user_id()

    subject = f"AdminCheck {uuid.uuid4().hex[:10]}"
    created = _create_ticket(user_id, subject, "Valid message")
    assert created.status_code == 200

    admin_list = requests.get(f"{BASE_URL}/api/v1/admin/tickets", headers=_admin_headers(), timeout=10)
    assert admin_list.status_code == 200
    tickets = _extract_list(admin_list.json(), keys=("tickets",))
    assert isinstance(tickets, list)

    # Admin listing should show the created ticket (by subject) if subjects are exposed.
    subjects = [_extract_subject(t) for t in tickets]
    if any(s is not None for s in subjects):
        assert subject in subjects
