import asyncio
import os
import sys

# Ensure backend folder is in path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

# Mock env if needed? No, user has it.
# But I am running this in my shell.
# I might not have GOOGLE_API_KEY in my shell.
# If I don't, this will fail.

from backend.agents.orchestrator import OrchestratorAgent

async def main():
    try:
        agent = OrchestratorAgent()
        print("Agent initialized.")
        response = await agent.chat("Hello, can you hear me?")
        print(f"Response: {response}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
