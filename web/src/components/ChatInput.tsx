import { useState } from 'react'
import type { KeyboardEvent } from 'react'
import SendIcon from '@mui/icons-material/Send'
import { Box, IconButton, TextField } from '@mui/material'

interface ChatInputProps {
  disabled: boolean
  onSend: (question: string) => void
}

export default function ChatInput({ disabled, onSend }: ChatInputProps) {
  const [value, setValue] = useState('')

  const submit = () => {
    const trimmed = value.trim()
    if (!trimmed || disabled) return
    onSend(trimmed)
    setValue('')
  }

  const handleKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      submit()
    }
  }

  return (
    <Box sx={{ display: 'flex', alignItems: 'flex-end', gap: 1, p: 2, borderTop: 1, borderColor: 'divider' }}>
      <TextField
        fullWidth
        multiline
        maxRows={5}
        size="small"
        label="Ask a question"
        placeholder="Type your question… (Shift+Enter for a new line)"
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={handleKeyDown}
      />
      <IconButton
        color="primary"
        aria-label="Send message"
        onClick={submit}
        disabled={disabled || value.trim().length === 0}
      >
        <SendIcon />
      </IconButton>
    </Box>
  )
}
