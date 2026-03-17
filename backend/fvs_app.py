from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.system_config import get_settings
from backend.api import router as api_router
# from backend.mcp_server import mcp_app # Uncomment when mcp is fully implemented and installed

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    debug=settings.DEBUG,
)

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development, allow all. In production, specify frontend URL.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)

# Mount MCP server if available
# app.mount("/mcp", mcp_app) 

@app.get("/")
async def root():
    return {"message": "欢迎使用基金估值系统 (FVS) API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
