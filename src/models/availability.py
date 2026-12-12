"""Model availability checking for atlas-foundry-144"""

import httpx
import asyncio
import time
from typing import Dict, List, Optional

# Model configuration with endpoints
MODEL_CONFIGS = {
    "deepseek-v4.1-flash": {
        "name": "DeepSeek V4.1 Flash",
        "provider": "deepseek",
        "free": True,
        "check_url": "https://api.deepseek.com/v1/models",
        "description": "Free tier with no usage cap"
    },
    "kimi-k3": {
        "name": "Kimi K3",
        "provider": "kimi",
        "free": True,
        "check_url": "https://api.kimi.ai/v1/models",
        "description": "Free tier with no usage cap"
    },
    "glm-5.3-flash": {
        "name": "GLM 5.3 Flash",
        "provider": "z.ai",
        "free": True,
        "check_url": "https://open.bigmodel.cn/api/v1/models",
        "description": "Free tier inference"
    }
}

# In-memory cache: model_id -> {"available": bool, "checked_at": timestamp}
_availability_cache: Dict[str, Dict] = {}
_CACHE_TTL = 300  # 5 minutes cache


def _is_cache_valid(cache_entry: Dict) -> bool:
    """Check if a cache entry is still within TTL."""
    if "checked_at" not in cache_entry:
        return False
    elapsed = time.monotonic() - cache_entry["checked_at"]
    return elapsed < _CACHE_TTL


async def check_model_availability(model_id: str, timeout: float = 5.0, use_cache: bool = True) -> Optional[Dict]:
    """Check if a model is currently available.

    Uses caching by default to avoid redundant external HTTP calls.
    Set use_cache=False to force a fresh check.
    """
    if model_id not in MODEL_CONFIGS:
        return None

    # Check cache first if enabled
    if use_cache and model_id in _availability_cache:
        cached = _availability_cache[model_id]
        if _is_cache_valid(cached):
            return {"available": cached["available"], "config": MODEL_CONFIGS[model_id],
                    "from_cache": True}

    config = MODEL_CONFIGS[model_id]
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.get(config["check_url"])
            available = resp.status_code == 200
    except Exception:
        available = False

    # Update cache
    _availability_cache[model_id] = {"available": available, "checked_at": time.monotonic()}

    return {"available": available, "config": config, "from_cache": False}


async def get_available_models() -> Dict[str, Dict]:
    """Get all models with their availability status.

    Results are cached per-call; individual model checks use the
    per-model cache from check_model_availability.
    """
    results = {}
    async with httpx.AsyncClient() as client:
        tasks = []
        for model_id in MODEL_CONFIGS:
            tasks.append(check_model_availability(model_id, use_cache=False))
        results_dict = await asyncio.gather(*tasks)

    for model_id, result in zip(MODEL_CONFIGS.keys(), results_dict):
        results[model_id] = result

    return results


def get_model_info(model_id: str) -> Optional[Dict]:
    """Get model configuration info."""
    return MODEL_CONFIGS.get(model_id)
