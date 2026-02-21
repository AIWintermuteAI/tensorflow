#!/usr/bin/env python3
"""Bisects XNNPACK commits for TensorFlow Lite CMake wheel mismatches.

This helper runs a user-provided command with `TFLITE_XNNPACK_GIT_TAG` set to
candidate revisions, so callers can compile and validate `tflite_runtime` at
each step of a binary search.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path


def run_command(cmd: str, env: dict[str, str], cwd: Path | None) -> int:
  print(f"\n$ {cmd}")
  completed = subprocess.run(cmd, shell=True, env=env, cwd=cwd)
  return completed.returncode


def git_output(repo: Path, *args: str) -> str:
  return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()


def ensure_repo(repo: Path, remote_url: str) -> None:
  if (repo / ".git").exists():
    subprocess.check_call(["git", "fetch", "--all", "--tags"], cwd=repo)
    return

  repo.parent.mkdir(parents=True, exist_ok=True)
  subprocess.check_call(["git", "clone", remote_url, str(repo)])


def collect_candidates(repo: Path, good: str, bad: str) -> list[str]:
  revs = git_output(repo, "rev-list", "--ancestry-path", "--reverse", f"{good}..{bad}")
  candidates = [good]
  if revs:
    candidates.extend(revs.splitlines())
  if candidates[-1] != bad:
    candidates.append(bad)
  return candidates


def short_sha(repo: Path, rev: str) -> str:
  return git_output(repo, "rev-parse", "--short", rev)


def parse_args() -> argparse.Namespace:
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument("--good", required=True, help="Known good XNNPACK commit.")
  parser.add_argument("--bad", required=True, help="Known bad XNNPACK commit.")
  parser.add_argument(
      "--command",
      required=True,
      help=(
          "Shell command that builds/tests tflite_runtime. "
          "Exit 0 for good behavior, non-zero for bad behavior."
      ),
  )
  parser.add_argument(
      "--xnnpack-repo",
      default="/tmp/xnnpack",
      help="Path to a local XNNPACK git checkout used to enumerate commits.",
  )
  parser.add_argument(
      "--repo-url",
      default="https://github.com/google/XNNPACK.git",
      help="Remote URL used when cloning XNNPACK.",
  )
  parser.add_argument(
      "--cwd",
      default=None,
      help="Working directory for --command (defaults to current directory).",
  )
  parser.add_argument(
      "--skip-boundary-checks",
      action="store_true",
      help="Skip verifying that --good passes and --bad fails before bisecting.",
  )
  return parser.parse_args()


def main() -> int:
  args = parse_args()
  repo = Path(args.xnnpack_repo).resolve()
  command_cwd = Path(args.cwd).resolve() if args.cwd else None

  ensure_repo(repo, args.repo_url)
  candidates = collect_candidates(repo, args.good, args.bad)

  print("Candidate count:", len(candidates))
  print("Good:", short_sha(repo, args.good), "Bad:", short_sha(repo, args.bad))

  base_env = os.environ.copy()

  def run_for_revision(rev: str) -> bool:
    env = base_env.copy()
    env["TFLITE_XNNPACK_GIT_TAG"] = rev
    print(f"\nTesting XNNPACK {short_sha(repo, rev)} ({rev})")
    return run_command(args.command, env=env, cwd=command_cwd) == 0

  if not args.skip_boundary_checks:
    if not run_for_revision(args.good):
      print("ERROR: --good revision failed the command.", file=sys.stderr)
      return 2
    if run_for_revision(args.bad):
      print("ERROR: --bad revision passed the command.", file=sys.stderr)
      return 2

  lo = 0
  hi = len(candidates) - 1

  while hi - lo > 1:
    mid = (lo + hi) // 2
    rev = candidates[mid]
    is_good = run_for_revision(rev)
    if is_good:
      lo = mid
      print(f"Result: GOOD @ {short_sha(repo, rev)}")
    else:
      hi = mid
      print(f"Result: BAD  @ {short_sha(repo, rev)}")

  culprit = candidates[hi]
  previous = candidates[lo]

  print("\nFirst bad XNNPACK revision:", culprit)
  print("Short SHA:", short_sha(repo, culprit))
  print("Previous good revision:", previous)
  print("Short SHA:", short_sha(repo, previous))
  return 0


if __name__ == "__main__":
  sys.exit(main())
