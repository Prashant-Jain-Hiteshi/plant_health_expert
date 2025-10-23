import uvicorn
import logging
from app.config import settings

# Configure detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),  # Console output
    ]
)

# Set specific loggers to DEBUG level
logging.getLogger("app").setLevel(logging.DEBUG)
logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)  # SQL queries
logging.getLogger("uvicorn").setLevel(logging.DEBUG)

if __name__ == "__main__":
    print("="*60)
    print("🌱 Plant Health Management System - DEBUG MODE")
    print("="*60)
    print(f"📍 Server URL: http://{settings.HOST}:{settings.PORT}")
    print(f"📚 API Docs: http://{settings.HOST}:{settings.PORT}/docs")
    print(f"🔍 Health Check: http://{settings.HOST}:{settings.PORT}/health")
    print(f"💾 DB Test: http://{settings.HOST}:{settings.PORT}/db-test")
    print("="*60)
    print("🐛 DEBUG MODE: Detailed error logs enabled")
    print("="*60)
    print("")
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level="debug"  # Enable debug logging
    )
