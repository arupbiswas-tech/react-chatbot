import ChatBubbleOutlinedIcon from '@mui/icons-material/ChatBubbleOutlined'
import { Box, Chip, Typography } from '@mui/material'

const EXAMPLE_QUESTION = 'How many days of annual leave do I get?'

interface EmptyStateProps {
  onSelectExample: (question: string) => void
}

export default function EmptyState({ onSelectExample }: EmptyStateProps) {
  return (
    <Box
      sx={{
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 1.5,
        textAlign: 'center',
        px: 2,
      }}
    >
      <ChatBubbleOutlinedIcon color="primary" sx={{ fontSize: 48 }} />
      <Typography variant="h5" component="h2">
        Ask your documents anything
      </Typography>
      <Typography variant="body2" color="text.secondary">
        Upload a PDF or text file with the paperclip, then ask about it. Answers come with
        their sources. Or try this example:
      </Typography>
      <Chip
        label={EXAMPLE_QUESTION}
        color="primary"
        variant="outlined"
        onClick={() => onSelectExample(EXAMPLE_QUESTION)}
      />
    </Box>
  )
}
