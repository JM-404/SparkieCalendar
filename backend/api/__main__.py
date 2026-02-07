import uvicorn

from backend.api.app import app


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=3078, log_level="info")
