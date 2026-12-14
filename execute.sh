set -euo pipefail

cd "$(dirname "$(realpath "$0")")"

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi

source .venv/bin/activate

python3 -m pip install flask requests

python3 server.py
