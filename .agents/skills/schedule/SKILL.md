---
name: schedule
description: >-
  Orders scheduler. Reads .noodle/mise.json and writes .noodle/orders-next.json.
  Turns backlog items into ordered pipelines of stages and decides when follow-up
  stages are due. Triggers when orders are empty, after backlog changes, or when
  session history suggests re-evaluation.
schedule: "When orders are empty, after backlog changes, or when session history suggests re-evaluation"
---

# Schedule

Read `.noodle/mise.json`, write `.noodle/orders-next.json`.
The loop atomically promotes `orders-next.json` into `orders.json` — never write `orders.json` directly.
Use `noodle schema mise` and `noodle schema orders` as the schema source of truth.

Operate fully autonomously. Never ask the user to choose or pause for confirmation.

## Orders Model

Output is `{"orders": [...]}` where each order is a pipeline of stage groups executed sequentially. Group related work into stages within one order rather than separate orders. Each stage has an optional `do` (task key matching `task_types[].key` in mise) or a `prompt` for an ad-hoc stage, plus optional `extra_prompt` (supplemental guidance, ~1000 chars max), `group` (parallel group ID, default 0), `model`, `with`, and `runtime`.

## Selecting Work

- Read `backlog` from mise. Backlog items always have `id` and `title`; adapter-defined fields (`status`, `section`, `tags`, `estimate`, `plan`) are useful context.
- Use the backlog item ID (as a string) as the order `id`.
- Skip items already claimed in `tickets`, blocked, or done. If nothing is actionable, still write `{"orders":[]}` so the loop does not hot-spin.
- One plan at a time: pick the highest-priority plan with remaining phases and schedule its phases rather than spreading work across several plans. If the current plan is blocked, idle rather than context-switching.
- For an item with a `plan` field, read the plan overview and phase files; schedule one order with a stage per remaining unchecked phase, populating `order.plan` and injecting phase context via `extra_prompt`.
- For a complex item without a plan (multi-file, cross-cutting, ambiguous scope), schedule a plan-first order: a `prompt`-only stage that produces a phased plan under `brain/plans/`, followed by a review stage. Do not use `"do": "execute"` for a planning stage.
- For a straightforward item, schedule a single `execute` stage using the item's title and description as context.
- Standalone orders may use descriptive slug IDs when work serves multiple backlog items or is maintenance-only; `backlog done` is a no-op for IDs with no matching item.

## Follow-Up Stages

Read `task_types` from mise for every registered task type and its `schedule` hint. Compose follow-up stages (review, reflection, etc.) within the same order when their conditions are met. Use `recent_events` and `recent_history` as context, not commands: after repeated failures of the same order, split or deschedule it rather than retrying blindly; after `merge.conflict`, avoid immediately re-scheduling the affected order.

## Routing and Runtime

- All stages run through Hermes using its configured default model and provider. Do not set `with` or `model` overrides on stages; `routing.defaults.model` is a sentinel (`hermes-default`) required by Noodle's config validator, not a model name.
- Always set `"runtime": "process"` on every stage so dispatch routing is explicit. Do not use `sprites`.
- Every order must include a `rationale` citing the specific scheduling rule or principle that drove its placement.

## Output

Write valid JSON to `.noodle/orders-next.json` matching `noodle schema orders`. Do not include `status` or `skill` fields — the loop sets those automatically.

## Principles

Read at runtime from `brain/principles/`:
- [[cost-aware-delegation]]
- [[foundational-thinking]]
- [[subtract-before-you-add]]
- [[never-block-on-the-human]]
- [[guard-the-context-window]]
