---
name: ai-ux
description: >
  Design and implement UX patterns for AI features: streaming text, loading states
  that feel intelligent not broken, confidence indicators, graceful degradation, and
  the critical question of when NOT to use AI. Covers skeleton states for AI content,
  error recovery, and how to make AI feel like a natural part of the product rather
  than a bolt-on. For any app with AI-generated content, chat interfaces, or LLM
  integration.
  Triggers on: "ai ux", "streaming ui", "ai loading", "llm interface", "chat ui",
  "ai feature", "/ai-ux", "typewriter", "ai error", "ai response", "make the ai feel",
  or any request to design or build the UI around an AI feature.
user_invocable: true
metadata:
  tags: ai, ux, streaming, llm, chat, design, frontend, claude, openai
---

# AI UX

Design patterns for AI features that feel like a native part of the product, not a gimmick. Covers the full interaction arc: loading → streaming → complete → error → retry.

The difference between AI UX that feels magical and AI UX that feels janky is almost entirely about the loading and error states, not the AI itself.

---

## Triggers

- "ai ux" / "ai feature" / "ai loading"
- "streaming ui" / "typewriter" / "llm interface"
- "chat ui" / "ai response"
- "/ai-ux"

---

## The AI interaction arc

```
User input → [pending] → [streaming] → [complete]
                 ↓              ↓
             [timeout]      [error]
                 ↓              ↓
             [retry]        [retry / fallback]
```

Every step needs a defined UI state. Most apps only design "pending" and "complete".

---

## Loading states for AI content

### The wrong approach: generic spinner

```tsx
// Bad: user has no idea what's happening or how long to wait
{loading && <Spinner />}
```

### The right approach: contextual loading

Show something meaningful while waiting. The loading UI should reflect the nature of the request:

```tsx
// For generated text: show a pulsing placeholder that looks like text
function AITextSkeleton({ lines = 3 }: { lines?: number }) {
  return (
    <div className="space-y-2 animate-pulse" aria-label="Generating response...">
      {Array.from({ length: lines }).map((_, i) => (
        <div
          key={i}
          className="h-4 bg-surface rounded"
          style={{ width: i === lines - 1 ? '60%' : '100%' }}
        />
      ))}
    </div>
  )
}
```

```tsx
// For a card/structured result: skeleton matching the output shape
function AICardSkeleton() {
  return (
    <div className="rounded-xl border border-border p-6 animate-pulse">
      <div className="flex items-center gap-3 mb-4">
        <div className="h-10 w-10 bg-surface rounded-full" />
        <div className="space-y-1 flex-1">
          <div className="h-4 bg-surface rounded w-1/3" />
          <div className="h-3 bg-surface rounded w-1/4" />
        </div>
      </div>
      <div className="space-y-2">
        <div className="h-3 bg-surface rounded w-full" />
        <div className="h-3 bg-surface rounded w-full" />
        <div className="h-3 bg-surface rounded w-3/4" />
      </div>
    </div>
  )
}
```

### Progressive loading (best for longer AI tasks)

Show progress through stages so the user knows something is happening:

```tsx
const STAGES = [
  "Reading your request...",
  "Searching for relevant context...",
  "Drafting a response...",
  "Reviewing and refining...",
]

function AIProgressIndicator({ stage }: { stage: number }) {
  return (
    <div className="flex items-center gap-2 text-text-secondary text-sm">
      <Spinner className="h-3 w-3 animate-spin text-primary" />
      <motion.span
        key={stage}
        initial={{ opacity: 0, y: 4 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.2 }}
      >
        {STAGES[stage] ?? "Working on it..."}
      </motion.span>
    </div>
  )
}
```

---

## Streaming text

Streaming (showing text as it generates) makes AI feel fast even when it's not. The wrong implementation makes it feel broken.

### Chunk reveal vs typewriter

| Approach | When to use | Feel |
|----------|-------------|------|
| **Chunk reveal** (show as chunks arrive) | API streaming, real token-by-token | Natural, responsive |
| **Typewriter** (animate chars one by one) | Post-load animation, marketing | Performative, can feel slow |
| **Fade in** (fade complete text in) | Short responses | Clean, but hides progress |

**Chunk reveal is almost always correct for real AI streaming:**

```tsx
'use client'
import { useState, useEffect } from 'react'

function StreamingText({ stream }: { stream: ReadableStream<string> }) {
  const [text, setText] = useState('')
  const [done, setDone] = useState(false)

  useEffect(() => {
    const reader = stream.getReader()
    async function read() {
      while (true) {
        const { done, value } = await reader.read()
        if (done) { setDone(true); break }
        setText(prev => prev + value)
      }
    }
    read()
    return () => reader.cancel()
  }, [stream])

  return (
    <div className="text-text leading-relaxed">
      {text}
      {!done && <span className="inline-block w-0.5 h-4 bg-primary animate-pulse ml-0.5" />}
    </div>
  )
}
```

### With Next.js AI SDK

```tsx
import { useChat } from 'ai/react'

export function Chat() {
  const { messages, input, handleInputChange, handleSubmit, isLoading } = useChat()

  return (
    <div>
      {messages.map(m => (
        <div key={m.id}>
          {m.role === 'assistant' && m.content ? (
            <div className="text-text">{m.content}</div>
          ) : m.role === 'assistant' && isLoading ? (
            <AITextSkeleton />
          ) : (
            <div className="text-text-secondary">{m.content}</div>
          )}
        </div>
      ))}
    </div>
  )
}
```

