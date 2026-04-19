# Implementation Plan: Intelligent Pharmacy Benefit Selection Demo

## Overview

This plan implements a visual demo application showcasing AWS Bedrock AgentCore primitives through a pharmacy benefit management workflow. The backend is a Python Strands Agent SDK agent with 10 pharmacy domain tools and synthetic JSON data. The frontend is a React/TypeScript/Tailwind dashboard with real-time pipeline visualization, AgentCore primitives sidebar, rich card responses, and multi-modal capabilities.

## Tasks

- [x] 1. Project Scaffolding and Configuration
  - [x] 1.1 Create monorepo directory structure with `backend/` and `frontend/` directories, including `backend/tools/`, `backend/data/`, `backend/tests/`, and `frontend/src/` with `components/`, `components/cards/`, `hooks/`, `types/`, `styles/` subdirectories
    - _Requirements: 7.5, 10.1_
  - [x] 1.2 Initialize Python backend project with `pyproject.toml` or `requirements.txt` listing dependencies: `strands-agents`, `strands-agents-tools`, `bedrock-agentcore`, `fastapi`, `uvicorn`, `sse-starlette`, `hypothesis`, `pytest`
    - _Requirements: 1.1, 1.3_
  - [x] 1.3 Initialize React/TypeScript frontend with Vite, install Tailwind CSS, `html2canvas`, `jspdf`, `qrcode.react`, and configure `tailwind.config.ts`, `tsconfig.json`, `vite.config.ts`
    - _Requirements: 7.5_
  - [x] 1.4 Create configuration files: `.bedrock_agentcore.yaml` for AgentCore Runtime config, `.env.example` with placeholder environment variables, and `README.md` with setup instructions
    - _Requirements: 1.1, 1.2_

- [x] 2. Synthetic Data Fixtures
  - [x] 2.1 Create `backend/data/members.json` with 10+ member records (member_id, name, DOB, plan_id, medications list, medication_history, pharmacy_preferences, location with lat/lon/zip, fhir_patient_id) and `backend/data/medications.json` with 30+ medication records (drug_name, generic_name, drug_class, ndc_code, dosage_forms, is_specialty, is_biosimilar, reference_biologic, fhir_medication_knowledge_id)
    - _Requirements: 5.1, 5.2, 10.2, 10.4_
  - [x] 2.2 Create `backend/data/plans.json` with 4+ benefit plan records (plan_id, plan_name, plan_type, 5-tier copay structure, coinsurance_rates, deductible, OOP max, mail_order_discount, mail_order_supply_days, savings_program_eligible, fhir_coverage_id) and `backend/data/pharmacies.json` with 15+ pharmacy records including retail, specialty, and mail-order types with network_status per plan
    - _Requirements: 5.3, 5.5, 10.2_
  - [x] 2.3 Create `backend/data/formularies.json` mapping each medication × plan combination with tier, coverage status, quantity_limit, step_therapy_required, step_therapy_alternatives, prior_auth_required, prior_auth_timeline_days, prior_auth_documentation; and `backend/data/interactions.json` with drug interaction pairs (drug_a, drug_b, severity, description, recommendation)
    - _Requirements: 5.4, 4.1, 4.2_
  - [x] 2.4 Create `backend/data/ocr-medications.json` with simulated OCR lookup table mapping image identifiers to medication names from the synthetic data
    - _Requirements: Multi-Modal Image Upload_

- [x] 3. Backend Data Models and Data Loader
  - [x] 3.1 Implement `backend/models.py` with all Python dataclass models: enums (Tier, Severity, FulfillmentType, NetworkStatus, ShippingOption) and dataclasses (Member, Medication, BenefitPlan, FormularyEntry, Pharmacy, DrugInteraction, CostEstimation, AdherenceScore, PlanScore)
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 9.1_
  - [x] 3.2 Implement `backend/data_loader.py` module that reads all 6 JSON fixture files and returns typed lists of dataclass instances, with helper functions for lookups (get_member_by_id, get_medication_by_name, get_formulary_entry, get_plan_by_id, get_interactions_for_medications, get_pharmacies_for_plan)
    - _Requirements: 4.1, 4.2, 4.3, 4.9_
  - [x] 3.3 Implement `backend/fhir_adapter.py` with a FHIR data adapter interface defining conversion methods between internal models (Member→Patient, Medication→MedicationKnowledge, BenefitPlan→Coverage) and a synthetic adapter implementation
    - _Requirements: 10.2_

