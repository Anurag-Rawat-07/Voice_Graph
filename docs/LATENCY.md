# Latency

How fast does "speak → running graph" feel? We measure each stage separately so we know what to
optimise.

## What is measured

| Stage | Start | End | Where it is measured |
|-------|-------|-----|----------------------|
| Upload | `MediaRecorder.stop()` | request received by backend | frontend `performance.now()` + backend log |
| STT | transcriber call start | transcript returned | backend structlog `stt_ms` |
| Plan | planner call start | validated `Workflow` | backend structlog `plan_ms` (+ `repair_attempts`) |
| Tool call | `call_tool` start | result | `StepRun.duration_ms` |
| Run total | `Run.started_at` | `Run.finished_at` | DB |
| Event delivery | event persisted | rendered in UI | `Event.ts` vs frontend receive time |
| End to end | key released | graph visible | frontend `performance.now()` |

## Method

- Use the same audio clip and transcript for every comparison (store them under `backend/tests/evals/`).
- Warm up once, then run **10 times**; report **p50 and p95**, not the average.
- Note provider, model (from env), region/network and time of day: free tiers vary.
- Log fields are emitted by `app/logging.py` with `run_id`; a small script can aggregate them
  (TBD - milestone M10).

## Results

| Date | Stage | Provider / model (env) | p50 ms | p95 ms | Notes |
|------|-------|------------------------|--------|--------|-------|
| TBD - milestone M2 | STT | | | | |
| TBD - milestone M3 | Plan | | | | |
| TBD - milestone M5 | Tool call / run | | | | |
| TBD - milestone M10 | End to end | | | | |
