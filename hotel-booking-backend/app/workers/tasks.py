from celery import Celery

celery_app = Celery("worker", broker="redis://localhost:6379/0")

@celery_app.task
def example_task(word: str):
    return f"test task return {word}"
