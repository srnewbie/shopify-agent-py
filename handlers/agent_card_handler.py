import json
import os
from fastapi.responses import JSONResponse

class AgentCardHandler:
    def __init__(self):
        self.card_path = "card.json"
    
    def get_agent_card(self) -> JSONResponse:
        """Return the agent card for A2A protocol"""
        try:
            with open(self.card_path, 'r') as file:
                card_data = json.load(file)
            
            return JSONResponse(
                content=card_data,
                headers={"Content-Type": "application/json"}
            )
        except FileNotFoundError:
            return JSONResponse(
                status_code=500,
                content={"error": "Agent card file not found"}
            )
        except json.JSONDecodeError:
            return JSONResponse(
                status_code=500,
                content={"error": "Invalid JSON in agent card file"}
            )
        except Exception as e:
            return JSONResponse(
                status_code=500,
                content={"error": f"Error reading agent card: {str(e)}"}
            ) 