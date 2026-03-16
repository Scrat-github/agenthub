"""
Agent System - Core agent classes and workflow execution engine
"""

import time
import random
from datetime import datetime
from abc import ABC, abstractmethod


class Message:
    """Message passed between agents"""
    def __init__(self, sender, receiver, content, msg_type="data"):
        self.sender = sender
        self.receiver = receiver
        self.content = content
        self.type = msg_type
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            "sender": self.sender,
            "receiver": self.receiver,
            "content": self.content,
            "type": self.type,
            "timestamp": self.timestamp
        }


class BaseAgent(ABC):
    """Base class for all agents"""
    
    def __init__(self, agent_id, agent_type, config=None):
        self.id = agent_id
        self.type = agent_type
        self.config = config or {}
        self.state = "idle"
        self.messages = []
        self.results = {}
    
    def receive_message(self, message):
        """Receive a message from another agent"""
        self.messages.append(message)
        return self.process_message(message)
    
    @abstractmethod
    def process_message(self, message):
        """Process incoming message - implemented by subclasses"""
        pass
    
    @abstractmethod
    def execute(self, inputs=None):
        """Execute agent's main task - implemented by subclasses"""
        pass
    
    def send_message(self, receiver, content, msg_type="data"):
        """Send a message to another agent"""
        return Message(self.id, receiver, content, msg_type)
    
    def to_dict(self):
        return {
            "id": self.id,
            "type": self.type,
            "state": self.state,
            "config": self.config
        }


class ResearcherAgent(BaseAgent):
    """Agent that performs research tasks"""
    
    def __init__(self, agent_id, config=None):
        super().__init__(agent_id, "researcher", config)
    
    def process_message(self, message):
        """Process incoming research request"""
        if message.type == "request":
            return self.execute(message.content)
        return None
    
    def execute(self, inputs=None):
        """Simulate research task"""
        self.state = "working"
        topic = inputs.get("topic", self.config.get("topic", "general topic")) if inputs else self.config.get("topic", "general topic")
        depth = self.config.get("depth", "medium")
        
        # Simulate work time
        time.sleep(2 if depth == "shallow" else 3 if depth == "medium" else 5)
        
        # Generate mock research findings
        findings = self._generate_findings(topic, depth)
        
        self.results = {
            "findings": findings,
            "sources": [f"Source {i+1}" for i in range(random.randint(3, 6))],
            "summary": f"Research on '{topic}' completed with {depth} depth"
        }
        
        self.state = "completed"
        return self.results
    
    def _generate_findings(self, topic, depth):
        """Generate mock research findings"""
        findings = [
            f"Key finding 1: {topic} is a rapidly evolving field",
            f"Key finding 2: Multiple approaches exist for {topic}",
            f"Key finding 3: Best practices include modular design"
        ]
        if depth in ["medium", "deep"]:
            findings.extend([
                f"Key finding 4: Integration challenges are common in {topic}",
                f"Key finding 5: Performance optimization is critical"
            ])
        if depth == "deep":
            findings.extend([
                f"Key finding 6: Advanced techniques show 40% improvement",
                f"Key finding 7: Future trends indicate widespread adoption"
            ])
        return findings


class CoderAgent(BaseAgent):
    """Agent that writes and reviews code"""
    
    def __init__(self, agent_id, config=None):
        super().__init__(agent_id, "coder", config)
    
    def process_message(self, message):
        """Process incoming code request"""
        if message.type == "request":
            return self.execute(message.content)
        return None
    
    def execute(self, inputs=None):
        """Simulate coding task"""
        self.state = "working"
        language = self.config.get("language", "python")
        task = inputs.get("task", self.config.get("task", "implement function")) if inputs else self.config.get("task", "implement function")
        
        time.sleep(3)
        
        code_examples = {
            "python": f"""def process_data(data):
    # {task}
    result = []
    for item in data:
        processed = transform(item)
        result.append(processed)
    return result

def transform(item):
    return item * 2 if isinstance(item, (int, float)) else item.upper()""",
            "javascript": f"""function processData(data) {{
    // {task}
    return data.map(item => transform(item));
}}

function transform(item) {{
    return typeof item === 'number' ? item * 2 : item.toUpperCase();
}}""",
            "typescript": f"""function processData<T>(data: T[]): T[] {{
    // {task}
    return data.map(item => transform(item));
}}

function transform<T>(item: T): T {{
    return item;
}}"""
        }
        
        self.results = {
            "code": code_examples.get(language, code_examples["python"]),
            "language": language,
            "explanation": f"Implemented {task} in {language} with error handling and type safety",
            "tests": ["test_case_1", "test_case_2", "test_case_3"]
        }
        
        self.state = "completed"
        return self.results


