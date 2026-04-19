// ============================================================================
// SSE Event Types — matches backend events.py
// ============================================================================

export type SSEEventType =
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

export interface SSEEvent {
  type: SSEEventType;
  timestamp: number;
  payload: Record<string, unknown>;
}

export interface WorkflowStepEvent {
  step_id: string;
  step_name: string;
  state: 'idle' | 'active' | 'completed' | 'error';
  primitive: string;
  tool_name?: string;
  input?: Record<string, unknown>;
  output?: Record<string, unknown>;
  icon: string;
  duration_ms?: number;
}

export interface PrimitiveEvent {
  primitive: 'runtime' | 'memory' | 'gateway' | 'tools' | 'strands_sdk' | 'app';
  state: 'idle' | 'active' | 'processing';
  detail?: string;
}

export interface ToolCallEvent {
  tool_name: string;
  input: Record<string, unknown>;
  output: Record<string, unknown>;
  duration_ms: number;
  gateway_route: string;
}

export interface MemoryEvent {
  operation: 'read' | 'write';
  memory_type: 'stm' | 'ltm';
  strategy?: 'summary' | 'user_preference' | 'semantic';
  data_summary: string;
}

export interface GatewayEvent {
  tool_name: string;
  route: string;
}

export interface AgentResponseEvent {
  text: string;
  is_partial: boolean;
}

export interface DataFlowEvent {
  source_step: string;
  target_step: string;
  data_label: string;
  data_preview?: Record<string, unknown>;
}

export interface CardDataEvent {
  card_type: CardType;
  payload: Record<string, unknown>;
}

export type CardType =
  | 'benefit_comparison'
  | 'cost_breakdown'
  | 'pharmacy_map'
  | 'medication_info'
  | 'adherence_gauge'
  | 'member_profile'
  | 'recommendation'
  | 'specialty_routing'
  | 'step_therapy';

export interface AudioCueEvent {
  cue_type: 'step_active' | 'step_complete' | 'primitive_active' | 'recommendation_ready' | 'error';
  step_id?: string;
}

export interface VoiceReadyEvent {
  message_id: string;
  text: string;
  language: string;
}

// ============================================================================
// Application State
// ============================================================================

export interface AppState {
  sessionId: string;
  memberId: string | null;
  members: MemberSummary[];
  messages: ChatMessage[];
  isStreaming: boolean;
  pipelineSteps: PipelineStepState[];
  dataFlows: DataFlowState[];
  primitives: PrimitiveState[];
  activityFeed: ActivityEntry[];
  activeCards: CardData[];
  multiModal: MultiModalState;
}

export interface MultiModalState {
  voiceInput: VoiceInputState;
  tts: TextToSpeechState;
  audioFeedback: AudioFeedbackState;
  imageUpload: ImageUploadState;
  quickActions: QuickAction[];
  export: { isExporting: boolean; lastExportUrl?: string };
}

// ============================================================================
// Pipeline
// ============================================================================

export interface PipelineStepConfig {
  id: string;
  name: string;
  icon: string;
  primitive: string;
}

export interface PipelineStepState {
  id: string;
  name: string;
  icon: string;
  state: 'idle' | 'active' | 'completed' | 'error';
  primitive: string;
  executionDetail?: ExecutionDetail;
  durationMs?: number;
}

export interface ExecutionDetail {
  primitive: string;
  toolName: string;
  input: Record<string, unknown>;
  output: Record<string, unknown>;
}

export interface DataFlowState {
  sourceStep: string;
  targetStep: string;
  dataLabel: string;
  dataPreview?: Record<string, unknown>;
}

// ============================================================================
// Primitives
// ============================================================================

export interface PrimitiveState {
  id: string;
  name: string;
  state: 'idle' | 'active' | 'processing';
  detail?: string;
  activationCount: number;
  lastActivated?: string;
}

// ============================================================================
// Chat
// ============================================================================

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  cards?: CardData[];
  timestamp: string;
}

export interface CardData {
  type: string;
  payload: Record<string, unknown>;
}

// ============================================================================
// Activity Feed
// ============================================================================

export interface ActivityEntry {
  id: string;
  timestamp: number;
  type: SSEEventType;
  title: string;
  detail: string;
  primitive?: string;
}

// ============================================================================
// Members
// ============================================================================

export interface MemberSummary {
  member_id: string;
  name: string;
  plan_id: string;
  medications: string[];
}

// ============================================================================
// Quick Actions
// ============================================================================

export interface QuickAction {
  id: string;
  label: string;
  icon: string;
  prompt: string;
}

// ============================================================================
// Multi-Modal
// ============================================================================

export interface VoiceInputState {
  isListening: boolean;
  transcript: string;
  supported: boolean;
  error?: string;
}

export interface TextToSpeechState {
  isSpeaking: boolean;
  enabled: boolean;
  currentMessageId?: string;
}

export interface AudioFeedbackState {
  enabled: boolean;
  volume: number;
}

export interface ImageUploadState {
  isProcessing: boolean;
  lastExtractedMedication?: string;
  previewUrl?: string;
}

export interface ImageAnalysisResult {
  extracted_medications: string[];
  extracted_member_id?: string;
  extracted_plan_info?: string;
  confidence: number;
  raw_text: string;
}

export interface MultiModalInput {
  type: 'text' | 'voice' | 'image';
  content: string;
  imageData?: string;
  imageAnalysis?: ImageAnalysisResult;
}

export interface ExportOptions {
  format: 'pdf' | 'image';
  content: 'comparison' | 'recommendation' | 'full_session';
}

export interface SimulatedOCRConfig {
  recognizedImages: Record<string, string>;
  confidence: number;
}
