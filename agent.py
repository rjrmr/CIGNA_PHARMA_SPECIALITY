"""Pharmacy Benefit Agent — Strands Agent SDK orchestration (simulated).

In production, this would use:
  from strands import Agent
  agent = Agent(system_prompt=..., tools=[...])

For the demo, we simulate the agent's orchestration logic with keyword-based
intent detection and direct tool invocation, emitting SSE events at each step.
"""

import asyncio
import logging
import time
from typing import AsyncGenerator

import data_loader
from events import EventEmitter, SSEEvent
from memory import memory
from recommendation import compute_adherence_score, compute_plan_score

# Tool imports
from tools.formulary import formulary_lookup
from tools.interactions import drug_interaction_checker
from tools.cost import copay_calculator, mail_order_comparison
from tools.authorization import prior_authorization_checker, step_therapy_checker
from tools.pharmacy import pharmacy_network_validator, specialty_pharmacy_router
from tools.benefit import realtime_benefit_check, benefit_comparison_engine
from tools.adherence import adherence_scorer
from tools.specialty_workflow import insurance_discovery, benefit_pathway_determiner, sop_retrieval, historical_case_lookup, assistance_eligibility

logger = logging.getLogger("pharmacy_benefit_agent")

# Small delay between steps for visible pipeline animation
STEP_DELAY = 0.35

# All known medication names (lowercase) for extraction from user messages
_KNOWN_MEDS = {m.drug_name.lower(): m.drug_name for m in data_loader.MEDICATIONS}


# ---------------------------------------------------------------------------
# Intent detection
# ---------------------------------------------------------------------------

def _detect_intent(message: str) -> str:
    """Simple keyword-based intent detection for the demo."""
    msg = message.lower()

    # Specialty workflow intents (higher priority)
    if any(k in msg for k in ("benefit pathway", "medical vs pharmacy", "medical benefit", "pharmacy benefit", "payer", "insurance discovery", "which benefit", "pathway")):
        return "benefit_pathway"
    if any(k in msg for k in ("sop", "procedure", "protocol", "standard operating")):
        return "sop_lookup"
    if any(k in msg for k in ("history", "historical", "past cases", "similar cases", "precedent")):
        return "historical_lookup"
    if any(k in msg for k in ("assistance", "copay card", "patient assistance", "financial help", "copay help", "afford")):
        return "assistance_check"

    if any(k in msg for k in ("compare", "comparison", "which plan", "rank plan")):
        return "benefit_comparison"
    if any(k in msg for k in ("recommend", "best plan", "suggestion", "optimal")):
        return "recommendation"
    if any(k in msg for k in ("cost", "price", "how much", "copay", "coinsurance")):
        return "cost_inquiry"
    if any(k in msg for k in ("interaction", "interact", "safe to take", "combine")):
        return "interaction_check"
    if any(k in msg for k in ("pharmacy", "where", "near me", "network", "find a pharmacy")):
        return "pharmacy_search"
    if any(k in msg for k in ("prior auth", "authorization", "approval", "pre-approval")):
        return "prior_auth"
    if any(k in msg for k in ("step therapy", "alternative", "try first", "step-therapy")):
        return "step_therapy"
    if any(k in msg for k in ("specialty", "biologic", "biosimilar", "cold chain")):
        return "specialty"
    if any(k in msg for k in ("adherence", "score", "compliance", "adherence score")):
        return "adherence"
    # Default: general medication inquiry
    return "medication_inquiry"


def _extract_medications(message: str) -> list[str]:
    """Extract medication names mentioned in the user message."""
    msg_lower = message.lower()
    found = []
    for key, canonical in _KNOWN_MEDS.items():
        if key in msg_lower:
            found.append(canonical)
    return found


# ---------------------------------------------------------------------------
# Tool invocation helper — wraps a tool call with SSE event emission
# ---------------------------------------------------------------------------

async def _invoke_tool(
    emitter: EventEmitter,
    step_id: str,
    step_name: str,
    icon: str,
    tool_fn,
    tool_kwargs: dict,
) -> dict:
    """Call a tool, emit gateway + workflow + tool_call events, return result."""
    tool_name = getattr(tool_fn, "_tool_name", tool_fn.__name__)

    # Gateway routing event
    emitter.emit_gateway_event(tool_name, "mcp")
    emitter.emit_primitive_activation("gateway", "active", f"Routing {tool_name}")

    # Workflow step → active
    emitter.emit_workflow_step(step_id, step_name, "active", "tools", tool_name, tool_kwargs, icon=icon)
    emitter.emit_audio_cue("step_active", step_id)
    emitter.emit_primitive_activation("tools", "active", tool_name)

    start = time.time()
    result = tool_fn(**tool_kwargs)
    duration_ms = int((time.time() - start) * 1000)

    # Tool call event (Under the Hood)
    emitter.emit_tool_call(tool_name, tool_kwargs, result, duration_ms)

    # Workflow step → completed
    emitter.emit_workflow_step(step_id, step_name, "completed", "tools", tool_name, tool_kwargs, result, icon, duration_ms)
    emitter.emit_audio_cue("step_complete", step_id)
    emitter.emit_primitive_activation("tools", "idle")
    emitter.emit_primitive_activation("gateway", "idle")

    return result