- [x] 4. Pharmacy Domain Tools
  - [x] 4.1 Implement `backend/tools/formulary.py` (formulary_lookup) and `backend/tools/interactions.py` (drug_interaction_checker) as `@tool`-decorated functions reading from synthetic fixtures
    - _Requirements: 4.1, 4.2, 3.1, 3.3_
  - [x] 4.2 Implement `backend/tools/cost.py` (copay_calculator, mail_order_comparison) and `backend/tools/authorization.py` (prior_authorization_checker, step_therapy_checker) as `@tool`-decorated functions
    - _Requirements: 4.3, 4.4, 4.5, 4.7_
  - [x] 4.3 Implement `backend/tools/pharmacy.py` (pharmacy_network_validator, specialty_pharmacy_router) and `backend/tools/benefit.py` (benefit_comparison_engine, realtime_benefit_check) as `@tool`-decorated functions
    - _Requirements: 4.6, 4.8, 4.9, 4.10_
  - [x] 4.4 Implement `backend/recommendation.py` with `compute_plan_score()` (composite score factoring cost, coverage, network, mail-order, step therapy, biosimilar savings) and `compute_adherence_score()` (predictive 0-100 score with factor breakdowns and color classification), plus `backend/tools/adherence.py` exposing adherence scoring as a tool
    - _Requirements: 8.1, 8.2, 8.3, 9.1, 9.2, 9.3, 9.4_

- [x] 5. Agent Setup, Memory, and SSE Event System
  - [x] 5.1 Implement `backend/app.py` with BedrockAgentCoreApp entrypoint that initializes the agent, registers with AgentCore Runtime, and handles initialization failure with descriptive error logging and non-zero exit
    - _Requirements: 1.1, 1.2, 1.4_
  - [x] 5.2 Implement `backend/agent.py` with Strands Agent SDK agent setup: system prompt describing pharmacy domain, tool registration for all 10 tools, and orchestration logic for medication inquiry, plan comparison, specialty medication, and recommendation workflows
    - _Requirements: 1.3, 6.1, 6.2, 6.3, 6.4, 6.5_
  - [x] 5.3 Implement `backend/memory.py` with AgentCore Memory wrapper supporting STM (session message history) and LTM (summary, user_preference, semantic strategies), including load/persist methods for session lifecycle
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  - [x] 5.4 Implement `backend/events.py` with EventEmitter class that emits typed SSE events (workflow_step, primitive_activation, tool_call, memory_operation, gateway_event, agent_response, card_data, data_flow, audio_cue, voice_ready) to the frontend stream
    - _Requirements: 7.2, 7.3, 7.6, 7.7, 7.8_

- [x] 6. Backend API Layer
  - [x] 6.1 Implement FastAPI application with `POST /api/chat` endpoint that accepts `{member_id, message, session_id}`, invokes the agent, and returns an SSE stream of typed events; include `POST /api/analyze-image` endpoint that delegates to Bedrock Claude 3.5 Sonnet multi-modal with simulated OCR fallback
    - _Requirements: 3.2, 6.2, 6.3, 6.4, Multi-Modal Image Upload_
  - [x] 6.2 Implement `GET /api/members`, `GET /api/members/{member_id}`, `GET /api/plans`, and `GET /api/session/{session_id}/history` endpoints returning data from synthetic fixtures and STM
    - _Requirements: 5.1, 5.3, 2.1_
  - [x] 6.3 Implement `backend/notifications.py` with notification service interface that accepts formulary change events, identifies affected members, and generates notification payloads
    - _Requirements: 10.3_
  - [x] 6.4 Implement modular tool group configuration in `backend/tools/__init__.py` with tool groups (formulary_tools, cost_tools, network_tools, authorization_tools, specialty_tools) and a single-agent/multi-agent mode toggle mechanism
    - _Requirements: 10.1_

- [x] 7. Checkpoint — Backend Verification
  - Ensure all backend tests pass, verify synthetic data fixtures load correctly, confirm all 10 tools return expected outputs, and ask the user if questions arise.

