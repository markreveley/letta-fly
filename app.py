"""
Letta Agent Hello World - Fly.io Deployment
A simple stateful conversational agent using Letta
"""

import os
from letta import create_client
from letta.schemas.llm_config import LLMConfig
from letta.schemas.embedding_config import EmbeddingConfig
from flask import Flask, request, jsonify

# Initialize Flask app
app = Flask(__name__)

# Initialize Letta client
client = create_client()

# Configuration
AGENT_NAME = "hello_world_agent"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def get_or_create_agent():
    """Get existing agent or create a new one"""
    try:
        # Try to get existing agent
        agents = client.list_agents()
        for agent in agents:
            if agent.name == AGENT_NAME:
                return agent

        # Create new agent if not exists
        agent_state = client.create_agent(
            name=AGENT_NAME,
            llm_config=LLMConfig.default_config("gpt-4"),
            embedding_config=EmbeddingConfig.default_config("text-embedding-ada-002"),
            system="You are a friendly hello world agent. You remember conversations and respond warmly.",
        )
        return agent_state
    except Exception as e:
        print(f"Error creating/getting agent: {e}")
        raise

@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Letta Hello World Agent",
        "version": "1.0.0"
    })

@app.route('/chat', methods=['POST'])
def chat():
    """
    Chat endpoint for interacting with the Letta agent

    Expected JSON body:
    {
        "message": "Hello, agent!"
    }
    """
    try:
        data = request.get_json()

        if not data or 'message' not in data:
            return jsonify({"error": "Missing 'message' in request body"}), 400

        user_message = data['message']

        # Get or create agent
        agent = get_or_create_agent()

        # Send message to agent
        response = client.send_message(
            agent_id=agent.id,
            message=user_message,
            role="user"
        )

        # Extract assistant messages from response
        assistant_messages = [
            msg.get('message', '')
            for msg in response.messages
            if msg.get('message_type') == 'assistant_message'
        ]

        return jsonify({
            "agent_id": str(agent.id),
            "response": assistant_messages,
            "message_count": len(response.messages)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/reset', methods=['POST'])
def reset():
    """Reset the agent's memory"""
    try:
        agent = get_or_create_agent()
        # Delete and recreate agent
        client.delete_agent(agent.id)
        new_agent = get_or_create_agent()

        return jsonify({
            "status": "Agent reset successfully",
            "agent_id": str(new_agent.id)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health')
def health():
    """Detailed health check"""
    try:
        # Check if Letta client is working
        agents = client.list_agents()

        return jsonify({
            "status": "healthy",
            "letta_connected": True,
            "agent_count": len(agents),
            "openai_configured": OPENAI_API_KEY is not None
        })
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 500

if __name__ == '__main__':
    # Get port from environment variable (Fly.io sets this)
    port = int(os.getenv('PORT', 8080))

    print(f"Starting Letta Hello World Agent on port {port}")
    print(f"OpenAI API Key configured: {OPENAI_API_KEY is not None}")

    # Run the Flask app
    app.run(host='0.0.0.0', port=port, debug=False)
