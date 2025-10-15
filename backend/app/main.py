from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.upload import router as upload_router
from app.routers.report import router as report_router
from app.routers.authrouter import router as auth_router
from app.routers import upload
try:
    from app.routers import report, authrouter
except ImportError as e:
    raise ImportError("Could not import 'upload' or 'report' from 'app.routers'. Make sure the modules exist and are named correctly.") from e

app = FastAPI(title="APK Analyzer API")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(upload.router)
app.include_router(report.router)
app.include_router(authrouter.router)

@app.get("/api/hello")
def home():
    return {"message": "APK Analyzer Backend Running"}
