"""Starts the service of the exercise, which is wrong on purpose, only for this machine: python -m app"""
import uvicorn

uvicorn.run("app.main:app", host="127.0.0.1", port=8010)
