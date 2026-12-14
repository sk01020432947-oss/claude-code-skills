---
name: connect-ai-browser
description: CONNECT AI Browser (ELDO) shared browser for AI employees. Human signs in once in their window; agents work in gold-framed spaces using shared sessions, hand off logins via askHuman, and end with task.done() so tabs stay open.
---

# CONNECT AI Browser (ELDO)

One browser: human signs in once in their window; agents run in gold-framed AI spaces ("AI Working") with shared logins and isolated tabs.

## Rules

1. **NEVER control ELDO via OS / Windows UI automation, Accessibility clicking, or generic Chrome DevTools.** **ALWAYS use ELDO MCP tools (`eldo_open`, `eldo_batch`, `eldo_act`, `eldo_snapshot`, `eldo_done`) or `cab` (`cab nodejs -f ...`).**
2. Prefer official APIs first (YouTube/Gmail/Drive/`gh`/Notion/Slack); use ELDO for sites without one.
3. Check `cab status` / `eldo_status`; if stopped run `cab start` (first run: `npx connect-ai-browser setup`). Never launch raw Chrome with `--remote-debugging-port`.
4. Command is `cab`. On this computer the command is `node /Users/kbg1023/.connect-ai/connect-ai-browser/current/bin/cab.mjs` (written by setup). Use it wherever this page says `cab`.

## Token & Speed Best Practices

- **MCP**: Chain multi-step forms/actions in `eldo_batch` (up to 25 steps, 1 call) instead of repeated `eldo_act` calls.
- **Snapshots**: Use `scope: "viewport"`, `interactive: true`, and `diff: true` on follow-up turns; use `eldo_snapshot({ extract: true })` (or `page.extract()`) for clean article Markdown instead of raw DOM/HTML.
- **Screenshots**: Only capture when layout check is needed (`format: "jpeg"` is ~5x smaller than PNG). **Do NOT record video** (`cab record` is disabled).

## CLI Scripting (`cab nodejs`)

```bash
CAB_AGENT=writer cab nodejs <<'EOF'
const task = await taskSpace("blog-research"); // reuses space/window
const page = task.page("p1");
await page.goto("https://ko.wikipedia.org/wiki/인공지능");
console.log(await page.snapshot({ scope: "viewport", interactive: true }));
await task.done();
EOF
```

- **Windows UTF-8**: Always write a UTF-8 `.mjs` file and run `cab nodejs -f C:\abs\script.mjs` (never pipe Korean directly from PowerShell 5.1).
- Set `CAB_AGENT` (letters/digits/`. _ -`); each space belongs to its agent. Reuse `taskSpace(name)` to open tabs in an idle AI window; use `newTaskSpace(name)` only for side-by-side windows. Print `task.spaceId` and continue via `taskSpace(id)`.
- Non-blocking handoff (when opening a page to inspect before replying in chat): call `await task.handOff("이유")` and mention `#<spaceId>` + space name.

## Page & Space API

- **Read/Nav**: `goto(url)` `reload()` `url()` `title()` `info()` `snapshot({ scope?, interactive?, diff?, maxChars?, scan? })` `extract({ maxChars?, includeLinks?, includeTables? })` `saveMarkdown(absPath, { tags?, links? })` `screenshot({ path, format?: "png"|"jpeg", quality? })` `evaluate(fn, arg)` `fetch(url, { saveAs })`
- **Act**: `click(sel, { label })` `clickFirst` `dblclick` `hover` `dragAndDrop(from, to)` `fill(sel, val)` `type` `press(sel, key)` `selectOption(sel, val)` `check` `focus` `setInputFiles(sel, [absPaths])`
- **Wait/Input/Events**: `waitForSelector` `waitForURL` `waitForLoadState` `waitForNetworkIdle` `waitForResponse` `captureResponses` `waitForFunction` `waitForTimeout` `waitForEvent("popup"|"download")` `download(sel, { saveAs })` `mouse.{click,dblclick,move,wheel}` `keyboard.{press,type,paste}` `acceptDialog()` `dismissDialog()` `events()` `cdp(method, params)`
- **Selectors**: CSS, `text=Sign in`, `text="Exact"`, `xpath=...`, `loc=role:button[name='Save']`, `@e12` / `@c3` from last snapshot (single match required; use `clickFirst` if multiple).
- **Space**: `task.pages()` `task.tabs()` `task.newPage()` `task.adopt(p)` `task.release(label)` `task.done()` `task.finish({ close: true })` `task.handOff(reason)` `task.waitForControl()` `task.askHuman(reason)`

## Human Hand-Off (Login, 2FA, CAPTCHA, Payment)

Sensitive fields stop with `CAB_SENSITIVE_FIELD`. When login, 2FA, CAPTCHA, or payment is needed, **ALWAYS call `await task.askHuman(reason)`** in the running script (or `eldo_ask_human` in MCP) with a 2–4 word label (`"로그인"`):

```js
await task.askHuman("로그인 후 Done을 눌러 주세요."); // blocks until Done, then resumes automatically
```

- Run scripts with `askHuman` using a 5–10 min timeout or background task; if a space is already `DELEGATED`, run `cab wait <spaceId>` (or `eldo_wait_human`). Users can also click `Take over` / `Resume AI` anytime.

## Multi-Account Profiles

Each profile (`Main`, `OPCT`, `두번째 어카운트`, etc.) has isolated cookies and logins:
1. List accounts first: `eldo_profiles({ action: "list" })` or `cab profiles list`.
2. Target explicitly: `eldo_open({ name, url, profile })`, `cab nodejs --profile "이름" -f script.mjs`, or `taskSpace(name, { profile })`.
3. Closed profile windows auto-launch; unknown profiles fail with `CAB_NO_PROFILE` (never falls back to `Main`).
4. Run multi-agent × multi-account in parallel using distinct `agent` + `profile` pairs (`eldo_open({ agent: "a", profile: "Main" })`, etc.).

## Finishing & Modes

- **ALWAYS end your command with `await task.done()`** (or `eldo_done`) — marks the space `Done` and keeps windows/tabs open (`keepOpenOnFinish: true`). Only close if explicitly asked (`task.finish({ keep: [], close: true })` or `close: true`).
- **Errors**: `CAB_NOT_RUNNING`, `CAB_USER_CONTROL`, `CAB_USER_OWNED`, `CAB_NOT_OWNER`, `CAB_BLOCKED`, `CAB_SENSITIVE_FIELD`, `CAB_NO_PROFILE`, `CAB_AMBIGUOUS`, `CAB_NOT_FOUND`.
- **Modes/Tools**: `ext` (default visible, Extension Bridge), `cdp` (fastest/headless). `show`: `"luxury"` (0ms default shimmer), `"turbo"` (max speed), `"cinema"` (demo cursor). Shortcuts/CLI: `cab open <url>`, `cab clip <url> --out note.md`, `cab tile` (`⌥⇧G`), `cab wall` (`⌥⇧W`), `cab panel`, `cab log`.
