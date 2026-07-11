---
name: google-ai-mode
description: "Google AI 模式技能 - Query Google's AI Search mode for comprehensive, source-grounded answers. Use when the user wants current information beyond knowledge cutoff, documentation, coding examples, technical comparisons, or web research with citations."
version: 1.1.0
last_updated: 2026-06-11
author: agent
---

# Google AI Mode Skill

Query Google's AI Search mode to retrieve comprehensive, source-grounded answers from across the web.

## Triggers

- `/google-ai-mode` — activate Google AI search mode
- "搜索...", "Google AI", "AI 搜索"
- "search the web", "web research", "Google AI search", "AI mode"
- "find information about", "look up", "research"
- Any request for current information beyond knowledge cutoff (post-January 2025)
- Any request for documentation, coding examples, or implementation patterns

## Service Quirks

| Region/Country | Behavior | Workaround |
|----------------|----------|------------|
| China / GFW regions | Browser cannot reach Google directly (page load timeout) | **Browser must route through a proxy.** The skill auto-reads `HTTPS_PROXY`/`ALL_PROXY` at launch and passes it to Chromium. Ensure your proxy env var is set before running. |
| China / shared proxy IP | CAPTCHA frequently triggered | Use English queries; keep the persistent profile warm (solve CAPTCHA once with `--show-browser`); switch to a clean/dedicated proxy IP if CAPTCHA stays frequent. |
| US/UK/DE | AI Mode fully available | No workaround needed |
| Other regions | AI Mode may be limited | Use proxy/VPN to supported region |
| First-time use | CAPTCHA often required | Solve once with `--show-browser`, session preserved |
| Non-English queries | Higher CAPTCHA rate | Always translate to English first |

## Discovery

```bash
# Test if AI Mode is available in your region
python scripts/run.py search.py --query "test" --debug 2>&1 | grep -i "ai mode"

# Check skill version and capabilities
cat ~/.claude/skills/google-ai-mode/SKILL.md | grep -A5 "version:"

# List saved search results
ls -la ~/.claude/skills/google-ai-mode/results/ 2>/dev/null || echo "No results yet"
```

| Requirement | Details |
|-------------|---------|
| Browser | Google Chrome (not Chromium) |
| Dependencies | patchright, beautifulsoup4, html-to-markdown |
| Profile | Persistent at `~/.cache/google-ai-mode-skill/chrome_profile` |
| First run | Creates `.venv`, installs deps, downloads Chrome |

Trigger this skill when the user:
- Requests current information beyond the knowledge cutoff (post-January 2025)
- Needs documentation or API references for libraries and frameworks
- Asks for coding examples or implementation patterns
- Wants technical comparisons or best practices
- Requires research with citations and sources
- Mentions "Google AI search", "Google AI mode", or "web research"

## CLI Flags

### Essential Flags

**`--debug`** - Enable comprehensive logging
```bash
python scripts/run.py search.py --query "..." --debug
```
- Saves detailed logs to `logs/search_YYYY-MM-DD_HH-MM-SS.log`
- Logs every step: browser launch, CAPTCHA detection, AI content waiting, citation extraction
- Essential for troubleshooting CAPTCHA issues or failed searches
- Log file path printed at completion

**`--save`** - Save results to skill folder
```bash
python scripts/run.py search.py --query "..." --save
```
- Saves markdown to `results/YYYY-MM-DD_HH-MM-SS_Query_Name.md`
- Timestamped filename for organized storage
- Results preserved in skill directory for future reference
- Use instead of `--output` for automatic naming

**Combined usage** (recommended for debugging):
```bash
python scripts/run.py search.py --query "..." --debug --save
```

### Other Flags

**`--show-browser`** - Show browser window (for CAPTCHA solving)
```bash
python scripts/run.py search.py --query "..." --show-browser
```

**`--auto-retry-with-browser`** - If headless mode hits a CAPTCHA, automatically restart in visible mode and retry. A Chrome window pops up; solve the CAPTCHA there and the script continues. Pairs with `--max-retries` (default 1).
```bash
python scripts/run.py search.py --query "..." --save --auto-retry-with-browser
```

