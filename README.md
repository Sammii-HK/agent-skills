# Skills

Agent skills by [Sammii](https://sammii.dev). I ship whole products on my own and run them: design systems and interaction craft with an art-trained eye, agentic tooling and MCP servers, creative coding, video and content pipelines, and the automation that grows and runs my apps. These skills are the working parts of that, pulled out so your agent can use them too.

Each skill is a folder under `skills/` with a `SKILL.md` that tells an agent when to use it and how; some also carry a tested script or reference code. They work with any agent that reads skills (Claude Code, Cursor, Codex and others).

## Install

```bash
npx skills add Sammii-HK/agent-skills
```

Or install one skill:

```bash
npx skills add Sammii-HK/agent-skills --skill <name>
```

## Skills

### Design

- [design-system](skills/design-system/SKILL.md): Audits or generates a whole design system: tokens, WCAG AA contrast in light and dark mode, typography, spacing and focus, with audit, generate and fix modes.
- [design-tokens](skills/design-tokens/SKILL.md): Pulls scattered hard-coded colours, spacing and radii into one token system as CSS custom properties, a Tailwind theme or a TS tokens file.
- [dark-mode](skills/dark-mode/SKILL.md): Makes a project work properly in both light and dark mode, checking contrast in each mode separately.
- [wcag-audit](skills/wcag-audit/SKILL.md): WCAG AA audit covering contrast in both modes, keyboard, focus, ARIA, semantics, forms and target sizes, with a prioritised fix list.
- [web-design-guidelines](skills/web-design-guidelines/SKILL.md): Deep design audit with full reference material on contrast, tokens, dark mode gaps and type scale, producing line-by-line fixes.
- [component-states](skills/component-states/SKILL.md): Every state a component needs to feel finished: hover, focus, loading (skeleton or spinner), error, empty, disabled and selected.
- [ai-ux](skills/ai-ux/SKILL.md): UX for AI features: streaming text, loading states that feel intentional, per-error messaging, confidence cues and when not to use AI.

### Motion and interaction

- [motion](skills/motion/SKILL.md): Opinionated UI motion: CSS vs Framer Motion vs GSAP, motion tokens, micro-interactions, choreography and reduced motion done properly.
- [spring-pointer-ui](skills/spring-pointer-ui/SKILL.md): Builds cursor-reactive components with one shared pointer, colour mapped from position and hand-rolled springs. Zero dependencies. Live at [prism.sammii.dev](https://prism.sammii.dev).

### Video

- [subtitle-align](skills/subtitle-align/SKILL.md): Captions that take the words from your script and only the timings from Whisper, so names and jargon are never misheard on screen.
- [video-legibility](skills/video-legibility/SKILL.md): Measures a finished vertical video for brightness, text contrast and text sitting under each platform's interface, and suggests a lift only when it is safe.
- [ar-filter](skills/ar-filter/SKILL.md): Web AR face filters with Three.js and MediaPipe: mesh texturing, 3D overlays, shaders and One Euro smoothing so they don't jitter.

### Writing and content

- [ai-tells](skills/ai-tells/SKILL.md): Lints copy for the things that make text read as generated or broken (placeholders, model chatter, leaked labels, cut-off lines, dashes) and fixes the mechanical ones.
- [hook-score](skills/hook-score/SKILL.md): Scores a hook 0 to 100 on first words, framing, address, specificity, curiosity gap and truth, and rewrites weak ones from the post's own strongest line.
- [hashtag-picker](skills/hashtag-picker/SKILL.md): Picks a few post-specific, rotating semi-niche tags within each platform's cap, never your own brand, and catches misspelt tags.
- [repeat-check](skills/repeat-check/SKILL.md): Catches near-duplicate posts and hooks before they publish, with named thresholds, and picks the most distinct of several variants.
- [x-craft](skills/x-craft/SKILL.md): Drafts X posts and threads by content type, with hook formulas, thread rules and the reach signals that matter.
- [shitpost](skills/shitpost/SKILL.md): Writes a short, opinionated hot take with a self-reply, grounded in real experience and free of self-promotion.
- [repurpose](skills/repurpose/SKILL.md): Turns one piece of content into native versions for X, LinkedIn, Instagram and short video, staggered rather than cross-posted.
- [write-article](skills/write-article/SKILL.md): Writes a blog article from a content calendar end to end: research, draft, cross-posting and companion social posts.
- [engage](skills/engage/SKILL.md): Triages unread comments and mentions, drafts replies for approval and spots posts worth a follow-up.
- [notebook-digest](skills/notebook-digest/SKILL.md): Turns a newsletter digest into a NotebookLM audio overview through the browser, one generation per run.

### Analytics

- [median-verdict](skills/median-verdict/SKILL.md): Judges a post's reach against its own account and platform median, only after views settle, so a 0 is never called a flop.
- [weak-post-pruner](skills/weak-post-pruner/SKILL.md): Lists settled posts far below the account median as candidates to hide or archive, never deleting anything with comments or saves.
- [x-analytics](skills/x-analytics/SKILL.md): Scrapes your X profile in the browser, works out engagement rate by content type and says what to post more of.
- [tiktok-analytics](skills/tiktok-analytics/SKILL.md): Scrapes TikTok profile and creator analytics in the browser and ranks content categories by real views.

### Agents and tooling

- [agent-memory](skills/agent-memory/SKILL.md): A file-based memory and task protocol so several agents, or sessions, can share state and hand work over cleanly.
- [multi-agent-orchestration](skills/multi-agent-orchestration/SKILL.md): Ten patterns for CLI multi-agent pipelines on `claude --print` and bash: queues, checkpoints, criticality tiers and cost logs.
- [mcp-builder](skills/mcp-builder/SKILL.md): Scaffold, test and publish a typed TypeScript MCP server, with a copy-paste starter and patterns from servers in daily use.
- [pr](skills/pr/SKILL.md): Opens a GitHub pull request whose summary covers every commit on the branch, never just the last one.
- [commit-clean](skills/commit-clean/SKILL.md): Lints and type-checks, then commits only if both pass, staging files deliberately.

### Code quality

- [check](skills/check/SKILL.md): Quick pre-commit check: lint and unit tests, with package manager detection.
- [check-all](skills/check-all/SKILL.md): Full pre-PR check: lint, unit tests, e2e smoke tests and a production build.
- [lint](skills/lint/SKILL.md): Runs ESLint with auto-fix and reports what it could not fix.
- [fix](skills/fix/SKILL.md): Runs ESLint and Prettier to format the codebase or a given path.
- [typecheck](skills/typecheck/SKILL.md): Runs `tsc --noEmit` and reports type errors by file and line.
- [test](skills/test/SKILL.md): Runs unit tests for the whole suite or a file pattern and reports failures clearly.

## Run the tests

```bash
python3 -m pytest skills/*/tests
node --test skills/subtitle-align/tests/*.test.ts skills/spring-pointer-ui/tests/*.test.ts
```

Python scripts use the standard library only (Python 3.9+). TypeScript runs directly on Node 22.18+ or 23.6+, with no install.

## Licence

MIT. See [LICENSE](LICENSE).
