# godot-lab

Small, self-contained Godot experiments: reproductions for engine issues, and probes that measure one behaviour across platforms.
Each lives in its own folder with a README, and its workflow in `.github/workflows/` runs it on GitHub's hosted runners.

| Experiment | What it checks |
|---|---|
| [`enet-socket-buffers/`](enet-socket-buffers/) | Whether ENet's requested 256 KiB UDP socket buffers reach the socket, and what the OS default costs when a receiver stalls |
