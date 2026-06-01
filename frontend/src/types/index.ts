// =============================================================================
// ureka — Core TypeScript Type Definitions
// =============================================================================

// ── API Response ───────────────────────────────────────────────────────────

export interface ApiResponse<T = unknown> {
  code: number;
  message: string;
  data: T | null;
}

// ── User ───────────────────────────────────────────────────────────────────

export interface User {
  id: string;
  username: string;
  email: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface UserPreferences {
  id: string;
  user_id: string;
  theme: "light" | "dark" | "auto";
  language: string;
  // Chat 配置
  chat_provider: string;
  chat_api_key: string;
  chat_base_url: string;
  chat_model: string;
  // Embedding 配置
  embed_provider: string;
  embed_api_key: string;
  embed_base_url: string;
  embed_model: string;
  // 其他
  daily_discovery_enabled: boolean;
}

export interface AIProvider {
  name: string;
  label: string;
  default_chat_model: string;
  default_embed_model: string;
  embed_dimension: number;
}

// ── API Key ────────────────────────────────────────────────────────────────

export interface ApiKey {
  id: string;
  name: string;
  prefix: string;
  last_used_at: string | null;
  expires_at: string | null;
  is_active: boolean;
  created_at: string;
}

export interface ApiKeyCreateResponse extends ApiKey {
  full_key: string; // Only returned once on creation
}

// ── Note ───────────────────────────────────────────────────────────────────

export interface Note {
  id: string;
  title: string;
  content: string;
  excerpt: string;
  word_count: number;
  is_pinned: boolean;
  is_archived: boolean;
  is_indexed: boolean;
  indexing_status: "indexed" | "pending" | "failed" | "not_indexed";
  indexing_error: string | null;
  category_id: string | null;
  tags: Tag[];
  links: NoteLink[];
  created_at: string;
  updated_at: string;
}

export interface NoteListResponse {
  items: Note[];
  total: number;
  page: number;
  page_size: number;
}

// ── Tag ────────────────────────────────────────────────────────────────────

export interface Tag {
  id: string;
  name: string;
  color: string;
  description: string | null;
  note_count?: number;
}

// ── Category ───────────────────────────────────────────────────────────────

export interface Category {
  id: string;
  name: string;
  parent_id: string | null;
  sort_order: number;
  children: Category[];
}

// ── Note Link ──────────────────────────────────────────────────────────────

export interface NoteLink {
  id: string;
  source_note_id: string;
  target_note_id: string;
  target_title: string;
  link_type: "direct" | "ai_suggested";
}

// ── Daily Note ─────────────────────────────────────────────────────────────

export interface DailyNote {
  id: string;
  date: string;
  content: string;
  mood: string | null;
  ai_summary: string | null;
  created_at: string;
  updated_at: string;
}

// ── Attachment ─────────────────────────────────────────────────────────────

export interface Attachment {
  id: string;
  filename: string;
  original_name: string;
  mime_type: string;
  size: number;
  note_id: string | null;
  md5_hash: string;
  created_at: string;
}

// ── Daily Calendar ─────────────────────────────────────────────────────────

export interface CalendarResponse {
  dates: string[];
}

// ── Discovery ──────────────────────────────────────────────────────────────

export interface RediscoverItem {
  id: string;
  title: string;
  excerpt: string;
  word_count: number;
  tags: Tag[];
  forgotten_days: number;
  score: number;
  reason: string;
  created_at: string;
  updated_at: string;
}

export interface ResonateItem {
  id: string;
  title: string;
  excerpt: string;
  word_count: number;
  similarity_score: number;
  created_at: string;
  updated_at: string;
}

export interface RandomEncounterItem {
  id: string;
  title: string;
  excerpt: string;
  quote: string;
  word_count: number;
  tags: Tag[];
  forgotten_days: number;
  created_at: string;
  updated_at: string;
}

// ── Chat ───────────────────────────────────────────────────────────────────

export interface ChatSession {
  id: string;
  title: string;
  model: string;
  message_count: number;
  created_at: string;
  updated_at: string;
}

export interface ChatMessage {
  id: string;
  session_id: string;
  role: "user" | "assistant" | "system";
  content: string;
  references: ChatReference[] | null;
  token_count: number;
  created_at: string;
}

export interface ChatReference {
  note_id: string;
  title: string;
  excerpt: string;
  similarity: number;
}

export interface ChatMessageListResponse {
  items: ChatMessage[];
  total: number;
  page: number;
  page_size: number;
}

// ── Graph ──────────────────────────────────────────────────────────────────

export interface GraphNode {
  note_id: string;
  title: string;
  is_archived: boolean;
  degree: number;
  tags: Tag[];
}

export interface GraphEdge {
  source: string;
  target: string;
  type: "explicit" | "semantic";
  weight: number;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

// ── Pagination ─────────────────────────────────────────────────────────────

export interface PaginationParams {
  page?: number;
  page_size?: number;
  sort?: string;
}
