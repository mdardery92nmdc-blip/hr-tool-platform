#!/usr/bin/env sh
set -eu
python -m uvicorn main:app --reload
