#!/usr/bin/env bash
# Convenience setup script for the End-to-End AI Capstone project.
#
# Usage:
#   bash scripts/setup.sh            # core dependencies only
#   bash scripts/setup.sh --voice    # core + optional voice/system-info extras
#
# Creates a local virtual environment in .venv/, installs dependencies,
# and runs the unit test suite so you know immediately if anything is wrong.

set -e

cd "$(dirname "$0")/.."

echo "==> Creating virtual environment in .venv/"
python3 -m venv .venv

echo "==> Activating virtual environment"
# shellcheck disable=SC1091
source .venv/bin/activate

echo "==> Upgrading pip"
pip install --upgrade pip

echo "==> Installing core dependencies"
pip install -r requirements.txt

if [[ "$1" == "--voice" ]]; then
  echo "==> Installing optional voice/system-info dependencies"
  pip install -r requirements-optional.txt
fi

echo "==> Running unit tests"
python -m unittest discover -v -s tests

echo ""
echo "Setup complete. Activate the environment in future shells with:"
echo "    source .venv/bin/activate"
echo ""
echo "Try it out:"
echo "    python demo.py                       # no camera needed"
echo "    python cli.py --enroll \"YourName\"     # enroll your face"
echo "    python cli.py                         # run with real webcam auth"