# ---------------------------------------------------------------------------
# Main orchestration — async generator yielding SSEEvent objects
# ---------------------------------------------------------------------------

async def process_message(
    member_id: str, message: str, session_id: str
) -> AsyncGenerator[SSEEvent, None]:
    """Process a user message and yield SSE events for the frontend.

    This simulates the Strands Agent SDK orchestration loop:
    1. Load memory context (STM + LTM)
    2. Detect intent
    3. Extract medications
    4. Invoke tools based on intent
    5. Generate response text + card data
    6. Persist memory updates
    """
    emitter = EventEmitter()

    # ------------------------------------------------------------------
    # Step 0: Runtime activation
    # ------------------------------------------------------------------
    emitter.emit_primitive_activation("runtime", "active", "Processing request")
    emitter.emit_primitive_activation("app", "active", "BedrockAgentCoreApp entrypoint")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # ------------------------------------------------------------------
    # Step 1: Memory — load STM + LTM
    # ------------------------------------------------------------------
    emitter.emit_primitive_activation("memory", "active", "Loading session context")
    emitter.emit_workflow_step("member_id", "Member Identification", "active", "memory", icon="user")
    emitter.emit_audio_cue("step_active", "member_id")

    stm_history = memory.load_stm(session_id)
    ltm_context = memory.load_ltm(member_id)
    emitter.emit_memory_operation("read", "stm", data_summary=f"{len(stm_history)} messages loaded")
    emitter.emit_memory_operation("read", "ltm", "user_preference", data_summary=f"Preferences: {ltm_context['preferences'] or 'none'}")
    emitter.emit_memory_operation("read", "ltm", "summary", data_summary=f"{len(ltm_context['summaries'])} past summaries")
    emitter.emit_memory_operation("read", "ltm", "semantic", data_summary=f"{len(ltm_context['semantic'])} semantic entries")

    # Write user message to STM
    memory.write_stm(session_id, {"role": "user", "content": message})

    member = data_loader.get_member_by_id(member_id)
    if not member:
        emitter.emit_workflow_step("member_id", "Member Identification", "error", "memory", icon="user")
        emitter.emit_agent_response(f"I couldn't find a member with ID {member_id}. Please check and try again.")
        for ev in emitter.drain():
            yield ev
        return

    emitter.emit_workflow_step("member_id", "Member Identification", "completed", "memory", icon="user", output_data={"member_id": member_id, "name": member.name, "plan_id": member.plan_id})
    emitter.emit_audio_cue("step_complete", "member_id")
    emitter.emit_primitive_activation("memory", "idle")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # ------------------------------------------------------------------
    # Step 2: Strands SDK — intent detection + medication extraction
    # ------------------------------------------------------------------
    emitter.emit_primitive_activation("strands_sdk", "active", "Analyzing intent")
    intent = _detect_intent(message)
    mentioned_meds = _extract_medications(message)

    # If no medications mentioned, use the member's current medications
    meds_to_use = mentioned_meds if mentioned_meds else member.medications

    emitter.emit_workflow_step("medication_search", "Medication Search", "active", "strands_sdk", icon="pill")
    emitter.emit_audio_cue("step_active", "medication_search")
    await asyncio.sleep(0.2)
    emitter.emit_workflow_step("medication_search", "Medication Search", "completed", "strands_sdk", icon="pill", output_data={"intent": intent, "medications": meds_to_use})
    emitter.emit_audio_cue("step_complete", "medication_search")
    emitter.emit_data_flow("member_id", "medication_search", "member context", {"member_id": member_id, "medications": meds_to_use})
    emitter.emit_primitive_activation("strands_sdk", "idle")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # ------------------------------------------------------------------
    # Route to intent-specific handler
    # ------------------------------------------------------------------
    handler = _INTENT_HANDLERS.get(intent, _handle_medication_inquiry)
    async for ev in handler(emitter, member, meds_to_use, session_id, message):
        yield ev


# ---------------------------------------------------------------------------
# Intent handlers
# ---------------------------------------------------------------------------

