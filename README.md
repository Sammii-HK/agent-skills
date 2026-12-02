# Skills

Agent skills by [Sammii](https://sammii.dev). I ship whole products on my own and run them: design systems and interaction craft with an art-trained eye, agentic tooling and MCP servers, creative coding, video and content pipelines, and the automation that grows and runs my apps. These skills are the working parts of that, pulled out so your agent can use them too.

Each skill is a folder under `skills/` with a `SKILL.md` that tells an agent when to use it and how, plus a small tested script or reference code. They work with any agent that reads skills (Claude Code, Cursor, Codex and others).

## Install

```bash
npx skills add Sammii-HK/agent-skills
```

## Skills

| Skill | What it gives you |
|---|---|
| [ai-tells](skills/ai-tells/SKILL.md) | Lints copy for the things that make text read as generated or broken (placeholders, model chatter, leaked labels, cut-off lines, dashes) and fixes the mechanical ones. |
| [repeat-check](skills/repeat-check/SKILL.md) | Catches near-duplicate posts and hooks before they publish, with named thresholds, and picks the most distinct of several variants. |
| [median-verdict](skills/median-verdict/SKILL.md) | Judges a post's reach against its own account and platform median, only after views settle, so a 0 is never called a flop. |
| [subtitle-align](skills/subtitle-align/SKILL.md) | Captions that take the words from your script and only the timings from Whisper, so names and jargon are never misheard on screen. |
| [spring-pointer-ui](skills/spring-pointer-ui/SKILL.md) | Builds cursor-reactive components with one shared pointer, colour mapped from position and hand-rolled springs. Zero dependencies. Live at [prism.sammii.dev](https://prism.sammii.dev). |

## Run the tests

```bash
python3 -m pytest skills/*/tests
node --test skills/subtitle-align/tests/*.test.ts skills/spring-pointer-ui/tests/*.test.ts
```

Python scripts use the standard library only (Python 3.9+). TypeScript runs directly on Node 22.18+ or 23.6+, with no install.

## Licence

MIT. See [LICENSE](LICENSE).
