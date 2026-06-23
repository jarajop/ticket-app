from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

import os 

load_dotenv()

NEON_DATABASE_URL= os.getenv("NEON_DATABASE_URL") 
DATABASE_URL=os.getenv("DATABASE_URL")
print(NEON_DATABASE_URL)
url=NEON_DATABASE_URL or DATABASE_URL
engine = create_engine(url)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()