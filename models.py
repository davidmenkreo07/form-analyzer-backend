from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from database import Base

class Session(Base):
    __tablename__ = "sessions"

    id          = Column(Integer, primary_key=True, index=True)
    created_at  = Column(DateTime, default=datetime.utcnow)
    exercise    = Column(String, default="deadlift")
    duration    = Column(Float)    # seconds
    total_frames = Column(Integer)
    
    # Key angle metrics
    min_knee_angle = Column(Float)
    min_hip_angle  = Column(Float)
    max_hip_angle  = Column(Float)
    early_hip_rise = Column(Boolean)
    
    # Full frame data stored as JSON — flexible, no fixed schema needed
    frame_data  = Column(JSONB)
    
    # Claude's feedback
    ai_feedback = Column(String)