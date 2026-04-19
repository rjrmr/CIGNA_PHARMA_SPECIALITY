# Demo Script — Intelligent Benefit Selection in Specialty Pharmacy

## Setup

```bash
# Terminal 1 — Backend
cd backend
python -m uvicorn app:app --reload --port 8080

# Terminal 2 — Frontend
cd frontend
npm run dev
```

Open: `http://localhost:3001/`
Switch model dropdown to: **Claude Sonnet 4**

---

## Workshop Structure (65 mins total)

| Step | Duration | Focus |
|------|----------|-------|
| Step 1 | 5 mins | Introduce workflow and problem |
| Step 2 | 10 mins | Define input schema |
| Step 3 | 10 mins | Define output schema with explainability |
| Step 4 | 15 mins | Define tools (mock implementations) |
| Step 5 | 15 mins | Build agent logic using Kiro |
| Step 6 | 10 mins | Run test cases |

---

## Step 1: Introduce Workflow and Problem (5 mins)

**Talking point:** "In specialty pharmacy workflows, determining the correct benefit pathway — medical vs. pharmacy — is a manual, knowledge-driven process. PAC teams rely on SOPs, prior experience, and multiple disconnected tools. There's no unified decisioning layer. Users manually stitch together insights from insurance discovery, formulary databases, SOP documents, and case history. This leads to inconsistent outcomes, rework, and delays that directly impact speed to therapy."

**Show:** The dashboard in idle state — point out the 3-panel layout:
- Left: AgentCore Primitives (the infrastructure)
- Center: Workflow Pipeline (the process) + Chat (the interface)
- Right: Under the Hood (the transparency)

**Key message:** "We're going to build an intelligent assistant that standardizes this — combining insurance discovery, SOP guidance, historical patterns, and assistance eligibility into one unified recommendation. Humans stay in the loop. The agent explains its reasoning."

---

## Step 2: Define Input Schema (10 mins)

**Talking point:** "The agent takes in three types of context: patient, prescription, and insurance. Let's see what that looks like."

**Action:** Select member "David Thompson (MEM-004)" — he's on Humira (specialty biologic)

**Show the input by typing:** `What's the correct benefit pathway for Humira?`

**Point out the input schema visible in the Under the Hood panel:**
```json
{
  "member_id": "MEM-004",
  "message": "What's the correct benefit pathway for Humira?",
  "session_id": "sess-abc123"
}
```

**Explain:** "The agent receives: member context (who), medication context (what), and session context (continuity). From the member ID, it pulls insurance records, medication history, plan enrollment, and preferences from AgentCore Memory."

**Point out pipeline:** Member Identification step lights up → loads STM + LTM from AgentCore Memory.

---

## Step 3: Define Output Schema with Explainability (10 mins)

**Talking point:** "The agent doesn't just give an answer — it explains WHY. Every recommendation includes the reasoning chain: what data it found, which SOP applies, what historical cases show, and what assistance is available."

**Wait for the response to complete.** Point out the BenefitPathwayCard:

**Expected visual output (card):**
- Hero section: "Pharmacy Benefit — HIGH CONFIDENCE"
- 4-panel grid: Insurance Discovery | Historical Cases | SOP Guidance | Assistance Programs
- Next Steps checklist with reasoning

**Expected text response:**
```
🏥 Benefit Pathway Determination for Humira

📋 Recommended Pathway: Pharmacy Benefit
• Confidence: High
• Reasoning: Self-injection = pharmacy benefit; office injection = medical benefit

🔍 Insurance Discovery:
• Primary: HealthFirst PPO (Medical benefit)
• Secondary: HealthFirst PPO (Pharmacy benefit)
• Route to: Pharmacy benefit via secondary payer

📋 Relevant SOP: SOP-001 — Specialty Medication Benefit Determination

📊 Historical Precedent: 3 similar Humira cases
• Approval rate: 100%
• Avg time to approval: 6.7 days

💰 Assistance Available: AbbVie Complete — as low as $5/month

✅ Next steps:
1. Route to pharmacy benefit (secondary payer)
2. Submit PA with specialist letter
3. Enroll in AbbVie Complete copay card
4. Expected approval: ~5-7 days
```

