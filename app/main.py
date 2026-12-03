from fastapi import FastAPI

app = FastAPI(title="Helpdesk Tracker")

@app.get("/api/health")
def health():
    return {"status": "ok"}