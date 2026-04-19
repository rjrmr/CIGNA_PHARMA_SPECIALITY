# Design Document: Intelligent Pharmacy Benefit Selection Demo

## Overview

This design describes a visual demo application showcasing AWS Bedrock AgentCore primitives through a pharmacy benefit management workflow. The system consists of three layers:

1. **Python Backend** — A Strands Agent SDK-based agent deployed on AgentCore Runtime, with 10 pharmacy domain tools exposed via AgentCore Gateway as MCP endpoints, backed by synthetic JSON fixture data.
2. **React Frontend** — A projector-ready dashboard with dark theme, glass-morphism, and gradient accents. Features a real-time animated workflow pipeline, AgentCore Primitives sidebar, Under the Hood developer panel, and rich card responses.
3. **Synthetic Data Layer** — JSON fixtures modeling a PBM ecosystem: members, medications, formularies, benefit plans, pharmacy networks, drug interactions, and step therapy rules.

The demo tells the AgentCore story visually: every API call, memory operation, gateway route, and tool execution is surfaced in an engaging interface for dual audiences (business stakeholders and developers).

### Multi-Modal Demo Capabilities

The frontend supports multiple input and output modalities to create a polished, accessible demo experience:

- **Voice Input** — Microphone button using the Web Speech API (SpeechRecognition) for hands-free queries. Members can speak naturally (e.g., "What's the cheapest plan for my Atorvastatin?"). Ideal for live demo presentations.
- **Image Upload** — Upload or photograph a prescription label/medication bottle. A simulated OCR module recognizes pre-configured medication images from the synthetic data and extracts the medication name.
- **Quick Action Buttons** — Clickable cards for common workflows (Compare My Plans, Find a Pharmacy, Check Drug Interactions, Get Recommendation) as a touch/click alternative to typing.
- **Text-to-Speech** — Speaker button on agent responses using Web Speech API (SpeechSynthesis) to read responses aloud. Useful for accessibility and projector demos.
- **Audio Feedback** — Toggleable subtle sound effects when pipeline steps activate/complete, primitives light up, and recommendations are generated. Adds polish to live demos.
- **Export/Share** — Export benefit comparisons or recommendations as PDF or shareable image for business audience demos.

### AgentCore Primitives Showcased

| Primitive | Role in Demo |
|---|---|
| **AgentCore Runtime** | Hosts the Pharmacy_Benefit_Agent, handles request routing |
| **AgentCore Memory (STM + LTM)** | STM for conversation continuity; LTM for member preferences, session summaries, semantic medication history |
| **AgentCore Gateway** | MCP endpoints routing tool calls to Lambda targets |
| **Strands Agent SDK** | Agent orchestration, system prompt, tool registration, multi-step reasoning |
| **AgentCore Tools (@tool)** | 10 pharmacy domain tools with `@tool` decorator |
| **BedrockAgentCoreApp** | Entrypoint pattern for agent deployment |

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph Frontend["React Frontend (TypeScript + Tailwind)"]
        Chat[Chat Interface]
        MultiModal[Multi-Modal Input<br/>Voice / Image / Quick Actions]
        Pipeline[Workflow Pipeline Infographic]
        Primitives[AgentCore Primitives Sidebar]
        DevPanel[Under the Hood Panel]
        Cards[Rich Card Responses]
        OutputModal[Multi-Modal Output<br/>TTS / Audio Feedback / Export]
    end

    subgraph Backend["Python Backend"]
        App[BedrockAgentCoreApp Entrypoint]
        Agent[Pharmacy_Benefit_Agent<br/>Strands Agent SDK]
        Memory[AgentCore Memory<br/>STM + LTM]
    end

    subgraph Gateway["AgentCore Gateway"]
        MCP[MCP Endpoints]
    end

    subgraph Tools["AgentCore Tools (@tool)"]
        T1[formulary_lookup]
        T2[drug_interaction_checker]
        T3[copay_calculator]
        T4[prior_authorization_checker]
        T5[step_therapy_checker]
        T6[specialty_pharmacy_router]
        T7[mail_order_comparison]
        T8[realtime_benefit_check]
        T9[pharmacy_network_validator]
        T10[benefit_comparison_engine]
    end

    subgraph Data["Synthetic Data (JSON Fixtures)"]
        Members[members.json]
        Meds[medications.json]
        Plans[plans.json]
        Formulary[formularies.json]
        Pharmacies[pharmacies.json]
        Interactions[interactions.json]
    end

    Chat -->|WebSocket / SSE| Agent
    MultiModal -->|Converted Text / Medication Name| Chat
    Agent --> Memory
    Agent -->|Tool Calls| MCP
    MCP --> T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 & T9 & T10
    T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 & T9 & T10 --> Data
    Agent -->|Stream Events| Pipeline
    Agent -->|Stream Events| Primitives
    Agent -->|Stream Events| DevPanel
    Agent -->|Structured Responses| Cards
    Agent -->|Stream Events| OutputModal
```

### Communication Pattern

The frontend connects to the backend via **Server-Sent Events (SSE)** for real-time streaming. Each agent interaction produces a stream of typed events:

```
POST /api/chat  →  SSE stream of events
```

Event types:
- `workflow_step` — Pipeline step state change (idle → active → completed)
- `primitive_activation` — AgentCore primitive state change
- `tool_call` — Tool invocation with input/output
- `memory_operation` — STM/LTM read/write event
- `gateway_event` — MCP routing event
- `agent_response` — Final or partial agent text response
- `card_data` — Structured data for rich card rendering
- `data_flow` — Data passing between pipeline steps
- `audio_cue` — Sound effect trigger for pipeline/primitive events (consumed by AudioFeedback component)

### Request Lifecycle

```mermaid
sequenceDiagram
    participant FE as React Frontend
    participant BE as BedrockAgentCoreApp
    participant AG as Pharmacy_Benefit_Agent
    participant MEM as AgentCore Memory
    participant GW as AgentCore Gateway
    participant TOOL as @tool Functions
    participant DATA as Synthetic JSON

    FE->>BE: POST /api/chat {member_id, message, session_id}
    BE->>MEM: Load STM (session history)
    BE->>MEM: Retrieve LTM (preferences, summaries, semantic)
    MEM-->>BE: Context payload
    BE-->>FE: SSE: primitive_activation {memory, active}
    BE->>AG: Invoke agent with context + message
    AG->>GW: Tool call (e.g., formulary_lookup)
    GW-->>FE: SSE: gateway_event {routing}
    GW->>TOOL: Route to Lambda target
    TOOL->>DATA: Read synthetic fixture
    TOOL-->>GW: Tool response
    GW-->>AG: Tool result
    AG-->>FE: SSE: tool_call {name, input, output}
    AG-->>FE: SSE: workflow_step {step, active}
    Note over AG: Agent may invoke multiple tools
    AG-->>FE: SSE: agent_response {text}
    AG-->>FE: SSE: card_data {type, payload}
    BE->>MEM: Write STM (updated history)
    BE->>MEM: Write LTM (preferences, summary)
    BE-->>FE: SSE: memory_operation {write, ltm}
    BE-->>FE: SSE: workflow_step {recommendation, completed}
```


## Components and Interfaces

### Backend Components

#### 1. BedrockAgentCoreApp Entrypoint (`app.py`)

The application entrypoint that initializes the agent and registers it with AgentCore Runtime.

```python
# Pseudocode structure
class PharmacyBenefitApp:
    def __init__(self):
        self.app = BedrockAgentCoreApp()
        self.agent = self._create_agent()
        self.memory = AgentCoreMemory(stm_enabled=True, ltm_strategies=["summary", "user_preference", "semantic"])

    def _create_agent(self) -> Agent:
        return Agent(
            system_prompt=PHARMACY_SYSTEM_PROMPT,
            tools=[formulary_lookup, drug_interaction_checker, copay_calculator,
                   prior_authorization_checker, step_therapy_checker,
                   specialty_pharmacy_router, mail_order_comparison,
                   realtime_benefit_check, pharmacy_network_validator,
                   benefit_comparison_engine],
        )

    def handle_request(self, member_id: str, message: str, session_id: str) -> SSEStream:
        # 1. Load memory context
        # 2. Invoke agent
        # 3. Stream events to frontend
        # 4. Persist memory updates
        ...
