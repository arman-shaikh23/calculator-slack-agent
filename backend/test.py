import asyncio
import sys
sys.path.append('.')
from app.agent.planner import Planner
from app.agent.memory import Memory

async def main():
    p = Planner()
    m = Memory()
    async for chunk in p.run_stream("send to slack that tomorrow i won't come", m):
        print(chunk, end='', flush=True)
    print("\n\n--- HISTORY ---")
    for msg in m.get_history():
        print(msg)

if __name__ == "__main__":
    asyncio.run(main())
