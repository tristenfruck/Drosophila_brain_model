#!/bin/bash
# Starts the live fly simulator. Double-click on a Mac, or run ./start.command
cd "$(dirname "$0")" || exit 1
for py in .venv/bin/python "$HOME/miniforge3/envs/brian2/bin/python" python3; do
  if "$py" -c "import numpy, pandas, pyarrow" 2>/dev/null; then exec "$py" server.py "$@"; fi
done
echo "First start: installing numpy, pandas and pyarrow into simulator/.venv"
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && exec .venv/bin/python server.py "$@"
