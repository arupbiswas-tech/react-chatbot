import ExpandMoreIcon from '@mui/icons-material/ExpandMore'
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Box,
  Typography,
} from '@mui/material'
import type { Source } from '../types/chat'

interface SourcesPanelProps {
  sources: Source[]
}

export default function SourcesPanel({ sources }: SourcesPanelProps) {
  if (sources.length === 0) return null

  return (
    <Accordion
      disableGutters
      elevation={0}
      sx={{ mt: 1, bgcolor: 'transparent', '&::before': { display: 'none' } }}
    >
      <AccordionSummary
        expandIcon={<ExpandMoreIcon />}
        aria-label="Toggle sources"
        sx={{ px: 0, minHeight: 32, '& .MuiAccordionSummary-content': { my: 0.5 } }}
      >
        <Typography variant="caption" sx={{ fontWeight: 600 }}>
          Sources ({sources.length})
        </Typography>
      </AccordionSummary>
      <AccordionDetails sx={{ px: 0, pt: 0 }}>
        {sources.map((s, index) => (
          <Box
            key={`${s.source}-${s.page ?? 'na'}-${index}`}
            sx={{ mb: 1, pl: 1.5, borderLeft: 2, borderColor: 'divider' }}
          >
            <Typography variant="caption" sx={{ fontWeight: 600, display: 'block' }}>
              {s.source}
              {s.page !== null ? ` · page ${s.page}` : ''}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              {s.snippet}
            </Typography>
          </Box>
        ))}
      </AccordionDetails>
    </Accordion>
  )
}
