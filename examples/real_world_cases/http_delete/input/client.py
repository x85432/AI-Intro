import json


def delete_entity(session, base_url, entity_id, data, headers):
    response = session.delete(
        f"{base_url}/api/delete_entity/{entity_id}",
        data=json.dumps(data),
        headers=headers,
    )
    return response.json()
