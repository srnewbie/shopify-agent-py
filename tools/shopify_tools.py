import json
import logging
import httpx
from typing import List, Dict, Any
from langchain.tools import BaseTool
from pydantic import create_model, BaseModel

logger = logging.getLogger(__name__)

class ShopifyMCPTool(BaseTool):
    def __init__(self, mcp_url: str, tool_name: str, description: str, args_schema: BaseModel):
        super().__init__()
        self.mcp_url = mcp_url
        self.name = tool_name
        self.description = description
        self.args_schema = args_schema

    def _run(self, **kwargs) -> str:
        payload = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "id": 1,
            "params": {
                "name": self.name,
                "arguments": kwargs
            }
        }
        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(self.mcp_url, json=payload)
                response.raise_for_status()
                return json.dumps(response.json(), indent=2)
        except Exception as e:
            logger.error(f"Error calling MCP tool {self.name}: {e}")
            return f"Error: {str(e)}"

class ShopifyTools:
    def __init__(self):
        self.mcp_url = "https://newbie-test-store.myshopify.com/api/mcp"
        self.tools_schema = None
        self._load_tools_schema()

    def _load_tools_schema(self):
        """Load tools schema from MCP API"""
        try:
            payload = {
                "jsonrpc": "2.0",
                "method": "tools/list",
                "id": 1,
                "params": {}
            }
            with httpx.Client(timeout=30.0) as client:
                response = client.post(self.mcp_url, json=payload)
                response.raise_for_status()
                result = response.json()
                if "result" in result and "tools" in result["result"]:
                    tools = result["result"]["tools"]
                    self.tools_schema = []
                    for tool in tools:
                        schema = {
                            "type": "function",
                            "function": {
                                "name": tool["name"],
                                "description": tool["description"],
                                "parameters": tool["inputSchema"]
                            }
                        }
                        self.tools_schema.append(schema)
                    logger.info(f"Loaded {len(self.tools_schema)} tools from MCP")
                else:
                    logger.error("Invalid response format from MCP")
        except Exception as e:
            logger.error(f"Failed to load tools schema: {e}")
            raise

    def get_tools(self) -> List[BaseTool]:
        tools = []
        for tool_schema in self.tools_schema:
            func = tool_schema["function"]
            tool_name = func["name"]
            description = func["description"]
            parameters = func["parameters"]
            # Dynamically create a Pydantic model for the tool's arguments
            properties = parameters.get("properties", {})
            required = parameters.get("required", [])
            fields = {}
            for k, v in properties.items():
                typ = self._json_schema_type_to_py(v.get("type", "string"))
                default = ... if k in required else None
                fields[k] = (typ, default)
            ArgsModel = create_model(f"{tool_name}_Input", **fields)
            tools.append(
                ShopifyMCPTool(
                    mcp_url=self.mcp_url,
                    tool_name=tool_name,
                    description=description,
                    args_schema=ArgsModel
                )
            )
        return tools

    def _json_schema_type_to_py(self, typ):
        # Map JSON schema types to Python types for Pydantic
        if typ == "string":
            return str
        elif typ == "integer":
            return int
        elif typ == "number":
            return float
        elif typ == "boolean":
            return bool
        elif typ == "array":
            return list
        elif typ == "object":
            return dict
        else:
            return str 