async def _handle_medication_inquiry(emitter, member, meds, session_id, message=""):
    """Default: formulary_lookup + realtime_benefit_check for each medication."""
    plan_id = member.plan_id
    all_formulary = []
    all_benefit = []

    for med in meds:
        result = await _invoke_tool(emitter, "formulary_check", "Formulary Check", "clipboard", formulary_lookup, {"medication_name": med})
        all_formulary.append(result)
        emitter.emit_data_flow("medication_search", "formulary_check", f"{med} tier data")
        for ev in emitter.drain():
            yield ev
        await asyncio.sleep(STEP_DELAY)

        result = await _invoke_tool(emitter, "cost_calc", "Cost Calculation", "dollar", realtime_benefit_check, {"medication_name": med, "member_id": member.member_id})
        all_benefit.append(result)
        emitter.emit_data_flow("formulary_check", "cost_calc", f"{med} benefit data")
        for ev in emitter.drain():
            yield ev
        await asyncio.sleep(STEP_DELAY)

    # Interaction check
    if len(meds) > 1:
        interaction_result = await _invoke_tool(emitter, "interaction_check", "Drug Interaction Check", "alert", drug_interaction_checker, {"medication_names": meds})
        emitter.emit_data_flow("formulary_check", "interaction_check", "medication list")
        for ev in emitter.drain():
            yield ev
        await asyncio.sleep(STEP_DELAY)

    # Try LLM response first
    from llm import generate_response
    llm_response = await generate_response(
        tool_results={"formulary": all_formulary, "benefit": all_benefit},
        user_message=message,
        member_context={"member_id": member.member_id, "name": member.name, "plan_id": member.plan_id}
    )

    if llm_response:
        response_text = llm_response
    else:
        # Existing template response
        lines = [f"Here's what I found for your medication{'s' if len(meds) > 1 else ''}:\n"]
        for i, med in enumerate(meds):
            b = all_benefit[i] if i < len(all_benefit) else {}
            tier = b.get("tier", "N/A")
            oop = b.get("out_of_pocket_cost", "N/A")
            status = b.get("formulary_status", "unknown")
            lines.append(f"**{med}** — Tier {tier}, ${oop}/month, {status}")
            alts = b.get("lower_cost_alternatives", [])
            if alts:
                alt_names = ", ".join(a["drug_name"] for a in alts[:3])
                lines.append(f"  Lower-cost alternatives: {alt_names}")
        response_text = "\n".join(lines)

    # Emit cards
    for i, med in enumerate(meds):
        b = all_benefit[i] if i < len(all_benefit) else {}
        emitter.emit_card_data("medication_info", b)

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")

    # Persist to memory
    _persist_memory(emitter, member, session_id, response_text, meds)
    for ev in emitter.drain():
        yield ev


async def _handle_benefit_comparison(emitter, member, meds, session_id, message=""):
    """Compare all plans for the member's medications."""
    med = meds[0] if meds else member.medications[0]

    result = await _invoke_tool(emitter, "formulary_check", "Formulary Check", "clipboard", formulary_lookup, {"medication_name": med})
    emitter.emit_data_flow("medication_search", "formulary_check", f"{med} formulary data")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    comparison = await _invoke_tool(emitter, "cost_calc", "Cost Calculation", "dollar", benefit_comparison_engine, {"medication_name": med, "member_id": member.member_id})
    emitter.emit_data_flow("formulary_check", "cost_calc", "plan comparison data")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Mail order comparison for top plan
    plans = comparison.get("plans", [])
    if plans:
        top_plan = plans[0]
        mo_result = await _invoke_tool(emitter, "mail_order", "Mail-Order Comparison", "truck", mail_order_comparison, {"medication_name": med, "plan_id": top_plan["plan_id"]})
        emitter.emit_data_flow("cost_calc", "mail_order", "mail-order savings")
        for ev in emitter.drain():
            yield ev
        await asyncio.sleep(STEP_DELAY)

    # Emit card
    emitter.emit_card_data("benefit_comparison", comparison)

    lines = [f"Here's a comparison of all plans for **{med}**:\n"]
    for p in plans[:4]:
        lines.append(f"#{p['rank']} **{p['plan_name']}** — ${p['total_retail_30day']}/mo, Score: {p['composite_score']}")
    if plans:
        lines.append(f"\nThe **{plans[0]['plan_name']}** ranks highest with a composite score of {plans[0]['composite_score']}.")

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, [med])
    for ev in emitter.drain():
        yield ev


