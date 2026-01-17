from .database import SessionLocal
from .agents.orchestrator import OrchestratorAgent

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class MockOrchestrator:
    async def chat(self, msg): 
        return {
            "response": "I'm offline due to configuration errors (Agents failed to initialize).", 
            "tool_calls": []
        }

# Global instance
orchestrator = None

try:
    orchestrator = OrchestratorAgent()
except Exception as e:
    print(f"WARNING: Failed to initialize OrchestratorAgent: {e}")
    orchestrator = MockOrchestrator()
