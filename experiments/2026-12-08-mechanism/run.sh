#!/usr/bin/env bash
set -euo pipefail
task_root=/data/dyy/codex-runs/mixfusion-mechanism-20261208
old_root=/data/dyy/codex-runs/mixfusion-blog-20261206
task_source=$old_root/vllm-omni-f56cd7103dfbded4c39e1ffb5404b484fed376fa
export PYTHONPATH=
source /data/dyy/env_setup.sh
DYY
export LD_LIBRARY_PATH="/data/dyy/.local/lib/python3.12/site-packages/nvidia/cudnn/lib:$LD_LIBRARY_PATH"
export PYTHONPATH="$task_root:$task_source:$old_root/runtime-vllm033:/data/dyy/.local/lib/python3.12/site-packages:$PYTHONPATH"
export OMP_NUM_THREADS=4
export PYTHONDONTWRITEBYTECODE=1
export HF_HUB_OFFLINE=1
cd "$task_source"
task_phase=${1:-measure}
export MIXFUSION_MECHANISM_PHASE=$task_phase
task_code=0
if test "$task_phase" = measure; then
  python "$task_root/model_probe.py" --model /data/models/hub/Qwen-Image --output "$task_root/measure" --extended mechanism > "$task_root/measure.log" 2>&1 || task_code=$?
else
  nsys profile --trace=cuda,nvtx,osrt --sample=none --cpuctxsw=none --cuda-graph-trace=node --capture-range=cudaProfilerApi --capture-range-end=stop --force-overwrite=true --output="$task_root/timeline" python "$task_root/model_probe.py" --model /data/models/hub/Qwen-Image --output "$task_root/trace" --extended mechanism > "$task_root/trace.log" 2>&1 || task_code=$?
fi
printf '%s\n' "$task_code" > "$task_root/$task_phase.exit"
tail -18 "$task_root/$task_phase.log"
exit "$task_code"
