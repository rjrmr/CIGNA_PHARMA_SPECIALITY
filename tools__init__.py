"""Pharmacy domain tools with modular tool groups for future multi-agent decomposition.

In production, each tool group could be extracted into an independent sub-agent
behind AgentCore Gateway. The AGENT_MODE toggle switches between single-agent
(all tools in one agent) and multi-agent (tool groups routed to sub-agents).
"""


def tool(func):
    """Decorator marking a function as an agent tool.

    In production, this would be strands.tool. For the demo,
    it preserves the function signature and adds metadata.
    """
    func._is_tool = True
    func._tool_name = func.__name__
    return func


# --- Agent mode toggle ---
AGENT_MODE = "single"  # "single" or "multi"

# --- Tool group configuration ---
TOOL_GROUPS = {
    "formulary_tools": ["formulary_lookup", "realtime_benefit_check"],
    "cost_tools": ["copay_calculator", "mail_order_comparison", "benefit_comparison_engine"],
    "network_tools": ["pharmacy_network_validator"],
    "authorization_tools": ["prior_authorization_checker", "step_therapy_checker"],
    "specialty_tools": ["specialty_pharmacy_router"],
    "scoring_tools": ["adherence_scorer"],
    "specialty_workflow_tools": ["insurance_discovery", "benefit_pathway_determiner", "sop_retrieval", "historical_case_lookup", "assistance_eligibility"],
}


def get_all_tools() -> list:
    """Import and return all tool functions for single-agent mode."""
    from tools.formulary import formulary_lookup
    from tools.interactions import drug_interaction_checker
    from tools.cost import copay_calculator, mail_order_comparison
    from tools.authorization import prior_authorization_checker, step_therapy_checker
    from tools.pharmacy import pharmacy_network_validator, specialty_pharmacy_router
    from tools.benefit import realtime_benefit_check, benefit_comparison_engine
    from tools.adherence import adherence_scorer
    from tools.specialty_workflow import insurance_discovery, benefit_pathway_determiner, sop_retrieval, historical_case_lookup, assistance_eligibility

    return [
        formulary_lookup,
        drug_interaction_checker,
        copay_calculator,
        mail_order_comparison,
        prior_authorization_checker,
        step_therapy_checker,
        pharmacy_network_validator,
        specialty_pharmacy_router,
        realtime_benefit_check,
        benefit_comparison_engine,
        adherence_scorer,
        insurance_discovery,
        benefit_pathway_determiner,
        sop_retrieval,
        historical_case_lookup,
        assistance_eligibility,
    ]


def get_tool_by_name(name: str):
    """Look up a single tool function by name."""
    for t in get_all_tools():
        if getattr(t, "_tool_name", t.__name__) == name:
            return t
    return None
