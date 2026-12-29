from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from critics_cut.api.routes import router

app = FastAPI(title="Critic's Cut Enterprise API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Lock to your UI domain in production
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(router)
