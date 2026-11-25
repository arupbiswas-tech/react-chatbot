import { describe, expect, it } from 'vitest'
import { MAX_UPLOAD_MB, validateFile } from './ingestService'

function fileOfSize(name: string, bytes: number): File {
  return new File([new Uint8Array(bytes)], name)
}

describe('validateFile', () => {
  it('accepts a PDF', () => {
    expect(validateFile(fileOfSize('report.pdf', 1024))).toBeNull()
  })

  it('accepts a text file', () => {
    expect(validateFile(fileOfSize('notes.txt', 10))).toBeNull()
  })

  it('treats the extension case-insensitively', () => {
    expect(validateFile(fileOfSize('REPORT.PDF', 1024))).toBeNull()
  })

  it('rejects unsupported file types', () => {
    expect(validateFile(fileOfSize('report.docx', 1024))).toBe(
      'Only .pdf and .txt files are supported.',
    )
  })

  it('rejects files over the size limit', () => {
    const tooBig = fileOfSize('big.pdf', MAX_UPLOAD_MB * 1024 * 1024 + 1)

    expect(validateFile(tooBig)).toBe(`File exceeds the ${MAX_UPLOAD_MB} MB limit.`)
  })

  it('accepts a file exactly at the size limit', () => {
    const atLimit = fileOfSize('limit.pdf', MAX_UPLOAD_MB * 1024 * 1024)

    expect(validateFile(atLimit)).toBeNull()
  })
})
