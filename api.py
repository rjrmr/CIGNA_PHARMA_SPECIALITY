"""FastAPI router — all HTTP endpoints for the Pharmacy Benefit Agent demo.

Endpoints:
  POST /api/chat           — SSE stream of agent events
  POST /api/analyze-image  — Simulated OCR / multi-modal image analysis
  GET  /api/members        — List all synthetic members
  GET  /api/members/{id}   — Single member detail
  GET  /api/plans          — List all benefit plans
  GET  /api/session/{id}/history — Conversation history from STM
  GET  /api/models         — List available LLM models
  POST /api/models/select  — Select active LLM model
  POST /api/quicksight-q   — Simulated Amazon Q in QuickSight query
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

router = APIRouter()


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    member_id: str
    message: str
    session_id: str


class ImageAnalysisRequest(BaseModel):
    image: str   # base64-encoded image data
    type: str    # "prescription" or "insurance_card"


# ---------------------------------------------------------------------------
# POST /api/chat — SSE stream
# ---------------------------------------------------------------------------

@router.post("/chat")
async def chat(request: ChatRequest):
    """Main chat endpoint — returns an SSE stream of typed events."""

    async def event_stream():
        from agent import process_message

        async for event in process_message(
            request.member_id, request.message, request.session_id
        ):
            yield event.to_sse()
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


# ---------------------------------------------------------------------------
# GET endpoints — data access
# ---------------------------------------------------------------------------

@router.get("/members")
async def list_members():
    """Return summary list of all synthetic members."""
    import data_loader

    return [
        {
            "member_id": m.member_id,
            "name": m.name,
            "plan_id": m.plan_id,
            "medications": m.medications,
        }
        for m in data_loader.MEMBERS
    ]


@router.get("/members/{member_id}")
async def get_member(member_id: str):
    """Return full member profile."""
    import data_loader

    member = data_loader.get_member_by_id(member_id)
    if not member:
        return {"error": "Member not found"}
    return member.__dict__


@router.get("/plans")
async def list_plans():
    """Return summary list of all benefit plans."""
    import data_loader

    return [
        {
            "plan_id": p.plan_id,
            "plan_name": p.plan_name,
            "plan_type": p.plan_type,
            "deductible": p.deductible,
            "out_of_pocket_max": p.out_of_pocket_max,
        }
        for p in data_loader.PLANS
    ]


@router.get("/session/{session_id}/history")
async def get_session_history(session_id: str):
    """Return conversation history for a session from STM."""
    from memory import memory

    return {"session_id": session_id, "messages": memory.load_stm(session_id)}


# ---------------------------------------------------------------------------
# POST /api/analyze-image — simulated multi-modal
# ---------------------------------------------------------------------------

@router.post("/analyze-image")
async def analyze_image(request: ImageAnalysisRequest):
    """Simulated image analysis — uses OCR lookup table for demo.

    In production, this would call Bedrock Claude 3.5 Sonnet multi-modal.
    """
    import data_loader

    # For demo: try to match against known OCR mappings
    for key, med_name in data_loader.OCR_MEDICATIONS.items():
        if key in request.image or request.type == "prescription":
            return {
                "extracted_medications": [med_name],
                "extracted_member_id": None,
                "extracted_plan_info": None,
                "confidence": 0.95,
                "raw_text": f"Rx: {med_name} — simulated OCR extraction",
            }

    return {
        "extracted_medications": [],
        "extracted_member_id": None,
        "extracted_plan_info": None,
        "confidence": 0,
        "raw_text": "No medication recognized",
    }


# ---------------------------------------------------------------------------
# GET /api/models — list available LLM models
# ---------------------------------------------------------------------------

@router.get("/models")
async def list_models():
    """Return available LLM models and current selection."""
    from llm import get_available_models, get_current_model
    return {"models": get_available_models(), "current": get_current_model().value}


# ---------------------------------------------------------------------------
# POST /api/models/select — select active LLM model
# ---------------------------------------------------------------------------

@router.post("/models/select")
async def select_model(request: dict):
    """Switch the active LLM model."""
    from llm import set_model, LLMProvider
    model_id = request.get("model_id", "mock:demo")
    try:
        model = LLMProvider(model_id)
        set_model(model)
        return {"success": True, "current": model.value}
    except ValueError:
        return {"success": False, "error": f"Unknown model: {model_id}"}


# ---------------------------------------------------------------------------
# POST /api/quicksight-q — simulated Amazon Q in QuickSight query
# ---------------------------------------------------------------------------

@router.post("/quicksight-q")
async def quicksight_q_query(request: dict):
    """Simulated Amazon Q in QuickSight query against pharmacy data.

    Returns pre-computed analytics based on keyword matching.
    This simulates what Q would return from a QuickSight dataset
    backed by AgentCore Gateway MCP tool endpoints.
    """
    import data_loader

    query = request.get("query", "").lower()

    # Pre-computed analytics responses
    if any(k in query for k in ("average copay", "copay across", "mean copay")):
        plans = data_loader.PLANS
        plan_data = []
        for p in plans:
            entries = data_loader.get_formulary_entries_for_plan(p.plan_id)
            if entries:
                copays = []
                for e in entries:
                    tier_key = str(e.tier)
                    copay = p.tier_copays.get(tier_key, 0)
                    if copay:
                        copays.append(copay)
                avg_copay = sum(copays) / max(len(copays), 1) if copays else 0
                plan_data.append({"label": p.plan_name, "value": round(avg_copay, 2)})
        return {
            "query": request.get("query", ""),
            "visualization": "bar_chart",
            "title": "Average Copay by Plan",
            "data": plan_data,
            "insight": f"Across {len(plans)} plans, average copays range from ${min(d['value'] for d in plan_data):.0f} to ${max(d['value'] for d in plan_data):.0f} per fill." if plan_data else "No copay data available.",
            "source": "formularies + plans datasets via AgentCore Gateway MCP",
        }

    if any(k in query for k in ("highest cost", "highest medication", "most expensive", "member cost")):
        members = data_loader.MEMBERS
        member_costs = []
        for m in members:
            total = 0
            plan = data_loader.get_plan_by_id(m.plan_id)
            if not plan:
                continue
            for med_name in m.medications:
                entry = data_loader.get_formulary_entry(med_name, m.plan_id)
                if entry:
                    tier_key = str(entry.tier)
                    copay = plan.tier_copays.get(tier_key, 0)
                    total += copay
            member_costs.append({"label": m.name, "value": round(total, 2)})
        member_costs.sort(key=lambda x: x["value"], reverse=True)
        return {
            "query": request.get("query", ""),
            "visualization": "bar_chart",
            "title": "Monthly Medication Cost by Member",
            "data": member_costs[:6],
            "insight": f"{member_costs[0]['label']} has the highest estimated monthly cost at ${member_costs[0]['value']:.0f}." if member_costs else "No cost data available.",
            "source": "members + formularies + plans datasets via AgentCore Gateway MCP",
        }

    if any(k in query for k in ("step therapy", "compliance", "step-therapy")):
        plans = data_loader.PLANS
        plan_data = []
        for p in plans:
            entries = data_loader.get_formulary_entries_for_plan(p.plan_id)
            st_count = sum(1 for e in entries if e.step_therapy_required)
            total = len(entries) or 1
            plan_data.append({"label": p.plan_name, "value": round((st_count / total) * 100, 1)})
        return {
            "query": request.get("query", ""),
            "visualization": "bar_chart",
            "title": "Step Therapy Requirement Rate by Plan (%)",
            "data": plan_data,
            "insight": "Plans with higher step therapy rates may have lower premiums but require trying alternatives first.",
            "source": "formularies dataset via AgentCore Gateway MCP",
        }

    if any(k in query for k in ("formulary", "tier", "coverage", "tier distribution")):
        tier_counts = {}
        for f in data_loader.FORMULARY:
            tier = f"Tier {f.tier}"
            tier_counts[tier] = tier_counts.get(tier, 0) + 1
        data = [{"label": k, "value": v} for k, v in sorted(tier_counts.items())]
        return {
            "query": request.get("query", ""),
            "visualization": "bar_chart",
            "title": "Formulary Tier Distribution",
            "data": data,
            "insight": f"Total of {len(data_loader.FORMULARY)} formulary entries across {len(data)} tiers.",
            "source": "formularies dataset via AgentCore Gateway MCP",
        }

    if any(k in query for k in ("pharmacy", "network", "in-network")):
        type_counts = {}
        for p in data_loader.PHARMACIES:
            ft = p.fulfillment_type or "retail"
            type_counts[ft] = type_counts.get(ft, 0) + 1
        data = [{"label": k.replace("_", " ").title(), "value": v} for k, v in type_counts.items()]
        return {
            "query": request.get("query", ""),
            "visualization": "bar_chart",
            "title": "Pharmacy Network by Type",
            "data": data,
            "insight": f"{len(data_loader.PHARMACIES)} pharmacies in the network across {len(type_counts)} fulfillment types.",
            "source": "pharmacies dataset via AgentCore Gateway MCP",
        }

    if any(k in query for k in ("interaction", "drug interaction", "safety")):
        severity_counts = {}
        for i in data_loader.INTERACTIONS:
            sev = i.severity
            severity_counts[sev] = severity_counts.get(sev, 0) + 1
        data = [{"label": k, "value": v} for k, v in severity_counts.items()]
        return {
            "query": request.get("query", ""),
            "visualization": "bar_chart",
            "title": "Drug Interactions by Severity",
            "data": data,
            "insight": f"{len(data_loader.INTERACTIONS)} known interactions tracked across the formulary.",
            "source": "interactions dataset via AgentCore Gateway MCP",
        }

    # Default: summary metrics
    return {
        "query": request.get("query", ""),
        "visualization": "metrics",
        "title": "Pharmacy Benefit Summary",
        "data": [
            {"label": "Members", "value": len(data_loader.MEMBERS)},
            {"label": "Plans", "value": len(data_loader.PLANS)},
            {"label": "Medications", "value": len(data_loader.MEDICATIONS)},
            {"label": "Pharmacies", "value": len(data_loader.PHARMACIES)},
            {"label": "Formulary Entries", "value": len(data_loader.FORMULARY)},
            {"label": "Known Interactions", "value": len(data_loader.INTERACTIONS)},
        ],
        "insight": "Query the pharmacy benefit data using natural language. Try asking about copays, costs, or step therapy rates.",
        "source": "all datasets via AgentCore Gateway MCP",
    }
