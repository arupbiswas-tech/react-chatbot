import { useRef } from 'react'
import type { ChangeEvent } from 'react'
import AttachFileIcon from '@mui/icons-material/AttachFile'
import { IconButton, Tooltip } from '@mui/material'
import { ACCEPTED_EXTENSIONS } from '../services/ingestService'

interface UploadButtonProps {
  disabled: boolean
  onSelect: (file: File) => void
}

export default function UploadButton({ disabled, onSelect }: UploadButtonProps) {
  const inputRef = useRef<HTMLInputElement>(null)

  const handleChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (file) onSelect(file)
    // Reset so selecting the same file again still triggers onChange
    event.target.value = ''
  }

  return (
    <>
      <input
        ref={inputRef}
        type="file"
        hidden
        accept={ACCEPTED_EXTENSIONS.join(',')}
        aria-label="Choose a document to upload"
        onChange={handleChange}
      />
      <Tooltip title="Upload a PDF or text file">
        {/* span lets the tooltip work while the button is disabled */}
        <span>
          <IconButton
            color="primary"
            aria-label="Upload document"
            disabled={disabled}
            onClick={() => inputRef.current?.click()}
          >
            <AttachFileIcon />
          </IconButton>
        </span>
      </Tooltip>
    </>
  )
}