**Key message:** "This is explainable AI. The PAC specialist can see exactly why the agent recommends pharmacy benefit — the administration route, the payer hierarchy, the SOP reference, and the historical success rate. This builds trust and accelerates onboarding."

---

## Step 4: Define Tools — Mock Implementations (15 mins)

**Talking point:** "The agent orchestrates 5 specialty workflow tools. Each one is a focused capability that can be called independently or chained together. Let's see each one."

### Tool 1: Insurance Discovery
**Prompt:** `Show me the insurance details for this member`
**Expected:** Payer hierarchy with primary/secondary, benefit types, BIN/PCN identifiers

### Tool 2: SOP Retrieval
**Prompt:** `Show me the SOP for biologic prior authorization`
**Expected:**
```
📋 SOP-002: Prior Authorization for Biologics
Steps:
1. Confirm diagnosis matches FDA-approved indication
2. Verify trial of conventional therapy
3. Obtain specialist letter of medical necessity
4. Submit PA with supporting documentation
5. Follow up within 5-7 business days
6. If denied, initiate peer-to-peer review or appeal
```

### Tool 3: Historical Case Lookup
**Prompt:** `Show me historical cases for Humira`
**Expected:** 3 cases with 100% approval rate, avg 6.7 days, all pharmacy pathway

### Tool 4: Assistance Eligibility
**Prompt:** `What assistance programs are available for Humira?`
**Expected:** AbbVie Complete ($5/mo copay card) + AbbVie Patient Assistance Foundation (free for uninsured)

### Tool 5: Benefit Comparison
**Prompt:** `Compare all plans for Humira`
**Expected:** Benefit Comparison Card with 4 plans ranked — all Tier 5 Specialty with different copay structures

**Point out:** Each tool call shows up in the Under the Hood panel with input/output JSON. The pipeline step lights up. The Gateway primitive activates for each MCP routing.

---

## Step 5: Build Agent Logic Using Kiro (15 mins)

**Talking point:** "This entire system was built using Kiro's spec-driven development workflow. Requirements → Design → Tasks → Implementation. Let me show you the architecture."

**Show:** The Kiro spec files (switch to editor briefly):
- `.kiro/specs/agentcore-pharmacy-benefit-selection/requirements.md` — 10 requirements with acceptance criteria
- `.kiro/specs/agentcore-pharmacy-benefit-selection/design.md` — Architecture, data models, API contracts, correctness properties
- `.kiro/specs/agentcore-pharmacy-benefit-selection/tasks.md` — 12 implementation tasks

**Show:** The `architecture.drawio` diagram — AWS solution architecture with AgentCore primitives

**Key talking points:**
- "Kiro generated the spec, designed the architecture, and implemented the code"
- "6 AgentCore primitives: Runtime, Memory, Gateway, Strands SDK, Tools, BedrockAgentCoreApp"
- "16 tools total — 10 pharmacy + 5 specialty workflow + 1 adherence scorer"
- "LLM-powered responses via Bedrock Claude Sonnet 4 — switchable in the UI"
- "The pipeline visualization shows every primitive activating in real-time"

**Demo the model selector:** Switch from "Claude Sonnet 4" to "Demo Mode" and back — show that the pipeline works identically, only the response text changes.

---

## Step 6: Run Test Cases (10 mins)

**Talking point:** "Let's run through real scenarios a PAC team would face."

### Test Case 1: New Specialty Rx — Full Pathway
**Member:** David Thompson | **Prompt:** `Recommend the best plan for my medications`
**Expected:** Full 10-step pipeline, Recommendation Card, Adherence Gauge

