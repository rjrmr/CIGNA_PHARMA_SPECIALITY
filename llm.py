"""LLM abstraction layer with model selection.

Supports:
- Amazon Bedrock (Claude 3.5 Sonnet, Claude 3 Haiku, Llama 3)
- OpenAI (GPT-4o, GPT-4o-mini) — via API key
- Local/Mock mode for demo without credentials
"""
import os
import json
from enum import Enum
from typing import Optional


class LLMProvider(Enum):
    BEDROCK_CLAUDE_SONNET = "bedrock:claude-3-5-sonnet"
    BEDROCK_CLAUDE_HAIKU = "bedrock:claude-3-haiku"
    BEDROCK_LLAMA3 = "bedrock:llama-3-70b"
    OPENAI_GPT4O = "openai:gpt-4o"
    OPENAI_GPT4O_MINI = "openai:gpt-4o-mini"
    MOCK = "mock:demo"


# Current model selection (can be changed via API)
_current_model: LLMProvider = LLMProvider.MOCK


def get_current_model() -> LLMProvider:
    return _current_model


def set_model(model: LLMProvider):
    global _current_model
    _current_model = model


def get_available_models() -> list[dict]:
    return [
        {"id": "mock:demo", "name": "Demo Mode (No LLM)", "provider": "Local", "description": "Uses keyword matching — no API keys needed"},
        {"id": "bedrock:claude-3-5-sonnet", "name": "Claude Sonnet 4", "provider": "Amazon Bedrock", "description": "Latest Claude, best quality"},
        {"id": "bedrock:claude-3-haiku", "name": "Claude Haiku 4", "provider": "Amazon Bedrock", "description": "Fast and efficient"},
        {"id": "bedrock:llama-3-70b", "name": "Llama 3.1 70B", "provider": "Amazon Bedrock", "description": "Open source, good quality"},
        {"id": "openai:gpt-4o", "name": "GPT-4o", "provider": "OpenAI", "description": "OpenAI flagship model"},
        {"id": "openai:gpt-4o-mini", "name": "GPT-4o Mini", "provider": "OpenAI", "description": "Fast and affordable"},
    ]


PHARMACY_SYSTEM_PROMPT = """You are a Pharmacy Benefit Selection Agent powered by AWS Bedrock AgentCore.
You help members understand their pharmacy benefits, compare plans, check drug interactions,
find pharmacies, and get personalized plan recommendations.

FORMATTING RULES (follow strictly):
- Use **bold** for medication names, plan names, and key values
- Use bullet points (•) for lists
- Use emojis for visual markers: 🏆 for top recommendation, ⚠️ for warnings, ✅ for positive, 💰 for savings, 💊 for medications, 🏥 for pharmacies, 📋 for coverage details
- Start with a one-line summary, then details
- Keep responses under 200 words — concise and scannable
- Use line breaks between sections
- Format costs as $XX.XX
- When comparing plans, use a clear ranked format: #1, #2, #3
- End with a one-line actionable next step or suggestion

EXAMPLE FORMAT:
💊 **Atorvastatin** is covered under your plan at the lowest cost tier.

📋 **Coverage Details:**
• Tier: 1 (Preferred Generic)
• Monthly cost: **$5.00** (retail) / **$12.00** (90-day mail-order)
• No prior authorization needed
• No step therapy required

💰 **Save $3.00/month** by switching to mail-order through the Smart90 program.

✅ **Next step:** Enroll in mail-order at your preferred pharmacy for automatic refills.

You have access to these tools:
- formulary_lookup: Look up medication tier and coverage across plans
- drug_interaction_checker: Check for dangerous drug interactions
- copay_calculator: Calculate out-of-pocket costs
- prior_authorization_checker: Check if prior auth is needed
- step_therapy_checker: Check step therapy requirements
- specialty_pharmacy_router: Route specialty medications
- mail_order_comparison: Compare retail vs mail-order costs
- realtime_benefit_check: Comprehensive benefit check
- pharmacy_network_validator: Find nearby in-network pharmacies
- benefit_comparison_engine: Compare all plans for a medication

Based on the tool results provided, generate a helpful, conversational response.
Use markdown formatting. Be concise but informative. Include relevant emojis for visual appeal.
If the data shows concerning drug interactions, highlight them prominently.
Always mention cost-saving opportunities (mail-order, biosimilars, savings programs)."""


async def generate_response(tool_results: dict, user_message: str, member_context: dict) -> Optional[str]:
    """Generate a natural language response using the selected LLM.

    Falls back to template-based responses in mock mode.
    """
    model = get_current_model()

    if model == LLMProvider.MOCK:
        return None  # Signal to use template responses

    prompt = f"""User question: {user_message}

Member context: {json.dumps(member_context, default=str)}

Tool results: {json.dumps(tool_results, default=str)}

Generate a helpful response based on the tool results. Be conversational and use markdown."""

    if model.value.startswith("bedrock:"):
        return await _call_bedrock(model, prompt)
    elif model.value.startswith("openai:"):
        return await _call_openai(model, prompt)

    return None


async def _call_bedrock(model: LLMProvider, prompt: str) -> Optional[str]:
    """Call Amazon Bedrock model."""
    try:
        import boto3
        client = boto3.client("bedrock-runtime", region_name=os.environ.get("AWS_REGION", "us-west-2"))

        model_map = {
            LLMProvider.BEDROCK_CLAUDE_SONNET: "us.anthropic.claude-sonnet-4-20250514-v1:0",
            LLMProvider.BEDROCK_CLAUDE_HAIKU: "us.anthropic.claude-haiku-4-20250514-v1:0",
            LLMProvider.BEDROCK_LLAMA3: "us.meta.llama3-1-70b-instruct-v1:0",
        }
        model_id = model_map.get(model, "anthropic.claude-3-5-sonnet-20241022-v2:0")

        if "claude" in model_id:
            body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1024,
                "system": PHARMACY_SYSTEM_PROMPT,
                "messages": [{"role": "user", "content": prompt}]
            })
        else:
            body = json.dumps({
                "prompt": f"<s>[INST] {PHARMACY_SYSTEM_PROMPT}\n\n{prompt} [/INST]",
                "max_gen_len": 1024,
                "temperature": 0.7,
            })

        response = client.invoke_model(modelId=model_id, body=body)
        result = json.loads(response["body"].read())

        if "claude" in model_id:
            return result["content"][0]["text"]
        else:
            return result.get("generation", "")
    except Exception as e:
        return f"[LLM Error: {str(e)}. Falling back to template response.]"


async def _call_openai(model: LLMProvider, prompt: str) -> Optional[str]:
    """Call OpenAI model."""
    try:
        import httpx
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            return None

        model_map = {
            LLMProvider.OPENAI_GPT4O: "gpt-4o",
            LLMProvider.OPENAI_GPT4O_MINI: "gpt-4o-mini",
        }
        model_name = model_map.get(model, "gpt-4o-mini")

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": model_name,
                    "messages": [
                        {"role": "system", "content": PHARMACY_SYSTEM_PROMPT},
                        {"role": "user", "content": prompt},
                    ],
                    "max_tokens": 1024,
                },
                timeout=30,
            )
            data = response.json()
            return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"[LLM Error: {str(e)}. Falling back to template response.]"
