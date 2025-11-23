import pytest
import json
from server.models import Episode, Guest, Appearance, db

def test_get_episodes(client, app):
    with app.app_context():
        episode = Episode(date="1/1/2023", number=1)
        db.session.add(episode)
        db.session.commit()

    response = client.get('/episodes')
    assert response.status_code == 200
    data = response.get_json()
    assert any(ep['id'] == episode.id for ep in data)

def test_get_episode_success(client, app):
    with app.app_context():
        episode = Episode(date="1/2/2023", number=2)
        db.session.add(episode)
        db.session.commit()

    response = client.get(f'/episodes/{episode.id}')
    assert response.status_code == 200
    data = response.get_json()
    assert data['id'] == episode.id

def test_get_episode_not_found(client):
    response = client.get('/episodes/9999')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data

def test_delete_episode_success(client, app):
    with app.app_context():
        episode = Episode(date="1/3/2023", number=3)
        db.session.add(episode)
        db.session.commit()

    response = client.delete(f'/episodes/{episode.id}')
    assert response.status_code == 204

    # Verify episode is deleted
    with app.app_context():
        deleted = Episode.query.get(episode.id)
        assert deleted is None

def test_delete_episode_not_found(client):
    response = client.delete('/episodes/9999')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data

def test_get_guests(client, app):
    with app.app_context():
        guest = Guest(name="Test Guest", occupation="Actor")
        db.session.add(guest)
        db.session.commit()

    response = client.get('/guests')
    assert response.status_code == 200
    data = response.get_json()
    assert any(g['id'] == guest.id for g in data)

def test_post_appearance_success(client, app):
    with app.app_context():
        episode = Episode(date="1/4/2023", number=4)
        guest = Guest(name="Test Star", occupation="Comedian")
        db.session.add_all([episode, guest])
        db.session.commit()

    payload = {
        "rating": 5,
        "episode_id": episode.id,
        "guest_id": guest.id
    }
    response = client.post('/appearances', json=payload)
    assert response.status_code == 201
    data = response.get_json()
    assert data['rating'] == 5
    assert data['episode']['id'] == episode.id
    assert data['guest']['id'] == guest.id

def test_post_appearance_validation_error(client, app):
    payload = {
        "rating": 10,  # invalid rating
        "episode_id": 1,
        "guest_id": 1
    }
    response = client.post('/appearances', json=payload)
    assert response.status_code == 400
    data = response.get_json()
    assert 'errors' in data

def test_post_appearance_missing_fields(client):
    response = client.post('/appearances', json={})
    assert response.status_code == 400
    data = response.get_json()
    assert 'errors' in data
    assert 'Rating is required' in data['errors']
    assert 'episode_id is required' in data['errors']
    assert 'guest_id is required' in data['errors']

def test_post_appearance_episode_guest_not_found(client):
    payload = {
        "rating": 4,
        "episode_id": 9999,
        "guest_id": 9999
    }
    response = client.post('/appearances', json=payload)
    assert response.status_code == 400
    data = response.get_json()
    assert 'errors' in data
    assert 'Episode not found' in data['errors']
    assert 'Guest not found' in data['errors']

def test_get_guests_empty(client):
    response = client.get('/guests')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) == 0

def test_get_episodes_empty(client):
    response = client.get('/episodes')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) == 0

def test_post_appearance_missing_fields(client):
    response = client.post('/appearances', json={})
    assert response.status_code == 400
    data = response.get_json()
    assert 'errors' in data

def test_post_appearance_invalid_episode_guest(client, app):
    payload = {
        "rating": 3,
        "episode_id": 9999,
        "guest_id": 9999
    }
    response = client.post('/appearances', json=payload)
    assert response.status_code == 400
    data = response.get_json()
    assert 'errors' in data

def test_post_appearance_rating_not_int(client, app):
    with app.app_context():
        episode = next(iter(app.test_client().get('/episodes').get_json()), None)
        guest = next(iter(app.test_client().get('/guests').get_json()), None)

    if episode is None or guest is None:
        # If there are no episodes or guests, create them for tests
        from server.models import Episode, Guest, db
        ep = Episode(date="1/5/2023", number=5)
        gu = Guest(name="NonIntRating", occupation="Tester")
        db.session.add_all([ep, gu])
        db.session.commit()
        episode_id = ep.id
        guest_id = gu.id
    else:
        episode_id = episode['id']
        guest_id = guest['id']

    payload = {
        "rating": "four",
        "episode_id": episode_id,
        "guest_id": guest_id
    }
    response = client.post('/appearances', json=payload)
    assert response.status_code == 400
    data = response.get_json()
    assert 'errors' in data

def test_concurrent_appearance_creation(client, app):
    import threading

    with app.app_context():
        ep = Episode(date="2/1/2023", number=10)
        gu = Guest(name="Concurrency Guest", occupation="Tester")
        db.session.add_all([ep, gu])
        db.session.commit()
        episode_id = ep.id
        guest_id = gu.id

    errors = []
    success_responses = []

    def create_appearance(rating):
        payload = {
            "rating": rating,
            "episode_id": episode_id,
            "guest_id": guest_id
        }
        response = client.post('/appearances', json=payload)
        if response.status_code == 201:
            success_responses.append(response.get_json())
        else:
            errors.append(response.get_json())

    threads = []
    for i in range(5):
        thread = threading.Thread(target=create_appearance, args=(i % 5 + 1,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    assert len(success_responses) == 5
    assert len(errors) == 0

import threading

def post_appearance_concurrently(client, payload, results, index):
    response = client.post('/appearances', json=payload)
    results[index] = response

def test_concurrent_post_appearances(client, app):
    with app.app_context():
        episode = Episode(date="2/1/2023", number=100)
        guest = Guest(name="Concurrent Tester", occupation="Tester")
        db.session.add_all([episode, guest])
        db.session.commit()
        episode_id = episode.id
        guest_id = guest.id

    payload = {
        "rating": 4,
        "episode_id": episode_id,
        "guest_id": guest_id
    }

    threads = []
    results = [None] * 10

    for i in range(10):
        thread = threading.Thread(target=post_appearance_concurrently, args=(client, payload, results, i))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    success_count = sum(1 for res in results if res.status_code == 201)
    assert success_count == 10

def test_post_appearance_large_payload(client, app):
    with app.app_context():
        episode = Episode(date="2/2/2023", number=101)
        guest = Guest(name="Large Payload Tester", occupation="Tester")
        db.session.add_all([episode, guest])
        db.session.commit()

    payload = {
        "rating": 3,
        "episode_id": episode.id,
        "guest_id": guest.id,
        "extra_field": "unexpected_value",  # field not used by the API
        "another_field": 12345
    }

    response = client.post('/appearances', json=payload)
    assert response.status_code == 201
    data = response.get_json()
    assert data['rating'] == 3
    assert data['episode']['id'] == episode.id
    assert data['guest']['id'] == guest.id

def test_post_appearance_invalid_json(client):
    response = client.post('/appearances', data="this is not a json", content_type='application/json')
    assert response.status_code == 400 or response.status_code == 415
