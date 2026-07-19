from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.tools.drive import router as drive_router
from app.api.agent import router as agent_router

app = FastAPI(title="AI Drive Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(drive_router)
app.include_router(agent_router)

@app.get("/")
def root():
    return {"message": "Backend is running 🚀"}
    