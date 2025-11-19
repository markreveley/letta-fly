# Letta Agent Hello World - Fly.io Deployment

A simple stateful conversational agent built with [Letta](https://github.com/letta-ai/letta) and deployed to Fly.io.

## What is Letta?

Letta (formerly MemGPT) is a framework for building stateful LLM agents with memory management. Unlike stateless chatbots, Letta agents can:
- Remember past conversations across sessions
- Maintain long-term memory
- Manage context windows intelligently
- Store and retrieve information from persistent storage

## Project Structure

```
.
├── app.py              # Main Flask application with Letta agent
├── requirements.txt    # Python dependencies
├── Dockerfile          # Multi-stage Docker build
├── fly.toml           # Fly.io configuration
├── .dockerignore      # Docker build exclusions
├── README.md          # This file
└── DEPLOYMENT_ANALYSIS.md  # Detailed deployment comparison
```

## Features

- **Stateful Conversations**: Agent remembers context across sessions
- **RESTful API**: Simple HTTP endpoints for interaction
- **Health Monitoring**: Built-in health checks
- **Persistent Storage**: Agent memory persists across restarts
- **Production Ready**: Uses Gunicorn for production deployment

## API Endpoints

### GET `/`
Health check endpoint
```json
{
  "status": "healthy",
  "service": "Letta Hello World Agent",
  "version": "1.0.0"
}
```

### POST `/chat`
Send a message to the agent
```bash
curl -X POST https://your-app.fly.dev/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, how are you?"}'
```

Response:
```json
{
  "agent_id": "agent-uuid",
  "response": ["Hello! I'm doing well, thank you for asking..."],
  "message_count": 2
}
```

### POST `/reset`
Reset the agent's memory
```bash
curl -X POST https://your-app.fly.dev/reset
```

### GET `/health`
Detailed health check
```json
{
  "status": "healthy",
  "letta_connected": true,
  "agent_count": 1,
  "openai_configured": true
}
```

## Local Development

### Prerequisites
- Python 3.11+
- OpenAI API key

### Setup

1. Clone the repository:
```bash
git clone <your-repo-url>
cd letta-fly
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set environment variables:
```bash
export OPENAI_API_KEY="sk-your-key-here"
export PORT=8080
```

5. Run the application:
```bash
python app.py
```

6. Test locally:
```bash
# Health check
curl http://localhost:8080/

# Send a message
curl -X POST http://localhost:8080/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!"}'
```

## Fly.io Deployment

### Prerequisites
- [Fly.io account](https://fly.io/signup)
- [Flyctl CLI](https://fly.io/docs/hands-on/install-flyctl/)
- OpenAI API key

### Deployment Steps

1. **Install Flyctl** (if not already installed):
```bash
# macOS
brew install flyctl

# Linux
curl -L https://fly.io/install.sh | sh

# Windows
iwr https://fly.io/install.ps1 -useb | iex
```

2. **Login to Fly.io**:
```bash
flyctl auth login
```

3. **Create a Fly.io app** (if not already created):
```bash
flyctl launch --no-deploy
```

This will:
- Create a new Fly.io app
- Generate a `fly.toml` configuration (use the existing one)
- Set up regions and resources

4. **Create persistent volume** (for agent memory):
```bash
flyctl volumes create letta_data --size 1 --region iad
```

5. **Set secrets**:
```bash
flyctl secrets set OPENAI_API_KEY="sk-your-key-here"
```

6. **Deploy**:
```bash
flyctl deploy
```

7. **Check status**:
```bash
flyctl status
flyctl logs
```

8. **Test the deployment**:
```bash
# Health check
curl https://your-app-name.fly.dev/

# Send a message
curl -X POST https://your-app-name.fly.dev/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello from Fly.io!"}'
```

### Scaling

```bash
# Scale to 2 instances
flyctl scale count 2

# Scale memory
flyctl scale memory 1024

# Scale VM
flyctl scale vm shared-cpu-2x
```

### Monitoring

```bash
# View logs
flyctl logs

# Monitor metrics
flyctl dashboard

# SSH into container
flyctl ssh console
```

## Configuration

### Environment Variables

- `OPENAI_API_KEY` (required): Your OpenAI API key
- `PORT` (optional): Port to run the server on (default: 8080)
- `LETTA_DIR` (optional): Directory for Letta data (default: /app/.letta)

### Fly.io Configuration (`fly.toml`)

Key settings:
- **CPU/Memory**: 1 CPU, 512MB RAM (adjustable)
- **Auto-scaling**: Automatically starts/stops based on traffic
- **Health checks**: Monitors `/health` endpoint
- **Persistent storage**: Mounted volume for agent memory

## Troubleshooting

### Agent not responding
- Check OpenAI API key is set: `flyctl secrets list`
- Check logs: `flyctl logs`
- Verify health: `curl https://your-app.fly.dev/health`

### Out of memory
- Scale up memory: `flyctl scale memory 1024`
- Check resource usage: `flyctl status`

### Deployment failures
- Check build logs: `flyctl logs`
- Verify Dockerfile syntax
- Ensure all dependencies are in `requirements.txt`

### Volume issues
- List volumes: `flyctl volumes list`
- Create new volume: `flyctl volumes create letta_data --size 1`

## Cost Estimation

Fly.io pricing (as of 2024):
- **Free tier**: 3 shared-cpu-1x VMs with 256MB RAM
- **This setup**: ~$0/month (within free tier with auto-stop)
- **With constant running**: ~$2/month for 1 instance
- **Storage**: $0.15/GB/month (1GB = $0.15/month)

Additional costs:
- **OpenAI API**: Pay-per-use (GPT-4: ~$0.03/1K tokens)

## Next Steps

- Add authentication to secure endpoints
- Implement conversation history endpoint
- Add custom tools for the agent
- Set up monitoring and alerts
- Add support for multiple agents
- Integrate with PostgreSQL for production
- Add rate limiting

## Resources

- [Letta Documentation](https://github.com/letta-ai/letta)
- [Fly.io Documentation](https://fly.io/docs/)
- [Deployment Analysis](./DEPLOYMENT_ANALYSIS.md)

## License

MIT
