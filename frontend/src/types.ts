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

export interface TranscriptTopicFinding {
  topic_id: string;
  label: string;
  concern: boolean;
  evidence: string;
  discussed: boolean;
}

export interface TranscriptScreening {
  topics: TranscriptTopicFinding[];
  concern_count: number;
  topics_discussed: number;
  screen_positive: boolean;
  suicide_risk_flag: boolean;
  passive_suicidal_thoughts: boolean;
  active_suicidal_ideation: boolean;
  items_with_evidence: number;
  estimate_confidence: "low" | "medium" | "high";
}

export interface RiskAnalysis {
  session_id: string;
  screening: TranscriptScreening;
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
