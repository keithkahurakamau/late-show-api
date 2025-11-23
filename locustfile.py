ookay
from locust import HttpUser, TaskSet, task, between

class UserBehavior(TaskSet):
    @task(2)
    def get_episodes(self):
        self.client.get("/episodes")

    @task(2)
    def get_guests(self):
        self.client.get("/guests")

    @task(1)
    def post_appearance(self):
        # For load testing POST /appearances with sample data
        payload = {
            "rating": 4,
            "episode_id": 1,
            "guest_id": 1
        }
        headers = {'Content-Type': 'application/json'}
        self.client.post("/appearances", json=payload, headers=headers)

class WebsiteUser(HttpUser):
    tasks = [UserBehavior]
    wait_time = between(1, 3)
