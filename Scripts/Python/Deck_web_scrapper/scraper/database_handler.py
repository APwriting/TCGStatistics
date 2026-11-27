import logging

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

#from database.base import Base
#from database.models import Deck
from config import DATABASE_URL

#TODO: Need to define Base and Deck models.
#TODO: Decide on a database schema.

class DatabaseHandler:

    def __init__(self, database_url=DATABASE_URL):

        self.logger = logging.getLogger(__name__)

        # Initialize database engine
        self.engine = create_engine(
            database_url,
            echo=False
        )

        # Initialize session factory
        self.SessionLocal = sessionmaker(
            bind=self.engine,
            autoflush=False,
            expire_on_commit=False
        )

        self.logger.info("DatabaseHandler initialized")

    def create_tables(self):
        """Create all database tables defined in the ORM models."""

        Base.metadata.create_all(self.engine)

        self.logger.info("Database tables initialized")

    def insert_data(self, data):
        """Insert processed deck data into the database."""

        with self.SessionLocal() as session:

            try:
                deck = Deck(**data)

                session.add(deck)
                session.commit()

                self.logger.info("Deck successfully inserted")

            except Exception:
                session.rollback()
                self.logger.exception("Failed to insert deck data")
                raise

    def close(self):
        """Dispose of the database engine."""

        self.engine.dispose()

        self.logger.info("Database connection closed")