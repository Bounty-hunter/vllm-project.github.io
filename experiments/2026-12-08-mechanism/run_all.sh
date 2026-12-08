#!/usr/bin/env bash
set -euo pipefail
task_root=/data/dyy/codex-runs/mixfusion-mechanism-20261208
bash "$task_root/run.sh" measure
bash "$task_root/run.sh" trace
nsys export --type=sqlite --force-overwrite=true --output="$task_root/timeline.sqlite" "$task_root/timeline.nsys-rep" > "$task_root/export.log" 2>&1
printf '0\n' > "$task_root/all.exit"
