# Shopify Agent - LangChain Implementation

This is a Python implementation of the Shopify Agent using LangChain, providing the same functionality as the original Go implementation.

## Features

- **Web Chat Interface**: Interactive chat interface for customer queries
- **A2A Protocol Support**: Agent-to-Agent messaging for integration with other AI systems
- **Shopify MCP Integration**: Full integration with Shopify's Model Context Protocol tools
- **Product Search**: Natural language product search with filtering
- **Cart Management**: Add, update, and manage shopping carts
- **Policy & FAQ Search**: Access to store policies and frequently asked questions
- **Product Details**: Detailed product information with variant selection

## Architecture

The application is built using:

- **FastAPI**: Modern, fast web framework for building APIs
- **LangChain**: Framework for building LLM-powered applications
- **OpenAI GPT-4o**: Large language model for natural language processing
- **Shopify MCP**: Model Context Protocol for tool integration

## Project Structure

```
shopify-agent/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── card.json              # Agent card for A2A protocol
├── handlers/              # Request handlers
│   ├── __init__.py
│   ├── chat_handler.py    # Web chat interface handler
│   ├── agent_card_handler.py  # A2A agent card handler
│   └── a2a_handler.py    # A2A message handler
├── models/                # Data models
│   ├── __init__.py
│   └── chat_message.py    # Chat message model
├── tools/                 # LangChain tools
│   ├── __init__.py
│   └── shopify_tools.py   # Shopify MCP tools implementation
└── templates/             # HTML templates
    └── index.html         # Chat interface template
```

## Installation

1. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables** (optional):
   ```bash
   export OPENAI_API_KEY="your-openai-api-key"
   ```

## Running the Application

### Development Mode
```bash
python main.py
```

### Production Mode
```bash
uvicorn main:app --host 0.0.0.0 --port 8090
```

The application will be available at `http://localhost:8090`

## API Endpoints

### Web Interface
- `GET /` - Main chat interface
- `POST /chat` - Handle chat messages

### A2A Protocol
- `GET /.well-known/agent.json` - Agent card for A2A protocol
- `POST /a2a/message` - Handle A2A messages

## Key Differences from Go Implementation

### LangChain Advantages

1. **Built-in Agent Framework**: LangChain provides a robust agent framework with automatic tool selection and execution
2. **Async Support**: Native async/await support for better performance
3. **Type Safety**: Pydantic models provide runtime type validation
4. **Tool Management**: Automatic tool schema generation and validation
5. **Memory Management**: Built-in conversation memory and history management

### Implementation Details

1. **Tool Integration**: Uses LangChain's `BaseTool` class for Shopify MCP tools
2. **Agent Creation**: Uses `create_openai_tools_agent` for automatic tool calling
3. **Message Handling**: Converts between custom message format and LangChain messages
4. **Error Handling**: Comprehensive error handling with logging
5. **Template Rendering**: Uses Jinja2 templates for HTML rendering

## Usage Examples

### Web Chat
Visit `http://localhost:8090` and start chatting with the assistant. You can ask questions like:
- "Show me snowboards"
- "What's your return policy?"
- "Add a red jacket to my cart"

### A2A Protocol
Send POST requests to `/a2a/message` with the following format:
```json
{
  "skill": "prompt",
  "params": {
    "prompt": "Show me winter jackets",
    "history": []
  }
}
```

## Configuration

The application uses the same Shopify MCP endpoint and OpenAI API key as the original Go implementation. You can modify these in the respective handler files:

- **OpenAI API Key**: Set in `ChatHandler` and `A2AHandler` classes
- **MCP URL**: Set in `ShopifyTools` class
- **Model**: Currently uses `gpt-4o`, can be changed in handler classes

## Development

### Adding New Tools
1. Create a new tool class in `tools/shopify_tools.py`
2. Inherit from `BaseTool` and implement the `_run` method
3. Add the tool to the `get_tools()` method in `ShopifyTools`

### Modifying the Agent
The agent prompt and behavior can be modified in the handler classes:
- `ChatHandler` for web chat
- `A2AHandler` for A2A messages

## Troubleshooting

### Common Issues

1. **OpenAI API Key**: Ensure your API key is valid and has sufficient credits
2. **MCP Connection**: Verify the Shopify MCP endpoint is accessible
3. **Dependencies**: Make sure all requirements are installed correctly

### Logging
The application uses Python's logging module. Set the log level to DEBUG for detailed information:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Performance Considerations

- **Async Operations**: All I/O operations are async for better performance
- **Connection Pooling**: Uses httpx for HTTP requests with connection pooling
- **Memory Management**: Chat history is managed efficiently with Pydantic models
- **Tool Caching**: Tool schemas are loaded once at startup

## Security Notes

- API keys are currently hardcoded for demonstration
- In production, use environment variables or secure key management
- Consider rate limiting for the chat endpoints
- Validate all user inputs before processing 