### Test Case 2: Drug Safety Check
**Member:** Lisa Nguyen (MEM-009) | **Prompt:** `Check drug interactions`
**Expected:** Xarelto + Meloxicam moderate interaction warning

### Test Case 3: Cost Optimization
**Member:** Michael Brown (MEM-008) | **Prompt:** `How much does Ozempic cost?`
**Expected:** Cost Breakdown Card with retail vs mail-order savings

### Test Case 4: Step Therapy Validation
**Member:** James Wilson (MEM-006) | **Prompt:** `Check step therapy for Rosuvastatin`
**Expected:** Step therapy satisfied — Atorvastatin previously tried

### Test Case 5: Analytics (Business Audience)
**Amazon Q Panel:** Click "What's the average copay across all plans?"
**Expected:** Bar chart visualization with insight text

---

## Key Talking Points (Reference Throughout)

- **Rapid prototyping of domain intelligence** — "Built in under 4 hours using Kiro spec-driven development. From PDF requirements to working demo with 16 tools, LLM integration, and visual dashboard."

- **Structured reasoning and explainability** — "Every recommendation shows its work: insurance data, SOP reference, historical precedent, assistance options. PAC teams can verify and trust the output."

- **Tool-driven agent design** — "Each capability is a discrete tool with clear input/output schema. Tools can be tested independently, composed into workflows, and extracted into sub-agents for multi-agent orchestration."

- **Human-in-the-loop decision support** — "The agent recommends, humans decide. The confidence level, reasoning chain, and next steps empower the specialist — they don't replace them."

---

## Closing Positioning (2 mins)

**Say:** "This solution demonstrates how AI can act as an intelligence layer on top of existing specialty pharmacy systems, standardizing complex decision-making while preserving human oversight."

**Three pillars:**

1. **Rapid Development with Kiro** — "Spec-driven development: requirements → design → tasks → working code. The entire demo was built in a single session using Kiro's agentic workflow."

2. **Enterprise-Grade Operationalization with AgentCore** — "6 primitives working together: Runtime for hosting, Memory for persistence, Gateway for tool routing via MCP, Strands SDK for orchestration, Tools for domain logic, BedrockAgentCoreApp for deployment lifecycle."

3. **Scalable Intelligence Layer** — "This pattern scales: add more tools, connect real data sources via FHIR, decompose into multi-agent topology, integrate with Amazon Q for analytics. The architecture is ready."

**Final line:** "From fragmented manual processes to unified intelligent decisioning — that's the AgentCore story for specialty pharmacy."

---

## Macro Insights & Industry Trends

**Share these data points during the demo to add business context:**

**Market Scale:**
- Specialty pharmacy spend exceeds $350B annually in the US, growing 10-15% year-over-year
- Specialty drugs represent ~2% of prescriptions but ~55% of total drug spend
- The average specialty medication costs $7,000-$10,000/month before insurance

**The Benefit Selection Problem:**
- 40% of specialty prescriptions require benefit investigation before dispensing
- Incorrect benefit pathway selection (medical vs pharmacy) causes 15-20% rework rate
- Average time from prescription to first fill for specialty drugs: 7-14 days
- PAC teams handle 200-500 benefit investigations per specialist per month

**AI Opportunity:**
- McKinsey estimates AI could reduce PBM administrative costs by 20-30%
- First-pass accuracy improvement from ~70% to ~95% with intelligent decisioning
- Onboarding time for new PAC specialists: reduced from 6 months to 6 weeks with AI-guided SOPs
- Real-time benefit checks at point-of-prescribing can reduce prescription abandonment by 25%

**Agentic AI Trend:**
- Gartner predicts 33% of enterprise software will include agentic AI by 2028
- Healthcare is the #2 vertical for agentic AI adoption (after financial services)
- Tool-use agents outperform monolithic LLMs by 3-5x on structured domain tasks
- MCP (Model Context Protocol) is emerging as the standard for agent-tool communication

---

## Summary: Why This Approach

