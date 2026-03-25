#!/bin/bash
# Drag a CSV file onto this icon to launch PaperTinder
cd "$(dirname "$0")"
python3 papertinder.py "$@"
