import { useCallback, useRef, useState } from 'react'
import { sendChat } from '../services/chatService'
import type { ChatMessage } from '../types/chat'

interface UseChatResult {
  messages: ChatMessage[]
  isLoading: boolean
  error: string | null
  send: (question: string) => Promise<void>
  retry: () => Promise<void>
  clear: () => void
}

function createId(): string {
  return crypto.randomUUID()
}

export function useChat(): UseChatResult {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [lastQuestion, setLastQuestion] = useState<string | null>(null)

  const epochRef = useRef(0)

  const clear = useCallback(() => {
    epochRef.current += 1 // invalidate any in-flight request
    setMessages([])
    setError(null)
    setLastQuestion(null)
    setIsLoading(false)
  }, [])

  const ask = useCallback(async (question: string) => {
    const epoch = epochRef.current
    setIsLoading(true)
    setError(null)
    try {
      const response = await sendChat({ question })
      if (epoch !== epochRef.current) return
      setMessages((prev) => [
        ...prev,
        {
          id: createId(),
          role: 'assistant',
          content: response.answer,
          sources: response.sources,
        },
      ])
    } catch (err) {
      if (epoch !== epochRef.current) return
      setError(err instanceof Error ? err.message : 'Something went wrong.')
    } finally {
      if (epoch === epochRef.current) setIsLoading(false)
    }
  }, [])

  const send = useCallback(
    async (question: string) => {
      const trimmed = question.trim()
      if (!trimmed || isLoading) return
      setLastQuestion(trimmed)
      setMessages((prev) => [
        ...prev,
        { id: createId(), role: 'user', content: trimmed },
      ])
      await ask(trimmed)
    },
    [ask, isLoading],
  )

  const retry = useCallback(async () => {
    if (!lastQuestion || isLoading) return
    await ask(lastQuestion)
  }, [ask, isLoading, lastQuestion])

  return { messages, isLoading, error, send, retry, clear }
}