**Why Agentic (not a chatbot or rules engine):**

| Approach | Limitation | Why Agent Wins |
|----------|-----------|----------------|
| Rules Engine | Brittle, can't handle edge cases, expensive to maintain | Agent reasons over rules + data + context dynamically |
| Simple Chatbot | No tool use, hallucinates domain data, no memory | Agent calls verified tools, returns real data, persists context |
| Manual Process | Slow, inconsistent, doesn't scale, knowledge-dependent | Agent standardizes decisions, explains reasoning, scales infinitely |
| Monolithic LLM | No structured output, can't access real-time data, no audit trail | Agent orchestrates tools, produces structured cards, logs every step |

**Why AgentCore (not build-from-scratch):**
- Managed runtime eliminates infrastructure overhead
- Built-in memory (STM + LTM) provides conversation continuity without custom databases
- MCP Gateway standardizes tool access with OAuth2 security
- Strands SDK provides production-grade orchestration patterns
- BedrockAgentCoreApp handles deployment lifecycle

**Why Kiro (for development):**
- Spec-driven development ensures requirements traceability
- Automated task generation from design documents
- Parallel file creation accelerates scaffolding
- Built-in property-based testing for correctness guarantees

**The 3-Layer Architecture:**
```
┌─────────────────────────────────────────────┐
│  Presentation Layer (React Dashboard)        │
│  Pipeline viz, rich cards, multi-modal I/O   │
├─────────────────────────────────────────────┤
│  Intelligence Layer (AgentCore Agent)        │
│  LLM reasoning, tool orchestration, memory   │
├─────────────────────────────────────────────┤
│  Data Layer (Synthetic / FHIR-Ready)         │
│  Formulary, insurance, SOPs, cases, programs │
└─────────────────────────────────────────────┘
```

**Key Differentiators of This Demo:**
1. Every AgentCore primitive is visually observable in real-time
2. Explainable AI — every recommendation shows its reasoning chain
3. 16 domain tools covering the full specialty pharmacy workflow
4. LLM-powered responses with model selection (Bedrock/OpenAI)
5. Multi-modal input (voice, image, text) and output (TTS, charts, QR)
6. Amazon Q integration for business analytics
7. FHIR-aligned data models for production readiness
8. Built entirely with Kiro in a single development session
**Prompt:** `Tell me about Atorvastatin`

**What to say:** "Sarah is a member on the PPO plan taking 3 medications. She wants to know about her statin coverage. Watch what happens — the agent identifies her, searches the formulary, checks costs, all in real-time."

**Expected response:**
```
💊 **Atorvastatin** is covered under your HealthFirst Open Access PPO at the lowest cost tier.

📋 **Coverage Details:**
• Tier: **1** (Preferred Generic)
• Monthly cost: **$5.00** (retail 30-day)
• Mail-order 90-day: **$12.00** (save $3.00 vs 3x retail)
• No prior authorization required
• No step therapy required

💰 **You're already on the most cost-effective statin.** Consider mail-order for convenience and savings.

✅ **Next step:** Enroll in Smart90 mail-order program for automatic refills.
```

**Point out:** Pipeline steps lit up (Member ID → Medication Search → Formulary Check → Cost Calc). Primitives sidebar shows Memory read, Gateway routing, Tools executing. Dev panel shows the API calls.

---

## Scene 3: Plan Comparison

**Member:** Sarah Chen (MEM-001)
**Prompt:** `Compare all plans for Atorvastatin`

**What to say:** "Now she wants to see how Atorvastatin is covered across ALL available plans. The agent runs the benefit comparison engine — scoring each plan on cost, coverage, network, and mail-order savings."