```

#### 2. AgentCore Tools (`tools/`)

Each tool is a Python function decorated with `@tool`. Tools read from synthetic JSON fixtures and return structured responses. All tools emit SSE events for frontend visualization.

| Tool | Input | Output | Fixture Source |
|---|---|---|---|
| `formulary_lookup` | medication_name | Tier placement, coverage, limits per plan | formularies.json |
| `drug_interaction_checker` | medication_list[] | Interactions with severity + description | interactions.json |
| `copay_calculator` | medication, plan_id | Copay, coinsurance, deductible, retail vs mail cost | plans.json + formularies.json |
| `prior_authorization_checker` | medication, plan_id | PA required?, timeline, documentation | formularies.json |
| `step_therapy_checker` | medication, member_id, plan_id | Step therapy applies?, alternatives, satisfied?, next action | formularies.json + members.json |
| `specialty_pharmacy_router` | medication | Specialty pharmacy, shipping, biosimilar alts | pharmacies.json + medications.json |
| `mail_order_comparison` | medication, plan_id | Retail vs mail-order cost comparison, savings | plans.json + formularies.json |
| `realtime_benefit_check` | medication, member_id | OOP cost, formulary status, alternatives, coverage | All fixtures |
| `pharmacy_network_validator` | member_location, plan_id | In-network pharmacies sorted by distance | pharmacies.json |
| `benefit_comparison_engine` | medication, member_id | All plans ranked by composite score | All fixtures |

#### 3. Agent Orchestration Logic

The Strands Agent SDK agent uses a system prompt that describes the pharmacy domain and available tools. The agent autonomously decides which tools to invoke based on the member's query. Orchestration patterns:

- **Medication inquiry** → `formulary_lookup` → `realtime_benefit_check` → `drug_interaction_checker`
- **Plan comparison** → `benefit_comparison_engine` (which internally aggregates `copay_calculator`, `step_therapy_checker`, `pharmacy_network_validator`, `mail_order_comparison`)
- **Specialty medication** → `specialty_pharmacy_router` → `mail_order_comparison` → `realtime_benefit_check`
- **Recommendation** → Full pipeline: all tools aggregated → composite scoring → ranked output

#### 4. Event Emitter (`events.py`)

A middleware layer that intercepts tool calls and agent state transitions, emitting typed SSE events to the frontend stream.

```python
class EventEmitter:
    def emit_workflow_step(self, step: str, state: str, details: dict) -> None: ...
    def emit_primitive_activation(self, primitive: str, state: str) -> None: ...
    def emit_tool_call(self, tool_name: str, input: dict, output: dict) -> None: ...
    def emit_memory_operation(self, op_type: str, strategy: str, data: dict) -> None: ...
    def emit_gateway_event(self, tool_name: str, route: str) -> None: ...
    def emit_data_flow(self, source_step: str, target_step: str, data_summary: str) -> None: ...
```

#### 5. Recommendation Engine (`recommendation.py`)

Computes composite plan scores and adherence predictions.

```python
def compute_plan_score(member: Member, plan: BenefitPlan, medications: list[Medication]) -> PlanScore:
    """Composite score factoring cost, coverage, network, mail-order, step therapy, biosimilar savings."""
    ...

def compute_adherence_score(member: Member, plan: BenefitPlan) -> AdherenceScore:
    """Predictive score 0-100 based on cost burden, complexity, step therapy friction,
    mail-order convenience, savings program, pharmacy accessibility."""
    ...
```

### Frontend Components

#### Component Tree

```mermaid
graph TD
    App[App.tsx] --> Layout[DashboardLayout]
    Layout --> Header[DemoHeader]
    Layout --> Main[MainContent]
    Layout --> Sidebar[PrimitivesSidebar]

    Main --> ChatPanel[ChatPanel]
    Main --> PipelineView[WorkflowPipeline]
    Main --> DevPanel[UnderTheHoodPanel]

    ChatPanel --> MessageList[MessageList]
    ChatPanel --> ChatInput[ChatInput]
    ChatPanel --> QuickActions[QuickActions]
    MessageList --> RichCard[RichCard]
    MessageList --> VoiceOutput[VoiceOutput.tsx — TTS speaker button per message]

    ChatInput --> VoiceInput[VoiceInput]
    ChatInput --> ImageUpload[ImageUpload]

    RichCard --> BenefitComparisonCard
    RichCard --> CostBreakdownCard
    RichCard --> PharmacyCard
    RichCard --> MedicationCard
    RichCard --> AdherenceGauge
    RichCard --> MemberProfileCard

    PharmacyCard --> QRCodeCard[QRCodeCard]
    MedicationCard --> QRCodeCard

    BenefitComparisonCard --> ChartExport[ChartExport]
    CostBreakdownCard --> ChartExport
    AdherenceGauge --> ChartExport

    PipelineView --> PipelineStep[PipelineStep]
    PipelineStep --> StepIcon[StepIcon]
    PipelineStep --> ExecutionDetailCard[ExecutionDetailCard]
    PipelineView --> DataFlowLine[DataFlowLine]

    Sidebar --> PrimitiveCard[PrimitiveCard]

    DevPanel --> ActivityFeed[ActivityFeed]
    DevPanel --> ApiCallEntry[ApiCallEntry]

    App --> AudioFeedback[AudioFeedback]
    App --> ExportPanel[ExportPanel]
```

#### Key Frontend Interfaces

```typescript
// SSE Event Types
type SSEEventType =
  | 'workflow_step'
  | 'primitive_activation'
  | 'tool_call'
  | 'memory_operation'
  | 'gateway_event'
  | 'agent_response'
  | 'card_data'
  | 'data_flow'
  | 'audio_cue'
  | 'voice_ready';

interface SSEEvent {
  type: SSEEventType;
  timestamp: string;
  payload: WorkflowStepEvent | PrimitiveEvent | ToolCallEvent | MemoryEvent
    | GatewayEvent | AgentResponseEvent | CardDataEvent | DataFlowEvent | AudioCueEvent | VoiceReadyEvent;
}

// Voice Ready Event (TTS content available)
interface VoiceReadyEvent {
  message_id: string;
  text: string;              // Text content ready for TTS playback
  language: string;          // e.g., "en-US"
}

// Workflow Pipeline
interface WorkflowStepEvent {
  step_id: string;          // e.g., "formulary_check"
  step_name: string;        // e.g., "Formulary Check"
  state: 'idle' | 'active' | 'completed' | 'error';
  primitive: string;        // e.g., "AgentCore Tools"
  tool_name?: string;
  input?: Record<string, unknown>;
  output?: Record<string, unknown>;
  icon: string;             // e.g., "clipboard"
  duration_ms?: number;
}

// Primitive Sidebar
interface PrimitiveEvent {
  primitive: 'runtime' | 'memory' | 'gateway' | 'tools' | 'strands_sdk' | 'app';
  state: 'idle' | 'active' | 'processing';
  detail?: string;
}

// Tool Call (Under the Hood)
interface ToolCallEvent {
  tool_name: string;
  input: Record<string, unknown>;
  output: Record<string, unknown>;
  duration_ms: number;
  gateway_route: string;
}

// Memory Operation
interface MemoryEvent {
  operation: 'read' | 'write';
  memory_type: 'stm' | 'ltm';
  strategy?: 'summary' | 'user_preference' | 'semantic';
  data_summary: string;
}

// Data Flow Animation
interface DataFlowEvent {
  source_step: string;
  target_step: string;
  data_label: string;       // e.g., "medication tier data"
  data_preview: Record<string, unknown>;
}

