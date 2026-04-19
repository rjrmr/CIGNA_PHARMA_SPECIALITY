"""Simulated AgentCore Memory (STM + LTM) for demo.

In production, this would use:
  from bedrock_agentcore.memory.integrations.strands.config import AgentCoreMemoryConfig
  from bedrock_agentcore.memory.integrations.strands.session_manager import (
      AgentCoreMemorySessionManager,
  )

For the demo we keep everything in-memory with dict-based storage.
"""

from collections import defaultdict
from datetime import datetime


class SimulatedMemory:
    """In-memory simulation of AgentCore Memory with STM and LTM."""

    def __init__(self):
        # STM: session_id -> list of message dicts
        self.stm: dict[str, list[dict]] = defaultdict(list)
        # LTM: member_id -> preferences dict
        self.ltm_preferences: dict[str, dict] = defaultdict(dict)
        # LTM: member_id -> session summaries
        self.ltm_summaries: dict[str, list[str]] = defaultdict(list)
        # LTM: member_id -> semantic entries (medication lookups, comparisons)
        self.ltm_semantic: dict[str, list[dict]] = defaultdict(list)

    # --- STM operations ---

    def load_stm(self, session_id: str) -> list[dict]:
        """Load short-term memory (conversation history) for a session."""
        return self.stm.get(session_id, [])

    def write_stm(self, session_id: str, message: dict):
        """Append a message to the session's short-term memory."""
        self.stm[session_id].append(
            {**message, "timestamp": datetime.utcnow().isoformat()}
        )

    # --- LTM operations ---

    def load_ltm(self, member_id: str) -> dict:
        """Load all long-term memory for a member."""
        return {
            "preferences": self.ltm_preferences.get(member_id, {}),
            "summaries": self.ltm_summaries.get(member_id, []),
            "semantic": self.ltm_semantic.get(member_id, []),
        }

    def write_preference(self, member_id: str, key: str, value):
        """Store a user preference in LTM."""
        self.ltm_preferences[member_id][key] = value

    def write_summary(self, member_id: str, summary: str):
        """Persist a session summary to LTM."""
        self.ltm_summaries[member_id].append(summary)

    def write_semantic(self, member_id: str, entry: dict):
        """Store a semantic entry (medication lookup, comparison) in LTM."""
        self.ltm_semantic[member_id].append(
            {**entry, "timestamp": datetime.utcnow().isoformat()}
        )


# Module-level singleton — shared across the application
memory = SimulatedMemory()
