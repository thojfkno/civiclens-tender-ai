from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.tenders import router as tenders_router
from api.health import router as health_router
from api.upload import router as upload_router
from api.report import router as report_router
from api.alerts import router as alerts_router

app = FastAPI(
    title="CivicLens API",
    description="AI-powered government tender anomaly detection",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://civiclens-tender-ai-production.up.railway.app",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(tenders_router, prefix="/api/tenders")
app.include_router(upload_router, prefix="/api")
app.include_router(report_router, prefix="/api")
app.include_router(alerts_router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