- [x] 8. Frontend Core Dashboard and SSE Streaming
  - [x] 8.1 Create `frontend/src/types/index.ts` with all TypeScript interfaces (SSEEvent, SSEEventType, WorkflowStepEvent, PrimitiveEvent, ToolCallEvent, MemoryEvent, DataFlowEvent, CardDataEvent, AudioCueEvent, VoiceReadyEvent, AppState, MultiModalState, PipelineStepState, ChatMessage, CardData, QuickAction, ExportOptions, and all multi-modal interfaces)
    - _Requirements: 7.1, 7.2, 7.3_
  - [x] 8.2 Implement `frontend/src/styles/globals.css` with dark theme, glass-morphism effects, gradient accents, and Tailwind utility classes; build `DashboardLayout.tsx`, `DemoHeader.tsx` with audio feedback toggle, and responsive layout shell
    - _Requirements: 7.1, 7.5_
  - [x] 8.3 Implement `useSSEStream.ts` hook for SSE connection to `POST /api/chat` with auto-reconnect (exponential backoff), event parsing, and dispatch to pipeline/primitives/activity state; implement `ChatPanel.tsx`, `ChatInput.tsx`, `MessageList.tsx`, and `QuickActions.tsx` with glass-morphism styling
    - _Requirements: 7.1, 7.5, Multi-Modal Quick Actions_
  - [x] 8.4 Implement `WorkflowPipeline.tsx` with 10 pharmacy-themed pipeline steps, `PipelineStep.tsx` with animated idle→active→completed state transitions and pharmacy icons, `ExecutionDetailCard.tsx` showing primitive/tool/input/output details, `DataFlowLine.tsx` with animated directional arrows, `PrimitivesSidebar.tsx` with real-time primitive activation, and `UnderTheHoodPanel.tsx` with `ActivityFeed.tsx`
    - _Requirements: 7.2, 7.3, 7.6, 7.7, 7.8_

- [x] 9. Rich Card Components
  - [x] 9.1 Implement `BenefitComparisonCard.tsx` with cost breakdown bar charts and plan ranking, `CostBreakdownCard.tsx` with copay/coinsurance/deductible breakdown, and `RecommendationCard.tsx` with rationale display and composite score
    - _Requirements: 7.4, 8.2, 8.3_
  - [x] 9.2 Implement `PharmacyCard.tsx` with pharmacy details and QRCodeCard integration, `MedicationCard.tsx` with tier/coverage/alternatives and QRCodeCard, `MemberProfileCard.tsx` with medication list and preferences, and `StepTherapyCard.tsx` with step therapy progress indicators
    - _Requirements: 7.4, 4.5, 4.6, 4.9_
  - [x] 9.3 Implement `AdherenceGauge.tsx` with visual gauge (green >80, yellow 60-80, red <60), factor breakdown, and improvement suggestions display; integrate `ChartExport.tsx` on BenefitComparisonCard, CostBreakdownCard, and AdherenceGauge
    - _Requirements: 9.3, 9.4, 7.4_

- [x] 10. Multi-Modal Capabilities
  - [x] 10.1 Implement `VoiceInput.tsx` with `useVoiceInput.ts` (Web Speech API SpeechRecognition, pulsing animation, graceful fallback) and `VoiceOutput.tsx` with `useTextToSpeech.ts` (SpeechSynthesis, play/stop toggle, single-message-at-a-time)
    - _Requirements: Multi-Modal Voice Input, Multi-Modal Voice Output_
  - [x] 10.2 Implement `ImageUpload.tsx` with `useImageUpload.ts` (drag-and-drop, file picker, preview thumbnail) and `useImageAnalysis.ts` (calls POST /api/analyze-image, displays extracted medication chips/tags)
    - _Requirements: Multi-Modal Image Upload_
  - [x] 10.3 Implement `AudioFeedback.tsx` with `useAudioFeedback.ts` (Web Audio API, pre-loaded AudioBuffers, cue-type-to-sound mapping, volume control, enabled toggle), `QRCodeCard.tsx` with `useQRCode.ts` (qrcode.react, pharmacy/medication variants, tap-to-enlarge modal), and `useExport.ts` / `ExportPanel.tsx` (html2canvas + jspdf for PDF/image export)
    - _Requirements: Multi-Modal Audio Feedback, Multi-Modal Export_

- [ ] 11. Future-Ready Architecture Wiring
  - [ ] 11.1 Wire the modular tool groups from task 6.4 into the agent, verify single-agent mode works end-to-end, and document the multi-agent interface contracts in code comments
    - _Requirements: 10.1_
  - [ ] 11.2 Wire the FHIR adapter from task 3.3 into the data loader pipeline, wire the notification service from task 6.3 into the frontend with a notification panel component displaying formulary change alerts with affected medications
    - _Requirements: 10.2, 10.3_
  - [ ] 11.3 Wire all frontend components together: connect SSE stream to pipeline, primitives sidebar, under-the-hood panel, and rich cards; connect multi-modal inputs/outputs to chat flow; verify end-to-end data flow from chat input through agent to card rendering
    - _Requirements: 7.1, 7.2, 7.3, 7.6, 7.7, 7.8_

- [x] 12. Final Checkpoint — Full Integration Verification
  - Ensure all backend and frontend tests pass, verify SSE streaming works end-to-end, confirm pipeline visualization animates correctly, and ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints at tasks 7 and 12 ensure incremental validation
- Backend uses Python with Strands Agent SDK, FastAPI, and Hypothesis for property tests
- Frontend uses React, TypeScript, Vite, and Tailwind CSS with Vitest for component tests
