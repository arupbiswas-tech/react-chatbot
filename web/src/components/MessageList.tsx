import { useEffect, useRef } from 'react'
import { Alert, Box, Button } from '@mui/material'
import type { ChatMessage } from '../types/chat'
import EmptyState from './EmptyState'
import MessageBubble from './MessageBubble'
import TypingIndicator from './TypingIndicator'

interface MessageListProps {
  messages: ChatMessage[]
  isLoading: boolean
  error: string | null
  onRetry: () => void
  onSelectExample: (question: string) => void
}

export default function MessageList({
  messages,
  isLoading,
  error,
  onRetry,
  onSelectExample,
}: MessageListProps) {
  const endRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading, error])

  if (messages.length === 0 && !isLoading && !error) {
    return <EmptyState onSelectExample={onSelectExample} />
  }

  return (
    <Box
      sx={{ flex: 1, overflowY: 'auto', p: 2, display: 'flex', flexDirection: 'column', gap: 2 }}
      aria-live="polite"
    >
      {messages.map((message) => (
        <MessageBubble key={message.id} message={message} />
      ))}
      {isLoading && <TypingIndicator />}
      {error && (
        <Alert
          severity="error"
          action={
            <Button color="inherit" size="small" onClick={onRetry}>
              Retry
            </Button>
          }
        >
          {error}
        </Alert>
      )}
      <div ref={endRef} />
    </Box>
  )
}
