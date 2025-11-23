import threading
import time
from server.models import Episode, Guest, db

def perform_load_test(client, num_requests=100):
    with client.application.app_context():
        episode = Episode(date="3/1/2023", number=200)
        guest = Guest(name="Load Tester", occupation="Tester")
        db.session.add_all([episode, guest])
        db.session.commit()
        episode_id = episode.id
        guest_id = guest.id

    success_count = 0
    error_count = 0

    def post_appearance(i):
        nonlocal success_count, error_count
        payload = {
            "rating": (i % 5) + 1,
            "episode_id": episode_id,
            "guest_id": guest_id
        }
        response = client.post('/appearances', json=payload)
        if response.status_code == 201:
            success_count += 1
        else:
            error_count += 1

    threads = []
    for i in range(num_requests):
        t = threading.Thread(target=post_appearance, args=(i,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print(f"Load test completed: {success_count} successes, {error_count} errors")

if __name__ == "__main__":
    import pytest
    from server.testing.conftest import app, client

    def test_load(client):
        perform_load_test(client, 100)

    pytest.main(["-v", __file__])
