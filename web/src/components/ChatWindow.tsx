import { Alert, Box, LinearProgress, Paper, Snackbar, Typography } from '@mui/material'
import { useChat } from '../hooks/useChat'
import { useUpload } from '../hooks/useUpload'
import ChatInput from './ChatInput'
import ClearChatButton from './ClearChatButton'
import DocumentChips from './DocumentChips'
import MessageList from './MessageList'
import UploadButton from './UploadButton'

export default function ChatWindow() {
  const { messages, isLoading, error, send, retry, clear } = useChat()
  const upload = useUpload()
  const feedback = upload.error ?? upload.notice

  return (
    <Box sx={{ height: '100svh', display: 'flex', justifyContent: 'center', p: { xs: 0, sm: 2 } }}>
      <Paper
        variant="outlined"
        sx={{
          width: '100%',
          maxWidth: 800,
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
        }}
      >
        <Box
          sx={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            pl: 2,
            pr: 1,
            py: 0.75,
            borderBottom: 1,
            borderColor: 'divider',
          }}
        >
          <Typography variant="h6" component="h1">
            Document Assistant
          </Typography>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
            <ClearChatButton
              disabled={messages.length === 0 && !isLoading && error === null}
              onClear={clear}
            />
            <UploadButton disabled={upload.isUploading} onSelect={upload.upload} />
          </Box>
        </Box>
        {upload.isUploading && <LinearProgress aria-label="Uploading document" />}
        <DocumentChips documents={upload.documents} />
        <MessageList
          messages={messages}
          isLoading={isLoading}
          error={error}
          onRetry={retry}
          onSelectExample={send}
        />
        <ChatInput disabled={isLoading} onSend={send} />
      </Paper>

      <Snackbar
        open={feedback !== null}
        autoHideDuration={upload.error ? 8000 : 5000}
        onClose={upload.dismiss}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert
          severity={upload.error ? 'error' : 'success'}
          variant="filled"
          onClose={upload.dismiss}
        >
          {feedback}
        </Alert>
      </Snackbar>
    </Box>
  )
}
