#!/usr/bin/env bash
# Bash helper invoked by the Python application.
set -u
echo "Shell: ${BASH_VERSION:-unknown}"
echo "Timestamp: $(date '+%Y-%m-%d %H:%M:%S %Z')"
echo "Host: $(hostname 2>/dev/null || echo unavailable)"
echo "Current user: ${USER:-unknown}"
echo "Current directory: $(pwd)"
