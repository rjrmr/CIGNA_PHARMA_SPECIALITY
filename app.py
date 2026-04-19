"""BedrockAgentCoreApp entrypoint — simulated for demo.

In production, this would use:
  from bedrock_agentcore import BedrockAgentCoreApp
  app = BedrockAgentCoreApp()
  @app.entrypoint
  def invoke(payload): ...

For the demo, we use FastAPI to simulate the same patterns.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("pharmacy_benefit_agent")

app = FastAPI(title="Pharmacy Benefit Selection — AgentCore Demo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and include API routes
from api import router  # noqa: E402

app.include_router(router, prefix="/api")

logger.info("PharmacyBenefitAgent initialized on AgentCore Runtime (simulated)")
