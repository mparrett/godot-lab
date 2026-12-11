# ENet socket buffers

ENet asks for 256 KiB UDP receive and send buffers (`ENET_HOST_RECEIVE_BUFFER_SIZE` and `ENET_HOST_SEND_BUFFER_SIZE`, set in `enet_host_create`).
Godot's socket wrapper, `ENetUDP::set_option` in `thirdparty/enet/enet_godot.cpp`, handles only `NONBLOCK`, `BROADCAST`, and `REUSEADDR`, and returns -1 for `RCVBUF` and `SNDBUF`, so every ENet socket keeps the OS default.
On Windows that default is 64 KiB; on macOS and Linux it is several times larger.

This probe runs an ENet server and client as two headless processes on loopback.
The server sends a payload at a fixed rate.
The client stalls for a moment once a second, as a game does on a slow frame, so datagrams queue in its socket while it isn't polling.
When the queue outgrows the receive buffer, the OS drops datagrams: an unreliable message loses a fragment and is never delivered, and a reliable one waits for ENet to resend.

## Run

```sh
python run.py --godot /path/to/godot
```

It needs Python 3 and nothing else.
`--sizes`, `--modes`, `--rate`, `--seconds`, `--hitch-ms`, and `--hitch-every` change the case; `python run.py -h` lists them.
It prints the OS's default UDP buffer sizes, one JSON line per case, and a table, and writes `results.json`.

The `enet-socket-buffers` workflow runs it on Windows, macOS, and Linux with an official Godot release, checked against the release's SHA-512 sums.
Run it from the Actions tab to pick the Godot version, payload sizes, or stall length.

## Reading the result

The comparison that matters is across platforms at the same payload size.
A payload that is delivered whole on macOS and Linux and lost on Windows points at the receive buffer, since the engine, the probe, and the loopback link are the same.
Loopback has no loss of its own, so every drop is the receiving socket's.
