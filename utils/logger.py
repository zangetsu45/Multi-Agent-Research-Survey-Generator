"""Logger module for observability and tracing"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any


class TraceLogger:
    """Logs all agent activities to trace.jsonl for observability

    This provides complete transparency into the system's execution:
    - Agent initialization
    - Message inputs and outputs
    - Tool calls
    - Key decisions
    - Errors
    """

    def __init__(self, trace_file: str):
        self.trace_file = Path(trace_file)
        self.trace_file.parent.mkdir(parents=True, exist_ok=True)

        # Clear previous trace for clean start
        if self.trace_file.exists():
            self.trace_file.unlink()

    def log(self, event_type: str, agent: str, data: Dict[str, Any]):
        """Log an event to trace.jsonl

        Args:
            event_type: Type of event (config, init, start, complete, message, decision, error)
            agent: Name of the agent performing the action
            data: Event-specific data dictionary
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "agent": agent,
            "data": data,
        }
        with open(self.trace_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def log_message(self, agent: str, message: str, response: str):
        """Convenience method for logging message interactions

        Args:
            agent: Name of the agent
            message: Input message
            response: Agent's response
        """
        self.log(
            "message",
            agent,
            {
                "input": message[:500] + ("..." if len(message) > 500 else ""),
                "output": response[:500] + ("..." if len(response) > 500 else ""),
            },
        )

    def log_decision(self, agent: str, decision: str, reasoning: str):
        """Log key decisions made by agents

        Args:
            agent: Name of the agent
            decision: The decision made
            reasoning: Why the decision was made
        """
        self.log("decision", agent, {"decision": decision, "reasoning": reasoning})
