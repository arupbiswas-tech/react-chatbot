import DescriptionIcon from '@mui/icons-material/Description'
import { Box, Chip } from '@mui/material'
import type { UploadedDocument } from '../types/ingest'

interface DocumentChipsProps {
  documents: UploadedDocument[]
}

export default function DocumentChips({ documents }: DocumentChipsProps) {
  if (documents.length === 0) return null

  return (
    <Box
      aria-label="Uploaded documents"
      sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, px: 2, py: 1, borderBottom: 1, borderColor: 'divider' }}
    >
      {documents.map((doc) => (
        <Chip
          key={doc.id}
          size="small"
          icon={<DescriptionIcon />}
          label={`${doc.name} · ${doc.chunks} chunks`}
        />
      ))}
    </Box>
  )
}
