// Mirrors .claude/skills/rag-architecture/api-contract.md

export interface Source {
  source: string
  page: number | null
  snippet: string
}

export interface ChatRequest {
  question: string
  top_k?: number
}

export interface ChatResponse {
  answer: string
  sources: Source[]
}

export type ChatRole = 'user' | 'assistant'

export interface ChatMessage {
  id: string
  role: ChatRole
  content: string
  sources?: Source[]
}
