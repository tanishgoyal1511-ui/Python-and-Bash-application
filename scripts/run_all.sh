#!/usr/bin/env bash
# One-command pipeline: checks -> tests -> analysis -> traces -> screenshots.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p outputs/charts outputs/trace_images logs screenshots
echo "[1/6] Environment";  python3 --version
python3 -c "import matplotlib" 2>/dev/null || echo "  warning: matplotlib missing -> charts skipped (pip install -r requirements.txt)"
echo "[2/6] Unit + integration tests"
python3 -m unittest discover -s tests -v 2>&1 | tee outputs/test_report.txt | tail -n 6
echo "[3/6] Analysis (tables, CSV, charts)"
python3 main.py --analyze > outputs/analysis_console.txt
echo "[4/6] Demo trace";    python3 main.py --demo > outputs/demo_trace.txt
echo "[5/6] Scripted menu session (flow + invalid input handling)"
python3 main.py --menu < data/menu_script.txt > outputs/menu_session_trace.txt
bash scripts/log_summary.sh > outputs/log_summary.txt
echo "[6/6] Screenshots";  python3 tools/make_screenshots.py
echo "Done. See outputs/ (charts, traces, trace_images)"
