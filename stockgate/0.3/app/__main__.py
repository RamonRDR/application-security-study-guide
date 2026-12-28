"""Run the portal on this machine only: python -m app"""
import uvicorn

from app.main import create_app

# No proxy is in front, so nobody may choose their own address with X-Forwarded-For.
uvicorn.run(create_app(), host="127.0.0.1", port=8000, proxy_headers=False)
