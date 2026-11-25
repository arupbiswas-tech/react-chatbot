import type { IngestResponse } from '../types/ingest'
import { USE_MOCK, apiRequest, delay } from './api'

// Keep in sync with max_upload_mb in api/app/core/config.py
export const MAX_UPLOAD_MB = 10
export const ACCEPTED_EXTENSIONS = ['.pdf', '.txt']

const MOCK_DELAY_MS = 1500

/** Returns an error message, or null when the file is acceptable. */
export function validateFile(file: File): string | null {
  const name = file.name.toLowerCase()
  if (!ACCEPTED_EXTENSIONS.some((ext) => name.endsWith(ext))) {
    return 'Only .pdf and .txt files are supported.'
  }
  if (file.size > MAX_UPLOAD_MB * 1024 * 1024) {
    return `File exceeds the ${MAX_UPLOAD_MB} MB limit.`
  }
  return null
}

async function mockIngest(): Promise<IngestResponse> {
  await delay(MOCK_DELAY_MS)
  return { document_id: crypto.randomUUID(), chunks: 12 }
}

function realIngest(file: File): Promise<IngestResponse> {
  const body = new FormData()
  body.append('file', file)
  // No Content-Type header: the browser sets the multipart boundary itself.
  return apiRequest<IngestResponse>('/ingest', { method: 'POST', body })
}

export function uploadDocument(file: File): Promise<IngestResponse> {
  return USE_MOCK ? mockIngest() : realIngest(file)
}
