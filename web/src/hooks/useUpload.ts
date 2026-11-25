import { useCallback, useState } from 'react'
import { uploadDocument, validateFile } from '../services/ingestService'
import type { UploadedDocument } from '../types/ingest'

interface UseUploadResult {
  documents: UploadedDocument[]
  isUploading: boolean
  error: string | null
  notice: string | null
  upload: (file: File) => Promise<void>
  dismiss: () => void
}

export function useUpload(): UseUploadResult {
  const [documents, setDocuments] = useState<UploadedDocument[]>([])
  const [isUploading, setIsUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [notice, setNotice] = useState<string | null>(null)

  const upload = useCallback(async (file: File) => {
    setError(null)
    setNotice(null)

    const problem = validateFile(file)
    if (problem) {
      setError(problem)
      return
    }

    setIsUploading(true)
    try {
      const result = await uploadDocument(file)
      setDocuments((prev) => [
        ...prev,
        { id: result.document_id, name: file.name, chunks: result.chunks },
      ])
      setNotice(`Indexed "${file.name}" (${result.chunks} chunks). You can ask about it now.`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed.')
    } finally {
      setIsUploading(false)
    }
  }, [])

  const dismiss = useCallback(() => {
    setError(null)
    setNotice(null)
  }, [])

  return { documents, isUploading, error, notice, upload, dismiss }
}
