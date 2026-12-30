# Experimental POC Defaults

All values are configuration, not production constants:

- Upload: 100 MB
- Media duration: 30 minutes
- Child chunks: 700 target / 1,200 maximum tokens
- Parent context: 2,500 tokens
- Dense/sparse candidates: 30 / 30
- HyDE: 20 maximum
- Query variants: 3 maximum
- Rerank pool: 80
- Final passages: 8-12
- Graph: 8 seeds, depth 2, 50 paths, 30 source chunks
- Retrieval retries: 2; answer retries: 1
- Memory retention: 90 days
- Worker retries: 3

Evaluate changes against `apps/backend/tests/evaluation/dataset.json` and record quality,
latency, token, estimated-cost, owner-isolation, and deletion metrics.
