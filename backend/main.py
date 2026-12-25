# 
from fastapi import FastAPI


# APPLICATION FASTAPI

app = FastAPI(
    title="SAVIA API",
    description=(
        "API de l'assistant intelligent de support après-vente SAVIA. "
        "Elle permet d'interagir avec les services de diagnostic "
        "technique et de consultation des garanties."
    ),
    version="1.0.0",
)


# ROUTE PRINCIPALE

@app.get("/")
def root():
    return {
        "application": "SAVIA API",
        "version": "1.0.0",
        "message": "Bienvenue sur l'API SAVIA.",
        "documentation": "/docs",
    }


# ROUTE DE SANTÉ
# Check if the API process is alive
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "SAVIA API",
    }