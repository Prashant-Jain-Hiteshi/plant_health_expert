from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from app.database import test_db_connection, create_tables
from app.api.v1 import auth, organization, taxonomy, plants, geographic, locations, environmental, diseases, health, treatments, events, research, alerts, images

app = FastAPI(
    title="Plant Health Management System",
    description="Multi-tenant SaaS platform for plant health management",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(organization.router, prefix="")
app.include_router(taxonomy.router, prefix="")
app.include_router(plants.router, prefix="")
app.include_router(geographic.router, prefix="")
app.include_router(locations.router, prefix="")
app.include_router(environmental.router, prefix="")
app.include_router(diseases.router, prefix="")
app.include_router(health.router, prefix="")
app.include_router(treatments.router, prefix="")
app.include_router(events.router, prefix="")
app.include_router(research.router, prefix="")
app.include_router(alerts.router, prefix="")
app.include_router(images.router, prefix="")

# Configure static file serving for uploads
upload_dir = os.getenv('UPLOAD_DIR', './uploads')
if not os.path.exists(upload_dir):
    os.makedirs(upload_dir, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=upload_dir), name="uploads")

@app.on_event("startup")
async def startup_event():
    try:
        auto_create = os.getenv("AUTO_CREATE_TABLES", "false").lower() == "true"
        if auto_create:
            print("🔄 Initializing database tables...")
            create_tables()
            print("✅ Database tables created successfully!")
        else:
            print("⏭️  Skipping auto table creation (AUTO_CREATE_TABLES is not true).")
        
        # Ensure upload directory exists
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir, exist_ok=True)
            print(f"📁 Created upload directory: {upload_dir}")
        else:
            print(f"📁 Upload directory ready: {upload_dir}")
            
    except Exception as e:
        print(f"⚠️  Database initialization warning: {str(e)}")

@app.get("/")
def root():
    return {
        "message": "Hello World! Welcome to Plant Health Management System API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/db-test")
def database_test():
    try:
        test_db_connection()
        return {
            "status": "success",
            "message": "Database connection successful"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/init-db")
def initialize_database():
    try:
        create_tables()
        return {
            "status": "success",
            "message": "Database tables created successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
