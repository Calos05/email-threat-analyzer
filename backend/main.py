
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="Email Threat Analyzer API",
    version="0.1.0"
)


class EmailRequest(BaseModel):
    subject: str = Field(max_length=500)
    sender: str = Field(max_length=320)
    body: str = Field(max_length=50000)


@app.get("/api/v1/health")
def health():
    return {
        "status": "ok",
        "message": "Backend funcionando correctamente"
    }


@app.post("/api/v1/analyze")
def analyze_email(email: EmailRequest):
    return {
        "status": "test",
        "category": None,
        "message": "Solicitud recibida correctamente",
        "indicators": []
    }
