# Verification evidence for blood_validation

Toolchain: blood 0.0.27 (#b574eb11, store vintage #b6a0044a)

## blood check
ok: check

## blood lint
ok: 0 lint findings

## blood test --release (fresh execution, cache bypassed)
ok listed=0 picked=9 executed=9 passed=9 failed=0 skipped=0 refused=0

## blood test --list
query-v2 test scope=workspace
blood_validation.card type vectors (depth 0, Direct)
blood_validation.email vectors (depth 0, Direct)
blood_validation.luhn vectors (depth 0, Direct)
blood_validation.normalize digits (depth 0, Direct)
blood_validation.password scores (depth 0, Direct)
blood_validation.slug vectors (depth 0, Direct)
blood_validation.url scheme (depth 0, Direct)
blood_validation.url vectors (depth 0, Direct)
blood_validation.username rules (depth 0, Direct)
ok listed=9 picked=9 executed=0 passed=0 failed=0 skipped=0 refused=0

## Independent vector generator (python3 scripts/gen_vectors.py)
{"email": 27, "url": 24, "slug": 9, "luhn": 15, "card": 18, "all_match": true}
