from fastapi import FastAPI

import repository as repo
from teamsController import router as teams_router

app = FastAPI(title="Hockey Team Tracker")
app.include_router(teams_router)


@app.on_event("startup")
def startup():
    repo.init_db()


if __name__ == "__main__":  # pragma: no cover
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
