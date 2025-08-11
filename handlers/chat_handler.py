import json
import logging
from typing import List, Optional, Dict, Any
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain.schema.messages import ToolMessage
from langchain.tools import BaseTool
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder

from tools.shopify_tools import ShopifyTools
from models.chat_message import ChatMessage
import os

logger = logging.getLogger(__name__)
templates = Jinja2Templates(directory="templates")

class ChatHandler:
    def __init__(self):
        api_key = os.environ.get("SHOPIFY_API_KEY")
        if not api_key:
            raise ValueError("SHOPIFY_API_KEY environment variable not set")
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0,
            api_key=api_key
        )
        self.shopify_tools = ShopifyTools()
        self.tools = self.shopify_tools.get_tools()
        
        # Create the agent
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a helpful Shopify assistant. 
            Always include the product's variantId in your response when suggesting products.
            Always include the shopping cart id (its format is gid://shopify/Cart/xxx) in your response when discussing carts."""),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        self.agent = create_openai_tools_agent(self.llm, self.tools, prompt)
        self.agent_executor = AgentExecutor(agent=self.agent, tools=self.tools, verbose=True)
        
        # Chat history storage
        self.chat_histories = {}

    async def handle_chat(self, user_input: str, chat_history: Optional[str] = None) -> HTMLResponse:
        """Handle chat requests from the web interface"""
        try:
            # Parse chat history if provided
            history = []
            if chat_history:
                try:
                    history_data = json.loads(chat_history)
                    history = [ChatMessage(**msg) for msg in history_data]
                except json.JSONDecodeError:
                    logger.warning("Invalid chat history format")
            
            # Add system messages if history is empty
            if not history:
                history = [
                    ChatMessage(role="system", content="Always include the product's variantId in your response as possible as you can."),
                    ChatMessage(role="system", content="Always include the shopping cart id (its format is gid://shopify/Cart/xxx) in your response as possible as you can.")
                ]
            
            # Add user message
            history.append(ChatMessage(role="user", content=user_input))
            
            # Convert to LangChain messages
            lc_messages = self._convert_to_langchain_messages(history)
            
            # Run the agent
            response = await self.agent_executor.ainvoke({
                "input": user_input,
                "chat_history": lc_messages[:-1]  # Exclude the last user message
            })
            
            # Add assistant response to history
            history.append(ChatMessage(role="assistant", content=response["output"]))
            
            # Render the page with updated history
            return templates.TemplateResponse(
                "index.html", 
                {
                    "request": None,  # Will be set by FastAPI
                    "chat_history": history,
                    "user_input": ""
                }
            )
            
        except Exception as e:
            logger.error(f"Error in chat handler: {e}")
            history.append(ChatMessage(role="assistant", content=f"Error: {str(e)}"))
            return templates.TemplateResponse(
                "index.html",
                {
                    "request": None,
                    "chat_history": history,
                    "user_input": ""
                }
            )

    def _convert_to_langchain_messages(self, chat_messages: List[ChatMessage]):
        """Convert our ChatMessage format to LangChain messages"""
        lc_messages = []
        for msg in chat_messages:
            if msg.role == "user":
                lc_messages.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                lc_messages.append(AIMessage(content=msg.content))
            elif msg.role == "system":
                lc_messages.append(SystemMessage(content=msg.content))
            elif msg.role == "tool":
                lc_messages.append(ToolMessage(content=msg.content, tool_call_id=msg.tool_call_id))
        return lc_messages 
