"""
Database Migration Script for Real-Time Monitoring Features

Creates new tables:
- synthetic_models
- system_health_metrics
- alert_rules
- alert_history

This script is safe to run multiple times (idempotent).
"""

from sqlalchemy import create_engine, inspect
from app.database.session import Base, SessionLocal
from app.core.config import settings
from app.models.synthetic_model import SyntheticModel
from app.models.system_health_metric import SystemHealthMetric
from app.models.alert_rule import AlertRule, AlertHistory
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def table_exists(engine, table_name: str) -> bool:
    """Check if a table exists in the database"""
    inspector = inspect(engine)
    return table_name in inspector.get_table_names()


def create_new_tables():
    """Create new tables for real-time monitoring features"""
    logger.info("Starting database migration...")
    logger.info(f"Database URL: {settings.DATABASE_URL}")
    
    # Create engine
    engine = create_engine(settings.DATABASE_URL)
    
    # Check which tables need to be created
    tables_to_create = [
        ("synthetic_models", SyntheticModel.__table__),
        ("system_health_metrics", SystemHealthMetric.__table__),
        ("alert_rules", AlertRule.__table__),
        ("alert_history", AlertHistory.__table__),
    ]
    
    created_count = 0
    skipped_count = 0
    
    for table_name, table_obj in tables_to_create:
        if table_exists(engine, table_name):
            logger.info(f"✓ Table '{table_name}' already exists, skipping")
            skipped_count += 1
        else:
            logger.info(f"Creating table '{table_name}'...")
            table_obj.create(engine)
            logger.info(f"✓ Table '{table_name}' created successfully")
            created_count += 1
    
    logger.info("\n" + "="*50)
    logger.info("Migration Summary:")
    logger.info(f"  Tables created: {created_count}")
    logger.info(f"  Tables skipped: {skipped_count}")
    logger.info("="*50)
    
    if created_count > 0:
        logger.info("\n✅ Migration completed successfully!")
        logger.info("New tables are ready for use.")
    else:
        logger.info("\n✓ All tables already exist, no migration needed.")
    
    engine.dispose()


if __name__ == "__main__":
    try:
        create_new_tables()
    except Exception as e:
        logger.error(f"❌ Migration failed: {str(e)}", exc_info=True)
        exit(1)
