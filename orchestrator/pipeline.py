import asyncio

from agents.agent1_data_retrieval import DataRetrievalAgent
from agents.agent2_code_parsing import CodeParsingAgent
from agents.agent3_context_understanding import ContextUnderstandingAgent
from agents.agent4_bug_detection import BugDetectionAgent
from agents.agent5_bug_classification import BugClassificationAgent
from agents.agent6_explanation_generator import ExplanationGenerationAgent
from agents.agent7_output_generator import OutputGeneratorAgent
from agents.agent8_autofix import AutoFixAgent

from utils.logger import get_logger

LOGGER = get_logger("PIPELINE")


async def run_pipeline(dataset_path: str):

    LOGGER.info("🚀 Starting Agentic Bug Hunter Pipeline")

    # ---------------------------
    # Agent 1 — Data Retrieval
    # ---------------------------

    agent1 = DataRetrievalAgent(dataset_path)
    stage1_outputs = await agent1.run()

    LOGGER.info(f"✅ Agent 1 completed: {len(stage1_outputs)} records")

    # ---------------------------
    # Agent 2 — Code Parsing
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

    # ---------------------------
    # Agent 3 — Context Understanding
    # ---------------------------

    agent3 = ContextUnderstandingAgent()
    stage3_outputs = []

    for stage2_record, stage1_record in zip(stage2_outputs, stage1_outputs):

        contextualized = agent3.process(stage2_record, stage1_record)
        stage3_outputs.append(contextualized)

        LOGGER.info(
            f"[Agent3] Code {contextualized['code_id']} context analyzed."
        )

    # ---------------------------
    # Agent 4 — Bug Detection
    # ---------------------------

    agent4 = BugDetectionAgent()
    stage4_outputs = []

    for stage3_record, stage2_record in zip(stage3_outputs, stage2_outputs):

        detected = agent4.process(stage3_record, stage2_record)
        stage4_outputs.append(detected)

    LOGGER.info(
        f"[Agent4] Code {detected['code_id']} "
        f"Bug detected: {detected['bug_detected']} | "
        f"Details: {bool(detected['bug_details'])}"
    )


    # ---------------------------
    # Agent 5 — Bug Classification
    # ---------------------------

    agent5 = BugClassificationAgent()
    stage5_outputs = []

    for agent4_record, agent1_record in zip(stage4_outputs, stage1_outputs):

        # If no bug detected, skip classification
        if not agent4_record.get("bug_detected"):
            LOGGER.info(
                f"[Agent5] Code {agent4_record['code_id']} — no bug detected, skipping classification."
            )
            continue

        context = agent1_record.get("context", "")
        mcp_knowledge = agent1_record.get("mcp_knowledge", [])

        classified = agent5.run(
            agent4_output=agent4_record,
            context=context,
            mcp_knowledge=mcp_knowledge,
        )

        stage5_outputs.append(classified)

        LOGGER.info(
            f"[Agent5] Code {classified['code_id']} "
            f"Bug type: {classified['bug_type']} | "
            f"Category: {classified['bug_category']}"
        )

    # ---------------------------
    # Agent 8 — Auto Fix (line-level)
    # ---------------------------

    agent8 = AutoFixAgent()

    autofix_results = agent8.run_batch(stage5_outputs)

    LOGGER.info(
        f"[Agent8] Auto-fix attempts: {len(autofix_results)}"
    )


    # ---------------------------
    # Agent 6 — Explanation Generation (ASYNC)
    # ---------------------------

    agent6 = ExplanationGenerationAgent()
    stage6_outputs = []

    for record in stage5_outputs:

        explained = await agent6.run(record)
        stage6_outputs.append(explained)

        LOGGER.info(
            f"[Agent6] Code {explained['code_id']} explanation generated."
        )


    # ---------------------------
    # Agent 7 — Output Generator
    # ---------------------------

    agent7 = OutputGeneratorAgent()

    if stage6_outputs:
        output_path = agent7.run(stage6_outputs)

        LOGGER.info(
            f"[Agent7] Output written to {output_path}"
        )

        final_outputs = stage6_outputs
    else:
        LOGGER.info("[Agent7] No results to write.")
        final_outputs = []


# ------------------------------------

if __name__ == "__main__":

    results = asyncio.run(run_pipeline("samples/samples.csv"))

    print("\n=== PIPELINE OUTPUT (FIRST RECORD) Agent 7 ===\n")
    print(results[0])