**Expected response:**
```
💊 Here's how **Atorvastatin** compares across your available plans:

#1 🏆 **HealthFirst Open Access PPO** — $5.00/mo | Score: 82.0
• Tier 1 | No restrictions | Mail-order saves $3.00/quarter

#2 **HealthFirst LocalValue HMO** — $3.00/mo | Score: 78.4
• Tier 1 | Lowest copay but smaller pharmacy network

#3 **HealthFirst ConnectCare POS** — $7.00/mo | Score: 74.8
• Tier 1 | Mid-range, balanced coverage

#4 **HealthFirst FlexPlan HDHP** — $11.00/mo | Score: 62.0
• Tier 1 | Higher cost due to HDHP deductible structure

💰 All plans cover Atorvastatin at Tier 1. The PPO wins on network + mail-order savings.

✅ **Next step:** If switching plans, the HMO is cheapest at $3/mo but has fewer pharmacies.
```

**Point out:** Benefit Comparison Card with ranked plans, cost bars, tier badges.

---

## Scene 4: Full Recommendation (The Wow Moment)

**Member:** Sarah Chen (MEM-001)
**Prompt:** Click "Get Recommendation" quick action (or type: `Recommend the best plan for my medications`)

**What to say:** "This is the full agentic workflow. The agent will check formulary, step therapy, prior auth, drug interactions, costs, pharmacy network, mail-order savings — then synthesize everything into a personalized recommendation. Watch all 10 pipeline steps light up."

**Expected response:**
```
🏆 Based on your complete medication profile (Atorvastatin, Metformin, Lisinopril), here's my recommendation:

**HealthFirst Open Access PPO** is your optimal plan (Score: 72.8/100)

📋 **Why this plan wins:**
• Total annual cost: **$300** — lowest across all plans for your 3 medications
• All medications at **Tier 1** (Preferred Generic)
• No prior authorization required for any medication
• No step therapy barriers
• **13 in-network pharmacies** near your NYC location
• Mail-order savings: **$72/year** via Smart90 program

💊 **Adherence prediction: 85/100** (green)
• High score driven by: low cost burden, simple regimen, mail-order enrolled, excellent pharmacy access

💰 **Total savings opportunity:** $72/year with mail-order + Smart90

✅ **Next step:** You're already on the best plan. Maximize savings by using mail-order for all 3 medications.
```

**Point out:** All 10 pipeline steps completed. Recommendation Card with ranked plans. Adherence Gauge showing 85/100 in green with factor breakdown. Dev panel shows 20+ events.

---

## Scene 5: Drug Interactions (Safety)

**Member:** Lisa Nguyen (MEM-009) — switch in dropdown
**Prompt:** `Check drug interactions`

**What to say:** "Lisa takes Xarelto (blood thinner) and Meloxicam (NSAID). The agent checks for dangerous interactions — this is a real clinical concern."

**Expected response:**
```
⚠️ **Drug Interaction Found** between your current medications:

**Xarelto** (rivaroxaban) + **Meloxicam** (NSAID)
• Severity: **Moderate**
• Risk: NSAIDs increase the anticoagulant effect of rivaroxaban, raising bleeding risk
• Signs to watch: unusual bruising, blood in stool, prolonged bleeding

📋 **Recommendation:** Use with caution. Consider **acetaminophen** as a safer pain alternative.

✅ **Next step:** Discuss with your prescriber whether acetaminophen could replace Meloxicam.
```

**Point out:** Drug Interaction Check step lit up in the pipeline. The agent proactively flags safety concerns.

---

## Scene 6: Specialty Medication + Biosimilar

**Member:** David Thompson (MEM-004) — switch in dropdown
**Prompt:** `Tell me about Humira specialty routing`

**What to say:** "David is on Humira — a $7,000/month biologic. The agent routes him to the specialty pharmacy and proactively suggests a biosimilar that could save 30%."

