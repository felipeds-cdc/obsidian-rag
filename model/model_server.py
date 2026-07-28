from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import json
import time

app = FastAPI(title="Local Model Service")

MODEL_BACKEND = os.getenv("MODEL_BACKEND", "gpt4all")
MODEL_PATH = os.getenv("MODEL_PATH", "/data/models")

class GenRequest(BaseModel):
    prompt: str
    max_tokens: int = 256

# lazy load backend
model = None

def load_gpt4all():
    global model
    try:
        from gpt4all import GPT4All
    except Exception as e:
        raise RuntimeError("gpt4all not installed: " + str(e))
    # expect user to mount a model binary in MODEL_PATH
    files = [f for f in os.listdir(MODEL_PATH)] if os.path.exists(MODEL_PATH) else []
    if not files:
        raise RuntimeError(f"No model file found in {MODEL_PATH}. Download a quantized gpt4all .bin and mount it.")
    model_file = os.path.join(MODEL_PATH, files[0])
    print("Loading GPT4All model:", model_file)
    model = GPT4All(model=model_file)
    return model

@app.post("/generate")
def generate(req: GenRequest):
    global model
    if MODEL_BACKEND == "gpt4all":
        if model is None:
            try:
                load_gpt4all()
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        # call model
        try:
            resp = model.generate(req.prompt, max_tokens=req.max_tokens)
            # gpt4all generate API may differ; attempt best-effort
            text = resp if isinstance(resp, str) else str(resp)
            return {"text": text}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    else:
        raise HTTPException(status_code=501, detail=f"Backend {MODEL_BACKEND} not implemented. See model README.")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)
