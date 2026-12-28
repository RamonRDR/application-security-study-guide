"""Run the portal on this machine only: python -m app"""
import uvicorn

from app.main import create_app

uvicorn.run(create_app(), host="127.0.0.1", port=8000)
