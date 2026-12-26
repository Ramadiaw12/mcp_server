# 
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

from api.routes.chat import router as chat_router
from schemas.response import HealthResponse
from api.routes.conversations import router as conversations_router


app = FastAPI(
    title="SAVIA API",
    description=(
        "API de l'assistant intelligent de support après-vente SAVIA."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://localhost:5501",
        "http://127.0.0.1:5500",
        "http://127.0.0.1:5501",
        "http://localhost:3000",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "application": "SAVIA API",
        "version": "1.0.0",
        "message": "Bienvenue sur l'API SAVIA.",
        "documentation": "/docs",
    }


@app.get("/health", response_model=HealthResponse)
def health_check():
    return {
        "status": "ok",
        "service": "SAVIA API",
    }

# Alors là, 
app.include_router(chat_router)
app.include_router(conversations_router)
