from __future__ import annotations

import argparse
import json
from pathlib import Path

from .runtime import Runtime
from .runners.manual_runner import ManualRunner
from .runners.mock_runner import MockRunner
from .runners.codex_runner import CodexRunner
from .runners.fixture_runner import FixtureRunner


def default_skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="serenity-harness", description="Level 3 harness for serenity-a-share-chokepoint")
    p.add_argument("--skill-root", default=str(default_skill_root()))
    sub = p.add_subparsers(dest="cmd", required=True)

    init = sub.add_parser("init-run")
    init.add_argument("run_dir")
    init.add_argument("--scope", required=True)
    init.add_argument("--mode", default="full_debate")
    init.add_argument("--topology", default="dependency_dag")
    init.add_argument("--time-window", default="6-24 months")

    for name in ["status", "build-prompt", "repair-next", "render-dashboard", "compile-report", "validate-final", "validate-run"]:
        sp = sub.add_parser(name)
        sp.add_argument("run_dir")
        if name == "validate-final":
            sp.add_argument("--report")

    subm = sub.add_parser("submit-output")
    subm.add_argument("run_dir")
    subm.add_argument("task_id")
    subm.add_argument("output_path")

    retry = sub.add_parser("retry-task")
    retry.add_argument("run_dir")
    retry.add_argument("task_id")
    retry.add_argument("--clear-output", action="store_true")
    retry.add_argument("--force", action="store_true", help="allow resetting an ACCEPTED task for rerun after a harness fix")

    rn = sub.add_parser("run-next")
    rn.add_argument("run_dir")
    rn.add_argument("--runner", choices=["manual", "mock", "fixture", "codex"], default="manual")
    rn.add_argument("--fixture")
    rn.add_argument("--codex-timeout", type=int, default=600)

    ra = sub.add_parser("run-all")
    ra.add_argument("run_dir")
    ra.add_argument("--runner", choices=["mock", "fixture", "codex"], default="fixture")
    ra.add_argument("--fixture", required=False)
    ra.add_argument("--max-steps", type=int, default=100)
    ra.add_argument("--continue-on-repair", action="store_true")
    ra.add_argument("--codex-timeout", type=int, default=600)

    rr = sub.add_parser("run-repairs")
    rr.add_argument("run_dir")
    rr.add_argument("--runner", choices=["mock", "fixture", "codex"], default="fixture")
    rr.add_argument("--fixture", required=False)
    rr.add_argument("--max-steps", type=int, default=10)
    rr.add_argument("--codex-timeout", type=int, default=600)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    rt = Runtime(Path(args.skill_root), Path(getattr(args, "run_dir", ".")))

    if args.cmd == "init-run":
        print(json.dumps(rt.init_run(args.scope, args.mode, args.topology, args.time_window), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "status":
        print(json.dumps(rt.status(), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "build-prompt":
        path = rt.build_prompt_for_next()
        print(path if path else "NO_READY_TASK")
        return 0
    if args.cmd == "repair-next":
        path = rt.build_repair_prompt_for_next()
        print(path if path else "NO_REPAIR_TASK")
        return 0
    if args.cmd == "submit-output":
        print(json.dumps(rt.submit_output(args.task_id, Path(args.output_path)), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "retry-task":
        print(json.dumps(rt.retry_task(args.task_id, clear_output=args.clear_output, force=args.force), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "run-next":
        prompt = rt.build_prompt_for_next()
        if not prompt:
            print("NO_READY_TASK")
            return 0
        if args.runner == "manual":
            out = ManualRunner().run(prompt)
        elif args.runner == "mock":
            out = MockRunner(Path(args.fixture) if args.fixture else None).run(prompt)
        elif args.runner == "fixture":
            if not args.fixture:
                raise SystemExit("--fixture is required for fixture runner")
            out = FixtureRunner(Path(args.fixture)).run(prompt)
        else:
            out = CodexRunner(timeout_seconds=args.codex_timeout).run(prompt)
        print(json.dumps({"prompt": str(prompt), "output": str(out), "note": "submit output after editing if needed"}, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "run-all":
        if args.runner == "mock":
            runner = MockRunner(Path(args.fixture) if args.fixture else None)
        elif args.runner == "fixture":
            if not args.fixture:
                raise SystemExit("--fixture is required for fixture runner")
            runner = FixtureRunner(Path(args.fixture))
        else:
            runner = CodexRunner(timeout_seconds=args.codex_timeout)
        print(json.dumps(rt.run_until_blocked_or_complete(runner, max_steps=args.max_steps, stop_on_repair=not args.continue_on_repair), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "run-repairs":
        if args.runner == "mock":
            runner = MockRunner(Path(args.fixture) if args.fixture else None)
        elif args.runner == "fixture":
            if not args.fixture:
                raise SystemExit("--fixture is required for fixture runner")
            runner = FixtureRunner(Path(args.fixture))
        else:
            runner = CodexRunner(timeout_seconds=args.codex_timeout)
        print(json.dumps(rt.run_repairs(runner, max_steps=args.max_steps), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "render-dashboard":
        print(rt.render_dashboard())
        return 0
    if args.cmd == "compile-report":
        print(rt.compile_report())
        return 0
    if args.cmd == "validate-final":
        print(json.dumps(rt.validate_final_report(Path(args.report) if args.report else None), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "validate-run":
        print(json.dumps(rt.validate_run(), ensure_ascii=False, indent=2))
        return 0
    raise AssertionError(args.cmd)


if __name__ == "__main__":
    raise SystemExit(main())
