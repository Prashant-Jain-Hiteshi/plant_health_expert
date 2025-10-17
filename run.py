import uvicorn
from app.config import settings

if __name__ == "__main__":
    print("="*60)
    print("🌱 Plant Health Management System - Backend Server")
    print("="*60)
    print(f"📍 Server URL: http://{settings.HOST}:{settings.PORT}")
    print(f"📚 API Docs: http://{settings.HOST}:{settings.PORT}/docs")
    print(f"🔍 Health Check: http://{settings.HOST}:{settings.PORT}/health")
    print(f"💾 DB Test: http://{settings.HOST}:{settings.PORT}/db-test")
    print("="*60)
    print("")
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )
