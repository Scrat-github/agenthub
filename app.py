"""
AgentHub - AI Agent Orchestration Platform
Main Flask application with SocketIO for real-time updates
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import json
import uuid
import threading
import time
from datetime import datetime
from agents import AgentFactory, WorkflowEngine

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# In-memory storage (replace with database in production)
workflows = {}
executions = {}

# Demo workflow data
DEMO_WORKFLOW = {
    "id": "demo-001",
    "name": "Content Creation Pipeline",
    "description": "Research → Write → Review workflow",
    "nodes": [
        {
            "id": "node-1",
            "type": "researcher",
            "label": "Research Agent",
            "x": 100,
            "y": 150,
            "config": {"topic": "AI Agent Orchestration"}
        },
        {
            "id": "node-2", 
            "type": "writer",
            "label": "Writer Agent",
            "x": 400,
            "y": 150,
            "config": {"style": "technical", "length": "medium"}
        },
        {
            "id": "node-3",
            "type": "reviewer", 
            "label": "Reviewer Agent",
            "x": 700,
            "y": 150,
            "config": {"focus": "clarity"}
        }
    ],
    "edges": [
        {"id": "edge-1", "source": "node-1", "target": "node-2"},
        {"id": "edge-2", "source": "node-2", "target": "node-3"}
    ]
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/agents')
def get_agents():
    """Get available agent types and their configurations"""
    return jsonify({
        "agents": [
            {
                "type": "researcher",
                "name": "Research Agent",
                "description": "Gathers information and performs research tasks",
                "icon": "🔍",
                "color": "#4CAF50",
                "inputs": ["topic", "query"],
                "outputs": ["findings", "sources"],
                "config": {
                    "topic": {"type": "string", "label": "Research Topic", "default": ""},
                    "depth": {"type": "select", "label": "Research Depth", "options": ["shallow", "medium", "deep"], "default": "medium"}
                }
            },
            {
                "type": "coder",
                "name": "Coder Agent", 
                "description": "Writes and reviews code",
                "icon": "💻",
                "color": "#2196F3",
                "inputs": ["requirements", "code"],
                "outputs": ["code", "explanation"],
                "config": {
                    "language": {"type": "select", "label": "Language", "options": ["python", "javascript", "typescript", "rust"], "default": "python"},
                    "task": {"type": "string", "label": "Task Description", "default": ""}
                }
            },
            {
                "type": "writer",
                "name": "Writer Agent",
                "description": "Creates written content",
                "icon": "✍️",
                "color": "#FF9800",
                "inputs": ["topic", "outline", "research"],
                "outputs": ["content", "draft"],
                "config": {
                    "style": {"type": "select", "label": "Writing Style", "options": ["formal", "casual", "technical", "creative"], "default": "technical"},
                    "length": {"type": "select", "label": "Length", "options": ["short", "medium", "long"], "default": "medium"}
                }
            },
            {
                "type": "reviewer",
                "name": "Reviewer Agent",
                "description": "Reviews and provides feedback",
                "icon": "👁️",
                "color": "#9C27B0",
                "inputs": ["content", "code", "draft"],
                "outputs": ["feedback", "suggestions", "score"],
                "config": {
                    "focus": {"type": "select", "label": "Review Focus", "options": ["grammar", "clarity", "technical", "all"], "default": "all"},
                    "strictness": {"type": "select", "label": "Strictness", "options": ["lenient", "moderate", "strict"], "default": "moderate"}
                }
            }
        ]
    })

@app.route('/api/workflows', methods=['GET'])
def list_workflows():
    """List all workflows"""
    return jsonify({
        "workflows": [{"id": k, "name": v.get("name", "Untitled")} for k, v in workflows.items()]
    })

@app.route('/api/workflows', methods=['POST'])
def create_workflow():
    """Create or update a workflow"""
    data = request.json
    workflow_id = data.get('id') or str(uuid.uuid4())
    
    workflow = {
        "id": workflow_id,
        "name": data.get('name', 'Untitled Workflow'),
        "description": data.get('description', ''),
        "nodes": data.get('nodes', []),
        "edges": data.get('edges', []),
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    
    workflows[workflow_id] = workflow
    return jsonify({"id": workflow_id, "status": "saved"})

@app.route('/api/workflows/<workflow_id>', methods=['GET'])
def get_workflow(workflow_id):
    """Get a specific workflow"""
    if workflow_id == "demo":
        return jsonify(DEMO_WORKFLOW)
    
    if workflow_id not in workflows:
        return jsonify({"error": "Workflow not found"}), 404
    
    return jsonify(workflows[workflow_id])

@app.route('/api/workflows/<workflow_id>/execute', methods=['POST'])
def execute_workflow(workflow_id):
    """Execute a workflow"""
    if workflow_id == "demo":
        workflow = DEMO_WORKFLOW
    else:
        workflow = workflows.get(workflow_id)
    
    if not workflow:
        return jsonify({"error": "Workflow not found"}), 404
    
    execution_id = str(uuid.uuid4())
    
    # Initialize execution state
    executions[execution_id] = {
        "id": execution_id,
        "workflow_id": workflow_id,
        "status": "running",
        "started_at": datetime.now().isoformat(),
        "completed_at": None,
        "results": {},
        "logs": []
    }
    
    # Start execution in background thread
    def run_workflow():
        engine = WorkflowEngine(socketio, execution_id)
        engine.execute(workflow)
        executions[execution_id]["status"] = "completed"
        executions[execution_id]["completed_at"] = datetime.now().isoformat()
        socketio.emit('execution_complete', {
            "execution_id": execution_id,
            "workflow_id": workflow_id
        })
    
    thread = threading.Thread(target=run_workflow)
    thread.daemon = True
    thread.start()
    
    return jsonify({"execution_id": execution_id, "status": "started"})

@app.route('/api/executions/<execution_id>', methods=['GET'])
def get_execution(execution_id):
    """Get execution status and results"""
    if execution_id not in executions:
        return jsonify({"error": "Execution not found"}), 404
    
    return jsonify(executions[execution_id])

@app.route('/api/workflows/demo/load', methods=['POST'])
def load_demo():
    """Load demo workflow"""
    return jsonify({"status": "loaded", "workflow": DEMO_WORKFLOW})

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)