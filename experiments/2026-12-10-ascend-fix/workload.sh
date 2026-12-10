#!/usr/bin/env bash
set -euo pipefail
root=/tmp/mixfusion-blog-fixed-20261210-r2
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONUNBUFFERED=1
task_base_pythonpath="${PYTHONPATH:-}"
export PYTHONPATH="$root/fixed-source${task_base_pythonpath:+:$task_base_pythonpath}"
cd "$root/fixed-source"
python "$root/environment.py"
python -m pytest tests/diffusion/mixfusion tests/diffusion/hooks/test_mixfusion_hooks.py tests/diffusion/models/qwen_image/test_mixfusion.py tests/diffusion/sched/test_mixfusion_shape_relaxation.py -o addopts= -m 'core_model and cpu' --run-level core_model -q
export MIXFUSION_SOURCE_ROOT="$root/fixed-source"
export MIXFUSION_SOURCE_REVISION=bb35947-plus-11865-57b4214
python "$root/probe.py" --model /dataset/models/Qwen-Image --output "$root/fixed" --steps 20 --repeats 8 --scenario all --skip-profile
export PYTHONPATH="$root/baseline-source${task_base_pythonpath:+:$task_base_pythonpath}"
export MIXFUSION_SOURCE_ROOT="$root/baseline-source"
export MIXFUSION_SOURCE_REVISION=bb35947c6c629b495ed214e26d21544eaeec2761
cd "$root/baseline-source"
python "$root/probe.py" --model /dataset/models/Qwen-Image --output "$root/baseline" --steps 20 --repeats 8 --scenario all --skip-profile
printf 'both_model_processes_exit=0\n'
