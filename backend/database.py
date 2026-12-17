
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, declarative_base

# Load database settings from .env
load_dotenv()

# Get database information
database_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME"),
    query={
        "ssl_verify_cert": "true",
        "ssl_verify_identity": "true"
    }
)

# Create a secure connection to TiDB
SQL_ECHO = os.getenv("DB_ECHO", "false").lower() == "true"

engine = create_engine(
    database_url,
    echo=SQL_ECHO,
    pool_recycle=300,
    pool_pre_ping=True
)

# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for database models
Base = declarative_base()
