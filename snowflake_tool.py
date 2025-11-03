"""
SnowflakeAgentTool - Based on Medium article
"Empowering LangGraph — Snowflake Cortex Agents as a Modular Tool"
by Fabian Hernandez

Extended with OAuth and key-pair authentication support.
"""

import httpx
from langchain.tools import BaseTool
from typing import Union, Optional, Any
from pydantic import Field
from snowflake_auth import SnowflakeAuth


class SnowflakeAgentTool(BaseTool):
    """A tool to interact with Snowflake Cortex Agents."""
    
    name: str = "snowflake_agent"
    description: str = "A tool to interact with Snowflake Cortex Agents for data analysis."
    
    # Pydantic fields
    account: str = Field(..., description="Snowflake account identifier")
    agent_name: str = Field(..., description="Name of the Cortex Agent")
    auth: Union[SnowflakeAuth, str] = Field(..., description="Authentication")
    database: Optional[str] = Field(None, description="Database name")
    schema: Optional[str] = Field(None, description="Schema name")
    base_url: str = Field(default="", description="API endpoint URL")
    
    def __init__(self, **data: Any):
        """Initialize the Snowflake Agent Tool."""
        # Let Pydantic handle field initialization
        super().__init__(**data)
        
        # Build the API endpoint after initialization
        # Using the correct :run endpoint format from Snowflake documentation
        # Reference: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-run
        if self.database and self.schema:
            self.base_url = (
                f"https://{self.account}.snowflakecomputing.com"
                f"/api/v2/databases/{self.database}/schemas/{self.schema}/agents/{self.agent_name}:run"
            )
        else:
            # Fallback if no database/schema provided
            self.base_url = (
                f"https://{self.account}.snowflakecomputing.com"
                f"/api/v2/cortex/agent:run"
            )
    
    def _get_token(self) -> str:
        """Get the authentication token."""
        if isinstance(self.auth, SnowflakeAuth):
            return self.auth.get_auth_token()
        else:
            # Direct OAuth token string
            return self.auth
    
    async def _ainvoke(self, input_text: str) -> str:
        """Asynchronously invoke the Snowflake Cortex Agent."""
        headers = {
            "Authorization": f"Bearer {self._get_token()}",
            "Content-Type": "application/json"
        }
        
        # Payload format from Snowflake documentation
        # Reference: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-run
        payload = {
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": input_text
                        }
                    ]
                }
            ]
        }
        
        async with httpx.AsyncClient(timeout=300.0) as client:
            # The response is a server-sent events stream, not regular JSON
            # Reference: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-run
            async with client.stream("POST", self.base_url, json=payload, headers=headers) as response:
                response.raise_for_status()
                
                # Collect all text chunks from the stream
                result_text = ""
                current_event = None
                
                async for line in response.aiter_lines():
                    # Parse event type
                    if line.startswith("event: "):
                        current_event = line[7:].strip()
                    
                    # Parse data
                    elif line.startswith("data: "):
                        data_str = line[6:]  # Remove "data: " prefix
                        if data_str.strip():
                            try:
                                import json
                                event_data = json.loads(data_str)
                                
                                # Extract text from response.text.delta events
                                if current_event == "response.text.delta" and "text" in event_data:
                                    result_text += event_data["text"]
                                        
                            except json.JSONDecodeError:
                                # Skip non-JSON lines
                                continue
                
                return result_text if result_text else "No response received"
    
    def _run(self, input_text: str) -> str:
        """Synchronously invoke the Snowflake Cortex Agent."""
        import asyncio
        return asyncio.run(self._ainvoke(input_text))