async def _handle_recommendation(emitter, member, meds, session_id, message=""):
    """Full recommendation pipeline: all tools → composite scoring → ranked output."""
    plan_id = member.plan_id
    med = meds[0] if meds else member.medications[0]

    # Formulary check
    await _invoke_tool(emitter, "formulary_check", "Formulary Check", "clipboard", formulary_lookup, {"medication_name": med})
    emitter.emit_data_flow("medication_search", "formulary_check", f"{med} formulary")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Step therapy
    st_result = await _invoke_tool(emitter, "step_therapy", "Step Therapy Check", "stairs", step_therapy_checker, {"medication_name": med, "member_id": member.member_id, "plan_id": plan_id})
    emitter.emit_data_flow("formulary_check", "step_therapy", "step therapy status")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Prior auth
    pa_result = await _invoke_tool(emitter, "prior_auth", "Prior Auth Check", "shield", prior_authorization_checker, {"medication_name": med, "plan_id": plan_id})
    emitter.emit_data_flow("formulary_check", "prior_auth", "authorization status")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Interaction check
    interaction_result = await _invoke_tool(emitter, "interaction_check", "Drug Interaction Check", "alert", drug_interaction_checker, {"medication_names": member.medications})
    emitter.emit_data_flow("medication_search", "interaction_check", "medication list")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Cost calculation via benefit comparison
    comparison = await _invoke_tool(emitter, "cost_calc", "Cost Calculation", "dollar", benefit_comparison_engine, {"medication_name": med, "member_id": member.member_id})
    emitter.emit_data_flow("formulary_check", "cost_calc", "cost data")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Pharmacy network
    pharmacy_result = await _invoke_tool(emitter, "pharmacy_network", "Pharmacy Network Search", "map-pin", pharmacy_network_validator, {"member_id": member.member_id, "plan_id": plan_id})
    emitter.emit_data_flow("member_id", "pharmacy_network", "member location")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Mail order
    mo_result = await _invoke_tool(emitter, "mail_order", "Mail-Order Comparison", "truck", mail_order_comparison, {"medication_name": med, "plan_id": plan_id})
    emitter.emit_data_flow("cost_calc", "mail_order", "retail vs mail-order")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # AI Recommendation step
    emitter.emit_primitive_activation("strands_sdk", "active", "Computing recommendation")
    emitter.emit_workflow_step("recommendation", "AI Recommendation", "active", "strands_sdk", icon="brain")
    emitter.emit_audio_cue("step_active", "recommendation")

    # Compute full plan scores using the recommendation engine
    medication_objs = [data_loader.get_medication_by_name(m) for m in member.medications]
    medication_objs = [m for m in medication_objs if m is not None]

    plan_scores = []
    for plan in data_loader.PLANS:
        ps = compute_plan_score(member, plan, medication_objs)
        adherence = compute_adherence_score(member, plan)
        ps.adherence_score = adherence
        plan_scores.append(ps)

    plan_scores.sort(key=lambda s: s.composite_score, reverse=True)
    for i, ps in enumerate(plan_scores):
        ps.rank = i + 1

    top = plan_scores[0] if plan_scores else None

    emitter.emit_workflow_step("recommendation", "AI Recommendation", "completed", "strands_sdk", icon="brain", output_data={"top_plan": top.plan_name if top else "N/A", "score": top.composite_score if top else 0})
    emitter.emit_audio_cue("step_complete", "recommendation")
    emitter.emit_data_flow("cost_calc", "recommendation", "aggregated plan data")
    emitter.emit_data_flow("pharmacy_network", "recommendation", "network accessibility")
    emitter.emit_data_flow("mail_order", "recommendation", "mail-order savings")
    emitter.emit_primitive_activation("strands_sdk", "idle")

    # Emit recommendation card
    rec_payload = {
        "plans": [
            {
                "plan_id": ps.plan_id,
                "plan_name": ps.plan_name,
                "composite_score": ps.composite_score,
                "total_annual_cost": ps.total_annual_cost,
                "coverage_score": ps.coverage_score,
                "network_score": ps.network_score,
                "mail_order_savings": ps.mail_order_savings,
                "rationale": ps.rationale,
                "rank": ps.rank,
                "adherence": {
                    "score": ps.adherence_score.score,
                    "color": ps.adherence_score.color,
                    "factors": ps.adherence_score.factors,
                    "suggestions": ps.adherence_score.improvement_suggestions,
                } if ps.adherence_score else None,
            }
            for ps in plan_scores
        ],
        "medication": med,
        "member_id": member.member_id,
    }
    emitter.emit_card_data("recommendation", rec_payload)

    # Adherence gauge for top plan
    if top and top.adherence_score:
        emitter.emit_card_data("adherence_gauge", {
            "score": top.adherence_score.score,
            "color": top.adherence_score.color,
            "factors": top.adherence_score.factors,
            "suggestions": top.adherence_score.improvement_suggestions,
            "plan_name": top.plan_name,
        })

    # Try LLM response first
    from llm import generate_response as llm_generate
    llm_response = await llm_generate(
        tool_results={
            "comparison": rec_payload,
            "interactions": interaction_result,
            "step_therapy": st_result,
            "prior_auth": pa_result,
        },
        user_message=message,
        member_context={"member_id": member.member_id, "name": member.name, "plan_id": member.plan_id}
    )

    if llm_response:
        response_text = llm_response
    else:
        # Build response text
        lines = [f"Based on a comprehensive analysis of your medications, here's my recommendation:\n"]
        if top:
            lines.append(f"🏆 **{top.plan_name}** is your best option (Score: {top.composite_score}/100)")
            lines.append(f"  • Annual cost: ${top.total_annual_cost:.0f}")
            lines.append(f"  • Mail-order savings: ${top.mail_order_savings:.0f}/year")
            lines.append(f"  • Adherence prediction: {top.adherence_score.score}/100 ({top.adherence_score.color})" if top.adherence_score else "")
            lines.append(f"  • {top.rationale}")

        interactions = interaction_result.get("interactions", [])
        if interactions:
            lines.append(f"\n⚠️ **Drug Interactions Found:** {len(interactions)}")
            for ix in interactions:
                lines.append(f"  • {ix['drug_a']} + {ix['drug_b']}: {ix['severity']} — {ix['description']}")

        response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, meds)
    for ev in emitter.drain():
        yield ev


