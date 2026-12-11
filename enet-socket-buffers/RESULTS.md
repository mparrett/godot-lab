# Results

Measured 2026-12-11 on GitHub-hosted runners with the official Godot 4.7.2 (`4.7.2.stable.official.ed1daf0bf`).
Unreliable payloads at 30/s for 6 s, ENet throttle held at full (`--no-throttle`), client stalls once a second, 3 runs per cell.
Each cell is the mean share of payloads delivered.

The workflow's `rcvbuf` input set the system default UDP receive buffer before each Linux and macOS run; Windows can't change it without a reboot, so its runs are all at its default.
Since Godot ignores ENet's 256 KiB request, the 256 KiB rows are what the stock engine would get if it honoured the request.
Linux reports and allots twice the requested size, so its "reported" column is twice the setting.

## Linux (ubuntu-latest)

**Receive buffer: setting 64 KiB, reported 131,072 B** ([run 48886689081](https://github.com/mparrett/godot-lab/actions/runs/48886689081))

| Stall ms | 30 KB | 60 KB | 90 KB | 120 KB |
|---:|---:|---:|---:|---:|
| 0 | 100.0% | 100.0% | 0.0% | 0.0% |
| 50 | 100.0% | 98.5% | 11.3% | 0.0% |
| 100 | 97.2% | 94.4% | 5.0% | 0.0% |
| 200 | 88.9% | 86.1% | 4.4% | 0.0% |
| 400 | 72.2% | 69.4% | 0.0% | 0.0% |

**Receive buffer: setting 128 KiB, reported 262,144 B** ([run 48886702703](https://github.com/mparrett/godot-lab/actions/runs/48886702703))

| Stall ms | 30 KB | 60 KB | 90 KB | 120 KB |
|---:|---:|---:|---:|---:|
| 0 | 100.0% | 100.0% | 100.0% | 100.0% |
| 50 | 100.0% | 100.0% | 99.4% | 99.4% |
| 100 | 100.0% | 97.2% | 94.4% | 94.4% |
| 200 | 97.2% | 88.9% | 86.1% | 86.1% |
| 400 | 80.6% | 72.2% | 69.4% | 69.4% |

**Receive buffer: setting 256 KiB, reported 524,288 B** ([run 48886715255](https://github.com/mparrett/godot-lab/actions/runs/48886715255))

| Stall ms | 30 KB | 60 KB | 90 KB | 120 KB |
|---:|---:|---:|---:|---:|
| 0 | 100.0% | 100.0% | 100.0% | 100.0% |
| 50 | 100.0% | 100.0% | 100.0% | 100.0% |
| 100 | 100.0% | 100.0% | 100.0% | 97.2% |
| 200 | 100.0% | 97.2% | 91.7% | 88.9% |
| 400 | 94.4% | 80.6% | 75.0% | 72.2% |

**Receive buffer: setting 1024 KiB, reported 2,097,152 B** ([run 48886727885](https://github.com/mparrett/godot-lab/actions/runs/48886727885))

| Stall ms | 30 KB | 60 KB | 90 KB | 120 KB |
|---:|---:|---:|---:|---:|
| 0 | 100.0% | 100.0% | 100.0% | 100.0% |
| 50 | 100.0% | 100.0% | 100.0% | 100.0% |
| 100 | 100.0% | 100.0% | 100.0% | 100.0% |
| 200 | 100.0% | 100.0% | 100.0% | 100.0% |
| 400 | 100.0% | 100.0% | 100.0% | 94.4% |

## macOS (macos-latest)

**Receive buffer: setting 128 KiB, reported 131,072 B** ([run 48886702703](https://github.com/mparrett/godot-lab/actions/runs/48886702703))

| Stall ms | 30 KB | 60 KB | 90 KB | 120 KB |
|---:|---:|---:|---:|---:|
| 0 | 100.0% | 95.4% | 71.3% | 69.2% |
| 50 | 98.7% | 93.7% | 67.0% | 62.4% |
| 100 | 97.6% | 90.0% | 65.3% | 62.2% |
| 200 | 86.8% | 79.3% | 55.6% | 57.9% |
| 400 | 72.9% | 65.9% | 46.3% | 47.0% |

**Receive buffer: setting 256 KiB, reported 262,144 B** ([run 48886715255](https://github.com/mparrett/godot-lab/actions/runs/48886715255))

| Stall ms | 30 KB | 60 KB | 90 KB | 120 KB |
|---:|---:|---:|---:|---:|
| 0 | 100.0% | 100.0% | 97.6% | 96.5% |
| 50 | 100.0% | 99.3% | 92.0% | 91.8% |
| 100 | 99.6% | 97.2% | 89.0% | 85.9% |
| 200 | 99.1% | 88.9% | 81.6% | 79.2% |
| 400 | 82.0% | 72.6% | 63.5% | 64.4% |

**Receive buffer: setting 1024 KiB, reported 1,048,576 B** ([run 48886727885](https://github.com/mparrett/godot-lab/actions/runs/48886727885))

| Stall ms | 30 KB | 60 KB | 90 KB | 120 KB |
|---:|---:|---:|---:|---:|
| 0 | 100.0% | 100.0% | 100.0% | 100.0% |
| 50 | 100.0% | 100.0% | 100.0% | 100.0% |
| 100 | 100.0% | 100.0% | 100.0% | 100.0% |
| 200 | 100.0% | 100.0% | 99.6% | 98.7% |
| 400 | 100.0% | 99.6% | 88.2% | 85.5% |

## Windows Server 2025 (windows-latest)

**Receive buffer: default, reported 131,072 B** ([run 48886689081](https://github.com/mparrett/godot-lab/actions/runs/48886689081))

| Stall ms | 30 KB | 60 KB | 90 KB | 120 KB |
|---:|---:|---:|---:|---:|
| 0 | 100.0% | 100.0% | 100.0% | 100.0% |
| 50 | 100.0% | 100.0% | 99.4% | 98.7% |
| 100 | 100.0% | 97.2% | 94.4% | 94.4% |
| 200 | 94.4% | 88.9% | 86.1% | 86.1% |
| 400 | 77.8% | 68.1% | 69.0% | 69.0% |

**Receive buffer: default, reported 131,072 B** ([run 48886702703](https://github.com/mparrett/godot-lab/actions/runs/48886702703))

| Stall ms | 30 KB | 60 KB | 90 KB | 120 KB |
|---:|---:|---:|---:|---:|
| 0 | 100.0% | 100.0% | 100.0% | 100.0% |
| 50 | 100.0% | 100.0% | 97.2% | 98.7% |
| 100 | 100.0% | 97.2% | 94.0% | 94.0% |
| 200 | 94.4% | 88.7% | 86.1% | 86.1% |
| 400 | 77.8% | 72.2% | 69.4% | 69.4% |

**Receive buffer: default, reported 131,072 B** ([run 48886715255](https://github.com/mparrett/godot-lab/actions/runs/48886715255))

| Stall ms | 30 KB | 60 KB | 90 KB | 120 KB |
|---:|---:|---:|---:|---:|
| 0 | 100.0% | 100.0% | 100.0% | 100.0% |
| 50 | 100.0% | 100.0% | 98.7% | 97.2% |
| 100 | 100.0% | 97.0% | 92.4% | 92.2% |
| 200 | 94.4% | 88.3% | 85.9% | 85.7% |
| 400 | 77.8% | 72.0% | 69.0% | 69.4% |

**Receive buffer: default, reported 131,072 B** ([run 48886727885](https://github.com/mparrett/godot-lab/actions/runs/48886727885))

| Stall ms | 30 KB | 60 KB | 90 KB | 120 KB |
|---:|---:|---:|---:|---:|
| 0 | 100.0% | 100.0% | 99.6% | 100.0% |
| 50 | 100.0% | 100.0% | 97.6% | 97.2% |
| 100 | 100.0% | 97.2% | 94.4% | 94.4% |
| 200 | 94.4% | 88.9% | 86.1% | 86.1% |
| 400 | 77.8% | 72.2% | 69.0% | 67.6% |

The macOS run at 64 KiB never got a runner and has no results.
