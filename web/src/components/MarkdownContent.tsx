import { Box, Link } from '@mui/material'
import ReactMarkdown from 'react-markdown'

interface MarkdownContentProps {
  content: string
}

// react-markdown does not render raw HTML and sanitises link URLs by default,
// which keeps LLM output (derived from arbitrary documents) safe. Do not add rehype-raw.
export default function MarkdownContent({ content }: MarkdownContentProps) {
  return (
    <Box
      sx={{
        overflowWrap: 'anywhere',
        '& > :first-of-type': { mt: 0 },
        '& > :last-child': { mb: 0 },
        '& p': { my: 1 },
        '& ul, & ol': { my: 1, pl: 3 },
        '& li': { mb: 0.5 },
        '& h1, & h2, & h3, & h4': { fontSize: '1rem', fontWeight: 600, mt: 1.5, mb: 0.5 },
        '& code': {
          fontFamily: 'monospace',
          fontSize: '0.875em',
          px: 0.5,
          borderRadius: 0.5,
          bgcolor: 'action.selected',
        },
        '& pre': {
          my: 1,
          p: 1.5,
          borderRadius: 1,
          overflowX: 'auto',
          bgcolor: 'action.selected',
        },
        '& pre code': { p: 0, bgcolor: 'transparent' },
        '& blockquote': { m: 0, my: 1, pl: 1.5, borderLeft: 3, borderColor: 'divider' },
      }}
    >
      <ReactMarkdown
        components={{
          a: ({ href, children }) => (
            <Link href={href} target="_blank" rel="noopener noreferrer">
              {children}
            </Link>
          ),
        }}
      >
        {content}
      </ReactMarkdown>
    </Box>
  )
}
