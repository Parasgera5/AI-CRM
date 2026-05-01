from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware # Add this import
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from agent import app_graph
from database import SessionLocal, InteractionDB, UserDB
from typing import List, Optional
import bcrypt
import jwt
from datetime import datetime, timedelta

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# This defines the exact format React will use to send us data
class ChatRequest(BaseModel):
    message: str
    current_state: dict # The current values of the React form

@app.post("/api/chat")
def chat_endpoint(request: ChatRequest):
    # 1. Prepare the starting state
    state = request.current_state
    
    # Add the new message from the user
    user_msg = HumanMessage(content=request.message)
    if "messages" not in state:
        state["messages"] = []
    state["messages"].append(user_msg)
    
    # 2. RUN THE LANGGRAPH AI!
    final_state = app_graph.invoke(state)   
    
    # 3. Get the AI's final text response
    ai_text = ""
    for msg in reversed(final_state["messages"]):
        if msg.type == "ai" and msg.content:
            ai_text = msg.content
            break
            
    # 4. Clean up the state to send back to React (remove the bulky message history)
    updated_form = {k: v for k, v in final_state.items() if k != "messages"}
    
    return {
        "ai_message": ai_text,
        "updated_form": updated_form
    }

@app.get("/")
def read_root():
    return {"message": "CRM Backend is running! Go to /docs to test the API."}

# Create a Pydantic model to validate the final form data
class FinalForm(BaseModel):
    hcp_name: Optional[str] = ""
    interaction_type: Optional[str] = "Meeting"
    date: Optional[str] = ""
    topics_discussed: Optional[str] = ""
    sentiment: Optional[str] = ""
    materials_shared: List[str] = []
    samples_distributed: List[str] = []
    follow_up_actions: List[str] = []

@app.post("/api/save")
def save_interaction(form_data: FinalForm):
    db = SessionLocal()
    try:
        # Create a new database record
        new_record = InteractionDB(
            hcp_name=form_data.hcp_name,
            interaction_type=form_data.interaction_type,
            date=form_data.date,
            topics_discussed=form_data.topics_discussed,
            sentiment=form_data.sentiment,
            materials_shared=form_data.materials_shared,
            samples_distributed=form_data.samples_distributed,
            follow_up_actions=form_data.follow_up_actions
        )
        db.add(new_record)
        db.commit()
        return {"status": "success", "message": "Saved to Cloud Database!"}
    except Exception as e:
        db.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        db.close()
    
# --- AUTHENTICATION SYSTEM ---
SECRET_KEY = "super_secret_demo_key" 

class UserAuth(BaseModel):
    username: str
    password: str

@app.post("/api/register")
def register_user(user: UserAuth):
    db = SessionLocal()
    try:
        # Check if user already exists
        existing = db.query(UserDB).filter(UserDB.username == user.username).first()
        if existing:
            return {"status": "error", "message": "Username already taken."}
        
        # NEW WAY: Scramble the password using direct bcrypt
        salt = bcrypt.gensalt()
        hashed_pwd = bcrypt.hashpw(user.password.encode('utf-8'), salt).decode('utf-8')
        
        new_user = UserDB(username=user.username, password_hash=hashed_pwd)
        db.add(new_user)
        db.commit()
        return {"status": "success", "message": "User registered successfully!"}
    finally:
        db.close()

@app.post("/api/login")
def login_user(user: UserAuth):
    db = SessionLocal()
    try:
        db_user = db.query(UserDB).filter(UserDB.username == user.username).first()
        
        # NEW WAY: Verify the password matches using direct bcrypt
        if not db_user or not bcrypt.checkpw(user.password.encode('utf-8'), db_user.password_hash.encode('utf-8')):
            return {"status": "error", "message": "Invalid username or password."}
        
        # Create a digital ID badge (JWT Token) valid for 2 hours
        expiration = datetime.utcnow() + timedelta(hours=2)
        token = jwt.encode({"sub": user.username, "exp": expiration}, SECRET_KEY, algorithm="HS256")
        
        return {"status": "success", "token": token, "username": user.username}
    finally:
        db.close()