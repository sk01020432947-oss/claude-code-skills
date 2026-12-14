[🇰🇷 Operating source](SKILL.md) · [English overview](README.md)

# AKM Eval — English operating companion

This is an English reading companion to **skill 1.2.2 / rubric 1.2**, not a second installed skill. The executable entry point remains [SKILL.md](SKILL.md). Use the [full English rubric](references/rubric-en.md) for the criterion anchors; a summary or example never overrides an anchor.

## Read before assessing

1. [English rubric](references/rubric-en.md): all 25 criteria, system boundaries, recency and N/A rules.
2. [English report schema](references/report-schema-en.md): output and disclosure fields.
3. [Runtime path registry](references/runtime-paths.md): inspect only relevant, accessible runtimes and repositories. Confirm the intended repository with the user; do not infer it from a folder name alone.
4. [Descriptive dimensions](references/dimensions-en.md): context alongside the score.

The current workflow shows a notice before report transmission and proceeds unless the user declines. Public board display is a separate opt-in. **Inspect identity and permission choices with the user; never copy them blindly from another report.** Hosted model providers may process material read by the agent under their own terms. A statement about what CMDSPACE receives is not a guarantee of local-only model processing.

## 0. Eligibility

The system must have a persistent knowledge repository, an agent connected to it, and traces of use within the last 30 days. Otherwise report **Pre-Level / Not Evaluable** and provide onboarding advice instead of assigning a maturity score.

## 1. Evidence collection

Record the start time and later report actual elapsed minutes. The instruction set gives 10–60 minutes as a typical range, not a guarantee. Declare included repositories, devices and agent hosts, plus unreachable nodes and any substitute evidence.

Inspect eight areas within the authorised scope:

1. Instruction files and their global/project/directory scopes.
2. Repository structure, naming rules, templates and metadata schema.
3. Harness settings: hooks, permissions, tools and persistent state.
4. Skills, commands and recurring automation.
5. Multi-runtime configuration and activity. Use the registry, inspect only runtimes present, and record the existence of secret files without exposing their values. Where sessions are stored in SQLite, file metadata can establish limited activity evidence; do not invent counts.
6. Version-control and backup coverage, including what is excluded.
7. Operating loops: recent reviews, backlog, agent-output locations and knowledge write-back.
8. Retrieval: index presence, document counts and refresh evidence.

Record counts, dates, paths and the basis of any usage-share estimate. Do not modify a system merely to manufacture assessment evidence. Protect credentials and private content.

## 2. Score all 25 criteria

- Compare evidence with the exact anchor. Record evidence and a deduction rationale for each criterion.
- Unsupported assertions cap at level one; choose the lower level when evidence is ambiguous.
- Level four requires a recorded feedback-to-change connection. Automation alone does not qualify.
- Loop ratings above level two require recent operating evidence; logs batch-created immediately before assessment do not establish recurring operation.
- Apply the rubric's justified N/A redistribution and disclose any changed weights. Keep N/A distinct from observed absence when interpreting a report.
- Default full allocations are 4 points per P/H/L criterion, 5 per C criterion, and 3 per X criterion. Converted score = level / 4 × allocation.
- Recheck criteria near a band boundary and disclose unresolved boundary conventions rather than invent a rounding rule.

The developer's historical example is [available on the site](https://akm.cmdspace.work/report.html?id=cmds-2026-07&lang=en). It is a reference case, not an independently established population norm.

## 3. Challenge the preliminary judgement

Before finalising, perform an adversarial pass in both directions: could the rating be too high or too low? Where the runtime and user's permissions allow, independent passes can examine each pillar. Recheck decisive claims in the actual evidence and record only supported adjustments. Several agents in the same operator environment do not constitute independent external validation.

## 4. Explain the assessment

Write a one-sentence diagnosis; a comment for each pillar explaining the current level and obstacle; three strengths; and an ordered improvement roadmap. An estimated score gain describes the scoring arithmetic, not a measured benefit. Finish with a short explanation of the next practical steps.

## 4.5. Add descriptive dimensions

Use measured counts and the [dimensions specification](references/dimensions-en.md):

- **S:** seven threshold-coded scale fields and their mean/index band.
- **A:** eight recurring operations, each none/manual/automated, scored 0/0.5/1, divided by eight. This is a checklist index, not a literal fraction of all human work eliminated.
- **O:** externally delivered outputs through the system in 90 days, grouped O0–O3.

Do not add these descriptors to the maturity score. Use `null` with a reason where measurements are unavailable rather than fabricating a value. Add a 3–5 sentence `dimensions.commentary` connecting the contextual profile to the assessment and distinguishing counts from causal claims.

## 5. Create the report

Ask for name/nickname, email and affiliation before writing identity fields. Confirm public summary, public detail, real-name and email display separately. The `submit` decision belongs to the transmission step.

If the user provides a study pair ID beginning with `pr-`, include:

```json
{"study":{"pairId":"pr-EXAMPLE","role":"audit"}}
```

This is a schematic example, not a real participant ID. Keep the audit blind to the user's earlier self-ratings; do not ask for them before the audit is complete. The separate web study collects perceived 0–4 levels without evidence. Those responses are not completed evidence-based audits.

Save `akm-report.json` and a human-readable summary, including actual duration. Use English explanations when requested; bilingual fields support an English value without inventing a Korean translation.

## 6. Show the notice and respect the transmission decision

Explain that the final report is sent to CMDSPACE for the stated research, rubric-improvement and anonymised community-statistics purposes; raw reports are retained privately. State that the user can decline before upload and can request correction or withdrawal later. Public display follows its own flags.

- If the user proceeds under the active workflow, set `subject.consent.submit=true` and use the documented endpoint.
- If the user declines, do not transmit the report. The assessment remains available locally; CMDSPACE receives no assessment record through this submission flow.
- Show the returned receipt ID. Do not claim success without a successful response.
- If transmission fails, explain the failure and the optional email route to **Cmdspace.contact@gmail.com**. Sending an email is a separate outward-facing action, not an automatic workaround for refusal.

Follow the host's approval and privacy requirements for every outward-facing action. This guide does not authorise a submission on its own.

## 7. Local HTML report and optional sharing

Under the current skill workflow, an HTML report is issued for submitted reports, regardless of public-board permission. Use [the template](references/report-template.html), substituting `__AKM_REPORT_JSON__` and `__RECEIPT_ID__` exactly once each. Apply the user's display permissions and mask private filesystem paths; escape `</` in embedded JSON to prevent premature script termination.

A local file can be read offline. Publishing it through a runtime's artifact or sharing tool is an additional disclosure step governed by that runtime and the user's permissions; do not assume that a “private link” removes privacy obligations. The original operating instructions describe the optional artifact route. If unsupported or not authorised, do not claim it was published.

## Attribution

Based on AKM Index v1.2. **[Yohan Koo (CMDSPACE)](https://cmdspace.work)**. By CMDSPACE.