**`--max-retries <N>`** - Max visible-mode retries after a headless CAPTCHA (only used with `--auto-retry-with-browser`, default 1).
```bash
python scripts/run.py search.py --query "..." --auto-retry-with-browser --max-retries 2
```

**`--output <path>`** - Custom output file path
```bash
python scripts/run.py search.py --query "..." --output result.md
```

**`--json`** - Include JSON metadata in output
```bash
python scripts/run.py search.py --query "..." --output result.md --json
```

## Query Optimization Strategy

**CRITICAL**: Always optimize user queries before execution. Google AI Mode's quality depends on query precision.

### Optimization Template

```
[Technology/Topic] [Version] [Year] ([Specific Aspect 1], [Aspect 2], [Aspect 3]). [Output format request].
```

### Optimization Rules

1. **Include Current Year (2026)** for up-to-date results
2. **Use parentheses** to list specific aspects needed
3. **Request structured output** (tables, comparisons, categorized lists)
4. **Include version numbers** for library/framework queries

### Examples

| User Query | Optimized Query |
|-----------|----------------|
| "React hooks" | "React hooks best practices 2026 (useState, useEffect, custom hooks, common pitfalls). Provide code examples." |
| "What's new in Rust?" | "Rust 1.75 new features 2026 (async traits, impl Trait improvements, const generics, stabilized APIs). Include migration guide and code examples." |
| "PostgreSQL vs MySQL performance?" | "PostgreSQL vs MySQL performance comparison 2026 (query optimization, indexing strategies, concurrent writes, JSON handling, scaling patterns). Provide benchmark data and use case recommendations." |
| "How to handle errors in Go?" | "Go error handling patterns 2026 (error wrapping, custom errors, sentinel errors, panic vs error, testing error cases). Provide code examples and best practices comparison." |
| "Learn FastAPI basics" | "FastAPI tutorial 2026 (routing, dependency injection, async endpoints, request validation with Pydantic, OpenAPI documentation, testing). Include step-by-step implementation guide." |

**Note:** If user provides an already detailed query with version numbers and requirements, use it as-is.

### Workflow

1. Receive user request
2. **Language Detection & Translation** (CRITICAL - Avoids CAPTCHA):
   - If query contains non-ASCII characters (Chinese, Japanese, Korean, etc.):
     a. Translate query to English using internal knowledge
     b. Inform user: "正在搜索：'[中文原意]' → 英文查询：'[English query]'"
   - If query is ASCII (English): use as-is
3. Optimize English query using template above
4. Execute search with `--save --debug` flags
5. **Result Translation** (if original query was non-English):
   - Translate result summary to user's language
   - Keep source citations in original English
6. Return translated results with inline citations [1][2][3]

### Language Handling

**Why translate to English?**
- Chinese/non-English queries trigger Google CAPTCHA
- English queries bypass CAPTCHA with persistent browser context
- Google AI Mode works best with English input

**Translation Examples:**

| User Query (中文) | Translated Query (English) |
|------------------|---------------------------|
| "M5 芯片提升" | "Apple M5 chip performance improvements 2026" |
| "Python 异步编程" | "Python async programming best practices 2026" |
| "React Hooks 怎么用" | "React hooks usage examples and best practices 2026" |
| "PostgreSQL 性能优化" | "PostgreSQL performance optimization techniques 2026" |

## Script Execution

**CRITICAL**: Always use the `run.py` wrapper. Direct script execution will fail.

### Basic Search

```bash
python scripts/run.py search.py --query "Your search query"
```

### Recommended Usage

```bash
python scripts/run.py search.py --query "..." --save --debug
```

The `run.py` wrapper automatically:
- Creates `.venv` on first run
- Installs dependencies (patchright, beautifulsoup4, html-to-markdown)
- Activates virtual environment
- Executes search script
- Installs Google Chrome (not Chromium) for anti-detection

## How It Works