**Expected response:**
```
🏥 **Humira** is a Tier 5 Specialty medication requiring specialized pharmacy handling.

📋 **Your Specialty Pharmacy:**
• **BioPlus Specialty Pharmacy**
• 📍 6801 Lake Worth Rd, Lake Worth, FL 33467
• 📞 (888) 555-1313
• 📦 Shipping: Standard, Expedited, Cold-chain

💡 **Biosimilar Alternative — Save 30%:**
• **Hadlima** (adalimumab-bwwd)
• FDA-approved biosimilar with equivalent clinical efficacy
• Tier 3 (Preferred Brand) vs Humira's Tier 5
• Estimated copay: **$35/fill** vs Humira's **$150/fill**

💰 **Annual savings: ~$1,380** by switching to Hadlima.

✅ **Next step:** Ask your rheumatologist about switching to Hadlima for substantial savings.
```

**Point out:** Specialty pharmacy routing card with shipping options. Biosimilar comparison showing cost difference.

---

## Scene 7: Cost Inquiry + Prior Auth

**Member:** Michael Brown (MEM-008) — switch in dropdown
**Prompt:** `How much does Ozempic cost and does it need prior auth?`

**What to say:** "Michael is on Ozempic for diabetes. It's a Tier 4 brand medication that requires prior authorization. The agent gives him the full picture — cost, PA requirements, and how to save."

**Expected response:**
```
💊 **Ozempic** (semaglutide) under your HealthFirst Open Access PPO:

📋 **Cost:**
• Tier: **4** (Non-Preferred Brand)
• Retail 30-day: **$78.00/month**
• Mail-order 90-day: **$187.20** (save $46.80 vs 3x retail)

🔒 **Prior Authorization: Required**
• Timeline: ~5 business days
• Documentation needed:
  • Diagnosis of type 2 diabetes
  • Trial of metformin (or contraindication)
  • HbA1c lab results within 90 days

💰 **Save $46.80 every quarter** with mail-order.

✅ **Next step:** Ensure your doctor has submitted PA with latest HbA1c results, then enroll in mail-order.
```

**Point out:** Cost Breakdown Card with retail vs mail-order bars. Prior auth details with timeline.

---

## Scene 8: Step Therapy

**Member:** James Wilson (MEM-006) — switch in dropdown
**Prompt:** `Check step therapy for Rosuvastatin`

**What to say:** "James wants Rosuvastatin (Crestor generic), but his plan requires step therapy — try Atorvastatin first. The agent checks his history and finds he already tried it. Step therapy is satisfied."

**Expected response:**
```
✅ **Rosuvastatin** — Step therapy **satisfied**

📋 **Details:**
• Step therapy requirement: Try Atorvastatin first
• Your history: **Atorvastatin** taken from 2020-01-01 to 2023-03-14
• Status: ✅ Requirement met

💊 Rosuvastatin is approved for coverage under your plan without further steps.

✅ **Next step:** Your prescription can be filled immediately — no additional approvals needed.
```

**Point out:** Step Therapy Card showing progress indicator with "satisfied" status.

---

## Scene 9: Amazon Q Analytics

**Action:** Click the orange "Q" bar at the bottom to expand

**Click:** `What's the average copay across all plans?`

**What to say:** "This shows how the same pharmacy data exposed through AgentCore Gateway MCP endpoints can power Amazon Q in QuickSight for business analytics. Natural language queries against the benefit data."

**Expected:** Bar chart with 4 plans and their average copays.

**Click:** `Which members have the highest medication costs?`

**Expected:** Bar chart ranking members by monthly cost.

**Point out:** "Source: formularies + plans datasets via AgentCore Gateway MCP" — showing the MCP integration story.

---

## Scene 10: Under the Hood (Developer Audience)

**Action:** Point to the right panel

**What to say:** "For developers — every single operation is visible. You can see Memory reads and writes, Gateway routing each tool call through MCP, the Strands SDK orchestrating the workflow, and the exact input/output of every tool. This is what AgentCore looks like under the hood."

**Action:** Click a completed (green) pipeline step to show the Execution Detail Card with tool name, input JSON, output JSON.

---

## Scene 11: Specialty Workflow — Benefit Pathway Determination (The PAC Use Case)

