"""Database initialization and default admin seeding."""

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import get_logger
from app.core.security import get_password_hash
from app.database.base import Base
from app.database.session import SessionLocal, engine
import app.models  # Ensure all models are registered with Base.metadata
from app.models.admin import AdminUser
from app.models.audit import AuditLog

logger = get_logger("gsssb.db_init")


def init_db(db: Session) -> None:
    """Initialize database tables and default admin seed."""
    logger.info("Initializing database schema...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables verified/created successfully.")

    # Check for default admin user
    admin = db.query(AdminUser).filter(AdminUser.username == settings.DEFAULT_ADMIN_USERNAME).first()
    if not admin:
        logger.info(f"Creating default admin user: {settings.DEFAULT_ADMIN_USERNAME}")
        admin = AdminUser(
            username=settings.DEFAULT_ADMIN_USERNAME,
            email=settings.DEFAULT_ADMIN_EMAIL,
            hashed_password=get_password_hash(settings.DEFAULT_ADMIN_PASSWORD),
            full_name="GSSSB System Administrator",
            role="SUPER_ADMIN",
            is_active=True,
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)

        # Log system initialization audit
        audit = AuditLog(
            admin_id=admin.id,
            action="SYSTEM_INIT",
            target_entity="SYSTEM",
            target_id="DATABASE",
            details={"message": "Initial database created and superadmin seeded."},
        )
        db.add(audit)
        db.commit()
        logger.info("Default admin user created successfully.")
    else:
        logger.info("Admin user already exists.")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        init_db(db)
    finally:
        db.close()
