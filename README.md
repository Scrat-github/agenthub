# AgentHub - AI Agent Orchestration Platform

A simple yet powerful platform for creating and executing AI agent workflows.

## Features

- 🎨 Web UI for creating agent workflows (drag-drop interface)
- 🤖 Multiple agent types: Researcher, Coder, Writer, Reviewer
- 💬 Agent-to-agent communication
- ⚡ Simple workflow execution
- 📊 Results display with real-time updates

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

### 3. Open in Browser

Navigate to `http://localhost:5000`

## Usage

1. **Create a Workflow**: Drag agents from the sidebar to the canvas
2. **Connect Agents**: Click and drag from one agent's output port to another's input port
3. **Configure**: Click on an agent to set its parameters
4. **Execute**: Click "Run Workflow" to execute
5. **View Results**: See real-time execution results in the panel

## Demo Workflow

A sample workflow is pre-loaded demonstrating:
- Researcher → Writer → Reviewer pipeline
- Agent communication and data passing
- Result aggregation

## Architecture

- **Backend**: Flask + SocketIO for real-time updates
- **Frontend**: Vanilla HTML/JS with drag-drop
- **Agent System**: Modular agent classes with message passing

## API Endpoints

- `GET /api/agents` - List available agent types
- `POST /api/workflows` - Create/save workflow
- `GET /api/workflows/<id>` - Get workflow
- `POST /api/workflows/<id>/execute` - Execute workflow
- `GET /api/workflows/<id>/status` - Get execution status
