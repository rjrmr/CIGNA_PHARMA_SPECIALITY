"""SSE Event emitter for streaming typed events to the frontend.

In production, events would flow through AgentCore Runtime's event bus.
For the demo, we emit SSE events directly to the FastAPI response stream.
"""

import json
import time
from dataclasses import dataclass
from typing import Any


@dataclass
class SSEEvent:
    """A typed Server-Sent Event for the frontend pipeline visualization."""

    type: str
    payload: dict[str, Any]

    def to_sse(self) -> str:
        data = {"type": self.type, "timestamp": time.time(), "payload": self.payload}
        return f"data: {json.dumps(data)}\n\n"


class EventEmitter:
    """Collects SSE events during agent processing and drains them for streaming."""

    def __init__(self):
        self.events: list[SSEEvent] = []

    def emit_workflow_step(
        self,
        step_id: str,
        step_name: str,
        state: str,
        primitive: str,
        tool_name: str | None = None,
        input_data: Any = None,
        output_data: Any = None,
        icon: str = "",
        duration_ms: int = 0,
    ):
        self.events.append(
            SSEEvent(
                "workflow_step",
                {
                    "step_id": step_id,
                    "step_name": step_name,
                    "state": state,
                    "primitive": primitive,
                    "tool_name": tool_name,
                    "input": input_data,
                    "output": output_data,
                    "icon": icon,
                    "duration_ms": duration_ms,
                },
            )
        )

    def emit_primitive_activation(
        self, primitive: str, state: str, detail: str | None = None
    ):
        self.events.append(
            SSEEvent(
                "primitive_activation",
                {"primitive": primitive, "state": state, "detail": detail},
            )
        )

    def emit_tool_call(
        self,
        tool_name: str,
        input_data: Any,
        output_data: Any,
        duration_ms: int,
        gateway_route: str = "mcp",
    ):
        self.events.append(
            SSEEvent(
                "tool_call",
                {
                    "tool_name": tool_name,
                    "input": input_data,
                    "output": output_data,
                    "duration_ms": duration_ms,
                    "gateway_route": gateway_route,
                },
            )
        )

    def emit_memory_operation(
        self,
        operation: str,
        memory_type: str,
        strategy: str | None = None,
        data_summary: str = "",
    ):
        self.events.append(
            SSEEvent(
                "memory_operation",
                {
                    "operation": operation,
                    "memory_type": memory_type,
                    "strategy": strategy,
                    "data_summary": data_summary,
                },
            )
        )

    def emit_gateway_event(self, tool_name: str, route: str):
        self.events.append(
            SSEEvent("gateway_event", {"tool_name": tool_name, "route": route})
        )

    def emit_data_flow(
        self,
        source_step: str,
        target_step: str,
        data_label: str,
        data_preview: Any = None,
    ):
        self.events.append(
            SSEEvent(
                "data_flow",
                {
                    "source_step": source_step,
                    "target_step": target_step,
                    "data_label": data_label,
                    "data_preview": data_preview,
                },
            )
        )

    def emit_agent_response(self, text: str, is_partial: bool = False):
        self.events.append(
            SSEEvent("agent_response", {"text": text, "is_partial": is_partial})
        )

    def emit_card_data(self, card_type: str, payload: dict):
        self.events.append(
            SSEEvent("card_data", {"card_type": card_type, "payload": payload})
        )

    def emit_audio_cue(self, cue_type: str, step_id: str | None = None):
        self.events.append(
            SSEEvent("audio_cue", {"cue_type": cue_type, "step_id": step_id})
        )

    def drain(self) -> list[SSEEvent]:
        """Return all queued events and clear the internal buffer."""
        events = self.events.copy()
        self.events.clear()
        return events
