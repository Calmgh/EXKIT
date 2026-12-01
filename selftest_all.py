"""EXKIT 全模块自检。

逐模块 `python -m exkit.<name>` 跑；
判定口径（与模块内一致）：
  - 退出码 0                    -> PASS
  - 退出码 0 但输出含 SKIP      -> PASS(-s)，表示有检查因缺样本跳过
  - 非 0                        -> FAIL（打印尾部输出）

用法：
  python selftest_all.py             # 全部
  python selftest_all.py mql_header  # 指定模块
"""
from __future__ import annotations

import io
import os
import subprocess
import sys
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(HERE, "exkit")


def modules():
    out = []
    for fn in sorted(os.listdir(PKG)):
        if not fn.endswith(".py"):
            continue
        name = fn[:-3]
        if name in ("__init__",):
            continue
        out.append(name)
    return out


def run_one(name):
    env = dict(os.environ)
    env.setdefault("PYTHONIOENCODING", "utf-8")
    t0 = time.time()
    try:
        p = subprocess.run(
            [sys.executable, "-m", "exkit." + name],
            cwd=HERE, env=env, capture_output=True, timeout=1800,
        )
    except subprocess.TimeoutExpired:
        return "FAIL", 1800.0, "超时 1800s"
    out = (p.stdout or b"").decode("utf-8", "replace") + \
          (p.stderr or b"").decode("utf-8", "replace")
    dt = time.time() - t0
    tail = "\n".join([ln for ln in out.strip().splitlines()[-6:]])
    if p.returncode == 0:
        return ("PASS(-s)" if "SKIP" in out else "PASS"), dt, tail
    return "FAIL", dt, tail


def main(argv):
    want = argv[1:] or modules()
    rows, fails = [], 0
    print("=" * 70)
    print(" EXKIT 全模块自检")
    print("=" * 70)
    for name in want:
        verdict, dt, tail = run_one(name)
        if verdict == "FAIL":
            fails += 1
        rows.append((name, verdict, dt))
        print("  %-16s %-9s %6.1fs" % (name, verdict, dt))
        if verdict == "FAIL":
            for ln in tail.splitlines():
                print("        | " + ln)
    print("-" * 70)
    n_pass = sum(1 for r in rows if r[1].startswith("PASS"))
    n_skipmode = sum(1 for r in rows if r[1] == "PASS(-s)")
    print(" 共 %d 个模块：通过 %d（其中 %d 有检查因缺样本跳过）· 失败 %d · 用时 %.1fs"
          % (len(rows), n_pass, n_skipmode, fails, sum(r[2] for r in rows)))
    if n_skipmode:
        print(" 提示：设置 EXKIT_SAMPLES 指向真实样本目录可让跳过项真正执行。")
    print("=" * 70)
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
