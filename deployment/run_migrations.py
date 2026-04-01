"""
Run database migrations using Alembic
"""
import subprocess
import sys
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_migrations():
    """Run Alembic migrations"""
    try:
        logger.info("Running database migrations...")
        subprocess.run(["alembic", "upgrade", "head"], check=True)
        logger.info("Migrations completed successfully!")
    except subprocess.CalledProcessError as e:
        logger.error(f"Migration failed: {e}")
        sys.exit(1)
    except FileNotFoundError:
        logger.warning("Alembic not found. Skipping migrations.")
        logger.info("Run 'alembic init alembic' to set up migrations.")


if __name__ == "__main__":
    run_migrations()