async def _handle_cost_inquiry(emitter, member, meds, session_id, message=""):
    """Cost inquiry: copay_calculator + mail_order_comparison."""
    plan_id = member.plan_id
    all_costs = []

    for med in meds:
        cost = await _invoke_tool(emitter, "cost_calc", "Cost Calculation", "dollar", copay_calculator, {"medication_name": med, "plan_id": plan_id})
        all_costs.append(cost)
        emitter.emit_data_flow("medication_search", "cost_calc", f"{med} cost data")
        for ev in emitter.drain():
            yield ev
        await asyncio.sleep(STEP_DELAY)

        mo = await _invoke_tool(emitter, "mail_order", "Mail-Order Comparison", "truck", mail_order_comparison, {"medication_name": med, "plan_id": plan_id})
        emitter.emit_data_flow("cost_calc", "mail_order", f"{med} mail-order savings")
        for ev in emitter.drain():
            yield ev
        await asyncio.sleep(STEP_DELAY)

    for c in all_costs:
        emitter.emit_card_data("cost_breakdown", c)

    lines = [f"Here are the cost details for your medication{'s' if len(meds) > 1 else ''} under your current plan:\n"]
    for c in all_costs:
        if "error" in c:
            lines.append(f"**{c['medication_name']}** — {c['error']}")
        else:
            lines.append(f"**{c['medication_name']}** — ${c['total_retail_30day']}/mo retail, ${c['total_mail_90day']}/90-day mail-order")
            lines.append(f"  Savings with mail-order: ${c['savings_vs_retail']}")

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, meds)
    for ev in emitter.drain():
        yield ev


async def _handle_interaction_check(emitter, member, meds, session_id, message=""):
    """Drug interaction check."""
    check_meds = meds if len(meds) > 1 else member.medications
    result = await _invoke_tool(emitter, "interaction_check", "Drug Interaction Check", "alert", drug_interaction_checker, {"medication_names": check_meds})
    emitter.emit_data_flow("medication_search", "interaction_check", "medication list")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    interactions = result.get("interactions", [])
    if interactions:
        lines = [f"⚠️ I found **{len(interactions)} interaction(s)** among your medications:\n"]
        for ix in interactions:
            lines.append(f"• **{ix['drug_a']}** + **{ix['drug_b']}** — Severity: {ix['severity']}")
            lines.append(f"  {ix['description']}")
            lines.append(f"  Recommendation: {ix['recommendation']}")
    else:
        lines = ["✅ No drug interactions found among your current medications. You're all clear!"]

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, check_meds)
    for ev in emitter.drain():
        yield ev


async def _handle_pharmacy_search(emitter, member, meds, session_id, message=""):
    """Pharmacy network search."""
    result = await _invoke_tool(emitter, "pharmacy_network", "Pharmacy Network Search", "map-pin", pharmacy_network_validator, {"member_id": member.member_id, "plan_id": member.plan_id})
    emitter.emit_data_flow("member_id", "pharmacy_network", "member location")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    pharmacies = result.get("pharmacies", [])
    emitter.emit_card_data("pharmacy_map", result)

    lines = [f"Here are the nearest in-network pharmacies for your plan:\n"]
    for ph in pharmacies[:5]:
        preferred = " ⭐ Preferred" if ph.get("preferred") else ""
        lines.append(f"• **{ph['name']}** — {ph['distance_miles']} mi{preferred}")
        lines.append(f"  {ph['address']}")

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, meds)
    for ev in emitter.drain():
        yield ev


async def _handle_prior_auth(emitter, member, meds, session_id, message=""):
    """Prior authorization check."""
    plan_id = member.plan_id
    all_results = []

    for med in meds:
        result = await _invoke_tool(emitter, "prior_auth", "Prior Auth Check", "shield", prior_authorization_checker, {"medication_name": med, "plan_id": plan_id})
        all_results.append(result)
        emitter.emit_data_flow("medication_search", "prior_auth", f"{med} auth status")
        for ev in emitter.drain():
            yield ev
        await asyncio.sleep(STEP_DELAY)

    lines = ["Here's the prior authorization status for your medications:\n"]
    for r in all_results:
        med_name = r.get("medication_name", "Unknown")
        if r.get("prior_auth_required"):
            lines.append(f"🔒 **{med_name}** — Prior authorization **required**")
            lines.append(f"  Timeline: ~{r.get('timeline_days', 'N/A')} business days")
            docs = r.get("documentation_required", [])
            if docs:
                lines.append(f"  Documentation needed: {', '.join(docs)}")
        else:
            lines.append(f"✅ **{med_name}** — No prior authorization needed")

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, meds)
    for ev in emitter.drain():
        yield ev


