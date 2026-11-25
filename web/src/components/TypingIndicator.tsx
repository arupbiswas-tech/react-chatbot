import { Box, Paper } from '@mui/material'
import { keyframes } from '@mui/material/styles'

const bounce = keyframes`
  0%, 80%, 100% { transform: translateY(0); opacity: 0.4; }
  40% { transform: translateY(-4px); opacity: 1; }
`

export default function TypingIndicator() {
  return (
    <Box sx={{ display: 'flex', justifyContent: 'flex-start' }}>
      <Paper
        role="status"
        aria-label="Assistant is typing"
        elevation={0}
        sx={{
          display: 'flex',
          gap: 0.75,
          px: 2,
          py: 1.5,
          borderRadius: 3,
          bgcolor: 'action.hover',
        }}
      >
        {[0, 1, 2].map((i) => (
          <Box
            key={i}
            sx={{
              width: 8,
              height: 8,
              borderRadius: '50%',
              bgcolor: 'text.secondary',
              animation: `${bounce} 1.2s infinite ease-in-out`,
              animationDelay: `${i * 0.15}s`,
            }}
          />
        ))}
      </Paper>
    </Box>
  )
}