class WriterAgent(BaseAgent):
    """Agent that creates written content"""
    
    def __init__(self, agent_id, config=None):
        super().__init__(agent_id, "writer", config)
    
    def process_message(self, message):
        """Process incoming writing request"""
        if message.type == "data":
            # Received research data, use it for writing
            research = message.content
            return self.execute({"research": research})
        if message.type == "request":
            return self.execute(message.content)
        return None
    
    def execute(self, inputs=None):
        """Simulate writing task"""
        self.state = "working"
        style = self.config.get("style", "technical")
        length = self.config.get("length", "medium")
        
        research = inputs.get("research", {}) if inputs else {}
        topic = research.get("summary", "the topic")
        
        time.sleep(2 if length == "short" else 3 if length == "medium" else 4)
        
        word_counts = {"short": 150, "medium": 300, "long": 500}
        
        content = self._generate_content(topic, style, word_counts.get(length, 300))
        
        self.results = {
            "content": content,
            "word_count": len(content.split()),
            "style": style,
            "title": f"Understanding {topic.split()[-2] if len(topic.split()) > 2 else topic}"
        }
        
        self.state = "completed"
        return self.results
    
    def _generate_content(self, topic, style, word_count):
        """Generate mock content"""
        templates = {
            "technical": f"""# {topic}

## Introduction

This technical document explores {topic} in detail. The following sections provide comprehensive analysis.

## Key Concepts

1. **Architecture**: The system is designed with scalability in mind
2. **Implementation**: Core components follow industry best practices
3. **Performance**: Benchmarks indicate optimal resource utilization

## Conclusion

{topic} represents a significant advancement in the field. Future work should focus on optimization and extended functionality.""",
            "casual": f"""Hey there! Let's talk about {topic}.

So, here's the deal - {topic} is actually pretty interesting once you get into it. I've been looking into this lately and there are some cool things to share.

The main takeaway? Don't overthink it. Start small, experiment, and see what works for you.

Hope this helps!""",
            "formal": f"""## {topic}

The subject matter requires careful consideration of multiple factors. Analysis reveals several important insights that merit attention.

Primary among these considerations is the need for systematic approach. Evidence suggests that structured methodology yields superior outcomes.

In conclusion, further investigation is warranted to fully understand the implications."""
        }
        
        return templates.get(style, templates["technical"])


class ReviewerAgent(BaseAgent):
    """Agent that reviews content and provides feedback"""
    
    def __init__(self, agent_id, config=None):
        super().__init__(agent_id, "reviewer", config)
    
    def process_message(self, message):
        """Process incoming content to review"""
        if message.type == "data":
            return self.execute({"content": message.content})
        return None
    
    def execute(self, inputs=None):
        """Simulate review task"""
        self.state = "working"
        focus = self.config.get("focus", "all")
        strictness = self.config.get("strictness", "moderate")
        
        content = inputs.get("content", {}) if inputs else {}
        
        time.sleep(2)
        
        # Generate feedback based on focus area
        feedback = self._generate_feedback(focus, strictness, content)
        
        scores = {"lenient": (85, 95), "moderate": (70, 85), "strict": (60, 75)}
        score_range = scores.get(strictness, (70, 85))
        
        self.results = {
            "feedback": feedback,
            "suggestions": [
                "Consider adding more examples",
                "Structure could be improved in section 2",
                "Overall flow is good"
            ],
            "score": random.randint(*score_range),
            "focus_areas": focus,
            "approved": random.choice([True, True, False])  # 2/3 chance of approval
        }
        
        self.state = "completed"
        return self.results
    
    def _generate_feedback(self, focus, strictness, content):
        """Generate review feedback"""
        feedback_parts = []
        
        if focus in ["grammar", "all"]:
            if strictness == "strict":
                feedback_parts.append("Several grammatical issues found that need correction.")
            else:
                feedback_parts.append("Minor grammatical suggestions noted.")
        
        if focus in ["clarity", "all"]:
            if strictness == "strict":
                feedback_parts.append("Clarity could be significantly improved in multiple sections.")
            else:
                feedback_parts.append("Generally clear, with a few areas for improvement.")
        
        if focus in ["technical", "all"]:
            feedback_parts.append("Technical accuracy is satisfactory.")
        
        return " ".join(feedback_parts) if feedback_parts else "Good work overall."


