import DeleteSweepOutlinedIcon from '@mui/icons-material/DeleteSweepOutlined'
import { Button } from '@mui/material'

interface ClearChatButtonProps {
  disabled: boolean
  onClear: () => void
}

export default function ClearChatButton({ disabled, onClear }: ClearChatButtonProps) {
  return (
    <Button
      size="small"
      color="inherit"
      startIcon={<DeleteSweepOutlinedIcon />}
      disabled={disabled}
      onClick={onClear}
      aria-label="Clear chat"
    >
      Clear chat
    </Button>
  )
}
