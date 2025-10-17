from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.database import test_db_connection, create_tables
from app.api.v1 import auth, organization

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

@app.on_event("startup")
async def startup_event():
    try:
        print("🔄 Initializing database tables...")
        create_tables()
        print("✅ Database tables created successfully!")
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
