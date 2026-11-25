// @vitest-environment jsdom
import { act, renderHook, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import type { ChatResponse } from '../types/chat'
import { useChat } from './useChat'

const sendChat = vi.fn<(request: { question: string }) => Promise<ChatResponse>>()

vi.mock('../services/chatService', () => ({
  sendChat: (request: { question: string }) => sendChat(request),
}))

const ANSWER: ChatResponse = {
  answer: 'Under 800 ms.',
  sources: [{ source: 'bank.pdf', page: 7, snippet: '...' }],
}

/** A promise the test resolves or rejects by hand, to model a slow request. */
function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason: Error) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

beforeEach(() => {
  sendChat.mockReset()
})

describe('useChat', () => {
  it('adds the user message and then the assistant answer with its sources', async () => {
    sendChat.mockResolvedValue(ANSWER)
    const { result } = renderHook(() => useChat())

    await act(() => result.current.send('How fast?'))

    expect(result.current.messages.map((m) => [m.role, m.content])).toEqual([
      ['user', 'How fast?'],
      ['assistant', 'Under 800 ms.'],
    ])
    expect(result.current.messages[1].sources).toEqual(ANSWER.sources)
    expect(result.current.isLoading).toBe(false)
  })

  it('ignores blank questions', async () => {
    const { result } = renderHook(() => useChat())

    await act(() => result.current.send('   '))

    expect(sendChat).not.toHaveBeenCalled()
    expect(result.current.messages).toEqual([])
  })

  it('exposes the error message when the request fails, then retry succeeds', async () => {
    sendChat.mockRejectedValueOnce(new Error('Cannot reach the server. Is the API running?'))
    sendChat.mockResolvedValueOnce(ANSWER)
    const { result } = renderHook(() => useChat())

    await act(() => result.current.send('How fast?'))
    expect(result.current.error).toBe('Cannot reach the server. Is the API running?')

    await act(() => result.current.retry())

    expect(result.current.error).toBeNull()
    expect(result.current.messages.at(-1)?.content).toBe('Under 800 ms.')
  })

  it('clear empties messages and error', async () => {
    sendChat.mockResolvedValue(ANSWER)
    const { result } = renderHook(() => useChat())
    await act(() => result.current.send('How fast?'))

    act(() => result.current.clear())

    expect(result.current.messages).toEqual([])
    expect(result.current.error).toBeNull()
  })

  it('clear while a request is in flight discards the late reply', async () => {
    const pending = deferred<ChatResponse>()
    sendChat.mockReturnValue(pending.promise)
    const { result } = renderHook(() => useChat())

    let sending!: Promise<void>
    act(() => {
      sending = result.current.send('How fast?')
    })
    await waitFor(() => expect(result.current.isLoading).toBe(true))

    act(() => result.current.clear())
    await act(async () => {
      pending.resolve(ANSWER)
      await sending
    })

    expect(result.current.messages).toEqual([])
    expect(result.current.isLoading).toBe(false)
  })

  it('clear while a request is in flight discards a late error too', async () => {
    const pending = deferred<ChatResponse>()
    sendChat.mockReturnValue(pending.promise)
    const { result } = renderHook(() => useChat())

    let sending!: Promise<void>
    act(() => {
      sending = result.current.send('How fast?')
    })
    await waitFor(() => expect(result.current.isLoading).toBe(true))

    act(() => result.current.clear())
    await act(async () => {
      pending.reject(new Error('boom'))
      await sending
    })

    expect(result.current.error).toBeNull()
  })
})
