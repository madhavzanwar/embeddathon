# API probe

- Vector size (dim): **2048**; dtype float32 after adapter; norm 1.000 (1.0 = already normalised)
- Single-query latency ms: p50 551, max 969 (n=10)

## Batch sizes (document kind)
- batch 1: ok, 535 ms total, 1.9 texts/s
- batch 8: ok, 1315 ms total, 6.1 texts/s
- batch 32: ok, 2040 ms total, 15.7 texts/s
- batch 64: ok, 2710 ms total, 23.6 texts/s
- batch 128: ok, 5052 ms total, 25.3 texts/s
- batch 256: ok, 9741 ms total, 26.3 texts/s

## Text length
- 50 chars: ok
- 200 chars: ok
- 500 chars: ok
- 1000 chars: ok
- 2000 chars: ok
- 4000 chars: ok

## Behaviour checks
- Same text twice: cosine 1.00000
- Empty string: returned shape (1, 2048)
- query vs document kind, same text: cosine 1.0000 (1.0 = kind makes no difference; TODO check the API docs for prefixes)

## Cross-language sanity (same meaning vs unrelated)
- EN vs native same meaning: 0.853; EN vs unrelated: 0.413
- EN vs native same meaning: 0.830; EN vs unrelated: 0.432