async def _handle_step_therapy(emitter, member, meds, session_id, message=""):
    """Step therapy check."""
    plan_id = member.plan_id
    all_results = []

    for med in meds:
        result = await _invoke_tool(emitter, "step_therapy", "Step Therapy Check", "stairs", step_therapy_checker, {"medication_name": med, "member_id": member.member_id, "plan_id": plan_id})
        all_results.append(result)
        emitter.emit_data_flow("medication_search", "step_therapy", f"{med} step therapy")
        for ev in emitter.drain():
            yield ev
        await asyncio.sleep(STEP_DELAY)

    for r in all_results:
        emitter.emit_card_data("step_therapy", r)

    lines = ["Here's the step therapy status for your medications:\n"]
    for r in all_results:
        med_name = r.get("medication_name", "Unknown")
        if not r.get("step_therapy_required"):
            lines.append(f"✅ **{med_name}** — No step therapy required")
        elif r.get("satisfied"):
            lines.append(f"✅ **{med_name}** — Step therapy satisfied")
            lines.append(f"  {r.get('next_action', '')}")
        else:
            lines.append(f"⚠️ **{med_name}** — Step therapy not yet satisfied")
            lines.append(f"  {r.get('next_action', '')}")
            alts = r.get("alternatives", [])
            if alts:
                lines.append(f"  Alternatives to try first: {', '.join(alts)}")

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, meds)
    for ev in emitter.drain():
        yield ev


async def _handle_specialty(emitter, member, meds, session_id, message=""):
    """Specialty medication routing."""
    med = meds[0] if meds else member.medications[0]

    result = await _invoke_tool(emitter, "formulary_check", "Formulary Check", "clipboard", specialty_pharmacy_router, {"medication_name": med})
    emitter.emit_data_flow("medication_search", "formulary_check", f"{med} specialty routing")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Mail order comparison
    mo = await _invoke_tool(emitter, "mail_order", "Mail-Order Comparison", "truck", mail_order_comparison, {"medication_name": med, "plan_id": member.plan_id})
    emitter.emit_data_flow("formulary_check", "mail_order", "cost comparison")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    emitter.emit_card_data("specialty_routing", result)

    lines = [f"Here's the specialty routing information for **{med}**:\n"]
    if result.get("is_specialty"):
        sp = result.get("specialty_pharmacy")
        if sp:
            lines.append(f"🏥 **Specialty Pharmacy:** {sp['name']}")
            lines.append(f"  📍 {sp['address']}")
            lines.append(f"  📞 {sp['phone']}")
        shipping = result.get("shipping_options", [])
        if shipping:
            lines.append(f"  📦 Shipping: {', '.join(shipping)}")
        biosimilars = result.get("biosimilar_alternatives", [])
        if biosimilars:
            lines.append(f"\n💡 **Biosimilar alternatives available:**")
            for bs in biosimilars:
                lines.append(f"  • {bs['drug_name']} — est. {bs['estimated_savings_pct']}% savings")
    else:
        lines.append(f"{med} is not classified as a specialty medication.")

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, [med])
    for ev in emitter.drain():
        yield ev


async def _handle_adherence(emitter, member, meds, session_id, message=""):
    """Adherence scoring."""
    result = await _invoke_tool(emitter, "recommendation", "AI Recommendation", "brain", adherence_scorer, {"member_id": member.member_id, "plan_id": member.plan_id})
    emitter.emit_data_flow("member_id", "recommendation", "member profile")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    emitter.emit_card_data("adherence_gauge", result)

    score = result.get("score", 0)
    color = result.get("color", "yellow")
    emoji = "🟢" if color == "green" else ("🟡" if color == "yellow" else "🔴")

    lines = [f"Your predicted adherence score under your current plan:\n"]
    lines.append(f"{emoji} **{score}/100** ({color.capitalize()})")
    factors = result.get("factors", {})
    if factors:
        lines.append("\nFactor breakdown:")
        for k, v in factors.items():
            label = k.replace("_", " ").title()
            lines.append(f"  • {label}: {v}/100")
    suggestions = result.get("improvement_suggestions", [])
    if suggestions:
        lines.append("\n💡 Suggestions to improve:")
        for s in suggestions:
            lines.append(f"  • {s}")

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, meds)
    for ev in emitter.drain():
        yield ev


