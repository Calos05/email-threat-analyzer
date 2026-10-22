
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.services.classifier import classify_email
from backend.services.decision import build_decision

app = FastAPI(
    title="Email Threat Analyzer API",
    version="0.4.0"
)


class EmailRequest(BaseModel):
    subject: str = Field(default="", max_length=500)
    sender: str = Field(default="", max_length=320)
    body: str = Field(min_length=1, max_length=50000)


@app.get("/api/v1/health")
def health():
    return {
        "status": "ok",
        "message": "Backend funcionando correctamente"
    }


@app.post("/api/v1/analyze")
def analyze_email(email: EmailRequest):

    if not email.body.strip():
        raise HTTPException(
            status_code=422,
            detail="El contenido del correo esta vacio"
        )

    try:
        results = classify_email(
            subject=email.subject,
            body=email.body
        )

        decision = build_decision(results)

    except (FileNotFoundError, OSError):
        raise HTTPException(
            status_code=503,
            detail="Los modelos no estan disponibles"
        )

    return {
        "status": "success",
        "message": "Analisis completado mediante IA",
        "classification": decision,
        "results": results
    }