// Rich Card Types
interface CardDataEvent {
  card_type: 'benefit_comparison' | 'cost_breakdown' | 'pharmacy_map'
    | 'medication_info' | 'adherence_gauge' | 'member_profile'
    | 'recommendation' | 'specialty_routing' | 'step_therapy';
  payload: Record<string, unknown>;
}

// Audio Cue (Multi-Modal Output)
interface AudioCueEvent {
  cue_type: 'step_active' | 'step_complete' | 'primitive_active' | 'recommendation_ready' | 'error';
  step_id?: string;
}

// Multi-Modal Input/Output Interfaces
interface VoiceInputState {
  isListening: boolean;
  transcript: string;
  supported: boolean;       // Web Speech API availability
  error?: string;
}

interface TextToSpeechState {
  isSpeaking: boolean;
  enabled: boolean;
  currentMessageId?: string;
}

interface AudioFeedbackState {
  enabled: boolean;
  volume: number;           // 0.0 - 1.0
}

interface ImageUploadState {
  isProcessing: boolean;
  lastExtractedMedication?: string;
  previewUrl?: string;
}

// Multi-Modal Input (Voice, Image, Text)
interface MultiModalInput {
  type: 'text' | 'voice' | 'image';
  content: string;           // text or transcribed voice
  imageData?: string;        // base64 image for prescription/card upload
  imageAnalysis?: ImageAnalysisResult;
}

interface ImageAnalysisResult {
  extracted_medications: string[];
  extracted_member_id?: string;
  extracted_plan_info?: string;
  confidence: number;
  raw_text: string;
}

interface QuickAction {
  id: string;
  label: string;
  icon: string;             // e.g., "compare", "pharmacy", "interactions", "recommend"
  prompt: string;           // Pre-built message sent to agent
}

interface ExportOptions {
  format: 'pdf' | 'image';
  content: 'comparison' | 'recommendation' | 'full_session';
}

// Simulated OCR Configuration (for demo)
interface SimulatedOCRConfig {
  recognizedImages: Record<string, string>;  // filename/hash → medication_name
  confidence: number;                         // Always 1.0 for demo
}
```

#### Pipeline Steps Configuration

```typescript
const PIPELINE_STEPS: PipelineStepConfig[] = [
  { id: 'member_id',         name: 'Member Identification',   icon: 'user',       primitive: 'memory' },
  { id: 'medication_search', name: 'Medication Search',       icon: 'pill',        primitive: 'tools' },
  { id: 'formulary_check',   name: 'Formulary Check',         icon: 'clipboard',   primitive: 'tools' },
  { id: 'step_therapy',      name: 'Step Therapy Check',      icon: 'stairs',      primitive: 'tools' },
  { id: 'prior_auth',        name: 'Prior Auth Check',        icon: 'shield',      primitive: 'tools' },
  { id: 'interaction_check', name: 'Drug Interaction Check',  icon: 'alert',       primitive: 'tools' },
  { id: 'cost_calc',         name: 'Cost Calculation',        icon: 'dollar',      primitive: 'tools' },
  { id: 'pharmacy_network',  name: 'Pharmacy Network Search', icon: 'map-pin',     primitive: 'tools' },
  { id: 'mail_order',        name: 'Mail-Order Comparison',   icon: 'truck',       primitive: 'tools' },
  { id: 'recommendation',    name: 'AI Recommendation',       icon: 'brain',       primitive: 'strands_sdk' },
];
```

#### Quick Actions Configuration

```typescript
const QUICK_ACTIONS: QuickAction[] = [
  { id: 'compare',      label: 'Compare My Plans',       icon: 'compare',       prompt: 'Compare all my benefit plans for my current medications' },
  { id: 'pharmacy',     label: 'Find a Pharmacy',        icon: 'map-pin',       prompt: 'Find the nearest in-network pharmacies for my plan' },
  { id: 'interactions', label: 'Check Drug Interactions', icon: 'alert-triangle', prompt: 'Check for any drug interactions with my current medications' },
  { id: 'recommend',    label: 'Get Recommendation',     icon: 'brain',         prompt: 'Recommend the best benefit plan for me based on my medications and preferences' },
];
```

#### Multi-Modal Components

**VoiceInput (`VoiceInput.tsx`)**
Microphone button integrated into ChatInput. Uses the browser-native Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`). Displays a pulsing animation while listening. The recognized transcript is inserted into the chat input field as-is (no post-processing), allowing the member to review before sending. Falls back gracefully with a tooltip if the browser does not support the API.

**ImageUpload (`ImageUpload.tsx`)**
Camera/upload button integrated into ChatInput. Accepts image files via drag-and-drop or file picker (accepts `image/*`). For the demo, uses a simulated OCR module that matches uploaded images against a pre-configured lookup table of medication label images from the synthetic data. On match, the extracted medication name is inserted into the chat input. Displays a brief processing spinner and the extracted medication name as a chip/tag.

**QuickActions (`QuickActions.tsx`)**
A horizontal row of clickable action cards rendered above the ChatInput. Each card has a pharmacy-themed icon and label. Clicking a card sends the pre-built prompt to the agent, identical to typing and pressing Enter. Cards use glass-morphism styling consistent with the dashboard theme.

**TextToSpeech (`TextToSpeech.tsx`)**
A small speaker icon button rendered on each assistant message bubble. Uses the browser-native Web Speech API (`SpeechSynthesis`) to read the message text aloud. Shows a playing/stop toggle. Only one message can be spoken at a time — starting a new one stops the previous.

**AudioFeedback (`AudioFeedback.tsx`)**
A global sound effect manager mounted at the App level. Listens to SSE `audio_cue` events and `workflow_step` / `primitive_activation` events to play short sound effects (step activation whoosh, step completion chime, recommendation ready fanfare, error buzz). Uses the Web Audio API for low-latency playback. Controlled by a toggle in the DemoHeader. Volume is adjustable. All sounds are bundled as small audio files (< 50KB each).

**ExportPanel (`ExportPanel.tsx`)**
An export button available on benefit comparison cards and recommendation cards. Uses `html2canvas` for image export and a lightweight client-side PDF library (e.g., `jspdf`) for PDF export. Generates a styled snapshot of the card content with the demo branding. Shows a brief generating indicator and then a download link.

#### Multi-Modal Hooks

**`useVoiceInput.ts`**
Wraps the Web Speech API `SpeechRecognition` interface. Returns `{ isListening, transcript, supported, startListening, stopListening, error }`. Handles browser compatibility detection (`SpeechRecognition` vs `webkitSpeechRecognition`). Sets `lang` to `en-US`, `continuous` to `false`, and `interimResults` to `true` for real-time transcript preview. Cleans up recognition instance on unmount.

**`useTextToSpeech.ts`**
Wraps the Web Speech API `SpeechSynthesis` interface. Returns `{ isSpeaking, speak, stop, enabled, setEnabled }`. Accepts a text string and optional voice/rate/pitch config. Cancels any in-progress utterance before starting a new one. Handles the `onend` and `onerror` events to update state.

**`useAudioFeedback.ts`**
Manages a pool of pre-loaded `AudioBuffer` instances via the Web Audio API. Returns `{ enabled, setEnabled, volume, setVolume, playCue }`. The `playCue(cueType)` method maps cue types to audio files and plays them. Listens to SSE events internally (via the existing `useSSEStream` hook) to auto-trigger cues. Preloads all audio files on mount for zero-latency playback.

**`useImageUpload.ts`**
Manages the image upload flow. Returns `{ isProcessing, extractedMedication, previewUrl, handleFileSelect, reset }`. On file select, creates an object URL for preview, then runs the simulated OCR lookup against the `SimulatedOCRConfig` mapping. If a match is found, sets `extractedMedication`. The simulated OCR config is loaded from a static JSON file (`data/ocr-medications.json`) mapping image filenames/hashes to medication names from the synthetic data.

**`useExport.ts`**
Handles PDF and image export. Returns `{ isExporting, exportAsPdf, exportAsImage }`. Accepts a React ref to the target DOM element. Uses `html2canvas` to capture the element, then either downloads as PNG or feeds into `jspdf` for PDF generation.

### API Contract

