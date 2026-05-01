from sqlalchemy import create_engine, Column, Integer, String, Text, JSON
from sqlalchemy.orm import declarative_base, sessionmaker

# PASTE YOUR NEON URL HERE:
DATABASE_URL = "postgresql://neondb_owner:npg_l8Fbp7Jfesma@ep-steep-shape-aon25p1s.c-2.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"

# Connect to the cloud!
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Define the exact columns for our database table
class InteractionDB(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String(255))
    interaction_type = Column(String(100))
    date = Column(String(50))
    topics_discussed = Column(Text)
    sentiment = Column(String(50))
    materials_shared = Column(JSON)      
    samples_distributed = Column(JSON)
    follow_up_actions = Column(JSON)

class UserDB(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    password_hash = Column(String(255))
        

# This magically creates the table in your Neon Cloud Database!
Base.metadata.create_all(bind=engine)