from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# This is the connection string — tells SQLAlchemy where your database is
# format: postgresql://username:password@host:port/database_name
import os
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://david@localhost/form_analyzer")

# The engine is the actual connection to the database
engine = create_engine(DATABASE_URL)

# SessionLocal is what we use to talk to the database in our endpoints
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is what our models will inherit from
Base = declarative_base()

# This function gives us a database session and closes it when we're done
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()