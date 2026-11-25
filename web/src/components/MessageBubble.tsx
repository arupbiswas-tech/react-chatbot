import { Box, Paper, Typography } from '@mui/material'
import type { ChatMessage } from '../types/chat'
import MarkdownContent from './MarkdownContent'
import SourcesPanel from './SourcesPanel'

interface MessageBubbleProps {
  message: ChatMessage
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user'

  return (
    <Box sx={{ display: 'flex', justifyContent: isUser ? 'flex-end' : 'flex-start' }}>
      <Paper
        elevation={0}
        sx={{
          maxWidth: '80%',
          px: 2,
          py: 1.25,
          borderRadius: 3,
          bgcolor: isUser ? 'primary.main' : 'action.hover',
          color: isUser ? 'primary.contrastText' : 'text.primary',
        }}
      >
        {isUser ? (
          <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>
            {message.content}
          </Typography>
        ) : (
          <>
            <MarkdownContent content={message.content} />
            {message.sources && <SourcesPanel sources={message.sources} />}
          </>
        )}
      </Paper>
    </Box>
  )
}
