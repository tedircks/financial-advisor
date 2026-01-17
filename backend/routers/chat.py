from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel
import json
import asyncio
from datetime import datetime

from ..database import ChatSession, ChatMessage
from ..dependencies import get_db, orchestrator

router = APIRouter(
    prefix="/chat",
    tags=["chat"]
)

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[int] = None

@router.get("/sessions")
def get_chat_sessions(db: Session = Depends(get_db)):
    """List all chat sessions."""
    sessions = db.query(ChatSession).order_by(ChatSession.updated_at.desc()).all()
    return [
        {
            "id": s.id,
            "created_at": s.created_at,
            "updated_at": s.updated_at,
            "message_count": len(s.messages),
            "preview": s.messages[0].content[:50] + "..." if s.messages else "New conversation"
        }
        for s in sessions
    ]

@router.post("/sessions")
def create_chat_session(db: Session = Depends(get_db)):
    """Create a new chat session."""
    session = ChatSession()
    db.add(session)
    db.commit()
    db.refresh(session)
    return {"id": session.id, "created_at": session.created_at}

@router.get("/sessions/{session_id}")
def get_chat_session(session_id: int, db: Session = Depends(get_db)):
    """Get all messages for a chat session."""
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {
        "id": session.id,
        "created_at": session.created_at,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "tool_calls": json.loads(m.tool_calls) if m.tool_calls else None,
                "created_at": m.created_at
            }
            for m in session.messages
        ]
    }

@router.delete("/sessions/{session_id}")
def delete_chat_session(session_id: int, db: Session = Depends(get_db)):
    """Delete a chat session and all its messages."""
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    # Delete messages first
    db.query(ChatMessage).filter(ChatMessage.session_id == session_id).delete()
    db.delete(session)
    db.commit()
    return {"status": "deleted"}

@router.post("")
async def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Chat with the Orchestrator Agent.
    Persists messages to the database.
    Returns response text, tool calls, and session ID.
    """
    # Get or create session
    session_id = request.session_id
    if not session_id:
        session = ChatSession()
        db.add(session)
        db.commit()
        db.refresh(session)
        session_id = session.id
    else:
        session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    
    # Save user message
    user_msg = ChatMessage(
        session_id=session_id,
        role="user",
        content=request.message
    )
    db.add(user_msg)
    db.commit()
    
    try:
        # Get AI response
        result = await orchestrator.chat(request.message)
        response_text = result.get("response", "")
        
        # Ensure response_text is a string
        if isinstance(response_text, list):
            # Handle list of content blocks
            text_parts = []
            for block in response_text:
                if isinstance(block, dict) and 'text' in block:
                    text_parts.append(block['text'])
                elif isinstance(block, str):
                    text_parts.append(block)
            response_text = "".join(text_parts)
        elif not isinstance(response_text, str):
            response_text = str(response_text)
            
        tool_calls = result.get("tool_calls", [])
    except Exception as e:
        print(f"Orchestrator error: {e}")
        response_text = f"Sorry, I encountered an error: {str(e)}"
        tool_calls = []
    
    # Save assistant message
    assistant_msg = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=response_text,
        tool_calls=json.dumps(tool_calls) if tool_calls else None
    )
    db.add(assistant_msg)
    
    # Update session timestamp
    session.updated_at = datetime.utcnow()
    db.commit()
    
    return {
        "response": response_text,
        "tool_calls": tool_calls,
        "session_id": session_id
    }
