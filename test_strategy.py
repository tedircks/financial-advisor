from backend.agents.strategy_pipeline import app
import asyncio

async def test():
    print("Testing Strategy Pipeline...")
    result = await app.ainvoke({"user_query": "What should I buy?"})
    print("\n--- REPORT ---\n")
    print(result.get("final_report"))

if __name__ == "__main__":
    asyncio.run(test())
