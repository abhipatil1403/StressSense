import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import stress

app = FastAPI(
    title="StressSense AI – Backend",
    description="Intelligent stress monitoring and prediction API",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(stress.router, prefix="/api/v1", tags=["Stress Analysis"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to StressSense AI Backend",
        "status": "healthy",
        "docs": "/docs"
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
