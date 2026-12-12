# ENet socket buffers

ENet asks for 256 KiB UDP receive and send buffers (`ENET_HOST_RECEIVE_BUFFER_SIZE` and `ENET_HOST_SEND_BUFFER_SIZE`, set in `enet_host_create`).
Godot's socket wrapper, `ENetUDP::set_option` in `thirdparty/enet/enet_godot.cpp`, handles only `NONBLOCK`, `BROADCAST`, and `REUSEADDR`, and returns -1 for `RCVBUF` and `SNDBUF`, so every ENet socket keeps the OS default.
The defaults vary by machine. Measured in December 2026: 64 KiB on one Windows 11 desktop, 128 KiB on the Windows Server 2025 runner, about 208 KiB on the Ubuntu runner (as Linux reports it, 1 MiB on one image), and 768 KiB on macOS.

This probe runs an ENet server and client as two headless processes on loopback.
The server sends a payload at a fixed rate.
The client stalls for a moment once a second, as a game does on a slow frame, so datagrams queue in its socket while it isn't polling.
When the queue outgrows the receive buffer, the OS drops datagrams: an unreliable message loses a fragment and is never delivered, and a reliable one waits for ENet to resend.

## Run

```sh
python run.py --godot /path/to/godot
```

It needs Python 3 and nothing else.

| Flag | Default | Meaning |
|---|---|---|
| `--sizes` | `30000,60000,90000,120000` | Payload sizes in bytes, one case each |
| `--modes` | `unreliable,reliable` | ENet transfer mode; reliable resends what the OS drops, so loss shows as delay, not as missing messages |
| `--rate` | `30` | Payloads the server sends per second |
| `--seconds` | `10` | How long the server sends; both sides then run 3 s more so late packets arrive |
| `--hitch-ms` | `100` | How long the client stops polling each time; a comma-separated list sweeps |
| `--hitch-every` | `1` | Seconds between client stalls |
| `--repeats` | `1` | Runs per case |
| `--no-throttle` | off | Hold ENet's packet throttle at full, so the sender never drops unreliable packets itself |

Each case starts a fresh server and client on its own port, and the client starts only once the server prints that it is listening.
It prints the OS's default UDP buffer sizes, one JSON line per case, and a table, and writes `results.json`.
During a stall of *h* ms at *r* payloads a second, about *r* × *h* / 1000 payloads arrive while the client isn't reading; once they outgrow the receive buffer, datagrams are dropped.

The `enet-socket-buffers` workflow runs it on Windows, macOS, and Linux with an official Godot release, checked against the release's SHA-512 sums.
Run it from the Actions tab to pick the Godot version, payload sizes, or stall length.

Its `rcvbuf` input sets the system's default UDP receive buffer before probing, on Linux and macOS; Windows only reads that setting at boot.
Because Godot ignores ENet's request, every ENet socket gets the system default, so setting the default to 256 KiB gives the stock engine the buffer ENet asks for.
On Linux the default is set to twice the input, since Linux allots twice what a program requests.

## Reading the result

Compare runs on one OS with only `rcvbuf` changed: the engine, the probe, and the loopback link stay the same, so a change in delivery comes from the buffer.
Comparing across OSes is weaker, since each runner differs in more than its buffer.

Loopback has no loss of its own, but ENet's packet throttle does: when it sees round-trip time rise during a long stall, the sender drops some unreliable packets on purpose.
`--no-throttle` holds the throttle at full on both sides, which takes ENet's own dropping out of the comparison. The probe counts delivery; it doesn't attribute each missing message to a cause.

[`RESULTS.md`](RESULTS.md) has a sweep of buffer sizes, stall lengths, and payload sizes on all three runner OSes, with a link to each run.
