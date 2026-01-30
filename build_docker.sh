#!/bin/bash
NAMESPACE="${1:-codebase_b590_app}"
docker build -t "$NAMESPACE" .