### Cursor blink while streaming

Shows the user the AI is still going:

```css
@keyframes blink {
  0%, 100% { opacity: 1 }
  50% { opacity: 0 }
}
.streaming-cursor {
  display: inline-block;
  width: 2px;
  height: 1em;
  background: var(--color-primary);
  animation: blink 0.8s step-start infinite;
  vertical-align: text-bottom;
  margin-left: 1px;
}
```

---

## Error states for AI

AI errors are different from regular errors because they can be:
- **Rate limited**: too many requests
- **Content filtered**: refused
- **Timeout**: model took too long
- **Service down**: API unavailable
- **Context too long**: input exceeded limit

Each needs a different message:

```tsx
function AIErrorMessage({ error }: { error: string }) {
  const getMessage = () => {
    if (error.includes('rate_limit') || error.includes('429'))
      return { title: "Too many requests", body: "Taking a breather, try again in a moment.", canRetry: true, delay: 5000 }
    if (error.includes('content_filter') || error.includes('refused'))
      return { title: "Can't help with that", body: "Try rephrasing your request.", canRetry: false }
    if (error.includes('timeout') || error.includes('ETIMEDOUT'))
      return { title: "That took too long", body: "The response timed out. Try a shorter request.", canRetry: true }
    if (error.includes('context_length') || error.includes('too long'))
      return { title: "Request too long", body: "Try breaking it into smaller parts.", canRetry: false }
    return { title: "Something went wrong", body: "The AI couldn't respond. Try again.", canRetry: true }
  }

  const { title, body, canRetry, delay } = getMessage()

  return (
    <div className="flex items-start gap-3 p-4 rounded-lg bg-error-subtle border border-error/20">
      <span className="text-error text-lg">⚠</span>
      <div>
        <p className="text-text font-medium text-sm">{title}</p>
        <p className="text-text-secondary text-sm mt-0.5">{body}</p>
        {canRetry && <RetryButton delay={delay} />}
      </div>
    </div>
  )
}
```

---

## Confidence and uncertainty

When AI output might be wrong, communicate that honestly:

```tsx
// Subtle indicator: doesn't alarm, just signals
function AIBadge({ confidence }: { confidence: 'high' | 'medium' | 'low' }) {
  return (
    <span className={`text-xs px-2 py-0.5 rounded-full ${
      confidence === 'high' ? 'bg-success-subtle text-success' :
      confidence === 'medium' ? 'bg-warning-subtle text-warning' :
      'bg-surface text-text-secondary'
    }`}>
      {confidence === 'high' ? 'AI generated' :
       confidence === 'medium' ? 'AI: verify' :
       'AI: uncertain'}
    </span>
  )
}
```

```tsx
// Source citation: lets user check the work
function AIResponse({ content, sources }: { content: string; sources?: string[] }) {
  return (
    <div>
      <p className="text-text">{content}</p>
      {sources?.length && (
        <details className="mt-3">
          <summary className="text-text-secondary text-xs cursor-pointer hover:text-text">
            Sources ({sources.length})
          </summary>
          <ul className="mt-2 space-y-1">
            {sources.map(s => <li key={s} className="text-xs text-text-secondary">{s}</li>)}
          </ul>
        </details>
      )}
    </div>
  )
}
```

---

## When NOT to use AI in the UI

This is the most important decision. AI in the wrong place makes a product feel unreliable.

**Don't use AI for:**
- Data that must be exact (account balance, order status, dates, numbers)
- Operations that can't be undone (delete, send payment), AI mistakes are costly
- Simple lookups that a database query handles better
- Showing the user their own data back to them
- Anything where a wrong answer is worse than no answer

**Do use AI for:**
- Synthesis (summarise 20 emails into 3 bullet points)
- Generation (draft a reply, write a description)
- Interpretation (what does this contract clause mean)
- Categorisation (tag these items, classify these requests)
- Recommendation (what should I do next, similar items)
- Explanation (why did this happen, how does this work)

---

## Graceful degradation

AI features should fail gracefully, not block the whole UI:

```tsx
function AIEnhancedCard({ item }: { item: Item }) {
  const { data: summary, error, isLoading } = useAISummary(item.id)

  return (
    <div className="rounded-xl border border-border p-6">
      <h3 className="text-text font-semibold">{item.title}</h3>

      {/* AI summary: optional enhancement, not required */}
      {isLoading && <AITextSkeleton lines={2} />}
      {summary && <p className="text-text-secondary text-sm mt-2">{summary}</p>}
      {error && (
        /* Fail silently for optional AI: just show nothing */
        <p className="text-text-secondary text-sm mt-2 italic">
          {item.description}
        </p>
      )}
    </div>
  )
}
```

**Rule:** If the AI feature is optional enrichment, fail silently and show the underlying data instead. Never show an empty card because the AI failed.

---

## Copy patterns

What to say (and not say) in AI interfaces:

| Situation | Say | Don't say |
|-----------|-----|-----------|
| Generating | "Working on it..." | "Loading..." |
| Streaming | (just show the text) | "AI is typing..." |
| Complete | Nothing: the content speaks | "AI response generated" |
| Error | "Something went wrong. Try again." | "Error 500" / "Model unavailable" |
| Refused | "Can't help with that, try rephrasing" | "Content policy violation" |
| Uncertain | "This may not be accurate, verify before using" | "AI disclaimer: I may hallucinate" |
| Empty result | "Couldn't find anything for that" | "No results" |