class AgentFactory:
    """Factory for creating agent instances"""
    
    _agents = {
        "researcher": ResearcherAgent,
        "coder": CoderAgent,
        "writer": WriterAgent,
        "reviewer": ReviewerAgent
    }
    
    @classmethod
    def create_agent(cls, agent_type, agent_id, config=None):
        """Create an agent of the specified type"""
        agent_class = cls._agents.get(agent_type)
        if agent_class:
            return agent_class(agent_id, config)
        raise ValueError(f"Unknown agent type: {agent_type}")
    
    @classmethod
    def get_available_types(cls):
        """Get list of available agent types"""
        return list(cls._agents.keys())


class WorkflowEngine:
    """Engine for executing agent workflows"""
    
    def __init__(self, socketio, execution_id):
        self.socketio = socketio
        self.execution_id = execution_id
        self.agents = {}
        self.results = {}
    
    def emit_log(self, message, level="info"):
        """Emit log message via SocketIO"""
        self.socketio.emit('execution_log', {
            "execution_id": self.execution_id,
            "message": message,
            "level": level,
            "timestamp": datetime.now().isoformat()
        })
    
    def emit_node_update(self, node_id, state, result=None):
        """Emit node state update"""
        self.socketio.emit('node_update', {
            "execution_id": self.execution_id,
            "node_id": node_id,
            "state": state,
            "result": result
        })
    
    def execute(self, workflow):
        """Execute the workflow"""
        nodes = {n["id"]: n for n in workflow.get("nodes", [])}
        edges = workflow.get("edges", [])
        
        self.emit_log(f"Starting workflow execution: {workflow.get('name', 'Untitled')}")
        
        # Build dependency graph
        dependencies = {node_id: [] for node_id in nodes}
        dependents = {node_id: [] for node_id in nodes}
        
        for edge in edges:
            source = edge.get("source")
            target = edge.get("target")
            if source and target:
                dependencies[target].append(source)
                dependents[source].append(target)
        
        # Find starting nodes (no dependencies)
        ready = [nid for nid, deps in dependencies.items() if not deps]
        completed = set()
        
        self.emit_log(f"Found {len(ready)} starting nodes")
        
        # Execute workflow
        while ready:
            node_id = ready.pop(0)
            node_data = nodes[node_id]
            
            self.emit_log(f"Executing agent: {node_data.get('label', node_id)}")
            self.emit_node_update(node_id, "running")
            
            # Create and execute agent
            agent = AgentFactory.create_agent(
                node_data["type"],
                node_id,
                node_data.get("config", {})
            )
            self.agents[node_id] = agent
            
            # Gather inputs from dependencies
            inputs = {}
            for dep_id in dependencies[node_id]:
                if dep_id in self.results:
                    inputs.update(self.results[dep_id])
            
            # Execute agent
            try:
                result = agent.execute(inputs if inputs else None)
                self.results[node_id] = result
                self.emit_node_update(node_id, "completed", result)
                self.emit_log(f"Agent {node_data.get('label', node_id)} completed successfully")
            except Exception as e:
                self.emit_node_update(node_id, "error")
                self.emit_log(f"Agent {node_data.get('label', node_id)} failed: {str(e)}", "error")
                continue
            
            completed.add(node_id)
            
            # Check for message passing between agents
            for dep_id in dependencies[node_id]:
                if dep_id in self.agents:
                    message = self.agents[dep_id].send_message(
                        node_id, 
                        self.results.get(dep_id, {}),
                        "data"
                    )
                    self.emit_log(f"Message passed: {dep_id} → {node_id}")
            
            # Add newly ready nodes
            for dependent in dependents[node_id]:
                if dependent not in completed and dependent not in ready:
                    if all(d in completed for d in dependencies[dependent]):
                        ready.append(dependent)
        
        self.emit_log("Workflow execution completed")
        
        return {
            "execution_id": self.execution_id,
            "results": self.results,
            "completed_nodes": list(completed)
        }