1. **Persistent Browser Context**: Uses saved browser profile at `~/.cache/google-ai-mode-skill/chrome_profile` to preserve cookies/session between searches
2. **Eliminates CAPTCHAs**: Persistent context means Google recognizes the browser → rarely triggers CAPTCHA
3. **AI Content Detection**: Waits for Google AI Overview to appear on page
4. **Citation Extraction**: Injects JavaScript to extract source links from AI response
5. **Markdown Conversion**: Converts HTML to markdown with inline citations [1][2][3]
6. **Fast Results**: Typical search completes in 5-7 seconds (no CAPTCHA)

## CAPTCHA Handling

**With persistent context, CAPTCHAs are rare.** If encountered:

1. **Detection**: Multi-layer check (URL `/sorry/index`, page text, content length)
2. **Automatic Handling**: If CAPTCHA detected in headless mode → script returns `CAPTCHA_REQUIRED` error
3. **Manual Solution**: Re-run with `--show-browser` flag, solve CAPTCHA in browser, script continues automatically

**Note**: After CAPTCHA is solved once, persistent context preserves the session → future searches won't require CAPTCHA.

## Output Format

Returns markdown with inline citations and source list. Example:

```markdown
React 18 introduces concurrent features including Suspense for data fetching[1],
automatic batching for state updates[2], and transitions for non-urgent updates[3].

---

## Sources:

[1] React 18 Release Notes
https://react.dev/blog/2022/03/29/react-v18

[2] Automatic Batching Explained
https://github.com/reactwg/react-18/discussions/21

[3] Transitions API Documentation
https://react.dev/reference/react/useTransition
```

## Common Use Cases

### Finding Library Documentation
```bash
python scripts/run.py search.py --query "Prisma ORM 2026 (schema definition, migrations, client API, relation queries, transactions). Include TypeScript examples." --save --debug
```

### Getting Coding Examples
```bash
python scripts/run.py search.py --query "WebSocket implementation Node.js 2026 (server setup, client connection, message handling, authentication, reconnection logic). Production-ready code examples." --save
```

### Technical Comparisons
```bash
python scripts/run.py search.py --query "GraphQL vs REST API 2026 (performance, caching, tooling, type safety, learning curve). Comparison table with use case recommendations." --save
```

### Best Practices Research
```bash
python scripts/run.py search.py --query "Microservices security patterns 2026 (API gateway authentication, service mesh, mutual TLS, secret management, observability). Architecture diagrams and implementation guide." --save --debug
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError` | Use `run.py` wrapper, never execute scripts directly |
| CAPTCHA every time | First-time setup: solve CAPTCHA once with `--show-browser` (or `--auto-retry-with-browser`), then persistent context preserves session. If still frequent, the proxy exit IP is likely flagged — switch to a cleaner/dedicated proxy IP. |
| Page load timeout in China/GFW regions | Browser is not using your proxy. Ensure `HTTPS_PROXY`/`ALL_PROXY` is exported in the shell before running the skill; the launcher auto-forwards it to Chromium. |
| No AI overview found | Rephrase query with more specificity using optimization template |
| Browser fails to start | Verify internet connection and Chrome installation |
| Need detailed logs | Use `--debug` flag - log saved to `logs/` folder |
| AI Mode not available | Your region/country doesn't support Google AI Mode. Use a proxy/VPN to access from supported regions (US, UK, Germany, etc.) |

**Exit Codes:**
- `0` - Success
- `1` - General error
- `2` - CAPTCHA required (retry with `--show-browser`)
- `3` - Browser closed by user
- `4` - AI Mode not available in region (use proxy/VPN)
- `130` - User interrupted (Ctrl+C)

## Best Practices

1. **Always optimize queries** - Specificity determines result quality
2. **Use `--save --debug` for important searches** - Preserves results and provides audit trail
3. **Include version numbers** for library/framework queries
4. **Request structured output** - Tables and comparisons improve usability
5. **Solve CAPTCHA once** - Persistent context eliminates future CAPTCHAs
6. **Verify citations** - Check provided sources for accuracy
7. **Translate non-English queries** - Always convert Chinese/Japanese/Korean to English before searching (avoids CAPTCHA)
8. **Translate results back** - For user experience, translate summary back to original language while keeping citations in English
