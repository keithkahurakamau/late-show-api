def test_post_appearance_injection_attack(client, app):
    malicious_payload = {
        "rating": 5,
        "episode_id": 1,
        "guest_id": 1,
        "extra": "'; DROP TABLE episodes; --"
    }
    response = client.post('/appearances', json=malicious_payload)
    # API should ignore extra fields and not execute harmful commands
    assert response.status_code == 201 or response.status_code == 400
    data = response.get_json()
    assert 'errors' not in data or response.status_code == 400