#### POST `/api/chat`

Request:
```json
{
  "member_id": "MEM-001",
  "message": "Compare my benefit plans for Atorvastatin",
  "session_id": "sess-abc123"
}
```

Response: SSE stream of typed events (see SSEEvent interface above).

#### GET `/api/members`

Returns list of synthetic members for the demo member selector.

```json
[
  {
    "member_id": "MEM-001",
    "name": "Jane Doe",
    "plan_id": "PLAN-A",
    "medications": ["Atorvastatin", "Metformin"]
  }
]
```

#### GET `/api/members/{member_id}`

Returns full member profile including medication history, preferences, plan enrollment.

#### GET `/api/plans`

Returns list of available benefit plans with summary info.

#### GET `/api/session/{session_id}/history`

Returns conversation history for a session (from STM).

#### POST `/api/analyze-image`

Analyzes an uploaded prescription label or insurance card image using Amazon Bedrock's multi-modal model (Claude 3.5 Sonnet) to extract structured data.

Request:
```json
{
  "image": "<base64_encoded_image_string>",
  "type": "prescription" | "insurance_card"
}
```

Response:
```json
{
  "extracted_medications": ["Atorvastatin 20mg", "Metformin 500mg"],
  "extracted_member_id": "MEM-001",
  "extracted_plan_info": "Premier PPO",
  "confidence": 0.95,
  "raw_text": "Rx: Atorvastatin 20mg, Take 1 tablet daily..."
}
```

The endpoint delegates to Amazon Bedrock Claude 3.5 Sonnet with a multi-modal prompt. For the demo, a fallback simulated OCR path is available when Bedrock is not configured.


## Data Models

### Backend Models (Python)

```python
from dataclasses import dataclass
from enum import Enum
from typing import Optional

# --- Enums ---

class Tier(Enum):
    PREFERRED_GENERIC = 1
    GENERIC = 2
    PREFERRED_BRAND = 3
    NON_PREFERRED_BRAND = 4
    SPECIALTY = 5

class Severity(Enum):
    MINOR = "minor"
    MODERATE = "moderate"
    SEVERE = "severe"

class FulfillmentType(Enum):
    RETAIL = "retail"
    MAIL_ORDER = "mail_order"
    SPECIALTY = "specialty"

class NetworkStatus(Enum):
    IN_NETWORK = "in_network"
    PREFERRED = "preferred"
    OUT_OF_NETWORK = "out_of_network"

class ShippingOption(Enum):
    STANDARD = "standard"
    EXPEDITED = "expedited"
    COLD_CHAIN = "cold_chain"

# --- Core Models ---

@dataclass
class Member:
    member_id: str
    name: str
    date_of_birth: str
    plan_id: str
    medications: list[str]           # Current medication names
    medication_history: list[dict]   # {drug_name, start_date, end_date, status}
    pharmacy_preferences: dict       # {preferred_pharmacy_id, mail_order_enrolled, prefers_90_day}
    location: dict                   # {lat, lon, zip_code}
    # FHIR mapping fields
    fhir_patient_id: Optional[str] = None

@dataclass
class Medication:
    drug_name: str
    generic_name: str
    drug_class: str
    ndc_code: str
    dosage_forms: list[str]
    is_specialty: bool
    is_biosimilar: bool
    reference_biologic: Optional[str] = None  # For biosimilars
    # FHIR mapping fields
    fhir_medication_knowledge_id: Optional[str] = None

@dataclass
class BenefitPlan:
    plan_id: str
    plan_name: str
    plan_type: str                   # e.g., "HMO", "PPO", "HDHP", "POS"
    tier_copays: dict[int, float]    # {1: 5.00, 2: 15.00, 3: 35.00, 4: 60.00, 5: 150.00}
    coinsurance_rates: dict[int, float]  # {1: 0.0, 2: 0.0, 3: 0.20, 4: 0.30, 5: 0.30}
    deductible: float
    out_of_pocket_max: float
    mail_order_discount: float       # e.g., 0.20 for 20% discount
    mail_order_supply_days: int      # e.g., 90
    savings_program_eligible: bool
    savings_program_details: Optional[dict] = None
    # FHIR mapping fields
    fhir_coverage_id: Optional[str] = None

@dataclass
class FormularyEntry:
    medication_name: str
    plan_id: str
    tier: Tier
    covered: bool
    quantity_limit: Optional[str]    # e.g., "30 tablets/30 days"
    step_therapy_required: bool
    step_therapy_alternatives: list[str]
    prior_auth_required: bool
    prior_auth_timeline_days: Optional[int] = None
    prior_auth_documentation: Optional[list[str]] = None

@dataclass
class Pharmacy:
    pharmacy_id: str
    name: str
    address: str
    coordinates: dict                # {lat, lon}
    fulfillment_type: FulfillmentType
    network_status: dict[str, NetworkStatus]  # {plan_id: status}
    preferred_plans: list[str]
    phone: str
    hours: str
    specialty_capabilities: Optional[list[str]] = None
    shipping_options: Optional[list[ShippingOption]] = None

@dataclass
class DrugInteraction:
    drug_a: str
    drug_b: str
    severity: Severity
    description: str
    recommendation: str

# --- Output Models ---

@dataclass
class CostEstimation:
    medication_name: str
    plan_id: str
    tier: Tier
    copay: float
    coinsurance: float
    deductible_applied: float
    total_retail_30day: float
    total_mail_90day: float
    savings_vs_retail: float
    savings_program_eligible: bool

@dataclass
class AdherenceScore:
    score: int                       # 0-100
    factors: dict                    # {cost_burden, complexity, step_therapy_friction, ...}
    color: str                       # "green", "yellow", "red"
    improvement_suggestions: list[str]

@dataclass
class PlanScore:
    plan_id: str
    plan_name: str
    composite_score: float
    total_annual_cost: float
    coverage_score: float
    network_score: float
    mail_order_savings: float
    adherence_score: AdherenceScore
    rationale: str
    rank: int
```

### Synthetic Data Fixture Structure

```
data/
├── members.json          # 10+ member records
├── medications.json      # 30+ medication records (including biosimilars)
├── plans.json            # 4+ benefit plan records
├── formularies.json      # Medication × Plan tier mappings
├── pharmacies.json       # 15+ pharmacies (retail, specialty, mail-order)
└── interactions.json     # Drug interaction pairs
```

#### Sample Fixture: `members.json`
```json
[
  {
    "member_id": "MEM-001",
    "name": "Jane Doe",
    "date_of_birth": "1975-03-15",
    "plan_id": "PLAN-A",
    "medications": ["Atorvastatin", "Metformin"],
    "medication_history": [
      {"drug_name": "Atorvastatin", "start_date": "2023-01-10", "status": "active"},
      {"drug_name": "Metformin", "start_date": "2022-06-01", "status": "active"}
    ],
    "pharmacy_preferences": {
      "preferred_pharmacy_id": "PH-003",
      "mail_order_enrolled": true,
      "prefers_90_day": true
    },
    "location": {"lat": 40.7128, "lon": -74.0060, "zip_code": "10001"},
    "fhir_patient_id": "patient-001"
  }
]
```

#### Sample Fixture: `plans.json`
```json
[
  {
    "plan_id": "PLAN-A",
    "plan_name": "Premier PPO",
    "plan_type": "PPO",
    "tier_copays": {"1": 5.00, "2": 15.00, "3": 35.00, "4": 60.00, "5": 150.00},
    "coinsurance_rates": {"1": 0.0, "2": 0.0, "3": 0.20, "4": 0.30, "5": 0.30},
    "deductible": 500.00,
    "out_of_pocket_max": 4000.00,
    "mail_order_discount": 0.20,
    "mail_order_supply_days": 90,
    "savings_program_eligible": true,
    "fhir_coverage_id": "coverage-plan-a"
  }
]
```

### Frontend State Model

