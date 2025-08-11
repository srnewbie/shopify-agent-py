#!/usr/bin/env python3
"""
Run script for the Shopify Agent LangChain implementation
"""

import logging
import uvicorn
from main import app

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('shopify_agent.log')
        ]
    )

def main():
    """Main entry point"""
    setup_logging()
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Shopify Agent (LangChain Implementation)")
    logger.info("Server will be available at http://localhost:8090")
    
    # Run the application
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8090,
        log_level="info",
        reload=True  # Enable auto-reload for development
    )

if __name__ == "__main__":
    main() 