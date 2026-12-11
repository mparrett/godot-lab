"""Run probe.gd as a server and a client process for each payload size, and
print a table of what the client received. Standard library only.

    python run.py --godot /path/to/godot
"""

import argparse
import json
import os
import platform
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def default_udp_buffers():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        return (
            s.getsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF),
            s.getsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF),
        )
    finally:
        s.close()


def temp_log():
    fd, name = tempfile.mkstemp(suffix=".log")
    os.close(fd)
    return Path(name)


def result_line(text):
    for line in text.splitlines():
        if line.startswith("RESULT "):
            return json.loads(line[len("RESULT ") :])
    return None


def run_case(godot, size, reliable, hitch_ms, args, port):
    common = [
        f"--port={port}",
        f"--size={size}",
        f"--rate={args.rate}",
        f"--seconds={args.seconds}",
        f"--hitch-ms={hitch_ms}",
        f"--hitch-every={args.hitch_every}",
        f"--reliable={'true' if reliable else 'false'}",
        f"--throttle={'false' if args.no_throttle else 'true'}",
    ]
    base = [godot, "--headless", "--path", str(HERE), "-s", "probe.gd", "--"]
    server_log = temp_log()
    client_log = temp_log()
    with open(server_log, "w") as so, open(client_log, "w") as co:
        server = subprocess.Popen(base + ["--role=server"] + common, stdout=so, stderr=subprocess.STDOUT)
        # On Windows, a datagram sent before the server's socket exists can leave
        # the client's socket reporting a reset, and the client never connects.
        deadline = time.monotonic() + 30
        while "LISTENING" not in server_log.read_text(errors="replace"):
            if server.poll() is not None or time.monotonic() > deadline:
                server.kill()
                return {"size": size, "reliable": reliable, "error": "server never listened", "server_tail": server_log.read_text(errors="replace")[-1500:]}
            time.sleep(0.1)
        client = subprocess.Popen(base + ["--role=client"] + common, stdout=co, stderr=subprocess.STDOUT)
        timeout = args.seconds + 30
        try:
            client.wait(timeout=timeout)
            server.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            client.kill()
            server.kill()
            return {"size": size, "reliable": reliable, "error": "timeout"}
    server_out = server_log.read_text(errors="replace")
    client_out = client_log.read_text(errors="replace")
    server_log.unlink()
    client_log.unlink()
    s, c = result_line(server_out), result_line(client_out)
    if not s or not c or "error" in s or "error" in c:
        return {
            "size": size,
            "reliable": reliable,
            "error": "no result",
            "server_tail": server_out[-1500:],
            "client_tail": client_out[-1500:],
        }
    c["hitch_ms"] = hitch_ms
    c["sent"] = s["sent"]
    c["delivered_pct"] = round(100.0 * c["received"] / max(1, s["sent"]), 1)
    return c


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
    p.add_argument("--sizes", default="30000,60000,90000,120000")
    p.add_argument("--modes", default="unreliable,reliable", help="unreliable, reliable, or both, comma-separated")
    p.add_argument("--rate", type=float, default=30.0)
    p.add_argument("--seconds", type=float, default=10.0)
    p.add_argument("--hitch-ms", default="100", help="client stall per hitch, in ms; a comma-separated list sweeps")
    p.add_argument("--repeats", type=int, default=1)
    p.add_argument("--no-throttle", action="store_true", help="hold ENet's packet throttle at full on both sides")
    p.add_argument("--hitch-every", type=float, default=1.0)
    p.add_argument("--port", type=int, default=27900)
    p.add_argument("--output", default=str(HERE / "results.json"))
    args = p.parse_args()
    modes = []
    for m in (x.strip() for x in args.modes.split(",")):
        for mode in ("unreliable", "reliable") if m == "both" else (m,):
            if mode not in ("unreliable", "reliable"):
                p.error(f"unknown mode {mode!r}; use unreliable, reliable, or both")
            if mode not in modes:
                modes.append(mode)

    version = subprocess.run([args.godot, "--headless", "--version"], capture_output=True, text=True).stdout.strip().splitlines()[-1]
    rcv, snd = default_udp_buffers()
    header = {
        "os": f"{platform.system()} {platform.release()}",
        "godot": version,
        "default_udp_rcvbuf": rcv,
        "default_udp_sndbuf": snd,
        "rate": args.rate,
        "seconds": args.seconds,
        "hitch_ms": args.hitch_ms,
        "repeats": args.repeats,
        "throttle": not args.no_throttle,
        "hitch_every": args.hitch_every,
    }
    print(json.dumps(header))
    rows = []
    sizes = [int(x) for x in args.sizes.split(",")]
    hitches = [int(x) for x in args.hitch_ms.split(",")]
    case = 0
    for repeat in range(args.repeats):
        for mode in modes:
            for hitch in hitches:
                for size in sizes:
                    row = run_case(args.godot, size, mode == "reliable", hitch, args, args.port + case % 50)
                    row["repeat"] = repeat
                    row.setdefault("hitch_ms", hitch)
                    case += 1
                    print(json.dumps(row), flush=True)
                    rows.append(row)

    lines = [
        f"### {header['os']}, {header['godot']}",
        "",
        f"Default UDP buffers: receive {rcv:,} B, send {snd:,} B. "
        f"Server sends {args.rate:g}/s for {args.seconds:g} s; client stalls once every {args.hitch_every:g} s. "
        f"ENet throttle {'off' if args.no_throttle else 'on'}. "
        f"{args.repeats} run(s) per cell; each cell is the mean delivered share, with the range when runs differ.",
    ]
    for mode in modes:
        lines += [
            "",
            f"**{mode}**",
            "",
            "| Stall ms | " + " | ".join(f"{x:,} B" for x in sizes) + " |",
            "|---:|" + "---:|" * len(sizes),
        ]
        for hitch in hitches:
            cells = []
            for size in sizes:
                group = [r for r in rows if r["size"] == size and r["hitch_ms"] == hitch and r["reliable"] == (mode == "reliable")]
                ok = [r["delivered_pct"] for r in group if "error" not in r]
                if not ok:
                    cells.append("error")
                    continue
                mean = sum(ok) / len(ok)
                cell = f"{mean:.1f}%"
                if min(ok) != max(ok):
                    cell += f" ({min(ok):g}–{max(ok):g})"
                if len(ok) < len(group):
                    cell += f", {len(group) - len(ok)} error"
                cells.append(cell)
            lines.append(f"| {hitch} | " + " | ".join(cells) + " |")
    table = "\n".join(lines) + "\n"
    print(table)
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(table + "\n")
    Path(args.output).write_text(json.dumps({"header": header, "rows": rows}, indent=2) + "\n")
    return 1 if any("error" in r for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