```typescript
interface AppState {
  // Session
  sessionId: string;
  memberId: string | null;
  members: MemberSummary[];

  // Chat
  messages: ChatMessage[];
  isStreaming: boolean;

  // Pipeline
  pipelineSteps: PipelineStepState[];
  dataFlows: DataFlowState[];

  // Primitives
  primitives: PrimitiveState[];

  // Developer Panel
  activityFeed: ActivityEntry[];

  // Cards
  activeCards: CardData[];

  // Multi-Modal
  multiModal: MultiModalState;
}

interface MultiModalState {
  voiceInput: VoiceInputState;
  tts: TextToSpeechState;
  audioFeedback: AudioFeedbackState;
  imageUpload: ImageUploadState;
  quickActions: QuickAction[];
  export: {
    isExporting: boolean;
    lastExportUrl?: string;
  };
}

interface PipelineStepState {
  id: string;
  name: string;
  icon: string;
  state: 'idle' | 'active' | 'completed' | 'error';
  primitive: string;
  executionDetail?: ExecutionDetail;
  durationMs?: number;
}

interface ExecutionDetail {
  primitive: string;
  toolName: string;
  input: Record<string, unknown>;
  output: Record<string, unknown>;
}

interface PrimitiveState {
  id: string;
  name: string;
  state: 'idle' | 'active' | 'processing';
  detail?: string;
  activationCount: number;
  lastActivated?: string;
}

interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  cards?: CardData[];
  timestamp: string;
}

interface CardData {
  type: string;
  payload: Record<string, unknown>;
}
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: STM Message Accumulation Invariant

*For any* sequence of messages sent during a conversation session, the Short-Term Memory SHALL contain all messages in the order they were sent, and the message count SHALL equal the number of messages sent.

**Validates: Requirements 2.1**

### Property 2: LTM Preference Storage Round-Trip

*For any* member preference (preferred pharmacy, plan type, cost sensitivity, mail-order preference, 90-day supply interest), storing the preference to Long-Term Memory and then retrieving it SHALL return the same preference value.

**Validates: Requirements 2.3**

### Property 3: Formulary Lookup Correctness

*For any* valid medication name in the synthetic data, the formulary_lookup tool SHALL return an entry for every available Benefit_Plan, and each entry SHALL contain tier placement, coverage status, quantity limits, and restrictions that match the corresponding formulary fixture data.

**Validates: Requirements 4.1**

### Property 4: Drug Interaction Detection Completeness

*For any* subset of medications from the synthetic data, the drug_interaction_checker tool SHALL return exactly the set of interactions present in the interactions fixture for all pairs in the subset, each with correct severity level and description. No false interactions SHALL be reported.

**Validates: Requirements 4.2**

### Property 5: Copay Calculation Correctness

*For any* valid medication and Benefit_Plan combination, the copay_calculator tool SHALL return a copay equal to the plan's tier_copays for the medication's tier, a coinsurance matching the plan's coinsurance_rate for that tier, and a mail-order 90-day cost that is less than or equal to 3× the retail 30-day cost.

**Validates: Requirements 4.3**

### Property 6: Prior Authorization Lookup Correctness

*For any* valid medication and Benefit_Plan combination, the prior_authorization_checker tool SHALL return a PA-required status matching the formulary entry. When PA is required, the response SHALL include a non-null timeline and documentation list.

**Validates: Requirements 4.4**

### Property 7: Step Therapy Evaluation Correctness

*For any* valid medication, member, and Benefit_Plan combination where step therapy is required, the step_therapy_checker tool SHALL return the preferred alternatives from the formulary entry. If the member's medication history contains any of those alternatives, the satisfied flag SHALL be true.

**Validates: Requirements 4.5**

### Property 8: Specialty Pharmacy Routing Completeness

*For any* medication classified as Specialty tier, the specialty_pharmacy_router tool SHALL return a pharmacy with fulfillment_type "specialty", including contact information, at least one shipping option, and patient support program availability. If biosimilar alternatives exist for the medication, they SHALL be included in the response.

**Validates: Requirements 4.6**

### Property 9: Mail-Order Cost Comparison Correctness

*For any* valid medication and Benefit_Plan combination, the mail_order_comparison tool SHALL return a savings_amount equal to (3 × retail_30day_cost) - mail_order_90day_cost, and the mail_order_90day_cost SHALL reflect the plan's mail_order_discount applied to the equivalent retail cost.

**Validates: Requirements 4.7**

### Property 10: Real-Time Benefit Check Correctness

*For any* valid medication and member combination, the realtime_benefit_check tool SHALL return an out-of-pocket cost consistent with the member's enrolled plan's copay structure, a formulary status matching the formulary entry, and if lower-cost alternatives exist (generic or biosimilar), they SHALL be included.

**Validates: Requirements 4.8**

### Property 11: Pharmacy Network Filtering and Sorting Invariant

*For any* member location and Benefit_Plan, the pharmacy_network_validator tool SHALL return only pharmacies with in-network or preferred status for that plan, and the results SHALL be sorted by ascending distance from the member's location.

**Validates: Requirements 4.9**

### Property 12: Formulary Data Completeness

*For any* medication in medications.json and any plan in plans.json, there SHALL exist a corresponding entry in formularies.json with tier, coverage status, quantity limits, step therapy, and prior authorization fields.

**Validates: Requirements 5.4**

### Property 13: Benefit Plan Ranking Invariant

*For any* medication and member combination, the benefit_comparison_engine tool SHALL return all available Benefit_Plans, and the plans SHALL be sorted by composite score in descending order. Each entry SHALL contain copay, tier, coverage requirements, mail-order savings, in-network pharmacy count, and savings program eligibility.

**Validates: Requirements 4.10, 8.1, 8.2**

### Property 14: Preference-Weighted Scoring

*For any* member with stored preferences and any set of Benefit_Plans, the composite score for a plan that aligns with the member's preferences (e.g., mail-order preference matching a plan with strong mail-order benefits) SHALL be higher than the score computed without preference weighting for that same plan.

**Validates: Requirements 8.4**

### Property 15: Adherence Score Range Invariant

*For any* member and Benefit_Plan combination, the computed Adherence_Score SHALL be an integer in the range [0, 100], and the response SHALL include factor breakdowns and a color classification (green for >80, yellow for 60-80, red for <60).

**Validates: Requirements 9.1**

### Property 16: Low Adherence Triggers Improvement Suggestions

*For any* member and Benefit_Plan combination where the Adherence_Score is below 60, the response SHALL include at least one specific improvement suggestion referencing actionable steps (mail-order switch, savings program enrollment, or step therapy exception).

**Validates: Requirements 9.4**

### Property 17: Simulated OCR Lookup Correctness

*For any* entry in the simulated OCR configuration mapping (image identifier → medication name), processing an image with that identifier SHALL extract the exact medication name from the mapping. For any image identifier not present in the mapping, the system SHALL return a "not recognized" result.

**Validates: Multi-Modal Image Upload**

### Property 18: Quick Action Prompt Passthrough

*For any* quick action in the configuration, clicking that action SHALL send a message to the agent whose text is exactly equal to the quick action's configured prompt string.

**Validates: Multi-Modal Quick Actions**

### Property 19: Audio Feedback Enabled/Disabled Invariant

*For any* audio cue event type, a sound effect SHALL be played if and only if audio feedback is enabled. When audio feedback is disabled, no sound SHALL be played regardless of the event type.

**Validates: Multi-Modal Audio Feedback**


## Error Handling

### Backend Error Handling

| Error Scenario | Handling Strategy |
|---|---|
| **AgentCore Runtime initialization failure** | Log descriptive error with context (agent name, config), exit with non-zero status code (Req 1.4) |
| **Tool invocation failure via Gateway** | Return structured error: `{tool_name, error_type, message}` (Req 3.4). Agent receives error and reports gracefully to user. |
| **Medication not found in fixtures** | Tool returns `{found: false, medication_name, message: "Medication not found in formulary"}`. Agent suggests checking spelling or listing available medications. |
| **Member not found** | API returns 404 with `{error: "member_not_found", member_id}`. Frontend shows member selector. |
| **Invalid session** | Create new session automatically, log warning. STM starts fresh; LTM still available for returning members. |
| **Memory read/write failure** | Log error, continue with degraded experience (no personalization). Emit `memory_operation` event with error state so frontend shows memory primitive in error state. |
| **Ambiguous user intent** | Agent asks clarifying question referencing available capabilities (Req 6.5). |
| **Drug interaction severity: severe** | Tool flags interaction prominently. Agent includes warning in response. Frontend renders red alert card. |

### Frontend Error Handling

| Error Scenario | Handling Strategy |
|---|---|
| **SSE connection lost** | Show reconnection indicator, auto-retry with exponential backoff (1s, 2s, 4s, max 30s). Pipeline freezes at last known state. |
| **Malformed SSE event** | Log to console, skip event, continue processing stream. |
| **API request failure** | Show toast notification with error message. Chat input remains enabled for retry. |
| **Missing card data fields** | Render card with available data, show placeholder for missing fields. |
| **Pipeline step error state** | Show step with red border and error icon. Execution detail card shows error message. |

### Event Stream Error Protocol

```typescript
interface ErrorEvent {
  type: 'error';
  timestamp: string;
  payload: {
    error_type: 'tool_failure' | 'memory_failure' | 'gateway_failure' | 'agent_error';
    tool_name?: string;
    message: string;
    recoverable: boolean;
  };
}
```

## Testing Strategy

### Testing Approach

This project uses a dual testing approach:
- **Property-based tests** for pharmacy domain tool logic (pure functions over synthetic data)
- **Unit tests** for specific examples, edge cases, and component rendering
- **Integration tests** for agent orchestration and SSE streaming
- **Smoke tests** for infrastructure setup and data fixture validation

### Backend Testing (Python)

**Property-Based Testing Library:** [Hypothesis](https://hypothesis.readthedocs.io/)

Each property-based test runs a minimum of 100 iterations and is tagged with the corresponding design property.

**Property Tests (Hypothesis):**

| Test | Property | Tag |
|---|---|---|
| `test_stm_message_accumulation` | Property 1 | Feature: agentcore-pharmacy-benefit-selection, Property 1: STM message accumulation invariant |
| `test_ltm_preference_roundtrip` | Property 2 | Feature: agentcore-pharmacy-benefit-selection, Property 2: LTM preference storage round-trip |
| `test_formulary_lookup_correctness` | Property 3 | Feature: agentcore-pharmacy-benefit-selection, Property 3: Formulary lookup correctness |
| `test_drug_interaction_completeness` | Property 4 | Feature: agentcore-pharmacy-benefit-selection, Property 4: Drug interaction detection completeness |
| `test_copay_calculation_correctness` | Property 5 | Feature: agentcore-pharmacy-benefit-selection, Property 5: Copay calculation correctness |
| `test_prior_auth_lookup_correctness` | Property 6 | Feature: agentcore-pharmacy-benefit-selection, Property 6: Prior authorization lookup correctness |
| `test_step_therapy_evaluation` | Property 7 | Feature: agentcore-pharmacy-benefit-selection, Property 7: Step therapy evaluation correctness |
| `test_specialty_routing_completeness` | Property 8 | Feature: agentcore-pharmacy-benefit-selection, Property 8: Specialty pharmacy routing completeness |
| `test_mail_order_cost_comparison` | Property 9 | Feature: agentcore-pharmacy-benefit-selection, Property 9: Mail-order cost comparison correctness |
| `test_rtbc_correctness` | Property 10 | Feature: agentcore-pharmacy-benefit-selection, Property 10: Real-time benefit check correctness |
| `test_pharmacy_network_filter_sort` | Property 11 | Feature: agentcore-pharmacy-benefit-selection, Property 11: Pharmacy network filtering and sorting invariant |
| `test_formulary_data_completeness` | Property 12 | Feature: agentcore-pharmacy-benefit-selection, Property 12: Formulary data completeness |
| `test_benefit_plan_ranking` | Property 13 | Feature: agentcore-pharmacy-benefit-selection, Property 13: Benefit plan ranking invariant |
| `test_preference_weighted_scoring` | Property 14 | Feature: agentcore-pharmacy-benefit-selection, Property 14: Preference-weighted scoring |
| `test_adherence_score_range` | Property 15 | Feature: agentcore-pharmacy-benefit-selection, Property 15: Adherence score range invariant |
| `test_low_adherence_suggestions` | Property 16 | Feature: agentcore-pharmacy-benefit-selection, Property 16: Low adherence triggers improvement suggestions |

**Hypothesis Strategy Notes:**
- Generators draw medication names, member IDs, and plan IDs from the synthetic fixture data using `st.sampled_from()`
- Location coordinates generated with `st.floats()` within reasonable US bounds
- Preference values generated with `st.fixed_dictionaries()` covering all preference types
- Message sequences generated with `st.lists(st.text(min_size=1))`

**Unit Tests (pytest):**

| Test | Validates |
|---|---|
| `test_app_initialization_failure_logging` | Req 1.4 — error logging and exit code on init failure |
| `test_gateway_error_response_format` | Req 3.4 — structured error response |
| `test_agent_clarifying_question` | Req 6.5 — ambiguous intent handling |
| `test_recommendation_includes_rationale` | Req 8.3 — rationale string present |
| `test_adherence_score_in_comparison` | Req 9.2 — adherence score included in comparison |

**Smoke Tests:**

| Test | Validates |
|---|---|
| `test_app_entrypoint_initializes` | Req 1.1, 1.2 |
| `test_system_prompt_configured` | Req 1.3 |
| `test_all_tools_registered` | Req 3.1, 3.3, 6.1 |
| `test_members_fixture_count` | Req 5.1 |
| `test_medications_fixture_count` | Req 5.2 |
| `test_plans_fixture_count` | Req 5.3 |
| `test_pharmacies_fixture_count` | Req 5.5 |
| `test_biosimilar_data_present` | Req 10.4 |
| `test_fhir_mapping_fields_exist` | Req 10.2 |
| `test_modular_tool_groups` | Req 10.1 |

**Integration Tests:**

| Test | Validates |
|---|---|
| `test_medication_inquiry_orchestration` | Req 6.2 — agent invokes correct tools for medication query |
| `test_comparison_orchestration` | Req 6.3 — agent invokes multiple tools for comparison |
| `test_specialty_orchestration` | Req 6.4 — agent invokes specialty routing tools |
| `test_session_summary_persisted` | Req 2.2 — LTM summary on session end |
| `test_ltm_retrieval_on_session_start` | Req 2.4 — LTM context provided to agent |
| `test_semantic_memory_storage` | Req 2.5 — semantic strategy stores medication interactions |
| `test_gateway_routing` | Req 3.2 — gateway routes to correct tool |
| `test_notification_service_interface` | Req 10.3 — notification service generates payloads |

### Frontend Testing (Vitest + React Testing Library)

**Component Tests:**

| Test | Validates |
|---|---|
| `test_chat_interface_renders_cards` | Req 7.1 — rich card responses render |
| `test_primitives_sidebar_state_transitions` | Req 7.2 — primitive activation visualization |
| `test_under_the_hood_activity_feed` | Req 7.3 — developer panel shows events |
| `test_benefit_comparison_card_rendering` | Req 7.4 — visual cards with charts |
| `test_pipeline_step_icons_and_labels` | Req 7.6 — pipeline infographic rendering |
| `test_execution_detail_card_expansion` | Req 7.7 — detail card expands on active step |
| `test_data_flow_lines_render` | Req 7.8 — animated data flow lines |
| `test_adherence_gauge_color_coding` | Req 9.3 — gauge color matches score range |

### Project Structure

```
agentcore-pharmacy-benefit-selection/
├── backend/
│   ├── app.py                      # BedrockAgentCoreApp entrypoint
│   ├── agent.py                    # Pharmacy_Benefit_Agent setup
│   ├── events.py                   # SSE event emitter
│   ├── recommendation.py           # Scoring and adherence logic
│   ├── memory.py                   # AgentCore Memory wrapper
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── formulary.py            # formulary_lookup
│   │   ├── interactions.py         # drug_interaction_checker
│   │   ├── cost.py                 # copay_calculator, mail_order_comparison
│   │   ├── authorization.py        # prior_authorization_checker, step_therapy_checker
│   │   ├── pharmacy.py             # pharmacy_network_validator, specialty_pharmacy_router
│   │   ├── benefit.py              # benefit_comparison_engine, realtime_benefit_check
│   │   └── adherence.py            # adherence scoring
│   ├── data/
│   │   ├── members.json
│   │   ├── medications.json
│   │   ├── plans.json
│   │   ├── formularies.json
│   │   ├── pharmacies.json
│   │   └── interactions.json
│   ├── models.py                   # Dataclass definitions
│   ├── fhir_adapter.py             # FHIR conversion interface
│   ├── notifications.py            # Notification service interface
│   └── tests/
│       ├── test_tools_property.py  # Hypothesis property tests
│       ├── test_tools_unit.py      # Unit tests
│       ├── test_smoke.py           # Smoke tests
│       └── test_integration.py     # Integration tests
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   │   ├── DashboardLayout.tsx
│   │   │   ├── ChatPanel.tsx
│   │   │   ├── ChatInput.tsx
│   │   │   ├── MessageList.tsx
│   │   │   ├── VoiceInput.tsx             # Microphone button with Web Speech API
│   │   │   ├── VoiceOutput.tsx            # TTS speaker button per message
│   │   │   ├── ImageUpload.tsx            # Drag-and-drop image upload for prescriptions/insurance cards
│   │   │   ├── ChartExport.tsx            # Export button for visual charts (PNG/SVG)
│   │   │   ├── QRCodeCard.tsx             # QR code generator for pharmacy locations
│   │   │   ├── WorkflowPipeline.tsx
│   │   │   ├── PipelineStep.tsx
│   │   │   ├── DataFlowLine.tsx
│   │   │   ├── ExecutionDetailCard.tsx
│   │   │   ├── PrimitivesSidebar.tsx
│   │   │   ├── PrimitiveCard.tsx
│   │   │   ├── UnderTheHoodPanel.tsx
│   │   │   ├── ActivityFeed.tsx
│   │   │   └── cards/
│   │   │       ├── BenefitComparisonCard.tsx
│   │   │       ├── CostBreakdownCard.tsx
│   │   │       ├── PharmacyCard.tsx
│   │   │       ├── MedicationCard.tsx
│   │   │       ├── AdherenceGauge.tsx
│   │   │       ├── MemberProfileCard.tsx
│   │   │       ├── RecommendationCard.tsx
│   │   │       └── StepTherapyCard.tsx
│   │   ├── hooks/
│   │   │   ├── useSSEStream.ts
│   │   │   ├── usePipelineState.ts
│   │   │   ├── useVoiceInput.ts
│   │   │   ├── useTextToSpeech.ts
│   │   │   ├── useAudioFeedback.ts
│   │   │   ├── useImageUpload.ts
│   │   │   ├── useImageAnalysis.ts        # Bedrock multi-modal image analysis
│   │   │   ├── useChartExport.ts          # PNG/SVG chart export
│   │   │   ├── useQRCode.ts              # QR code generation
│   │   │   └── useExport.ts
│   │   ├── types/
│   │   │   └── index.ts
│   │   └── styles/
│   │       └── globals.css         # Tailwind + glass-morphism + gradients
│   ├── package.json
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── vite.config.ts
└── README.md
```


## Multi-Modal Frontend Capabilities

This section describes the enhanced multi-modal input and output capabilities that elevate the demo beyond a text-only chat interface. These features make the demo accessible, presentation-ready, and visually compelling for both business and technical audiences.

### Voice Input (Speech-to-Text)

A microphone button integrated into `ChatInput` uses the Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) for browser-native voice-to-text. Members can speak pharmacy questions naturally (e.g., "What's the cheapest plan for my Atorvastatin?").

**Behavior:**
- Clicking the microphone button starts listening; a pulsing animation indicates active recording
- The transcribed text appears in the chat input field in real-time (`interimResults: true`)
- The member reviews the transcript and presses Enter to send (no auto-send)
- Falls back gracefully with a tooltip ("Voice input not supported in this browser") if the API is unavailable
- Language is set to `en-US`, `continuous: false` for single-utterance capture

**Component:** `VoiceInput.tsx`
**Hook:** `useVoiceInput.ts`

### Voice Output (Text-to-Speech)

A speaker icon button rendered on each assistant message bubble uses the Web Speech API (`SpeechSynthesis`) to read agent responses aloud.

**Behavior:**
- Clicking the speaker icon starts TTS playback of that message's text content
- A playing/stop toggle replaces the speaker icon during playback
- Only one message can be spoken at a time — starting a new one cancels the previous
- The backend emits a `voice_ready` SSE event when a complete response is available for TTS, containing the full text and language code
- Useful for accessibility (screen-reader alternative) and live demo presentations where the audience should hear the agent's response

**Component:** `VoiceOutput.tsx`
**Hook:** `useTextToSpeech.ts`

### Image Upload for Prescription/Insurance Card

An image upload button in `ChatInput` accepts photos of prescription labels or insurance cards. The frontend sends the base64-encoded image to the backend `POST /api/analyze-image` endpoint.

**Processing Pipeline:**
1. User uploads an image via drag-and-drop or file picker (`accept: image/*`)
2. Frontend displays a preview thumbnail and a processing spinner
3. Frontend sends `{ image: base64_string, type: "prescription" | "insurance_card" }` to the backend
4. Backend invokes Amazon Bedrock Claude 3.5 Sonnet with a multi-modal prompt that includes the image
5. Bedrock extracts structured data: medication names, dosages, member IDs, plan information
6. Backend returns an `ImageAnalysisResult` to the frontend
7. Extracted data auto-populates the chat context — medication names are inserted as chips/tags above the input, and the agent is informed of the extracted context

**Fallback:** When Bedrock is not configured, the backend falls back to the existing simulated OCR lookup table (`data/ocr-medications.json`) for demo purposes.

**Component:** `ImageUpload.tsx`
**Hook:** `useImageAnalysis.ts` (calls `/api/analyze-image`), `useImageUpload.ts` (file handling)

```typescript
// Image Analysis Hook
interface UseImageAnalysis {
  isAnalyzing: boolean;
  result: ImageAnalysisResult | null;
  error: string | null;
  analyzeImage: (imageData: string, type: 'prescription' | 'insurance_card') => Promise<void>;
  reset: () => void;
}
```

### Visual Chart Export

An export button available on benefit comparison cards, cost breakdown charts, and adherence gauges allows users to export visual content as PNG or SVG images for sharing or embedding in reports.

**Behavior:**
- A small download icon appears on hover over exportable card components
- Clicking opens a dropdown: "Export as PNG" / "Export as SVG"
- Uses `html2canvas` for rasterized PNG capture and a DOM-to-SVG serializer for vector export
- Exported images include the demo branding (logo watermark, dark theme preserved)
- Shows a brief generating indicator, then triggers a browser download

**Component:** `ChartExport.tsx`
**Hook:** `useChartExport.ts`

```typescript
interface UseChartExport {
  isExporting: boolean;
  exportAsPng: (elementRef: React.RefObject<HTMLElement>, filename: string) => Promise<void>;
  exportAsSvg: (elementRef: React.RefObject<HTMLElement>, filename: string) => Promise<void>;
}
```

### QR Code Generation

QR codes are generated for pharmacy locations (linking to Google Maps) and for medication information summaries that can be scanned on mobile devices.

**Use Cases:**
- **Pharmacy Location QR:** Each `PharmacyCard` includes a QR code that encodes a Google Maps URL (`https://maps.google.com/?q={lat},{lon}`) for the pharmacy's coordinates. Scanning opens directions on a mobile device.
- **Medication Summary QR:** Each `MedicationCard` includes a QR code encoding a compact JSON summary of the medication info (name, tier, copay, alternatives). Useful for sharing medication details quickly.

**Implementation:**
- Uses the `qrcode.react` library for client-side QR code rendering as SVG
- QR codes are rendered inline within the card components at a compact size (80×80px default)
- A "tap to enlarge" interaction shows a modal with a larger QR code for easier scanning

**Component:** `QRCodeCard.tsx`
**Hook:** `useQRCode.ts`

```typescript
interface QRCodeCardProps {
  data: string;              // URL or JSON string to encode
  size?: number;             // Default 80
  label?: string;            // e.g., "Scan for directions"
  variant: 'pharmacy' | 'medication';
}
```

### Updated Multi-Modal Component Descriptions

| Component | File | Description |
|---|---|---|
| VoiceInput | `VoiceInput.tsx` | Microphone button with Web Speech API for speech-to-text |
| VoiceOutput | `VoiceOutput.tsx` | TTS speaker button per assistant message using SpeechSynthesis |
| ImageUpload | `ImageUpload.tsx` | Drag-and-drop image upload for prescription labels and insurance cards |
| ChartExport | `ChartExport.tsx` | Export button for benefit comparison charts, cost breakdowns, adherence gauges as PNG/SVG |
| QRCodeCard | `QRCodeCard.tsx` | QR code generator for pharmacy locations (Google Maps) and medication summaries |

### Multi-Modal Data Flow

```mermaid
graph LR
    subgraph Input["Multi-Modal Input"]
        Voice[🎤 Voice Input<br/>Web Speech API]
        Text[⌨️ Text Input]
        Image[📷 Image Upload<br/>Prescription / Insurance Card]
    end

    subgraph Processing["Backend Processing"]
        Chat[Chat Pipeline]
        Bedrock[Amazon Bedrock<br/>Claude 3.5 Sonnet<br/>Multi-Modal]
    end

    subgraph Output["Multi-Modal Output"]
        TTS[🔊 Voice Output<br/>SpeechSynthesis]
        Cards[📊 Rich Cards]
        Charts[📈 Chart Export<br/>PNG / SVG]
        QR[📱 QR Codes<br/>Pharmacy / Medication]
    end

    Voice -->|Transcribed text| Chat
    Text --> Chat
    Image -->|base64| Bedrock
    Bedrock -->|ImageAnalysisResult| Chat
    Chat -->|SSE stream| TTS
    Chat -->|SSE card_data| Cards
    Cards --> Charts
    Cards --> QR
```


## Kiro Powers and AWS MCP Integration

This section describes how the demo leverages Kiro Powers and AWS MCP Servers throughout the development, deployment, and operational lifecycle.

### Kiro Powers Used During Development

| Kiro Power | Purpose | Lifecycle Phase |
|---|---|---|
| **aws-agentcore** | AgentCore Runtime management (`manage_agentcore_runtime`), Memory resource creation (`manage_agentcore_memory`), Gateway configuration (`manage_agentcore_gateway`), and deployment orchestration | Development, Deployment |
| **strands** | Building the Strands Agent SDK-based Pharmacy_Benefit_Agent, tool registration with `@tool` decorator, agent orchestration patterns, system prompt design | Development |
| **aws-observability** | CloudWatch monitoring of the deployed agent — log analysis, metrics dashboards, traces, and alarms for agent performance and error tracking | Monitoring |

#### aws-agentcore Power

The `aws-agentcore` power provides MCP tools that guide the infrastructure setup for the demo:

- **`manage_agentcore_runtime`** — Creates and configures the AgentCore Runtime that hosts the Pharmacy_Benefit_Agent. Used to set up the runtime environment, configure model access (Claude 3.5 Sonnet), and manage deployment lifecycle.
- **`manage_agentcore_memory`** — Creates Memory resources with STM and LTM strategies (summary, user_preference, semantic). Configures memory retention policies and retrieval parameters.
- **`manage_agentcore_gateway`** — Configures the MCP Gateway that exposes the 10 pharmacy tools as MCP-compliant endpoints. Sets up Lambda target routing, OAuth2 authentication via Cognito, and rate limiting.

#### strands Power

The `strands` power assists in building the agent:

- Agent initialization with system prompt and tool registration
- Multi-step reasoning patterns for pharmacy benefit orchestration
- Tool-use patterns: sequential tool chains, parallel tool invocation, conditional branching
- Event emission hooks for SSE streaming to the frontend

#### aws-observability Power

The `aws-observability` power enables production monitoring:

- CloudWatch log group configuration for agent execution logs
- Custom metrics for tool execution latency, memory operation duration, and agent response time
- Distributed traces for end-to-end request flows (frontend → agent → gateway → tools)
- Alarms for error rate thresholds and latency SLA violations

### AWS MCP Servers Used in the Architecture

| AWS MCP Server | Role | Lifecycle Phase |
|---|---|---|
| **awslabs.aws-documentation-mcp-server** | Documentation lookup for AgentCore, Bedrock, Lambda, and Strands SDK APIs during development | Development |
| **awslabs.cloudwatch-mcp-server** | Monitoring agent runtime metrics, tool execution latency, error rates, and memory operation performance in production | Monitoring |
| **awslabs.cloudwatch-applicationsignals-mcp-server** | Distributed tracing of agent → gateway → tool call chains for performance analysis and debugging | Monitoring |
| **awslabs.cloudtrail-mcp-server** | Security auditing of agent API calls, IAM access patterns, and Bedrock model invocations | Security |
| **awslabs.bedrock-kb-retrieval-mcp-server** | Future iteration: connect the agent to a Bedrock Knowledge Base containing real formulary documentation (PDLs, drug monographs) | Future |
| **awslabs.iam-mcp-server** | Managing IAM roles and policies for the agent runtime, gateway Lambda execution roles, and Bedrock model access policies | Deployment, Security |

### Lifecycle Mapping

```mermaid
graph TB
    subgraph Development["🔨 Development Phase"]
        P1[aws-agentcore power<br/>Runtime + Memory + Gateway setup]
        P2[strands power<br/>Agent + Tools + Orchestration]
        M1[aws-documentation-mcp-server<br/>API reference lookup]
    end

    subgraph Deployment["🚀 Deployment Phase"]
        P1D[aws-agentcore power<br/>Deploy runtime + configure gateway]
        M6[iam-mcp-server<br/>IAM roles + policies]
    end

    subgraph Monitoring["📊 Monitoring Phase"]
        P3[aws-observability power<br/>Logs + Metrics + Alarms]
        M2[cloudwatch-mcp-server<br/>Runtime metrics + latency]
        M3[applicationsignals-mcp-server<br/>Distributed tracing]
    end

    subgraph Security["🔒 Security Phase"]
        M4[cloudtrail-mcp-server<br/>API audit trail]
        M6S[iam-mcp-server<br/>Access review]
    end

    subgraph Future["🔮 Future"]
        M5[bedrock-kb-retrieval-mcp-server<br/>Real formulary knowledge base]
    end

    Development --> Deployment --> Monitoring
    Deployment --> Security
    Monitoring --> Future
```

### Integration Points

The Kiro Powers and MCP Servers integrate at these key points in the demo architecture:

1. **Agent Runtime Setup** — `aws-agentcore` power creates the runtime, registers the agent, and configures model access. The `iam-mcp-server` ensures least-privilege IAM roles.
2. **Gateway Configuration** — `aws-agentcore` power configures MCP endpoints for each of the 10 pharmacy tools, routing to Lambda targets. Cognito OAuth2 is configured for gateway authentication.
3. **Tool Development** — `strands` power guides `@tool` decorator usage, input/output schema definition, and agent orchestration patterns. `aws-documentation-mcp-server` provides API references.
4. **Production Monitoring** — `aws-observability` power + `cloudwatch-mcp-server` provide real-time dashboards. `applicationsignals-mcp-server` enables end-to-end trace analysis.
5. **Security Auditing** — `cloudtrail-mcp-server` tracks all API calls. `iam-mcp-server` reviews and tightens access policies post-deployment.

