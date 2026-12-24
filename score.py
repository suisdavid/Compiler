#!/usr/bin/env python3
"""RX Compiler 本地几何平均分。可重跑官方测试，或读取已有报告。"""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

# 2026-12-07 的 Rust 标程实测值，每题三组输入的 cycles 之和。
BASE = {
    "floyd-warshall": 1_069_539_147,
    "graph-bfs": 1_354_773_898,
    "integer-mixing": 115_505_377,
    "jacobi-stencil": 2_058_954_965,
    "knapsack": 1_080_726_686,
    "large-control-flow": 43_802_992,
    "live-state-calls": 828_040_792,
    "loop-state-merges": 290_162_201,
    "matrix-multiply": 1_087_539_993,
    "merge-sort": 3_935_541_751,
    "prime-sieve": 734_530_185,
    "recursive-heap-tree": 3_286_632_162,
    "scalar-optimization": 72_606_149,
}


def root():
    for path in (Path.cwd(), Path(__file__).resolve().parent):
        if (path / "scripts/test.py").is_file() and (path / "Makefile").is_file():
            return path
    return Path.cwd()


def run(repo):
    if not (repo / "scripts/test.py").is_file():
        raise ValueError("请在 Compiler 仓库根目录运行，或指定已有报告。")
    parent = repo / "target/tests"
    parent.mkdir(parents=True, exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix="score-", dir=parent))
    # 使用仓库 Makefile 导出的 BUILD / CODEGEN / RUN，并隔离本次报告。
    rule = '.PHONY: rx-score\nrx-score:\n\t@"$(PYTHON)" scripts/test.py --output-dir "$(SCORE_DIR)"\n'
    cmd = ["make", "-f", "Makefile", "-f", "-", "rx-score", "STAGE=optimization",
           "FILTER=official:optimization", "SCORE_DIR=" + str(out),
           "COMPILE_TIMEOUT=" + os.getenv("COMPILE_TIMEOUT", "120"),
           "RUN_TIMEOUT=" + os.getenv("RUN_TIMEOUT", "600")]
    result = subprocess.run(cmd, cwd=repo, input=rule, text=True, stdout=sys.stderr)
    if result.returncode:
        raise ValueError(f"测试失败，未计分。日志保存在 {out}")
    reports = list(out.glob("run-*/optimization-cycles.json"))
    if len(reports) != 1:
        raise ValueError(f"未生成唯一的 cycles 报告，请检查 {out}")
    return reports[0]


def latest(repo):
    files = [p for pattern in ("tests/run-*/optimization-cycles.json",
                               "tests/score-*/run-*/optimization-cycles.json",
                               "optimization-bench/*/comparison.csv")
             for p in (repo / "target").glob(pattern)]
    if not files:
        raise ValueError("未找到已有报告。去掉 --latest 可重新测试。")
    return max(files, key=lambda p: p.stat().st_mtime_ns)


def case_name(label):
    # 例如 official:optimization:live-state-calls/acc-recursive-...rx@optimization
    name = label.strip().split("/")[0].split("@")[0].split(":")[-1]
    if name not in BASE:
        raise ValueError(f"无法匹配测试题 {label!r}，请检查测试集版本。")
    return name


def from_json(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if data.get("metric") != "REIMU Total cycles":
        raise ValueError("报告的 metric 不是 REIMU Total cycles。")
    pairs = {}
    for row in data["runs"]:
        name, i, n = case_name(row["testcase"]), row["io"], row["cycles"]
        if type(i) is not int or i not in (1, 2, 3) or (name, i) in pairs:
            raise ValueError(f"{name} 输入编号重复或无效 {i!r}")
        if type(n) is not int or n <= 0:
            raise ValueError(f"{name} 的 cycles 必须是正整数。")
        pairs[name, i] = n
    missing = [f"{k}#{i}" for k in BASE for i in (1, 2, 3) if (k, i) not in pairs]
    if missing:
        raise ValueError("报告不完整，缺少 " + ", ".join(missing))
    if sum(pairs.values()) != data["total_cycles"]:
        raise ValueError("报告总 cycles 与各项之和不符。")
    return {k: sum(pairs[k, i] for i in (1, 2, 3)) for k in BASE}


def from_csv(path):
    # benchmark_optimization.sh 生成的按题汇总表，忽略 TOTAL 和已舍入的 RATIO。
    yours, refs = {}, {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["TESTCASE"].strip().upper().startswith("TOTAL"):
                continue
            name = case_name(row["TESTCASE"])
            if name in yours:
                raise ValueError(f"{name} 重复，请使用按题汇总的 comparison.csv。")
            yours[name] = int(row["YOUR CYCLES"].replace(",", ""))
            refs[name] = int(row["BASELINE CYCLES"].replace(",", ""))
            if min(yours[name], refs[name]) <= 0:
                raise ValueError(f"{name} 的 cycles 必须是正整数。")
    if set(BASE) != set(yours):
        raise ValueError("汇总表缺题 " + ", ".join(sorted(set(BASE) - set(yours))))
    return yours, refs


def main():
    parser = argparse.ArgumentParser(description="默认重跑 13 道 Optimization 题，输出各题性能比的几何平均。")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("report", nargs="?", type=Path, help="现有 optimization-cycles.json、your-cycles.json 或 comparison.csv")
    source.add_argument("--latest", action="store_true", help="使用 target 下最新的测试报告，不重跑")
    parser.add_argument("--details", action="store_true", help="同时打印每题的 cycles 和比值")
    args = parser.parse_args()
    repo = root()
    path = args.report or (latest(repo) if args.latest else run(repo))
    print(f"报告  {path}", file=sys.stderr)
    if path.suffix.lower() == ".csv":
        yours, refs = from_csv(path)
        origin = "CSV 内的 BASELINE CYCLES"
    else:
        yours = from_json(path)
        refs, origin = BASE, "2026-12-07 Rust 标程"
    print(f"基准  {origin}", file=sys.stderr)
    ratios = [refs[k] / yours[k] for k in BASE]
    if args.details:
        print(f"{'Benchmark':<23} {'Your cycles':>16} {'Rust cycles':>16} {'Ratio':>11}")
        for k, r in zip(BASE, ratios):
            print(f"{k:<23} {yours[k]:>16,} {refs[k]:>16,} {r:>11.6f}")
        print("Geometric mean =", end=" ")
    print(f"{math.exp(math.fsum(map(math.log, ratios)) / len(ratios)):.8f}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        sys.exit(f"无法计分  {exc}")

