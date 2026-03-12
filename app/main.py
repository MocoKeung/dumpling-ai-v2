"""
Dumpling AI v2.0 - FastAPI Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import customers, inventory, compliance, marketing

app = FastAPI(
    title="Dumpling AI v2.0",
    description="悉尼餃子店 AI 電話訂餐自動化系統",
    version="2.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(customers.router)
app.include_router(inventory.router)
app.include_router(compliance.router)
app.include_router(marketing.router)

@app.get("/")
async def root():
    return {"message": "🥟 Dumpling AI v2.0 is running!", "status": "healthy"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "2.0.0"}
