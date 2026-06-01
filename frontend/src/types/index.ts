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
  default_ai_model: string;
  daily_discovery_enabled: boolean;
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

// ── Pagination ─────────────────────────────────────────────────────────────

export interface PaginationParams {
  page?: number;
  page_size?: number;
  sort?: string;
}
