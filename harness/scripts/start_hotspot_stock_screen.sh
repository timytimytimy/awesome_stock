#!/usr/bin/env bash
set -euo pipefail

# Serenity A-share Chokepoint Level 3 Harness launcher
# Task: 预测未来6-24个月的热点方向筛选股票推荐
# Boundary: 输出研究候选/观察池优先级，不输出买卖建议、仓位、目标价或交易指令。

SKILL_ROOT="${SERENITY_SKILL_ROOT:-/Users/liumiao/.codex/skills/serenity-a-share-chokepoint}"
RUNS_ROOT="${SERENITY_RUNS_ROOT:-$SKILL_ROOT/runs}"
PYTHON_BIN="${PYTHON_BIN:-python3}"
MODE="${SERENITY_MODE:-full_debate}"
TOPOLOGY="${SERENITY_TOPOLOGY:-dependency_dag}"
TIME_WINDOW="${SERENITY_TIME_WINDOW:-6-24 months}"
RUNNER="${SERENITY_RUNNER:-manual}"
FIXTURE_DIR="${SERENITY_FIXTURE_DIR:-$SKILL_ROOT/harness/tests/fixtures/full_debate}"
AUTO_RUN="${SERENITY_AUTO_RUN:-0}"

TASK_SCOPE="${1:-预测未来6-24个月的热点方向，按 scheme-first / public-evidence-first / multi-agent debate 方法筛选 A 股研究候选/观察池优先级；重点寻找二三四阶 chokepoint 公司。仅输出研究分析，不构成投资建议，不输出买卖建议、仓位、目标价或交易指令。}"

if [[ ! -d "$SKILL_ROOT" ]]; then
  echo "ERROR: skill root not found: $SKILL_ROOT" >&2
  exit 1
fi

mkdir -p "$RUNS_ROOT"
RUN_ID="$(date '+%Y%m%d-%H%M%S')-hotspot-stock-screen"
RUN_DIR="$RUNS_ROOT/$RUN_ID"

export PYTHONPATH="$SKILL_ROOT${PYTHONPATH:+:$PYTHONPATH}"

echo "== Serenity A-share Chokepoint Harness Launcher =="
echo "Skill root : $SKILL_ROOT"
echo "Run dir    : $RUN_DIR"
echo "Mode       : $MODE"
echo "Topology   : $TOPOLOGY"
echo "Runner     : $RUNNER"
echo "Task scope : $TASK_SCOPE"
echo "Boundary   : 研究分析，不构成投资建议。"
echo

"$PYTHON_BIN" -m harness.cli init-run "$RUN_DIR" \
  --mode "$MODE" \
  --topology "$TOPOLOGY" \
  --time-window "$TIME_WINDOW" \
  --scope "$TASK_SCOPE"

echo
echo "== Initial status =="
"$PYTHON_BIN" -m harness.cli status "$RUN_DIR"

FIRST_PROMPT=""

if [[ "$AUTO_RUN" != "1" ]]; then
  echo
  echo "== Build first prompt =="
  FIRST_PROMPT="$($PYTHON_BIN -m harness.cli build-prompt "$RUN_DIR")"
  echo "$FIRST_PROMPT"
fi

if [[ "$AUTO_RUN" == "1" ]]; then
  echo
  echo "== Auto run enabled =="
  case "$RUNNER" in
    fixture)
      "$PYTHON_BIN" -m harness.cli run-all "$RUN_DIR" --runner fixture --fixture "$FIXTURE_DIR"
      ;;
    mock)
      "$PYTHON_BIN" -m harness.cli run-all "$RUN_DIR" --runner mock
      ;;
    codex)
      "$PYTHON_BIN" -m harness.cli run-all "$RUN_DIR" --runner codex
      ;;
    manual)
      echo "AUTO_RUN=1 with SERENITY_RUNNER=manual is not supported; use fixture/mock/codex." >&2
      exit 2
      ;;
    *)
      echo "ERROR: unsupported SERENITY_RUNNER=$RUNNER" >&2
      exit 2
      ;;
  esac
fi

echo
echo "== Dashboard =="
"$PYTHON_BIN" -m harness.cli render-dashboard "$RUN_DIR"

echo
echo "== Next steps =="
cat <<EOF
1) Open the first prompt:
   ${FIRST_PROMPT:-Use the prompts/ directory in the run directory if AUTO_RUN was enabled.}

2) Run the agent/Codex with that prompt. The agent must return YAML or Markdown-fenced YAML with:
   artifacts:
   handoff_packets:

3) Save the output to a file, then submit it, for example:
   PYTHONPATH="$SKILL_ROOT" \\
   $PYTHON_BIN -m harness.cli submit-output "$RUN_DIR" stage_0_orchestration__agent_1 /path/to/agent-output.yaml

4) Continue:
   PYTHONPATH="$SKILL_ROOT" $PYTHON_BIN -m harness.cli status "$RUN_DIR"
   PYTHONPATH="$SKILL_ROOT" $PYTHON_BIN -m harness.cli build-prompt "$RUN_DIR"
   PYTHONPATH="$SKILL_ROOT" $PYTHON_BIN -m harness.cli validate-run "$RUN_DIR"
   PYTHONPATH="$SKILL_ROOT" $PYTHON_BIN -m harness.cli render-dashboard "$RUN_DIR"

Optional full fixture smoke test:
   SERENITY_AUTO_RUN=1 SERENITY_RUNNER=fixture "$0"

Run directory:
   $RUN_DIR
EOF