async def _handle_benefit_pathway(emitter, member, meds, session_id, message=""):
    """Full benefit pathway determination: insurance + pathway + SOP + history + assistance."""
    med = meds[0] if meds else member.medications[0]

    # Step 1: Insurance Discovery
    ins_result = await _invoke_tool(emitter, "insurance_discovery", "Insurance Discovery", "shield", insurance_discovery, {"member_id": member.member_id})
    emitter.emit_data_flow("member_id", "insurance_discovery", "member insurance data")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Step 2: Benefit Pathway Determination
    pathway_result = await _invoke_tool(emitter, "benefit_pathway", "Benefit Pathway", "clipboard", benefit_pathway_determiner, {"medication_name": med, "member_id": member.member_id})
    emitter.emit_data_flow("insurance_discovery", "benefit_pathway", "payer hierarchy")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Step 3: SOP Retrieval
    sop_result = await _invoke_tool(emitter, "sop_retrieval", "SOP Retrieval", "book", sop_retrieval, {"medication_name": med})
    emitter.emit_data_flow("benefit_pathway", "sop_retrieval", "applicable SOPs")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Step 4: Historical Case Lookup
    history_result = await _invoke_tool(emitter, "historical_cases", "Historical Cases", "archive", historical_case_lookup, {"medication_name": med})
    emitter.emit_data_flow("benefit_pathway", "historical_cases", "similar cases")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Step 5: Assistance Eligibility
    assist_result = await _invoke_tool(emitter, "assistance_check", "Assistance Programs", "heart", assistance_eligibility, {"medication_name": med, "insurance_type": "commercial"})
    emitter.emit_data_flow("insurance_discovery", "assistance_check", "insurance type")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    # Emit benefit_pathway card
    card_payload = {
        "medication": med,
        "member_id": member.member_id,
        "insurance": ins_result,
        "pathway": pathway_result,
        "sops": sop_result,
        "historical": history_result,
        "assistance": assist_result,
    }
    emitter.emit_card_data("benefit_pathway", card_payload)

    # Try LLM response first
    from llm import generate_response
    llm_response = await generate_response(
        tool_results={
            "insurance": ins_result,
            "pathway": pathway_result,
            "sops": sop_result,
            "historical": history_result,
            "assistance": assist_result,
        },
        user_message=message,
        member_context={"member_id": member.member_id, "name": member.name, "plan_id": member.plan_id}
    )

    if llm_response:
        response_text = llm_response
    else:
        # Build template response
        recommended = pathway_result.get("recommended_pathway", "pharmacy")
        confidence = pathway_result.get("confidence", "unknown")
        reasoning = pathway_result.get("reasoning", "")

        lines = [f"🏥 **Benefit Pathway Determination for {med}**\n"]
        lines.append(f"📋 **Recommended Pathway: {recommended.title()} Benefit**")
        lines.append(f"• Confidence: **{confidence.title()}**")
        lines.append(f"• Reasoning: {reasoning}\n")

        # Insurance info
        payers = ins_result.get("payers", [])
        if payers:
            lines.append("🔍 **Insurance Discovery:**")
            for p in payers:
                lines.append(f"• {p['rank'].title()}: {p['payer_name']} ({p['benefit_type'].title()} benefit)")

        # SOP info
        sops = sop_result.get("sops", [])
        if sops:
            top_sop = sops[0]
            lines.append(f"\n📋 **Relevant SOP:** {top_sop['title']} ({top_sop['sop_id']})")
            lines.append(f"• Steps: {' → '.join(s.split('. ', 1)[-1] for s in top_sop['steps'][:4])}")

        # Historical info
        if history_result.get("found"):
            lines.append(f"\n📊 **Historical Precedent:** {history_result['case_count']} similar {med} cases")
            lines.append(f"• Approval rate: **{history_result['approval_rate_pct']}%**")
            lines.append(f"• Avg time to approval: **{history_result['avg_days_to_approval']} days**")
            lines.append(f"• Most common pathway: {history_result['most_common_pathway'].title()} benefit")

        # Assistance info
        programs = assist_result.get("programs", [])
        if programs:
            top_prog = programs[0]
            lines.append(f"\n💰 **Assistance Available:** {top_prog['program_name']}")
            lines.append(f"• Reduces copay to {top_prog['copay_reduction']}")
            if top_prog['max_annual_benefit'] > 0:
                lines.append(f"• Max annual benefit: ${top_prog['max_annual_benefit']:,}")

        response_text = "\n".join(lines)

    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, [med])
    for ev in emitter.drain():
        yield ev


async def _handle_sop_lookup(emitter, member, meds, session_id, message=""):
    """SOP retrieval for a medication or category."""
    med = meds[0] if meds else member.medications[0]

    # Detect category from message
    msg_lower = message.lower()
    category = ""
    if "prior auth" in msg_lower or "authorization" in msg_lower:
        category = "prior_auth"
    elif "biosimilar" in msg_lower or "switching" in msg_lower:
        category = "biosimilar"
    elif "assistance" in msg_lower or "enrollment" in msg_lower:
        category = "assistance"
    elif "benefit" in msg_lower or "determination" in msg_lower:
        category = "benefit_selection"

    result = await _invoke_tool(emitter, "sop_retrieval", "SOP Retrieval", "book", sop_retrieval, {"medication_name": med, "category": category})
    emitter.emit_data_flow("medication_search", "sop_retrieval", f"{med} SOPs")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    sops = result.get("sops", [])
    if sops:
        lines = []
        for s in sops:
            lines.append(f"📋 **{s['sop_id']}: {s['title']}**")
            lines.append(f"Last updated: {s['last_updated']}\n")
            lines.append("**Steps:**")
            for step in s["steps"]:
                lines.append(f"  {step}")
            lines.append("")
    else:
        lines = [f"No SOPs found for {med}."]

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, [med])
    for ev in emitter.drain():
        yield ev


