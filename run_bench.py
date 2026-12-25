#!/usr/bin/env python3
"""Jadeight (j8) 跨语言性能基准：解释器 / --jit / CPython / Node / Java JIT / Java -Xint / C -O2。

用法：
  python3 run_bench.py [--j8c /path/to/j8c] [--j8run /path/to/j8run] [--repeats 3]

特性：
- 自动编译 fib/loop/sieve 的 -O0/-O2 字节码与 C -O2 基线、Java .class；
- 每次运行都断言输出校验值（fib=2178309, loop=1250000025000000, sieve=148933）；
- 每次运行前重新编译 j8 模块（确保测的是同一份源码）；
- 结果写入 results.json（含机器信息、版本、全部单次耗时、min/median）。
"""
import argparse
import json
import os
import platform
import statistics
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECT = {"fib": "2178309", "loop": "1250000025000000", "sieve": "148933"}


def sh(cmd, cwd=HERE, timeout=120):
    r = subprocess.run([str(x) for x in cmd], cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"command failed ({r.returncode}): {cmd}\n{r.stderr[:400]}")
    return r.stdout


def parse_j8(out: str) -> str:
    lines = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("=====") or not line:
            continue
        lines.append(line)
    if len(lines) == 1 and lines[0].isdigit():
        return lines[0]
    if lines and all(len(l) == 1 and l.isdigit() for l in lines):
        return "".join(lines)
    raise ValueError(f"unexpected j8 output lines: {lines!r}")


def run_timed(cmd, is_j8, cwd=HERE):
    t0 = time.perf_counter()
    r = subprocess.run([str(x) for x in cmd], cwd=cwd, capture_output=True, text=True, timeout=300)
    dt = time.perf_counter() - t0
    if r.returncode != 0:
        raise RuntimeError(f"rc={r.returncode} stderr={r.stderr[:300]}")
    val = parse_j8(r.stdout) if is_j8 else r.stdout.strip()
    return dt, val


def cmd_version(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        s = (out.stdout or out.stderr).splitlines()
        return s[0].strip() if s else ""
    except Exception:
        return "unavailable"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--j8c", default=os.environ.get("J8C", str(HERE.parent / "JadeightCompiler" / "build" / "j8c")))
    ap.add_argument("--j8run", default=os.environ.get("J8RUN", str(HERE.parent / "JadeightCompiler" / "build" / "j8run")))
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--out", default=str(HERE / "results.json"))
    args = ap.parse_args()
    j8c, j8run = Path(args.j8c).resolve(), Path(args.j8run).resolve()

    build_dir = HERE / "build"
    build_dir.mkdir(exist_ok=True)

    # 1. 构建所有被测二进制
    bc = {}
    for opt in ("O0", "O2"):
        bc[opt] = {}
        for b in EXPECT:
            p = build_dir / f"{b}_{opt}.bc"
            sh([j8c, HERE / f"bench_{b}.j8", "-o", p, f"-{opt}"])
            bc[opt][b] = p
    for b in EXPECT:
        sh(["gcc", "-O2", HERE / f"bench_{b}.c", "-o", build_dir / f"{b}_c"])
    sh(["javac", HERE / "BenchFib.java", HERE / "BenchLoop.java", HERE / "BenchSieve.java"], cwd=build_dir)
    # 把 Java 源放进 build 目录编译（javac -d 更稳）
    sh(["javac", "-d", build_dir, HERE / "BenchFib.java", HERE / "BenchLoop.java", HERE / "BenchSieve.java"])

    # (impl_name, is_j8, cmd_fn(bench))
    JCLS = {"fib": "BenchFib", "loop": "BenchLoop", "sieve": "BenchSieve"}
    impls = [
        ("j8 -O2 interp", True, lambda b: [j8run, bc["O2"][b]]),
        ("j8 -O2 --jit", True, lambda b: [j8run, bc["O2"][b], "--jit"]),
        ("j8 -O0 interp", True, lambda b: [j8run, bc["O0"][b]]),
        ("j8 -O0 --jit", True, lambda b: [j8run, bc["O0"][b], "--jit"]),
        ("CPython 3.10", False, lambda b: ["python3", HERE / f"bench_{b}.py"]),
        ("Node 24", False, lambda b: ["node", HERE / f"bench_{b}.mjs"]),
        ("Java 17 (JIT)", False, lambda b: ["java", "-cp", build_dir, JCLS[b]]),
        ("Java 17 (-Xint)", False, lambda b: ["java", "-Xint", "-cp", build_dir, JCLS[b]]),
        ("C (gcc -O2)", False, lambda b: [build_dir / f"{b}_c"]),
    ]

    meta = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "cpu": next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), platform.processor()),
        "os": f"{platform.system()} {platform.release()}",
        "versions": {
            "CPython": cmd_version(["python3", "--version"]),
            "Node": cmd_version(["node", "--version"]),
            "Java": cmd_version(["java", "-version"]),
            "gcc": cmd_version(["gcc", "--version"]),
        },
        "expect": EXPECT,
        "repeats": args.repeats,
        "note": "j8 编译产物与 C/Java 均在本次会话内重新构建；每项均校验精确输出。loop 为纯算术循环（C 与 JIT 下常量折叠/消除为已知语义）。",
    }
    results = {}
    raw_times = {}

    for name, is_j8, mkcmd in impls:
        for b in EXPECT:
            times = []
            for _ in range(args.repeats):
                dt, val = run_timed(mkcmd(b), is_j8)
                if val != EXPECT[b]:
                    raise RuntimeError(f"[校验失败] {b} / {name}: got {val!r}, expected {EXPECT[b]}")
                times.append(round(dt, 4))
            key = f"{b}|{name}"
            raw_times[key] = times
            results[key] = round(min(times), 4)
            print(f"  {b:6s} {name:18s} min={min(times):8.3f}s  runs={['%.3f' % t for t in times]}", flush=True)

    out_doc = {"meta": meta, "min_seconds": results, "all_times_seconds": raw_times}
    Path(args.out).write_text(json.dumps(out_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n已写入 {args.out}")


if __name__ == "__main__":
    main()
