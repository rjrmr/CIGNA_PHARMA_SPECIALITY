# Intelligent Pharmacy Benefit Selection — AgentCore Demo

A visual demo application showcasing AWS Bedrock AgentCore primitives through a pharmacy benefit management workflow.

## Architecture

- **Backend**: Python Strands Agent SDK agent with 10 pharmacy domain tools, deployed on AgentCore Runtime
- **Frontend**: React/TypeScript/Tailwind dashboard with real-time pipeline visualization and rich card responses
- **Data**: Synthetic JSON fixtures modeling a PBM ecosystem

## AgentCore Primitives Showcased

| Primitive | Role |
|---|---|
| AgentCore Runtime | Hosts the agent, handles request routing |
| AgentCore Memory | STM for conversation continuity; LTM for preferences and summaries |
| AgentCore Gateway | MCP endpoints routing tool calls |
| Strands Agent SDK | Agent orchestration and multi-step reasoning |
| AgentCore Tools | 10 pharmacy domain tools with `@tool` decorator |
| BedrockAgentCoreApp | Entrypoint pattern for deployment |

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- AWS credentials configured

### Environment

```bash
cp .env.example .env
# Fill in your AWS region and AgentCore configuration
```

### Backend

```bash
cd backend
pip install -r requirements.txt
python app.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
backend/           Python agent, tools, and data fixtures
frontend/          React TypeScript dashboard
.bedrock_agentcore.yaml   AgentCore Runtime configuration
.env.example              Environment variable template
```
