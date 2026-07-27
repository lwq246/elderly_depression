export type RiskLevel = "low" | "moderate" | "elevated";

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export type TopicStatus = "not_discussed" | "partial" | "discussed";

export interface TopicCoverage {
  topic_id: string;
  label: string;
  status: TopicStatus;
}

export interface LocaleOption {
  code: string;
  label: string;
}

export interface ConversationStart {
  session_id: string;
  locale: string;
  greeting: string;
  disclaimer: string;
  topic_coverage: TopicCoverage[];
}

export interface ConversationTurn {
  session_id: string;
  reply: string;
  turn_count: number;
  ready_for_analysis: boolean;
  topic_coverage: TopicCoverage[];
}

export interface RiskIndicator {
  domain: "emotional" | "behavioural" | "physical" | "elderly_specific";
  indicator: string;
  present: boolean;
  observation: string;
  severity: "none" | "mild" | "moderate" | "notable";
}

export interface Phq9ItemEstimate {
  item: number;
  label: string;
  score: number;
  evidence: string;
  discussed: boolean;
}

export interface GdsItemEstimate {
  item: number;
  label: string;
  concern: boolean;
  evidence: string;
  discussed: boolean;
}

export type Phq9SeverityBand =
  | "minimal"
  | "mild"
  | "moderate"
  | "moderately_severe"
  | "severe";

export interface InstrumentScreening {
  gds15_total: number;
  gds15_screen_positive: boolean;
  phq9_total: number;
  phq9_screen_positive: boolean;
  phq9_severity_band: Phq9SeverityBand;
  suicide_risk_flag: boolean;
  phq9_items: Phq9ItemEstimate[];
  gds_items: GdsItemEstimate[];
  items_with_evidence: number;
  estimate_confidence: "low" | "medium" | "high";
}

export interface RiskAnalysis {
  session_id: string;
  screening: InstrumentScreening;
  risk_score: number;
  risk_level: RiskLevel;
  explanation: string;
  recommendation: string;
  summary: string;
  indicators: RiskIndicator[];
  recommended_actions: string[];
  disclaimer: string;
}

export interface SessionSummary {
  session_id: string;
  turn_count: number;
  created_at: string;
  has_analysis: boolean;
  risk_level: RiskLevel | null;
}
