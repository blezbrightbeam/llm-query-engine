# LLM Query Engine Setup Guide

## Quick Start

1. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd llm-query-engine
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   ```bash
   cp env.template .env
   # Edit .env with your API keys and preferences
   ```

3. **Run the Application**
   ```bash
   python src/app.py
   ```

4. **Test the API**
   - Open browser: http://localhost:8000
   - API docs: http://localhost:8000/docs
   - Test research: `POST http://localhost:8000/research`

## Environment Configuration

Just fill in your AWS Bedrock credentials:

```env
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key  
AWS_DEFAULT_REGION=eu-west-2
CREWAI_MODEL=bedrock/anthropic.claude-3-7-sonnet-20250219-v1:0
CREWAI_TELEMETRY_OPT_OUT=true
```

That's it! The application will use sensible defaults for everything else.

## API Endpoints

### Research Endpoint
```bash
curl -X POST "http://localhost:8000/research" \
  -H "Content-Type: application/json" \
  -d '{"topic": "artificial intelligence trends 2024"}'
```

### Health Check
```bash
curl http://localhost:8000/
```



## Troubleshooting

### Common Issues

1. **Import Error: No module named 'crewai'**
   ```bash
   source .venv/bin/activate
   pip install crewai
   ```

2. **AWS Credentials Error**
   - Check your AWS credentials in `.env`
   - Ensure your AWS account has Bedrock access
   - Try a different AWS region

3. **Port 8000 Already in Use**
   ```bash
   # Change port in .env
   FASTAPI_PORT=8001
   ```

4. **Model Not Found**
   - Check model name spelling in `.env`
   - Ensure you have access to the model
   - Try a different model

### Getting Help

- Check the FastAPI docs: http://localhost:8000/docs
- Review logs in the terminal
- Ensure all environment variables are set correctly

## Development

### Adding New Crews
1. Create new directory: `src/new_crew/`
2. Copy structure from `src/research_crew/`
3. Update configurations and integrate with FastAPI

### Configuration
- All settings in `.env` file
- Agent configs in `src/research_crew/config/agents.yaml`
- Task configs in `src/research_crew/config/tasks.yaml`
