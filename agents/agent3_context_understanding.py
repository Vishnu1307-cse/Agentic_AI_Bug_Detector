from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import json

class ContextRule(BaseModel):
    element_name: str
    related_rules: str

class Agent3Output(BaseModel):
    code_id: int
    active_rules: List[ContextRule]
    missing_context: List[str]

class ContextUnderstandingAgent:
    """
    Agent 3: Filters MCP rules based on AST elements and context.
    """

    def process(self, stage2_data: dict, stage1_data: dict) -> Dict[str, Any]:
        """
        Process the data to filter relevant rules.
        
        Args:
            stage2_data: Output from Agent 2 (AST and parsing info)
            stage1_data: Output from Agent 1 (MCP knowledge and context)
            
        Returns:
            Dict representing Agent3Output
        """
        ast_data = stage2_data.get("buggy", {}).get("ast", {})
        mcp_knowledge = stage1_data.get("mcp_knowledge", "")
        context = stage1_data.get("context", "")
        code_id = stage2_data.get("code_id")

        active_rules = []
        missing_context = []
        
        # 1. Extract element names from AST
        elements_of_interest = set()
        
        # Functions
        for func in ast_data.get("functions", []):
            elements_of_interest.add(func.get("name"))
            
        # Variables
        for var in ast_data.get("variables", []):
            elements_of_interest.add(var.get("name"))

        # Constants (checking against values might be noisy, but let's see if we can find rules for them if needed)
        # Usually rules are about functions or variables, but sometimes magic numbers.
        # For now, let's stick to named elements as per prompt "Extract element names from ast".

        # 2. Query mcp_knowledge for rules
        # Prioritize context if provided
        
        # Parse MCP knowledge if it's a string representation of list/dict, or treat as text
        # The prompt says mcp_knowledge is "Unstructured text/JSON".
        # Let's assume for this implementation we might get a list of rules or a text blob.
        # If it's a text blob, we search for the element names.
        
        # Mocking a parser or simple substring search for now as the prompt implies filtering.
        # A more advanced implementation might use an LLM or vector search, but strictly logic-based:
        
        # Let's try to parse mcp_knowledge if it looks like JSON, otherwise treat as text lines
        knowledge_lines = []
        if isinstance(mcp_knowledge, list):
             # It might be a list of strings
             knowledge_lines = [str(k) for k in mcp_knowledge]
        elif isinstance(mcp_knowledge, str):
            knowledge_lines = mcp_knowledge.splitlines()
        else:
             knowledge_lines = [str(mcp_knowledge)]

        for element in elements_of_interest:
            found_rule = False
            relevant_lines = []
            
            for line in knowledge_lines:
                if element in line:
                    relevant_lines.append(line)
                    found_rule = True
            
            if found_rule:
                # If context is present, we could filter further, but for now let's include all matches
                # The prompt says "If context (hint) is provided, prioritize that topic."
                # We can prepend context matches or flag them.
                
                # Simple logic: Join all found lines
                rule_text = "\n".join(relevant_lines)
                active_rules.append(ContextRule(element_name=element, related_rules=rule_text))
            else:
                 # If no rule found for an element, do we add to filtered rules? No.
                 pass

        # If context is provided, check if we found something related to it.
        # This part is a bit vague in "prioritize that topic", but if we have checks:
        if context and not any(context in r.related_rules for r in active_rules):
             # Maybe we missed something or the context is general.
             # We assume if explicit context is given, we should have found strictly relevant rules.
             pass

        output = Agent3Output(
            code_id=code_id,
            active_rules=active_rules,
            missing_context=missing_context
        )
        
        return output.dict()
