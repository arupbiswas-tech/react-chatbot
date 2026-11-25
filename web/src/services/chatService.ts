import type { ChatRequest, ChatResponse } from '../types/chat'
import { USE_MOCK, apiRequest, delay } from './api'

const MOCK_DELAY_MS = 1200

async function mockChat(request: ChatRequest): Promise<ChatResponse> {
  await delay(MOCK_DELAY_MS)

  if (request.question.toLowerCase().includes('error')) {
    throw new Error('Mock failure: the server could not process the request.')
  }

  return {
    answer: `This is a mocked answer to: "${request.question}". Once the backend is connected, this text will be generated from your documents.`,
    sources: [
      {
        source: 'employee-handbook.pdf',
        page: 12,
        snippet: 'Employees are entitled to 25 days of paid annual leave per year.',
      },
      {
        source: 'faq.txt',
        page: null,
        snippet: 'Leave requests should be submitted at least two weeks in advance.',
      },
    ],
  }
}

function realChat(request: ChatRequest): Promise<ChatResponse> {
  return apiRequest<ChatResponse>('/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  })
}

export function sendChat(request: ChatRequest): Promise<ChatResponse> {
  return USE_MOCK ? mockChat(request) : realChat(request)
}
