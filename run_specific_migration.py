#!/usr/bin/env python3

import sys
import os
from alembic.config import Config
from alembic import command

def run_specific_migration():
    """Run the specific alert management migration"""
    try:
        # Get the directory containing this script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Create alembic config
        alembic_cfg = Config(os.path.join(script_dir, "alembic.ini"))
        
        # Run upgrade to the specific revision
        print("🔄 Running specific migration for alert management tables...")
        command.upgrade(alembic_cfg, "alert_mgmt_001")
        print("✅ Migration completed successfully!")
        
    except Exception as e:
        print(f"❌ Migration failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    run_specific_migration()
