from sqlmodel import create_engine, Session
from dotenv import load_dotenv
import os 

load_dotenv()

DATABASE_URL=os.getenv("DATABASE_URL")
url= DATABASE_URL # or NEON_DATABASE_URL
engine = create_engine(
    url,
    pool_pre_ping=True,      # Pessimistic disconnect handling: tests connection before running SQL
    pool_recycle=1800,        # Automatically drop and recreate connections older than 30 min 
    pool_size=5,             # Number of permanent connections to keep open
    max_overflow=10          # Number of temporary connections allowed during high traffic spikes

) # engine is for keeping the connection
print("connection established")


def get_db():
    with Session(engine) as session:
        yield session
 