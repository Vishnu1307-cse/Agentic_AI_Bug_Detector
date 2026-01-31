import asyncio

from agents.agent1_data_retrieval import DataRetrievalAgent
from agents.agent2_code_parsing import CodeParsingAgent

from utils.logger import get_logger

LOGGER = get_logger("PIPELINE")


async def run_pipeline(dataset_path: str):

    LOGGER.info("Starting Agentic Bug Hunter Pipeline")

    # ---------------------------
    # Agent 1 (ASYNC MCP calls)
    # ---------------------------

    agent1 = DataRetrievalAgent(dataset_path)

    stage1_outputs = await agent1.run()

    LOGGER.info(f"Agent 1 completed: {len(stage1_outputs)} records")

    # ---------------------------
    # Agent 2
    # ---------------------------

    agent2 = CodeParsingAgent()

    stage2_outputs = []

    for record in stage1_outputs:

        parsed = agent2.process(record)

        stage2_outputs.append(parsed)

        LOGGER.info(
            f"[Agent2] Code {parsed['code_id']} parsed. "
            f"Buggy lines: {len(parsed['buggy']['lines'])}"
        )

    return stage2_outputs


# ------------------------------------

if __name__ == "__main__":

    results = asyncio.run(run_pipeline("samples/samples.csv"))

    print("\n=== PIPELINE OUTPUT (FIRST RECORD) ===\n")
    print(results[0])
