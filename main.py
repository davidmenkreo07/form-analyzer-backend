from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import os
import anthropic
from database import engine, get_db
from models import Base, Session as LiftSession

# Create the database tables if they don't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data shapes we expect from the frontend
class FrameData(BaseModel):
    t: float
    leftKnee: int
    rightKnee: int
    hip: int

class AnalyzeRequest(BaseModel):
    frameData: List[FrameData]
    exercise: Optional[str] = "deadlift"

@app.get("/")
def root():
    return {"status": "Form Analyzer API running"}

@app.post("/analyze")
async def analyze(
    request: AnalyzeRequest,
    db: Session = Depends(get_db)
):
    frame_data = request.frameData

    if not frame_data:
        return {"error": "No frame data received"}

    # Build summary from the frame data sent by the browser
    knee_angles = [f.leftKnee for f in frame_data]
    hip_angles  = [f.hip for f in frame_data]

    min_knee = min(knee_angles)
    min_hip  = min(hip_angles)
    max_hip  = max(hip_angles)

    early_hip_rise = any(
        f.leftKnee > 120 and f.hip < 80
        for f in frame_data
    )

    # Call Claude
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    sample = frame_data[::10]
    coaching_prompt = f"""You are an expert strength coach analyzing a deadlift based on joint angle data.

Movement data:
- Duration: {frame_data[-1].t}s ({len(frame_data)} frames analyzed)
- Minimum knee angle: {min_knee}°
- Minimum hip angle: {min_hip}°
- Maximum hip angle: {max_hip}°
- Early hip rise detected: {'YES' if early_hip_rise else 'No'}

Frame sample (time, knee, hip):
{chr(10).join(f"  {f.t}s — knee: {f.leftKnee}°, hip: {f.hip}°" for f in sample)}

Give feedback in 3 sections:
1. What they're doing well
2. Main fault and why it matters
3. One specific drill or cue to fix it

Be direct, reference actual numbers. Under 200 words."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        messages=[{"role": "user", "content": coaching_prompt}]
    )
    feedback = message.content[0].text

    # Save to database
    session = LiftSession(
        exercise=request.exercise,
        duration=frame_data[-1].t,
        total_frames=len(frame_data),
        min_knee_angle=min_knee,
        min_hip_angle=min_hip,
        max_hip_angle=max_hip,
        early_hip_rise=early_hip_rise,
        frame_data=[f.dict() for f in frame_data],
        ai_feedback=feedback
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return {
        "session_id": session.id,
        "feedback":   feedback,
        "summary": {
            "min_knee":       min_knee,
            "min_hip":        min_hip,
            "max_hip":        max_hip,
            "early_hip_rise": early_hip_rise,
            "frames":         len(frame_data)
        }
    }

@app.get("/sessions")
def get_sessions(db: Session = Depends(get_db)):
    sessions = db.query(LiftSession).order_by(LiftSession.created_at.desc()).all()
    return sessions
