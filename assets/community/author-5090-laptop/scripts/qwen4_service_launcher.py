"""Start Qwen4 Basalt/gateway as hidden detached processes on Windows."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\chenhua\Desktop\qwen4-35b-a3b-5090")
BASALT_ROOT = ROOT / "basalt" / "v0.7.3" / "basalt-v0.7.3-windows-x64"
BASALT_EXE = BASALT_ROOT / "bin" / "basalt.exe"
SERVE_VENV = ROOT / "basalt" / "serve-venv" / "Scripts"
CONFIG = ROOT / "docs" / "benchmarks" / "matrix-configs" / "serve-c4-1m-vision.json"
LOGDIR = ROOT / "docs" / "benchmarks" / "matrix-logs"
GW_DIR = ROOT / "docs" / "scripts"
GW_SCRIPT = GW_DIR / "qwen4_lb_gateway.py"
GW_CONFIG = GW_DIR / "qwen4-lb-config.json"
PY = Path(r"C:\Python314\python.exe")
ENVFILE = Path(r"C:\Users\chenhua\.config\lifepurpose\qwen4_lb.env")

CREATE_FLAGS = 0
if os.name == "nt":
    CREATE_FLAGS = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)


def clean_env() -> dict:
    env = os.environ.copy()
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
        env.pop(k, None)
    return env


def start_basalt() -> None:
    LOGDIR.mkdir(parents=True, exist_ok=True)
    env = clean_env()
    env["PATH"] = str(SERVE_VENV) + os.pathsep + env.get("PATH", "")
    env["PYTHONUTF8"] = "1"
    env["PYTHONHOME"] = ""
    env["PYTHONPATH"] = ""
    out = open(LOGDIR / "serve-c4-1m-vision.log", "ab", buffering=0)
    err = open(LOGDIR / "serve-c4-1m-vision.err.log", "ab", buffering=0)
    proc = subprocess.Popen(
        [str(BASALT_EXE), "serve", "--config", str(CONFIG), "--request-lines", "--health-loading", "503"],
        cwd=str(BASALT_ROOT),
        env=env,
        stdout=out,
        stderr=err,
        creationflags=CREATE_FLAGS,
        close_fds=True,
    )
    (LOGDIR / "serve-c4-1m-vision.pid").write_text(str(proc.pid), encoding="ascii")
    print(f"basalt_pid={proc.pid}")


def start_gateway() -> None:
    GW_DIR.mkdir(parents=True, exist_ok=True)
    env = clean_env()
    env["PYTHONUTF8"] = "1"
    for line in ENVFILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    out = open(GW_DIR / "qwen4_lb_gateway.log", "ab", buffering=0)
    err = open(GW_DIR / "qwen4_lb_gateway.err.log", "ab", buffering=0)
    proc = subprocess.Popen(
        [str(PY), "-u", str(GW_SCRIPT), str(GW_CONFIG)],
        cwd=str(GW_DIR),
        env=env,
        stdout=out,
        stderr=err,
        creationflags=CREATE_FLAGS,
        close_fds=True,
    )
    (GW_DIR / "qwen4_lb_gateway.pid").write_text(str(proc.pid), encoding="ascii")
    print(f"gateway_pid={proc.pid}")


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in {"start-basalt", "start-gateway"}:
        print("usage: qwen4_service_launcher.py start-basalt|start-gateway", file=sys.stderr)
        raise SystemExit(2)
    if sys.argv[1] == "start-basalt":
        start_basalt()
    else:
        start_gateway()


if __name__ == "__main__":
    main()
