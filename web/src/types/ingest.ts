// Mirrors .claude/skills/rag-architecture/api-contract.md (POST /ingest)

export interface IngestResponse {
  document_id: string
  chunks: number
}

/** A document indexed during this browser session (UI state only). */
export interface UploadedDocument {
  id: string
  name: string
  chunks: number
}
