"""Give a test event its own copy of its competition format.

race-service reads only the event's own copy (GET /events/{id}/format), as
event-service-gui stores it when the event is created.
"""

import uuid
from http import HTTPStatus

from httpx import AsyncClient


async def store_event_format(
    client: AsyncClient,
    events_url: str,
    event_id: str,
    competition_format: dict,
    headers: dict,
) -> None:
    """Store a copy of the format as the event's own format."""
    body = {**competition_format, "based_on": competition_format["name"]}
    body.setdefault("id", str(uuid.uuid4()))
    response = await client.put(
        f"{events_url}/events/{event_id}/format", headers=headers, json=body
    )
    assert response.status_code == HTTPStatus.NO_CONTENT, response.text
