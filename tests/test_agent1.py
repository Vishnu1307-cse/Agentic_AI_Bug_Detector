import asyncio
from agents.agent1_data_retrieval import DataRetrievalAgent


async def main():
    agent1 = DataRetrievalAgent("samples/samples.csv")
    data = await agent1.run()
    print(data[0])


if __name__ == "__main__":
    asyncio.run(main())
