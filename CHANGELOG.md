# Changelog

## 1.4.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.3.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.2.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.1.1 — work-in-progress checkpoint

- Added in-memory caching to model availability checks (`src/models/availability.py`)
  - 5-minute TTL cache reduces redundant external HTTP calls
  - `check_model_availability()` supports `use_cache` parameter
  - `get_available_models()` bypasses cache for fresh checks when needed
  - All 7 existing tests pass

## 1.1.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.0.0 — work-in-progress checkpoint

- Integrated models/availability.py into FastAPI application
- Added /v1/{model_id}/availability endpoint for real provider availability checks
- Updated /models endpoint to use shared model configuration from availability module
- All 7 existing tests pass

---

Alan Vo · [alanvo.net](https://alanvo.net) · [X: @alanvoasi](https://x.com/alanvoasi)