**Member:** David Thompson (MEM-004) — on Humira
**Prompt:** `What's the correct benefit pathway for Humira?`

**What to say:** "This is the PAC team use case. David is on Humira — the agent needs to determine: is this a medical benefit or pharmacy benefit? It checks insurance, determines the pathway, retrieves the relevant SOP, looks at historical cases, and checks assistance programs — all in one query."

**Expected response (LLM-generated):**
```
🏥 **Benefit Pathway Determination for Humira**

📋 **Recommended Pathway: Pharmacy Benefit**
• Confidence: **High**
• Reasoning: Self-injection at home = pharmacy benefit; office injection = medical benefit

🔍 **Insurance Discovery:**
• Primary: HealthFirst PPO (Medical benefit)
• Secondary: HealthFirst PPO (Pharmacy benefit)
• Route to: **Pharmacy benefit** via secondary payer

📋 **Relevant SOP:** Specialty Medication Benefit Determination (SOP-001)
• Steps: Verify coverage → Determine admin route → Self-inject = pharmacy → Verify payer hierarchy → Check PA → Route to specialty pharmacy

📊 **Historical Precedent:** 3 similar Humira cases
• Approval rate: **100%**
• Avg time to approval: **6.7 days**
• Most common pathway: Pharmacy benefit
• Note: Cases required specialist letter of medical necessity

💰 **Assistance Available:** AbbVie Complete (copay card)
• Reduces copay to as low as **$5/month**
• Max annual benefit: $16,000
• Eligibility: Commercially insured patients

✅ **Next steps:**
1. Route to pharmacy benefit (secondary payer)
2. Submit PA with specialist letter
3. Enroll in AbbVie Complete copay card
4. Expected approval: ~5-7 days
```

**Point out:** The agent orchestrated 5 tools in sequence — insurance discovery, pathway determination, SOP retrieval, historical case lookup, and assistance eligibility. This is the unified decisioning layer that PAC teams need.

---

## Scene 12: SOP Retrieval

**Member:** David Thompson (MEM-004)
**Prompt:** `Show me the SOP for biologic prior authorization`

**Expected response:**
```
📋 **SOP-002: Prior Authorization for Biologics**
Last updated: 2025-10-01

**Steps:**
1. Confirm diagnosis matches FDA-approved indication
2. Verify trial of conventional therapy (DMARDs, topicals, etc.)
3. Obtain specialist letter of medical necessity
4. Submit PA with supporting documentation
5. Follow up within 5-7 business days
6. If denied, initiate peer-to-peer review or appeal

✅ **Applicable to:** Humira, Enbrel, Stelara, Keytruda, Dupixent, Hadlima, Erelzi
```

---

## Scene 13: Assistance Programs

**Member:** David Thompson (MEM-004)
**Prompt:** `What assistance programs are available for Humira?`

**Expected response:**
```
💰 **Assistance Programs for Humira:**

**1. AbbVie Complete** (Manufacturer Copay Card)
• Copay reduction: As low as **$5/month**
• Max annual benefit: **$16,000**
• Eligibility: Commercially insured patients
• Enrollment: abbviecomplete.com

**2. AbbVie Patient Assistance Foundation**
• Copay reduction: **Free medication**
• Eligibility: Uninsured or underinsured, income <400% FPL
• Enrollment: abbvie.com/patients

✅ **Recommendation:** Since David is commercially insured, enroll in AbbVie Complete copay card to reduce monthly cost from $150 to $5.
```

---

## Closing (30 sec)

**What to say:** "This demo showcases 6 AgentCore primitives working together — Runtime hosting the agent, Memory persisting context across sessions, Gateway routing tools through MCP, Strands SDK orchestrating multi-step reasoning, Tools executing pharmacy domain logic, and BedrockAgentCoreApp as the deployment entrypoint. The architecture is modular — ready for multi-agent decomposition, FHIR integration, and real-time formulary notifications. Built with Kiro using spec-driven development in under 4 hours."