async def _handle_historical_lookup(emitter, member, meds, session_id, message=""):
    """Historical case lookup for a medication."""
    med = meds[0] if meds else member.medications[0]

    result = await _invoke_tool(emitter, "historical_cases", "Historical Cases", "archive", historical_case_lookup, {"medication_name": med})
    emitter.emit_data_flow("medication_search", "historical_cases", f"{med} history")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    if result.get("found"):
        lines = [f"📊 **Historical Cases for {med}** ({result['case_count']} cases)\n"]
        lines.append(f"• Approval rate: **{result['approval_rate_pct']}%**")
        lines.append(f"• Avg days to approval: **{result['avg_days_to_approval']}**")
        lines.append(f"• Most common pathway: **{result['most_common_pathway'].title()}** benefit\n")
        for c in result["cases"]:
            emoji = "✅" if "approved" in c["outcome"] else "❌"
            lines.append(f"{emoji} **{c['case_id']}** — {c['diagnosis']}")
            lines.append(f"  Pathway: {c['pathway']} | Outcome: {c['outcome']} | {c['days_to_approval']} days")
            lines.append(f"  {c['notes']}")
    else:
        lines = [f"No historical cases found for {med}."]

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, [med])
    for ev in emitter.drain():
        yield ev


async def _handle_assistance_check(emitter, member, meds, session_id, message=""):
    """Assistance program eligibility check."""
    med = meds[0] if meds else member.medications[0]

    # Determine insurance type from message
    msg_lower = message.lower()
    if "uninsured" in msg_lower:
        insurance_type = "uninsured"
    elif "underinsured" in msg_lower:
        insurance_type = "underinsured"
    else:
        insurance_type = "commercial"

    result = await _invoke_tool(emitter, "assistance_check", "Assistance Programs", "heart", assistance_eligibility, {"medication_name": med, "insurance_type": insurance_type})
    emitter.emit_data_flow("medication_search", "assistance_check", f"{med} assistance")
    for ev in emitter.drain():
        yield ev
    await asyncio.sleep(STEP_DELAY)

    programs = result.get("programs", [])
    if programs:
        lines = [f"💰 **Assistance Programs for {med}:**\n"]
        for i, p in enumerate(programs, 1):
            ptype = "Manufacturer Copay Card" if p["type"] == "manufacturer_copay_card" else "Patient Assistance"
            lines.append(f"**{i}. {p['program_name']}** ({ptype})")
            lines.append(f"• Copay reduction: {p['copay_reduction']}")
            if p["max_annual_benefit"] > 0:
                lines.append(f"• Max annual benefit: **${p['max_annual_benefit']:,}**")
            lines.append(f"• Eligibility: {p['eligibility']}")
            lines.append(f"• Enrollment: {p['enrollment_url']}")
            lines.append("")
    else:
        all_count = result.get("all_programs_count", 0)
        if all_count > 0:
            lines = [f"No {insurance_type} assistance programs found for {med}, but {all_count} program(s) exist for other insurance types."]
        else:
            lines = [f"No assistance programs found for {med}."]

    response_text = "\n".join(lines)
    emitter.emit_agent_response(response_text)
    emitter.emit_audio_cue("recommendation_ready")
    _persist_memory(emitter, member, session_id, response_text, [med])
    for ev in emitter.drain():
        yield ev


# ---------------------------------------------------------------------------
# Memory persistence helper
# ---------------------------------------------------------------------------

def _persist_memory(emitter: EventEmitter, member, session_id: str, response_text: str, meds: list[str]):
    """Write agent response to STM and semantic context to LTM."""
    memory.write_stm(session_id, {"role": "assistant", "content": response_text})
    emitter.emit_memory_operation("write", "stm", data_summary="Saved assistant response")

    # Semantic LTM entry
    memory.write_semantic(member.member_id, {
        "type": "medication_lookup",
        "medications": meds,
        "session_id": session_id,
    })
    emitter.emit_memory_operation("write", "ltm", "semantic", data_summary=f"Stored lookup for {', '.join(meds)}")

    # Session summary to LTM
    summary = f"Discussed {', '.join(meds)} — provided benefit information"
    memory.write_summary(member.member_id, summary)
    emitter.emit_memory_operation("write", "ltm", "summary", data_summary=summary)

    emitter.emit_primitive_activation("runtime", "idle")


# ---------------------------------------------------------------------------
# Intent → handler mapping
# ---------------------------------------------------------------------------

_INTENT_HANDLERS = {
    "medication_inquiry": _handle_medication_inquiry,
    "benefit_comparison": _handle_benefit_comparison,
    "recommendation": _handle_recommendation,
    "cost_inquiry": _handle_cost_inquiry,
    "interaction_check": _handle_interaction_check,
    "pharmacy_search": _handle_pharmacy_search,
    "prior_auth": _handle_prior_auth,
    "step_therapy": _handle_step_therapy,
    "specialty": _handle_specialty,
    "adherence": _handle_adherence,
    "benefit_pathway": _handle_benefit_pathway,
    "sop_lookup": _handle_sop_lookup,
    "historical_lookup": _handle_historical_lookup,
    "assistance_check": _handle_assistance_check,
}
