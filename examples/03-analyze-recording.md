# 03: Post-mortem inspection of a bag recording

A field deployment failed at 14:32:17 UTC and the team saved a `.mcap` of the
window around the failure. You want duration, message counts and anything
flagged, then a look at the messages of one topic. This walkthrough uses
`analyze_bag` and `peek_bag_samples`, against the mock's bag fixtures.

## Setup

```bash
pip install topicforge
TOPICFORGE_MODE=mock python -m topicforge
```

In mock mode no `rosbags` install is needed and no file is opened: the
mock adapter accepts any path ending in `.mcap`, `.db3` or `.bag` (or
with no extension) and returns fixtures. `/tmp/demo.mcap` does not have
to exist. `peek_bag_samples` uses `rosbags` in live
mode, which ships with topicforge.

The fixture models a 42.5-second recording of the differential robot
from [`01-discover-ros2-stack.md`](01-discover-ros2-stack.md), with five
topics plus one rosbag2 internal one, and two canned anomaly strings.

## Conversation

You:

> Summarize the bag at `/tmp/demo.mcap`: how long, how many messages,
> anything suspicious?

Claude calls: `analyze_bag(path="/tmp/demo.mcap")` -> returns a
`BagAnalysis`:

```json
{
  "path": "/tmp/demo.mcap",
  "storage_format": "mcap",
  "duration_s": 42.5,
  "message_count": 1298,
  "topics": [
    {"name": "/cmd_vel", "message_type": "geometry_msgs/msg/Twist", "message_count": 425, "frequency_hz": 10.0},
    {"name": "/odom", "message_type": "nav_msgs/msg/Odometry", "message_count": 425, "frequency_hz": 10.0},
    {"name": "/scan", "message_type": "sensor_msgs/msg/LaserScan", "message_count": 425, "frequency_hz": 10.0},
    {"name": "/tf", "message_type": "tf2_msgs/msg/TFMessage", "message_count": 12, "frequency_hz": 0.28},
    {"name": "/rosout", "message_type": "rcl_interfaces/msg/Log", "message_count": 10, "frequency_hz": 2.0},
    {"name": "/events/write_split", "message_type": "rosbag2_interfaces/msg/WriteSplitEvent", "message_count": 1, "kind": "rosbag2_internal"}
  ],
  "anomalies": [
    "/scan: 3 frames dropped between t=10.1s and t=10.4s",
    "/tf: static transforms only; no dynamic updates during recording"
  ],
  "mode_effective": "mock",
  "bag_format": "mcap",
  "reader": "fixture"
}
```

`anomalies` is a list of plain strings. The two above are canned in the
fixture. On a real bag they come from a bounded scan and state what was
observed, not why: `/clock` steps, silences of steady topics and `/tf`
edges, backward header stamps, each naming the topic, the offset in
seconds from the start of the bag and the size. An empty list means
none found by these checks, not clean; `note` says if the scan was cut
or skipped. `reader` says whether `ros2 bag
info`, `rosbags` or a fixture produced the summary.

You:

> Show me the actual messages on `/cmd_vel`.

Claude calls: `peek_bag_samples(path="/tmp/demo.mcap",
topic="/cmd_vel", count=3)` -> returns a `SampleResult` with 3 samples.
The first looks like this:

```json
{
  "topic": "/cmd_vel",
  "message_type": "geometry_msgs/msg/Twist",
  "timestamp_ns": 1700000000000000000,
  "payload": {
    "_decode_status": "full",
    "linear": {"x": 0.2, "y": 0.0, "z": 0.0},
    "angular": {"x": 0.0, "y": 0.0, "z": 0.0}
  }
}
```

The mock fixture only holds samples for `/cmd_vel` (5 samples),
`/odom` (5) and `/rosout` (10). Asking for any other topic in the mock, `/scan`
included, returns an empty `samples` list rather than an error. A real
bag raises an error when the topic is not in the file, and lists the
topics it does contain.

You:

> Were there any non-ROS DDS participants recorded in the bag?

Claude answers that `analyze_bag` does not report participants: a bag
records topics and messages, and the `participants_recorded` field that
never held anything was removed. `list_participants` shows the live bus.

## Going live

```bash
pip install topicforge
source /opt/ros/humble/setup.bash
TOPICFORGE_MODE=live python -m topicforge
```

Neither bag tool needs the `ros2` CLI:

- `analyze_bag` runs `ros2 bag info <path>` when `ros2` is on PATH and
  reads the file with `rosbags` for per-topic times and anomalies
  (`reader: "ros2_cli"`). Without `ros2`, or when the CLI fails on the
  bag, `rosbags` produces the whole summary (`reader: "rosbags"`).
  `storage_format` and `bag_format` come from the file. The path must
  exist.
- `peek_bag_samples` reads the file with `rosbags` and decodes
  messages (`rosbags` is a core dependency). Without the library it
  raises an error carrying the reinstall command.

This also holds with a DDS backend and no `ros2`. Only an explicit
`TOPICFORGE_MODE=mock` serves fixtures for every path. In `auto` or
`live` mode without `ros2`, the file is read for real and a path that
does not exist is an error, never fixture data.

## Formats

`rosbags` (Apache 2.0, pure-Python) reads MCAP, ROS2 `.db3`, and ROS1
`.bag` recordings through a single `AnyReader` API, and
`peek_bag_samples` goes through it, so the same call works on any of the
three containers. The `ros2 bag info` path behind `analyze_bag` depends
on what your ROS2 install can open.
