import asyncio
from utils.file_loader import load_dataset
from utils.code_normalizer import normalize_code
from fastmcp import Client


class DataRetrievalAgent:
    """
    Agent 1: Loads dataset and retrieves relevant documentation
    from the MCP server using context.
    """

    def __init__(self, dataset_path, mcp_url="http://localhost:8003/sse"):
        self.dataset_path = dataset_path
        self.mcp_url = mcp_url

    async def run(self):
        df = load_dataset(self.dataset_path)
        outputs = []

        async with Client(self.mcp_url) as client:
            for _, row in df.iterrows():
                result = await self._process_row(row, client)
                outputs.append(result)

        return outputs

    async def _process_row(self, row, client: Client):
        buggy_code = normalize_code(row["Code"])
        correct_code = normalize_code(row["Correct Code"])
        context = str(row["Context"]).strip()

        # ✅ THE ONLY CORRECT WAY (from FastMCP source)
        tool_result = await client.call_tool(
            "search_documents",
            {"query": context}
        )

        return {
            "code_id": int(row["ID"]),
            "buggy_code": buggy_code,
            "correct_code": correct_code,
            "context": context,
            "mcp_knowledge": tool_result.data  # parsed structured result
        }
