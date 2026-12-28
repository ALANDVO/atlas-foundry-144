from fastapi import FastAPI, HTTPException, Path
from fastapi.responses import JSONResponse
import uvicorn
import httpx
import os
import asyncio

from src.models.availability import get_available_models, get_model_info, MODEL_CONFIGS

app = FastAPI(
    title="atlas-foundry-144",
    description="Free AI/ML model access - DeepSeek V4.1 Flash, Kimi K3 and other frontier models",
    version="0.1.0"
)

@app.get("/")
async def root():
    return {"message": "atlas-foundry-144 - Free AI/ML model access", "status": "online"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/models")
async def list_models():
    """List available free AI/ML models with their configuration."""
    models = await get_available_models()
    model_list = {}
    for model_id, info in models.items():
        model_list[model_id] = info["config"]
    return {"models": model_list, "count": len(model_list)}

@app.get("/v1/{model_id}")
async def get_model_info_endpoint(model_id: str):
    """Get model information by model ID."""
    config = get_model_info(model_id)
    if config is None:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")
    
    return {
        "model": config["name"],
        "provider": config["provider"],
        "free": config["free"],
        "description": config["description"]
    }

@app.post("/v1/{model_id}/chat")
async def chat_with_model(model_id: str):
    """Chat with a specific model."""
    config = get_model_info(model_id)
    if config is None:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")
    
    return {
        "provider": config["provider"],
        "model": config["name"],
        "message": f"Free access to {config['name']} - {config['description']}",
        "free": config["free"]
    }

@app.get("/v1/{model_id}/availability")
async def model_availability(model_id: str):
    """Check actual availability of a model by querying its provider endpoint."""
    if model_id not in MODEL_CONFIGS:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not configured. Available models: {', '.join(MODEL_CONFIGS.keys())}")
    
    config = MODEL_CONFIGS[model_id]
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(config["check_url"])
            available = resp.status_code == 200
    except httpx.TimeoutException:
        available = False
        raise HTTPException(
            status_code=503,
            detail=f"Model {model_id} unavailable: provider endpoint timeout"
        )
    except httpx.ConnectError:
        available = False
        raise HTTPException(
            status_code=503,
            detail=f"Model {model_id} unavailable: provider endpoint connection refused"
        )
    except httpx.HTTPStatusError as e:
        available = False
        raise HTTPException(
            status_code=503,
            detail=f"Model {model_id} unavailable: provider returned HTTP {e.response.status_code}"
        )
    except httpx.RequestError:
        available = False
        raise HTTPException(
            status_code=503,
            detail=f"Model {model_id} unavailable: provider endpoint request failed"
        )
    except Exception as e:
        available = False
        raise HTTPException(
            status_code=503,
            detail=f"Model {model_id} unavailable: provider endpoint unreachable ({type(e).__name__})"
        )
    
    return {
        "model": model_id,
        "available": available,
        "provider": config["provider"],
        "check_url": config["check_url"]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
