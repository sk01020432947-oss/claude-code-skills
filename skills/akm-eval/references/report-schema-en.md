[한국어 schema](report-schema.md) · [English overview](../README.md)

# AKM report schema v1.2 — English companion

A report is one `akm-report.json` object. This guide explains the existing fields; it is not a new JSON Schema validator or a changed consent policy. The canonical operating contract is [report-schema.md](report-schema.md).

## Top-level fields

| Field | Meaning |
|---|---|
| `schemaVersion` | `"1.2"`; the submission contract accepts supported 1.x reports |
| `id` | Report identifier, matching `[a-z0-9-]{3,64}` |
| `assessment` | Date, rubric version, execution mode, evaluator and optional verification details |
| `subject` | User-confirmed identity and disclosure choices |
| `environment` | Device, knowledge repository, runtimes, usage basis and metrics |
| `scores` | Total, band, five pillar scores and exactly 25 criterion entries |
| `qualitative` | Diagnosis, pillar comments, strengths, improvements and guidance |
| `dimensions` | Optional scale/autonomy/output context; not extra maturity points |
| `history` | Optional earlier assessments or milestones; not independent execution proof |
| `study` | Pairing metadata for the separate self-report/audit workflow |

Bilingual text fields use `{ "ko": "...", "en": "..." }`; the documented contract allows either language to be supplied. A report ID is not necessarily a unique person, system or execution.

## Assessment

- `date`: assessment date in `YYYY-MM-DD` form.
- `durationMinutes`: optional actual elapsed minutes from assessment start to report completion.
- `rubricVersion`: for this rubric, `"1.2.0"` (distinct from skill release 1.2.2).
- `mode`: execution label such as `self-run`, `remote-kit`, or `local-parallel-audit`.
- `modeLabel`: bilingual description of that mode.
- `evaluator`: a factual description of the evaluator; do not describe an internal agent as independent external verification.
- `verification`: optional `panels`, `spotChecks`, and `adjustments` containing criterion/from/to/reason.

The study web form additionally uses `self-report` for perceived ratings without artefact inspection. That is a separate measurement condition, not an ordinary audit with the evidence gate disabled.

## Subject and consent

Confirm these with the user; never inherit another person's identity from a reference report.

```json
{
  "name": "Example Researcher",
  "nickname": "example-operator",
  "email": "example@example.org",
  "affiliation": "Example organisation",
  "consent": {
    "submit": false,
    "publicCard": false,
    "publicDetail": false,
    "showRealName": false,
    "showEmail": false
  }
}
```

This is a fictional illustration, not a submission-ready report.

- `submit`: transmission permission; the endpoint requires true for submission.
- `publicCard`: permission for a public board summary.
- `publicDetail`: permission for the detailed public report.
- `showRealName` and `showEmail`: separate identity-display choices.

False public-display flags do not cancel transmission when `submit` is true. Conversely, choosing public display does not override a declined transmission. Display flags do not automatically establish permission for every secondary research use.

## Environment

`device`, `os` and `knowledgeBase` describe the inspected system. `knowledgeBase` may contain `type`, `notes` and `detail`. `runtimes` entries may include `name`, `role` and `usageShare`; the sum of shares is at most one, with dormant runtimes at zero. Explain the evidence for shares in `usageBasis`.

`metrics` is extensible. Recommended keys include `skills`, `mcp`, `hooks`, `index` and `inbox`, with a bilingual label and value. A count does not, by itself, prove use or quality. Avoid secrets and unnecessary personal paths.

## Scores

- `total`: the submitted weighted total.
- `band`, `bandLabel`: maturity band and bilingual label, interpreted with the rubric's stated conventions.
- `pillars`: exactly P/C/H/L/X, each with `score`, `max` and a bilingual name.
- `criteria`: exactly P1–P5, C1–C5, H1–H5, L1–L5 and X1–X5. Each has an ID, name, integer `level` from 0 through 4, and a `note` containing evidence and deduction rationale.

The documented ingestion check compares the total with the sum of pillar scores within 0.05. It does not independently inspect source artefacts or prove that every N/A decision is admissible. Justified N/A cases redistribute weight within a pillar under the rubric; explain this distinctly from an observed zero.

Default full allocations are P/H/L:4 points, C:5 points, X:3 points per criterion. Converted contribution = level/4 × allocation. Disclose any alternative weights and do not silently change band boundaries.

## Qualitative assessment

- `diagnosis`: one-sentence overall description.
- `pillarComments`: why each pillar has its level and what limits it.
- `strengths`: three substantive strengths.
- `improvements`: action, target criterion, estimated score gain and optional completion date in `applied`.
- `guide`: a short practical next-step explanation.

Estimated score gain is level change × criterion allocation/4, not an empirical productivity effect.

## Descriptive dimensions (optional)

| Component | Fields / calculation |
|---|---|
| `scale` | Measured `notes`, `stores`, `runtimes`, `automations`, `skills`, `humans`, `yearsActive`; threshold-coded mean `index` and S/M/L/XL `band` |
| `autonomy` | Checklist keys `backup`, `indexing`, `measurement`, `retrospective`, `hygiene`, `secrets`, `promotion`, `memoryGc`; values `none`, `manual`, `auto`; `score=(auto+0.5×manual)/8` |
| `output` | `count90d`, O0–O3 `band`, and optional `kinds` |
| `commentary` | Three to five sentences interpreting the profile alongside maturity |

Use `null` with an explanation where a measurement is unavailable rather than inventing a value. See [the English dimensions specification](dimensions-en.md) for thresholds. The autonomy value is a checklist index, including half credit for manual operations—not the literal fraction of all work automated.

## History and study pairing

History entries use a date, total, band and note. Different receipts or history rows are not sufficient proof of independent reassessments.

For a user-supplied study pair ID, an audit report records `study.pairId` and `study.role="audit"`. Preserve the blind audit: do not ask the operator for their previous self-ratings before finishing the audit.

## Submission response

The documented endpoint is `POST https://akm.cmdspace.work/api/submit`, with JSON content, `subject.consent.submit=true`, and a payload limit of 300 KB. A successful response contains `ok`, `receiptId` and storage information. The server wraps reports with `receiptId` and `receivedAt` for private retention. Use the receipt for correction or withdrawal requests.

This document does not perform a submission. Respect the active workflow's notice, refusal and host permission requirements.
