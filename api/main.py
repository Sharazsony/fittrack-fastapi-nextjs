from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import initialize_database
from .routers import auth,workouts, routines, challenges, live_sync


app = FastAPI()

initialize_database()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health_check():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(workouts.router)
app.include_router(routines.router)
app.include_router(challenges.router)
app.include_router(live_sync.router)