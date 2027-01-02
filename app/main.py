from contextlib import asynccontextmanager
import threading

from fastapi import FastAPI

from app.poller import main as run_poller


@asynccontextmanager
async def lifespan(_app: FastAPI):
    stop_event = threading.Event()
    poller_thread = threading.Thread(
        target=run_poller,
        args=(stop_event,),
        name="gmail-poller",
        daemon=True,
    )
    poller_thread.start()
    try:
        yield
    finally:
        stop_event.set()
        poller_thread.join(timeout=5)


app = FastAPI(title="AI customer support", lifespan=lifespan)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}