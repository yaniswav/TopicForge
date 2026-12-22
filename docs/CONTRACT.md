# TopicForge output contract

Status: contract 2, shipped in 0.7.0. The baseline it started from (0.6.4) is recorded in
[`tests/contract/`](../tests/contract) (one JSON file per tool: description, input
schema, output schema, annotations) and rendered in [TOOLS.md](TOOLS.md).

The contract is the shape of what a tool returns and the meaning of its words. It is
what an AI client, a script or a test can rely on between releases. 0.6.4 is
`contract_version` 1 (the field does not exist yet, so 1 is implicit). 0.7.0 is
`contract_version` 2: it is the one breaking release, and the rest of this file
describes it. Section 7 lists every rename and split, so the break happens once.

Sections:

1. Principles
2. Decisions
3. Optional fields
4. Rate verdicts
5. Reserved multimodal exception
6. Change policy and tests
7. 0.7.0 migration list
8. Node tools
9. 0.7.x additions

## 1. Principles

### 1.1 A tool always returns one object

Never a bare list, never a scalar. A collection lives under a plural name, next to its
counts. Today `list_topics`, `list_participants` and `participant_events` return a bare
list, which the SDK wraps as `{"result": [...]}` in `structuredContent` and as one text
block per element in `content`. From 0.7.0:

```json
{
  "topics": [{"name": "/scan", "message_type": "sensor_msgs/msg/LaserScan"}],
  "returned": 1,
  "total": 1,
  "truncated": false,
  "mode_effective": "live",
  "note": null
}
```

`returned` is the number of elements in the list, `total` the number that exist,
`truncated` is true when `returned < total` because of a cap. A collection that has no
cap still carries `returned` and `total` (equal).

Every result is exactly one `structuredContent` object plus one `TextContent` block that
carries the same JSON. `tests/test_contract_shape.py` (section 6) asserts
`len(result.content) == 1` for every tool in mock mode.

### 1.2 One envelope, one `note`

Every top-level result carries `mode_effective` (`"live"` or `"mock"`) and a single
`note`: one sentence, or `null`. There is no `notes` array and no second free-text
field at the top level. When several things need saying, the most important comes first
in `note` and the rest become structured fields. Lists of findings that are data
(`anomalies`, `hints`, `policies_unchecked`) stay lists and are not notes.

```json
{"count": 3, "samples": [], "mode_effective": "live",
 "note": "3 of 5 messages arrived before the 10 s deadline; the publisher is slow."}
```

The envelope appears once, at the top level. Nested items do not repeat it: `mode_effective`
is removed from `ParticipantInfo`, `ParticipantEvent`, `EndpointInfo` and `MismatchReport`,
`domain_id` is removed from `EndpointInfo`, and a listing envelope carries `domain_id` once.

```json
{"participants": [{"guid": "01f1a2b3c4d5e6f7a8b9c0d1", "name": "/"}],
 "returned": 1, "total": 1, "truncated": false,
 "domain_id": 0, "mode_effective": "live", "note": null}
```

`ParticipantInfo` and `ParticipantEvent` keep their own `domain_id`: the 0.7.0 contract removed `domain_id`
from `EndpointInfo` only, and the lifecycle buffers filter on it.

`health_check` is the one result that has no `mode_effective`: it reports `mode` and
`requested_mode` instead.

### 1.3 No silent null

A `null` must always be explainable. Two mechanisms, applied by construction:

1. A field that a tool never fills does not exist in that tool's model. The list and
   detail views of a topic are two models (`TopicListItem`, `TopicInfo`), and three
   fields that no adapter ever filled are removed (section 7).
2. A field that can be `null` either has a fixed meaning written in its schema
   description ("`null` means no deadline is set"), or has a sibling that says why:
   `<field>_note` (a sentence), `<field>_source` (where the value came from) or
   `<field>_basis` (what it was computed from).

```json
{"subscription_qos": null,
 "subscription_qos_note": "The topic has no subscriber, so there is no QoS to report."}
```

```json
{"timestamp_ns": 0, "stamp_source": "none"}
```

A field is never `null` merely because the backend did not say. `stamp_source` is one
of five strings (decision 2.2), never `null`.

### 1.4 Locked suffix vocabulary

A name that carries a unit or a kind ends with exactly one of these suffixes:

| Suffix | Meaning | Example |
| --- | --- | --- |
| `_ns` | integer nanoseconds (instant or duration) | `timestamp_ns`, `deadline_ns` |
| `_s` | seconds, float | `timeout_s`, `window_s` |
| `_hz` | hertz, float | `observed_frequency_hz` |
| `_cv` | coefficient of variation: dimensionless, standard deviation divided by mean, >= 0 | `interval_cv` |
| `_count` | number of items in a set | `publisher_count` |
| `_total` | number of items before a cap | `reports_total` |
| `_source` | where a value came from (closed set of strings) | `stamp_source` |
| `_basis` | what a value was computed from (closed set of strings) | `frequency_basis` |
| `_note` | one sentence of explanation for a neighbouring field | `observed_domain_note` |

A new field uses one of these or no suffix. A physical quantity (distance, angle, speed, acceleration) carries no suffix: REP 103 fixes its unit (meters, radians, meters per second, meters per second squared), the description states it, and the name mirrors the ROS field where one exists. The time suffixes exist because nanosecond integers and float seconds are both in use; a meter or a radian has no second representation to tell apart. `_reason` is not in the vocabulary and is
removed (section 7). Adding a suffix is a contract change.

### 1.5 Enum casing follows the layer

The casing of a closed set of string values depends on where it comes from:

- A value that is a constant of the DDS specification is `UPPER_SNAKE`:
  `RELIABLE`, `BEST_EFFORT`, `TRANSIENT_LOCAL`, `KEEP_LAST`, `BY_SOURCE_TIMESTAMP`.
  This is the whole of `QosProfile` and everything derived from it.
- A value that is an argument or an output word of the ROS 2 CLI, or a vocabulary owned
  by TopicForge, is `lower_snake`: `reliable`, `best_effort`, `volatile`, `active`,
  `no_reader`, `topic_span`, `header`.

```json
{"qos": {"reliability": "RELIABLE", "durability": "TRANSIENT_LOCAL"}}
{"qos_reliability": "reliable", "qos_durability": "transient_local"}
```

0.6.4 already follows this rule, so it needs no rename; it is written down so a new
field cannot drift.

### 1.6 Errors are `isError` with the `AdapterError` text

A failure is never a successful result with an error body. The handler lets the
exception propagate, and the client receives an MCP result with `isError: true` whose
text is the `AdapterError` message (a user-safe sentence that says what to do).

```json
{"isError": true,
 "content": [{"type": "text",
              "text": "Topic '/nope' is not on the ROS 2 graph. Run list_topics to see what exists."}]}
```

On SDK 2.x, any exception other than `ToolError` is replaced by a generic message, so
`AdapterError` is translated to `ToolError` in `tools/` and a test pins the text.

### 1.7 Descriptions describe present behaviour

A tool or field description says what the tool does now: no version numbers, no
"Phase", no "new in", no "previously", no mention of a tool ceiling. It states the
caveats a caller needs (empty-result behaviour, mock versus live, caps) and the worst-case
duration, which stays under 45 s for every tool. The 45 s are wall time, from the request
to the response, lock wait included. A regex test fails on history words from 0.7.0 rc1.

Requirement: `health_check` never takes the lock, and a handler that waited for the
lock shortens its own deadline by the time it waited.

The 45 s are wall time from the request to the response, lock wait included. The server
enforces it (`topicforge.tools.guard`, with `topicforge.budget` passing the deadline down):

- Calls run in two lanes with one lock each: ROS (`list_topics`, `get_topic_info`,
  `list_nodes`, `get_node_info`, `inspect_tf`, `sample_messages`, `analyze_bag`) and DDS (`list_participants`, `detect_qos_mismatches`, `peek_dds_samples`,
  `participant_events`, `topic_metrics`, `list_endpoints`).
  `health_check` never takes a lock and never runs the `ros2` CLI; `peek_bag_samples` reads
  a file in pure Python and takes none either.
- A handler that waited for its lane has that much less time: the `ros2` timeouts and the
  `sample_messages` `timeout_s` are clamped to what is left of the 45 s.
- A call that cannot get its lane while at least 5 s remain fails at once with
  `busy: another <ros|dds> call is running, retry`.

### 1.8 Golden snapshots

The tools exactly as served by `list_tools` in mock mode (name, title, description,
input schema, output schema, annotations) are stored in `tests/contract/<tool>.json`.
`tests/test_contract_snapshots.py` fails with a readable diff on any difference, and
also fails when [TOOLS.md](TOOLS.md) is out of date. An intended change is recorded with:

```
python scripts/contract/snapshot_tools.py --update --docs
```

and the diff of the snapshots is reviewed like any other API change.

### 1.9 Additive only between breaks

Between two `contract_version` values only additions are made: a new optional field, a
new tool, a new value in an open set that the schema documents as extensible. A removal
or a rename goes first through "deprecated" (the description says so and names the
replacement) and is carried out in the next `contract_version`. Closed sets
(`stamp_source`, the rate verdicts) change only at a version break.

## 2. Decisions

### 2.1 Non-finite floats in raw payloads are strings

JSON has no `inf` or `nan`. In a raw message payload (`sample_messages`,
`peek_bag_samples`) a non-finite float is the string `"inf"`, `"-inf"` or `"nan"`, never
`null` (which would merge `inf` and `nan` and contradict 1.3). A consumer that wants
numbers converts those three strings itself.

```json
{"ranges": [1.25, "inf", "inf", 0.9], "intensities": ["nan", 0.0]}
```

A summary never mixes strings into numbers. It reports counts instead, with the
statistics computed over the finite values only:

```json
{"ranges": {"count": 541, "finite_count": 498, "inf_count": 41, "nan_count": 2,
            "min": 0.12, "max": 29.8, "mean": 4.7}}
```

Where `sample_messages` converts non-finite floats today, it already does this. Bag
decoding is brought in line in 0.7.0.

### 2.2 `stamp_source` is frozen to five values

`stamp_source` is exactly one of:

| Value | Meaning |
| --- | --- |
| `header` | `timestamp_ns` is the message's top-level `header.stamp` |
| `payload` | no header, but the time is in the body of `Clock`, `TFMessage` or `Log` |
| `recorded` | no time in the message; `timestamp_ns` is the bag record time |
| `dds_source` | `timestamp_ns` is the DDS source timestamp of the sample |
| `none` | no time anywhere; `timestamp_ns` is 0 |

It is never `null`. The `null` that the 0.6.4 schema allows is removed in 0.7.0. Which
values a tool can return:

| Tool | Possible values |
| --- | --- |
| `sample_messages` | `header`, `payload`, `none` |
| `peek_bag_samples` | `header`, `payload`, `recorded` |
| `peek_dds_samples` | `dds_source`, `none` |

```json
{"timestamp_ns": 1760000000123456789, "stamp_source": "dds_source"}
```

## 3. Optional fields

Some shapes were fixed before any tool filled them, so that they could be added without a
break. Each is optional and additive; a tool that does not fill one omits its content (1.3,
mechanism 1).

### 3.1 `suggested_fixes`

Populated by `detect_qos_mismatches` since 0.7.1, on `reports[]` (RxO mismatches) and on
`not_matched[]` (`partition` splits only). Not a tool: an optional list on a diagnostic
finding. TopicForge diagnoses, proposes a fix as text, a human applies it, TopicForge
verifies. Other tools may fill it later with the same shape.

```json
{"suggested_fixes": [
  {"kind": "qos_override",
   "target": "reader /nav2/controller on /scan",
   "text": "/nav2/controller:
  ros__parameters:
    qos_overrides./scan.subscription.reliability: best_effort",
   "tradeoff": "The reader stops requesting retransmission, so it can miss samples. Only works if the node enabled QoS overrides (rclcpp/rclpy QosOverridingOptions); pass the file when the node starts: --ros-args --params-file <file>.",
   "verify_with": "detect_qos_mismatches(topic='rt/scan')"}
]}
```

| Field | Content |
| --- | --- |
| `kind` | one of `cli`, `qos_override`, `dds_profile`, `launch_param` (closed set). 0.7.1 emits `qos_override` and `dds_profile` |
| `target` | which node or which side to change, writer or reader |
| `text` | the exact command, YAML or XML to apply |
| `tradeoff` | what is lost by applying it |
| `verify_with` | the TopicForge tool and arguments to run again to confirm the repair |

Behaviour:

- A finding gets one fix per side that can change, most often two (the safer side first,
  explained in `tradeoff`). A finding with no supported fix (DestinationOrder,
  DataRepresentation, History) has an empty list and a `hints` entry.
- `qos_override` is used for a ROS 2 topic (`rt/` prefix) when only Reliability and
  Durability differ; everything else is a `dds_profile`: a Fast DDS XML profile followed by
  the cyclonedds-python equivalent.
- Findings with the same topic and compared values share one set of fixes, carried by the
  first report; the others have an empty list and a `hints` entry says so. A fix lists at most
  three nodes.

Rules:

- The text is never executed by TopicForge. The tool description says: "suggestions are
  text for a human; TopicForge never applies them". `readOnlyHint` stays true.
- No destructive verb: nothing that kills a process, shuts down a lifecycle node,
  deletes or unsets a parameter, removes a file. A test fails any suggestion whose
  `text`, `target` or `tradeoff` contains a forbidden word (kill, pkill, delete, rm,
  shutdown, deactivate, cleanup, set, publish, call, launch, restart, reset); the list
  lives in that test.
- When two sides can fix the problem (the writer or the reader), both are offered as
  separate entries, each with its own `tradeoff`.

### 3.2 Participant to node link

On `ParticipantInfo`: `node_names` (list of ROS 2 node names that share the participant,
read from `ros_discovery_info`) and `node_names_source`.

```json
{"guid": "01f1a2b3c4d5e6f7a8b9c0d1", "name": "/",
 "node_names": ["/lidar_driver", "/lidar_filter"],
 "node_names_source": "ros_discovery_info"}
```

`node_names_source` is `ros_discovery_info` (read from that topic), `ros2_cli` (derived
from the `ros2` CLI) or `none` (no link could be made, and `node_names` is then empty
rather than absent). There is no `participant_name` value: since Foxy the participant
carries the name of the enclave, not of a node. The field exists because Fast DDS
participants all announce the name `/`.

Filled since 0.7.2 on the Cyclone backend (`node_names_source` `ros_discovery_info`) and
by the mock. A fourth reader on `ros_discovery_info` (type
`rmw_dds_common::msg::dds_::ParticipantEntitiesInfo_`, RELIABLE, TRANSIENT_LOCAL, KEEP_ALL)
feeds a cache keyed by the 12-byte GUID prefix; `adapters/common/ros_discovery.py` decodes
the XCDR1 payload by hand and accepts the gid width (24 or 16) that consumes the buffer
exactly. The decoder was checked on captures from real rmw_fastrtps nodes (Humble: 24,
Jazzy: 16, both in WSL), and the Docker ROS 2 bench names every node on Humble and Jazzy
with both rmw_fastrtps and rmw_cyclonedds; Connext writers are untested. A
participant that has left keeps the last non-empty list it announced. Fast DDS and RTI
backends leave it `none`.

Risk: `ros_discovery_info` is a user topic whose `Gid.data` is 24 bytes on Humble
and 16 bytes from Iron. Fallback: `ros2_cli`, through the GID prefixes printed by
`ros2 topic info -v /parameter_events` and `/rosout`.

### 3.3 QoS per side

On `TopicInfo` (the detail view): `publisher_qos` and `subscription_qos`, replacing the
publisher-only `qos_reliability` and `qos_durability`. Each describes one side and may be
`null` with its `_note` (1.3).

```json
{"publisher_qos": {"reliability": "reliable", "durability": "volatile", "endpoint_count": 1},
 "subscription_qos": {"reliability": "best_effort", "durability": "volatile", "endpoint_count": 2},
 "subscription_qos_note": null}
```

`reliability` and `durability` use the ROS casing (1.5) and the value `mixed` when the
endpoints of that side disagree. A side is `null` when it has no endpoint ("The topic has no
publisher...") or when one of the two policies is reported by none of its endpoints (the CLI
printed `UNKNOWN` or `SYSTEM_DEFAULT`), never half filled. A topic with subscribers only now reports its
subscription side instead of `null`.

`TopicInfo` also gains `publisher_nodes` and `subscriber_nodes`: lists of fully qualified
node names, read from the `Node name:` and `Node namespace:` lines of
`ros2 topic info -v`. An empty list, never `null`, when none is known.

```json
{"publisher_nodes": ["/lidar_driver"], "subscriber_nodes": ["/nav2/controller", "/slam"]}
```

### 3.4 RMW implementation

On `health_check`: `rmw_implementation` and `rmw_source`.

```json
{"rmw_implementation": "rmw_fastrtps_cpp", "rmw_source": "env"}
```

`rmw_source` is `env` (the `RMW_IMPLEMENTATION` variable is set), `ros2_cli` (reserved:
read from the `ros2` CLI), `distro_default` (not set; the distro default is reported and
was not verified on the running graph) or `none` (no ROS 2 available). The server implements
`env`, `distro_default` and `none`; `ros2_cli` is reserved. When `rmw_source` is `none`,
`rmw_implementation` is `null`.

### 3.5 Bag topic kind

On the per-topic entries of `analyze_bag`: `kind`, one of `user`, `rosbag2_internal`
(topics rosbag2 itself writes, such as `/events/write_split`) or `ros_builtin` (ROS 2
infrastructure topics such as `/parameter_events` and `/rosout`). `/tf`, `/tf_static` and
`/clock` are data and count as `user`.

```json
{"name": "/events/write_split", "kind": "rosbag2_internal", "message_count": 1}
```

## 4. Rate verdicts

A topic rate is reported as a `rate` block with a `verdict`. The block is computed from
the time the messages were received (`received_ns`), so it measures the delivery the
caller actually gets; `stamp_source` says which clock the message stamps use.

```json
{"rate": {"basis": "received_ns", "message_count": 50, "startup_burst_count": 0, "window_s": 5.0,
          "mean_interval_s": 0.1003, "interval_median_s": 0.1, "max_gap_s": 0.13,
          "interval_cv": 0.04, "observed_frequency_hz": 9.97, "sim_frequency_hz": 9.95,
          "trailing_gap_s": null, "verdict": "stable",
          "verdict_note": "Steady delivery at 10.0 Hz (interval variation 0.04)."}}
```

The block is `SampleResult.rate` (`sample_messages` and `peek_bag_samples`). Names as built in
`message_count` (suffix `_count`) replaces `samples_count`, `observed_frequency_hz`
replaces `rate_hz`, `sim_frequency_hz` is the same computation on the messages' own stamps
(`null` without stamps), and `basis` is `received_ns` for a live call or `recorded_ns` for a
bag, where there is no end of window and so `trailing_gap_s` is always `null`. Messages
dropped for size still count. `interval_cv` uses the population standard deviation.

On `received_ns` the measuring subscriber is a fresh `ros2 topic echo`, whose reader keeps 5 messages (2000 on a `rcl_interfaces/msg/Log` topic, section 9.12) (the `sensor_data` depth; the adapter overrides reliability and durability only) between the match and its first callback, then prints them in one go. On a fast topic that reads as a run of near-zero intervals at the start and inflates the frequency: the Docker bench read `/clock` (50 Hz) at 91.3 Hz over 12 messages, 11 intervals in 0.1205 s instead of 0.220 s, exactly five periods short. The block sets aside the leading run of intervals under a quarter of the median interval, never more than half of them, reports it as `startup_burst_count`, and computes the intervals, `observed_frequency_hz`, `interval_cv` and the verdict on the rest; `message_count` still counts them and their stamps still feed `sim_frequency_hz`. `recorded_ns` is never trimmed: what the recorder saw is the data. Kept messages spanning less than about a second stay coarse on both bases (one late message moves the frequency by several percent and the cv over 11 intervals by 0.2); the tool description asks for `count` 50 on a topic above 20 Hz. To check a configured publish rate, `sim_frequency_hz` is the number when the messages are stamped; `observed_frequency_hz` is what reached the subscriber.

`interval_cv` is the coefficient of variation of the intervals between consecutive
messages (standard deviation divided by mean). `trailing_gap_s` is the interval between
the last message and the end of the window; it is `null` when collection stopped on
`count` rather than on the deadline. The verdict is one of six values, evaluated in this
order, first match wins:

| Order | Verdict | Condition |
| --- | --- | --- |
| 1 | `silent` | no message in the window |
| 2 | `insufficient` | fewer than 5 samples |
| 3 | `intermittent` | at least one interval longer than 3 times the median interval; the trailing interval counts when collection stopped on the deadline and not on `count`; measured on `received_ns` |
| 4 | `stable` | `interval_cv < 0.2` |
| 5 | `jittery` | `0.2 <= interval_cv < 0.5` |
| 6 | `erratic` | `interval_cv >= 0.5` |

The tool description recommends `count >= 10` and warns that topics with several
publishers, such as `/tf`, come out `erratic` without being broken.

A verdict is a description of what was observed in the window, not a diagnosis: a
`silent` topic may be latched.

Thresholds confirmed 2026-10-09 under delegation and kept at 0.2 and 0.5, the same on both bases. Measured on the OmniSim fixture bag (`recorded_ns`, sliding windows of 10 to 50 messages): `/odom` cv 0.03-0.11 and `/imu/data` 0.03-0.17, `/scan` 0.16-0.40 and `/gps/local` 0.19-0.41, whose intervals alternate between about 0.16 and 0.25 s at 5 Hz. The same recorder and path give 0.05 on `/odom`, so the spread is the emitter's, not the transport's or the basis's; `jittery` describes it correctly, and the note gives the longest gap as a multiple of the median. 0.3 was rejected: with `count` 10 or 20, 7 to 12 percent of the windows on those two topics stay above 0.3, so the verdict would flap between calls, and a periodic loss of one message in 8 (cv 0.29) or 10 (0.27) would read `stable`; periodic loss never exceeds cv 0.35. The threshold moves to 0.3 only if the Docker bench, a fixed-rate publisher read through `ros2 topic echo`, lands at or above 0.2 on `received_ns` in two consecutive runs on a `count` 50 call (kept messages spanning at least 0.9 s), start-up burst set aside, while the cv of the same messages' stamps stays below 0.2: that would mean the measuring path, not the publisher, is that noisy. The 2026-10-09 readings on `/clock` over 12 messages do not qualify: cv 0.31 was one tick 20 ms late on a loaded runner (the stamps agree at 45.8 Hz), and 91.3 Hz was the drain described above.

### Message summaries

`MessageSample.summary` (null for any other type, for DDS peeks, and for a scan whose arrays
were replaced by `arrays_summary_only`) is one of six objects told apart by `summary_type`:
`laser_scan`, `odometry`, `imu`, `image`, `point_cloud2`, `goal_status`. `summary_type` is an
open set in the sense of 1.9 (declared so from 0.10.0, the advertised schema says it): a client
ignores a summary whose type it does not know. It is always computed on the whole
message, even when `payload` is cut at `max_array_length`. There is no `summarize` input: a
summary is small and always on.

Resolutions recorded here:

- The unit suffixes `_m`, `_rad`, `_mps` are not in the locked vocabulary (1.4), so summary
  fields carry no unit suffix. Units follow REP 103 (meters, radians, meters per second,
  radians per second) and each description says so; names mirror the ROS fields
  (`angle_min`, `range_max`) or are plain (`range`, `bearing`, `linear_speed`, `yaw`).
  Decided 2026-10-09 under delegation: no unit suffix on physical quantities, now a rule of 1.4. `_rad_s` would end in `_s` and read as seconds, `_mps` and `_mps2` are spellings nobody else uses, and `angle_min_rad` would stop mirroring the ROS field.
- Counts use `_count` (`beam_count`, `point_count`), not `n_*`.
- `inf_count` is `+inf` only; `-inf` is `neg_inf_count`; `nan_count` is `nan`. A finite range
  outside `range_min`..`range_max` is counted in `out_of_range_count` and is not a valid return.
- Sectors are defined on the bearing in the sensor frame: front within +-45 degrees, left
  above 45 up to 135, right from -135 up to -45, rear beyond +-135; an edge beam belongs to the
  narrower sector, with a tolerance of 0.006 degrees for float32 angles. A sector with no beam
  has `closest` null and a `note`.

## 5. Reserved multimodal exception

Section 1.1 says a tool returns one object. A future contract version may add a
multimodal exception: a tool that returns that object and, next to it, one MCP image
content block carrying the picture. The object is
still the contract; the image block is an attachment that a text-only client may ignore.
The image is size-bounded (under 300 KB) and only a compressed image type is accepted. No
other tool returns binary content.

## 6. Change policy and tests

| What changes | How |
| --- | --- |
| A description, an input schema, an output schema or an annotation | the snapshot test fails; regenerate and review the diff |
| A new optional field, a new tool | allowed between breaks; update snapshots and TOOLS.md in the same change |
| A removal, a rename, a new required field | only at a `contract_version` bump, after one release marked deprecated |
| A new suffix, a new closed-set value | contract change; written here first |

`health_check.contract_version` (integer, 2 for 0.7) is the only place a client reads the
version of this contract. It is not repeated in other results.

Tests (all three exist):

| File | Asserts |
| --- | --- |
| `tests/test_contract_shape.py` | `len(result.content) == 1` for every tool in mock mode (1.1) |
| `tests/test_field_names.py` | no output or input field name ends with `_seconds`, `_sec`, `_secs`, `_ms`, `_us`, `_nanos`, `_nanoseconds`, `_hertz`, `_reason`, `_num` or `_nb` (1.4) |
| `tests/test_server_info_version.py` | `serverInfo.version` of the initialize handshake equals `health_check.server_version` |

## 7. 0.7.0 migration list

This is the complete list of renames, splits and removals that make 0.7.0 a break. It was
produced by reading `tools/handlers.py`, `models/schemas.py` and the adapters of 0.6.4.
After rc1, no rename is added. Section 7.7 records the decision taken for each item the
audit found, and section 7.8 collects what the contract added.

### 7.1 Tools that return a bare list today

Exactly three of the twelve tools of 0.6.4 (the others already return an object):

| Tool | Today | From 0.7.0 |
| --- | --- | --- |
| `list_topics` | `list[TopicInfo]` | `TopicListing {topics: list[TopicListItem], returned, total, truncated, mode_effective, note}` |
| `list_participants` | `list[ParticipantInfo]` | `ParticipantListing {participants: list[ParticipantInfo], returned, total, truncated, mode_effective, note}` |
| `participant_events` | `list[ParticipantEvent]` | `ParticipantEventListing {events: list[ParticipantEvent], returned, total, truncated, mode_effective, note}`; the silent 200-event cap becomes `truncated` and `total` |

The participant and event listings also carry `domain_id` once, in the envelope (1.2).

### 7.2 `TopicInfo` splits in two

`TopicInfo` serves both `list_topics` and `get_topic_info`, and in `list_topics` several of
its fields are always `null`. It becomes:

- `TopicListItem` (in `list_topics`): `name`, `message_type`, `publisher_count`,
  `subscriber_count`. No QoS field. (`counts_unknown` was added in 0.10.0, section 9.22.)
- `TopicInfo` (in `get_topic_info`): the same four fields plus `publisher_qos`,
  `subscription_qos` and their `_note` fields (3.3), and `mode_effective`.

`qos_reliability` and `qos_durability` leave `TopicInfo` (replaced by 3.3). `mode_effective`
moves to the envelope of the listing.

### 7.3 Dead fields removed from `TopicInfo`

`reader_count`, `writer_count` and `qos_profile` are removed. Checked by grep over `src/`:
no adapter (`ros2_live`, `ros2_mock`, `dds_cyclone`, `dds_fast` (removed in 0.9.0), `composite`) and no
service ever assigns them, so they have always been `null`. Not to be confused with
`TopicSummary.writer_count` and `TopicSummary.reader_count` in `list_endpoints`, which are
filled and stay.

Three fields of `BagAnalysis` are removed for the same reason, because they were never
filled: `samples_decoded_count`, `participants_recorded` and `recording_duration_ns`.

### 7.4 `_reason` becomes `_note`

Every occurrence in the output schemas, found by grep of `src/` for `_reason`:

| Model | 0.6.4 field | 0.7.0 field |
| --- | --- | --- |
| `HealthReport` | `dds_inactive_reason` | `dds_inactive_note` |
| `HealthReport` | `payload_decoding_reason` | `payload_decoding_note` |

(The Python-side `dds_inactive_reason` attribute on the adapters, and the
`_dds_inactive_reason` factory helper, are internal and follow the rename as they are
touched.) No payload key is named `_reason`; the underscore-prefixed annotations in raw
payloads are `_decode_status`, `_decode_note`, `_truncated_fields`, `_raw_text`,
`_raw_bytes_hex` and `_raw_bytes_truncated`, and they stay.

### 7.5 `list_endpoints`

- `include_internal` is a new input, default `false`: the `rq/`, `rr/`, `rs/`, `rp/` and
  `ra/` ROS 2 service and action endpoints are hidden unless it
  is true. Today they make up most of the 155 endpoints of a small robot.
- `EndpointInfo.topic` is replaced by `dds_topic` (the raw DDS name, `rt/scan`) and
  `ros_topic` (the ROS name, `/scan`, `null` with a note when the endpoint is not a ROS
  topic). `TopicSummary.topic` follows the same split.
- `mode_effective` and `domain_id` are removed from `EndpointInfo` (1.2); the listing
  envelope carries `domain_id` once.
- A root-level `hints` list (strings, the same idea as `MismatchScan.hints`) replaces the
  sentence repeated on every endpoint: `EndpointInfo.activity` (always `null`) and
  `EndpointInfo.activity_note` (identical on all entries) are removed, and the sentence
  moves once to `hints`.
- The listing gains `returned`, `total` and `truncated` names consistent with 1.1: the
  existing `total_discovered` becomes `total`. It keeps its meaning (every endpoint in the
  discovery cache before any filter), so `returned < total` is explained by the filters and
  the observer exclusion as well as by the cap; `truncated` is only the cap. Two counts say
  what a default call left out: `excluded_observer_endpoint_count` and the new
  `hidden_internal_endpoint_count` (the `include_internal` filter).
- `ros_topic` is `null` with a one-sentence `ros_topic_note` on the endpoint when the DDS
  name is not a ROS 2 topic (no `rt/` prefix: `rq/`, `rr/`, `rs/`, `rp/`, `ra/`,
  `ros_discovery_info` and DDS-native names). `TopicSummary` carries `dds_topic` and
  `ros_topic` only.

### 7.6 Envelope and `health_check`

- `contract_version` (integer) is added to `health_check`.
- A single `note` is added to the results that have none: `get_topic_info`,
  `detect_qos_mismatches`, `topic_metrics`, `health_check`. Existing fields are not
  overloaded: this is additive.
- `MessageSample.stamp_source` becomes non-nullable, with five values (2.2). It is set
  explicitly in `adapters/dds_cyclone/adapter.py` (lines 165 and 442),
  `adapters/dds_fast/adapter.py` (line 314; adapter removed in 0.9.0), `adapters/common/dds_helpers.py`
  (line 135) and the DDS fixtures of the mock adapter.

### 7.7 Decided by audit

These are consequences of the principles that the brief did not list. Each line carries
the decision taken for contract 2 (2026-10-09).

| Item | Observation | Decision |
| --- | --- | --- |
| `BagAnalysis.duration_seconds`, `TopicMetrics.window_seconds`, `TopicMetrics.window_seconds_actual` | seconds without the `_s` suffix | renamed: `duration_s`, `window_s`, `window_actual_s` |
| tool inputs `participant_events.lookback_seconds`, `topic_metrics.window_seconds` | same, on the input side | renamed: `lookback_s`, `window_s` |
| `TopicMetrics.frequency_hz_observed`, `frequency_hz_declared` | `_hz` in the middle of the name | renamed: `observed_frequency_hz`, `declared_frequency_hz` |
| `EndpointListing.departed_endpoints`, `EndpointListing.excluded_observer_endpoints` | counts without `_count` | renamed: `departed_endpoint_count`, `excluded_observer_endpoint_count` |
| `MismatchScan.pairs_checked`, `topics_scanned`, `TopicMetrics.samples_observed`, `EndpointListing.returned` | counts without `_count`, but read as past participles | kept |
| `NotMatchedPair.reason` | an enum named `reason`, not a free sentence | kept (a closed set, not a `_reason` suffix) |
| `interval_cv` (section 4) | a ratio, no suffix in the vocabulary | `_cv` added to the locked vocabulary (1.4) |
| `sample_messages.timeout_s` maximum | allows 45 s and returns within about `timeout_s` + 2 s, so the worst case is 47 s, above the 45 s of 1.7 | maximum lowered from 45 to 40 (the default stays 10) |
| `HealthReport.mode` / `requested_mode` | `health_check` has no `mode_effective` | kept, documented in 1.2 |

### 7.8 Added by the contract

Everything below goes into the migration list and into `docs/MIGRATION.md`.

- Renames of 7.7, in output models and in the two tool inputs.
- `BagAnalysis` loses `samples_decoded_count`, `participants_recorded` and
  `recording_duration_ns` (7.3).
- Nested items no longer repeat envelope fields (1.2, 7.5): `mode_effective` leaves
  `ParticipantInfo`, `ParticipantEvent`, `EndpointInfo` and `MismatchReport`;
  `domain_id` leaves `EndpointInfo`.
- `stamp_source` has five values and is set explicitly in the DDS paths and in the mock
  fixtures (7.6).
- `sample_messages.timeout_s` maximum is 40.
- `rmw_source` values are `env`, `ros2_cli`, `distro_default`, `none`; `node_names_source`
  values are `ros_discovery_info`, `ros2_cli`, `none` (3.2, 3.4).
- Verdict `variable` is replaced by `jittery`; the `rate` block gains `trailing_gap_s`
  (section 4).
- `TopicInfo` gains `publisher_nodes` and `subscriber_nodes` (3.3).
- `list_nodes` (tool 13) is limited to one `ros2 node list` call: names, namespaces and
  duplicates. Per-node interfaces stay in `get_node_info` (tool 14). The only
  request TopicForge ever sends is a parameter read (list/get). Both tools ship in 0.7.0,
  in the ROS lane, and are additive: see section 8.
- External callers to update with the renames: `examples/dds/harness.py`,
  `scripts/integration/interop_check.py` (and the kit's `compare.py`).

## 8. Node tools

Tools 13 and 14, shipped in 0.7.0. Both are additive, run in the ROS lane and are open-world.

`list_nodes` returns `NodeListing {nodes, returned, total, truncated, duplicates,
lifecycle_count, lifecycle_note, by_namespace, mode_effective, note}` from `ros2 node list`
and, since 0.8.0, one `ros2 service list -t` (section 9.10). A node is `{name, namespace,
full_name, duplicate_count, lifecycle}`; `nodes` holds one entry per distinct full name and `duplicates`
the full names with `duplicate_count` above 1. Nodes whose name starts with an underscore
are hidden by the CLI and are not listed.

`get_node_info(node, timeout_s)` returns `NodeInfo {full_name, publishers, subscribers,
service_servers, service_clients, action_servers, action_clients, parameters, parameters_note,
parameters_status, use_sim_time, use_sim_time_note, lifecycle, duplicate_count, mode_effective, note}`. An interface is
`{name, type}`. It makes up to three CLI calls: `ros2 node list` (the node must exist,
duplicates are counted), `ros2 node info` (a graph query that never waits for the node) and
`ros2 param dump` bounded by `timeout_s` (1..20, default 8) and by what is left of the 45 s.

Rules:

- `parameters` is `null` only with a `parameters_note` (1.3): the node did not answer in time
  (a diagnosis, its executor is probably blocked, not an error), it offers no parameter
  service, or the dump was unreadable or over 1 MiB. The interfaces are returned anyway.
  `parameters_status` names the case: `timeout`, `no_parameter_services`, `no_budget` (no time
  left in the call budget) or `failed`; `null` when the parameters were read (section 9.22).
- `use_sim_time` is a boolean read from the parameters, else `null` with `use_sim_time_note`.
- A parameter is `{name, value, masked, truncated, original_size}`; names are dotted and
  sorted. A name containing password, secret, token, api_key or credential (any case) has its
  value replaced by `<masked>`. A string over 2048 characters or a list over 128 elements is
  cut and flagged `truncated`; `parameters_note` says how many were masked or cut.
- Non-finite floats are the strings `inf`, `-inf` and `nan` (2.1).
- The command is `ros2 param dump <node>` with no output option: it prints YAML on stdout and
  nothing is written to disk. The only request TopicForge ever sends is a parameter read
  (list/get).
- A name used by several nodes is flagged: `duplicate_count` above 1 and a `note`, because the
  CLI answers for one of them without saying which.
- An unknown node is an `isError` result naming close matches (1.6).

## 9. 0.7.x additions

Everything here is additive (1.9): a new optional field or input with a backward-compatible
default, or a description that says the same thing in fewer words. No property was renamed,
removed or retyped; `scripts/contract/snapshot_tools.py` regenerates the snapshots and the diff
shows only added properties.

### 9.1 Listing size

`tools/list` carries the description, input schema and output schema of every tool, and some
clients truncate it. In 0.7.0 it was about 178 KB compact (14 tools); 0.7.2 served about 119 KB
(118,884 bytes). The compaction of section 9.9 brought it to 94,957 bytes with fifteen tools;
0.8.0 serves 96,848 bytes with sixteen (sections 9.13, 9.15, 9.16) against a 100,000 test ceiling.
How:

- Pydantic's generated `title` is dropped from every property and nested model, and the
  docstring of a nested model is dropped (the model name stays). The output type name stays as
  the `title` of each `outputSchema`. Done by `tools/schema_compact.py`.
- Field descriptions are one sentence, and self-explanatory ones (`reader_guid`, `returned`)
  have none. The longer explanations are in this section and in section 4; the rules a client
  needs stay in the tool description.
- `tests/test_friction_fixes.py` fails if the listing grows back over 100 KB.

Rule for new fields: one sentence, no history, no restating the name.

### 9.1b `is_topicforge_cli` and `restarts_by_node` (0.7.2)

Both additive. `ParticipantInfo.is_topicforge_cli` (default `false`) marks the `ros2` CLI
process that a TopicForge call (`list_nodes`, `get_node_info`, `sample_messages`, ...)
spawned: it joins the domain as a participant and stays 0.3-2 s after exiting, so a bus
of 7 looked like 8. A participant is flagged, never removed, when one of these matches a
pid TopicForge started in the last 30 s: its `/_ros2cli_<pid>` node name; the pid in a
Fast DDS GUID prefix (bytes 4-5, low 16 bits); a Cyclone `__Pid` property. The listing
`note` says so, and counts participants that merely appeared within 5 s of a CLI call.
Only the composite (ROS CLI plus DDS) adapter flags; the pid check is unavailable where the
launcher is not the process that joins DDS (Windows `ros2.exe`), the note still applies.
`ParticipantListing.restarts_by_node` is `restarts_by_name` keyed by node full name, over
the participants that announced node names, the CLI ghosts left out.

### 9.2 `restarts_by_name`

A restarted ROS 2 node is a new DDS participant with a new GUID and the same name, so
`seen_count` (observations of one GUID) stays at 1 and an agent had to count GUIDs by hand.
`list_participants` and `participant_events` now carry:

- `restarts_by_name: {name: {lives, departures}}`. `lives` is the number of distinct GUIDs
  that carried the name (restarts = `lives` - 1); `departures` is the number of times a
  participant with that name was lost.
- Only names with `lives` > 1 or `departures` > 0 are listed, so a healthy bus adds nothing. A
  name that is absent ran once and stayed.
- `list_participants` counts the participants it lists (`status` `left` is a departure), bounded
  by the lifecycle buffer. `participant_events` counts the events in the `lookback_s` window
  only: a participant discovered before the window and still active does not appear, and one
  that left inside it counts one life and one departure.
- Participants and events without a `name` are excluded and `restarts_note` says how many.
  Dust DDS announces no name, and every Fast DDS participant of a ROS 2 setup is named `/`, so
  those cannot be separated by name.

### 9.3 `domain_id` is ignored, and says so

`domain_id` on `list_participants`, `participant_events`, `topic_metrics` and `list_endpoints`
never selected a domain: the adapter reports the one it joined at startup
(`TOPICFORGE_DDS_DOMAIN_ID`, `health_check.dds_domain_id`). The parameter stays (removing it
is a break). Its description now starts with "Ignored" and the response `domain_id` is the
domain actually observed.

When a non-zero `domain_id` differs from the joined domain, the response `note` says
`domain_id N was ignored: this server observes domain M ...`. Chosen over raising an
`AdapterError` because a note is additive and cannot break a client that always passed the
wrong value, while an error would; the envelope already carries the real domain. The default
`0` cannot be told from "not given", so an explicit `0` is never flagged, and an omitted
argument never produces a note when the joined domain is not 0. The mock adapter does not
report a joined domain and gives no note.

### 9.4 `list_endpoints` `fields`

New optional input `fields`: `"full"` (default, unchanged output) or `"compact"`. Compact
keeps every endpoint and the `by_topic` roll-up, sets `qos` to `null` and fills the new
`qos_summary` with a one-line reading (`RELIABLE VOLATILE KEEP_LAST(10) deadline=100ms
partitions=a`, defaults left out), and drops `type_id`, `announced_ns` and `ros_topic_note`.
The response echoes the level in `fields`. Use `full` on one topic or participant to read a
complete QoS. In compact mode `qos_summary` is `qos unresolved` when the QoS could not be
resolved.

### 9.5 `MismatchScan.summary`

One line stating the counts: `0 incompatible, 0 risky QoS pair(s); 3 pairs will never match
(3 by partition): no data flows between them, see `not_matched`; 5 pairs will match given the
announced QoS.` An empty `reports` next to a non-empty `not_matched` can no longer be read as
an all-clear from the summary alone. The counts are over the whole scan, before the 200-entry
cap. Built in `adapters/common/qos_scan.py`, so every backend and the mock carry it.

### 9.6 `ParticipantEvent.age_s`

Seconds between `timestamp_ns` and the moment the response was built (never negative, three
decimals), next to the `*_ns` fields that are hard to read. `null` in mock mode, whose timeline
is a fixed 2024 anchor. Only the events got it: the other `*_ns` stamps of the listing
(`first_seen_ns`, `last_seen_ns`) would add a field to every participant for little reading
value; compare against `health_check.now_ns` when needed.

### 9.7 Explanations moved out of the schema

- `TopicRate.startup_burst_count`: on a live call the fresh `ros2 topic echo` prints the
  messages its reader queued before the first callback (up to 5) in one go. A leading run of
  intervals under a quarter of the median interval is that drain; those messages are set aside
  before the intervals, `observed_frequency_hz` and the verdict, are still counted in
  `message_count`, and still feed `sim_frequency_hz`. Always 0 on `recorded_ns`.
- `TopicRate.observed_frequency_hz` is coarse when the messages span under about a second (one
  late message moves it by several percent): compare `sim_frequency_hz` when present and ask
  for `count` 50 on a topic above 20 Hz. `sim_frequency_hz` is `null` when the messages carry no
  stamp (`stamp_source` `none` or `recorded`) or the stamps do not advance.
- `TopicRate.verdict`: a `silent` topic may be latched; a topic with several publishers such as
  `/tf` reads `erratic` without being broken; a simulated or bridged sensor whose intervals
  alternate reads `jittery` while healthy: compare `max_gap_s` with `interval_median_s` before
  suspecting a lost message.
- `MessageSample.timestamp_ns` on simulated time is sim time since the simulation started (a
  few seconds, not a date) and 0 is a valid value. `peek_bag_samples` gives a message without a
  header the bag record time (`stamp_source` `recorded`), also in `recorded_ns`. Mock samples
  with a header carry synthetic increasing values. `stamp_source`: `sample_messages` gives
  `header`, `payload` or `none`; `peek_bag_samples` `header`, `payload` or `recorded`;
  `peek_dds_samples` `dds_source` or `none`.
- `MessageSample.payload`: `_truncated_fields` lists the dotted paths of arrays, strings or bytes
  cut at `max_array_length` (a string of exactly that length plus `...` that was not cut is
  listed too); `_raw_text` holds the unparsed output only when a message could not be parsed;
  with `arrays_summary_only` an array is a string such as `<sequence type: float, length: 541>`.
  A message over the size cap may be dropped with a `note`.
- `MessageSample.summary` is computed on the whole message even when `payload` is cut, and is
  `null` for a scan whose arrays were replaced by `arrays_summary_only`.
- `ParticipantInfo.lost_ns` and `ParticipantEvent.time_source` for `lost`: an upper bound of when
  the participant died. After a clean shutdown it is the exact leave time; after a crash it is
  when the lease expired, and the two cannot be told apart. The process died at or before it,
  and at most one lease earlier (10 s Cyclone default, 20 s Fast DDS, 100 s RTI).
- `ParticipantInfo.vendor` is read from the vendor prefix of the participant GUID. Dust DDS and
  RTI Connext do not put their vendor id there, and the Cyclone Python binding does not expose
  the RTPS header vendor id, so those are `unknown` (the participant is still reported). See
  `docs/dds-interop-matrix.md`.
- `QosProfile.partitions`: no Partition policy is the default partition, reported as `[""]`,
  never `[]`; `null` only when the backend cannot read partitions at all. `history` is reported
  only for TopicForge's own endpoints and for Cyclone peers that set it (see `history_note`);
  a reader `deadline_ns` tighter than the writer's is incompatible.
- `HealthReport.ros2_distro` discloses `ROS_DISTRO` by design under the local-trust threat model
  (README "Security model"); a hosted multi-tenant endpoint would scrub it.

### 9.8 `inspect_tf` (tool 15)

Tool 15, additive, ROS lane, open-world, `ros2` CLI only (a DDS-only setup raises the usual
error). It returns `TfReport`. Inputs: `window_s` (1..20, default 5), `stale_after_s` (default
2), `source_frame` and `target_frame` (both or neither).

- The tree comes from the transforms: `/tf_static` is read once (transient_local, one latched
  message per publisher; it stops as soon as they are in, and waits at most the longer of
  `window_s` and 6 s), concurrently with `/tf`, which is streamed uncut for `window_s`, at most
  3000 messages. A topic that is absent or has no publisher is a `note`; when both streams fail for any
  other reason the call raises an error instead of returning an empty tree.
- Time is the header stamp. `age_s` is the distance between a frame's newest stamp and the
  newest `/tf` stamp (`reference_ns`), so it is correct on sim time. `stale` is `age_s` above
  `stale_after_s`; static frames have no age. `observed_frequency_hz` uses the arrival time,
  `sim_frequency_hz` the stamps, `real_time_factor` is their ratio (about 1 on a real robot).
- `findings.kind` is an open set (1.9): `stale`, `two_parents`, `disconnected` (more than one
  root), `static_and_dynamic` (a frame on both topics), `cycle`, `no_path` (unknown or
  unconnected frames); 0.8.0 adds `declared_not_published` (9.15). A sound tree has none.
- Ages are measured against the newest `/tf` stamp, so one publisher with a future stamp or a
  zero stamp skews the staleness of every other frame: a frame can read as stale because
  another one runs ahead. Check `stamp_span_s` and the stamps when many frames go stale at once.
- `echo` can drop messages at high rates: the structure and the findings hold, the exact
  message counts and frequencies are approximate (`truncated` says when messages were lost).
- The mock `/tf_static` topic carries the fixed frames of the demo robot; mock `inspect_tf`
  is a fixed 5 s capture and ignores `window_s`.

### 9.9 `summary` is advertised as an open object (0.8.0, planned as 0.7.3)

Additive, a loosening of the advertised schema only. `MessageSample.summary` used to list the
five summary models (`LaserScanSummary`, `OdometrySummary`, `ImuSummary`, `ImageSummary`,
`PointCloud2Summary`, with `ScanReturn` and the other nested ones) in the `$defs` of every
tool that returns a sample: about 26 KB of `tools/list`. It is now advertised as
`object | null`, where the object requires `summary_type` (`laser_scan`, `odometry`, `imu`,
`image`, `point_cloud2`) and allows any other property. `default` keywords were also dropped
from every `outputSchema` (never from an `inputSchema`): a result always carries the field.

- The shapes did not change. They are the ones of section 4 and the "Message summaries"
  appendix of [TOOLS.md](TOOLS.md), generated from the models. Read `summary_type`, then the
  fields of that shape.
- The server still builds and validates the five models strictly (`extra="forbid"`); only
  what it advertises is looser. A client that validates `structuredContent` against the
  `outputSchema` can only see fewer failures, never new ones, so no client breaks. A client
  that generated typed code from the five models now gets an untyped object for `summary`.
- `tests/test_summary_schema_compat.py` pins this: no summary model in any `$defs`, a valid
  `LaserScanSummary` passes the served schema, a wrong `summary_type` fails it, and mock
  `sample_messages` and `peek_bag_samples` results validate against it.

### 9.10 `list_nodes` lifecycle and `by_namespace` (0.8.0, planned as 0.7.3)

Additive: new fields with defaults, no input change. `list_nodes` now costs two CLI calls
(`ros2 node list`, then `ros2 service list -t`).

- `NodeListItem.lifecycle` (bool, default `false`) is `true` when the graph has the service
  `<full_name>/get_state` of type `lifecycle_msgs/srv/GetState`, the rule of
  `ros2 lifecycle nodes`. `NodeInfo.lifecycle` applies the same rule to the node's own
  `service_servers`. The lifecycle state itself is never read: that would be a service call,
  and the tool surface stays graph-only.
- `NodeListing.lifecycle_count` (int, default 0) counts the flagged nodes.
- `NodeListing.lifecycle_note` (str or `null`) is set when the service list failed or came
  back empty although nodes exist. Then every `lifecycle` is `false` only because it is
  unknown, never silently (1.3); the listing itself still succeeds.
- `NodeListing.by_namespace` (object, default `{}`) maps each namespace (`/` is the root) to
  the number of distinct full names in it, sorted by namespace.
- Mock: `/camera_driver` is the lifecycle node (five lifecycle services and the topic
  `/camera_driver/transition_event`, which adds one topic to the mock graph).
- Bench: `/robot1/bench_lifecycle` (rclpy `LifecycleNode`, left unconfigured) and its
  `transition_event` topic; the comparator checks `lifecycle` and `by_namespace` on both
  distros.

### 9.11 `TopicRate` clock fields (0.8.0, planned as 0.7.3)

Additive; every field has a default, so older payloads still validate. They say what kind of
clock the messages' own stamps are on, which `sim_frequency_hz` alone cannot.

- `clock_basis`: `wall` (stamps are dates, at least 1e18 ns), `sim` (a smaller non-zero stamp,
  time since a simulation or robot start), `none` (no stamp: timestamp 0, or `stamp_source`
  `none` / `recorded`) or `mixed` (more than one of those kinds among the messages, for example
  two publishers on one topic, or one stamped and one unstamped message). Default `none`.
- `stamp_age_median_s`, `stamp_age_p95_s`: `(basis - stamp) / 1e9` per message, where the basis
  is `received_ns` (live) or `recorded_ns` (bag). Given only when `clock_basis` is `wall`,
  else `null`. Signed: negative means the publisher clock is ahead of the observer's. The p95
  is nearest-rank, and the maximum under 20 messages. An age of a few tens of milliseconds is
  normal transport delay; seconds point to a skewed or wrong publisher clock.
- `stamp_regression_count`: messages, in basis order, whose non-zero stamp is strictly lower
  than the previous non-zero stamp. A topic with several publishers interleaves and reads high;
  a simulation restart counts once. Default 0.
- Computed by the pure `adapters/common/summaries/clock.py` from `(basis_ns, stamp_ns, stamp_source)`
  of the messages that were decoded; messages dropped for size or decode errors are not seen.

### 9.12 `/rosout` filter and bag ranges (0.8.0, planned as 0.7.3)

Additive; every new input is optional and every new field has a default.

**`sample_messages`: `min_log_level`, `node`.** Both apply to `rcl_interfaces/msg/Log` topics
(`/rosout`) only; on any other topic the call raises ("filter `rcl_interfaces/msg/Log`
topics"). An unknown level or an empty node is an error too.

- Levels are the ROS 2 constants, `debug` 10, `info` 20, `warn` 30, `error` 40, `fatal` 50, and
  the test is `level >= threshold`.
- `node` takes `/ns/name`, `name` or `ns.name`. It is normalized (leading `/` removed, `/` to
  `.`) and compared with the log message's `name` field, which is the node's full name with the
  namespace separated by dots (`/robot1/driver` logs as `robot1.driver`). A log matches when
  `name == n` or `name` starts with `n + "."` (a child logger such as `driver.camera`). It
  never matches a free prefix (`drive` does not match `driver`) and it is case-sensitive.
  `node` matches the log `name` field, not the node's real identity: a node that logs under a
  custom logger name will not match its own `node` value.
- Live reader. With a filter, a `Log` topic is read with `--qos-history keep_last
  --qos-depth 2000`, because the `/rosout` writer is `RELIABLE`, `TRANSIENT_LOCAL`, `KEEP_LAST`
  1000 with a 10 s lifespan, and the CLI default depth of 5 would drop most of that buffer.
  Without a filter nothing changes from 0.7.2: the CLI default reader, the first `count`
  messages, `rate` as before.
- With a filter the call streams until `timeout_s` (at most 2000 messages), filters AFTER
  decoding, and returns the NEWEST `count` matches, oldest first (stamp order, arrival order
  for equal stamps). `note` says how many matched, for example `6 of 12 log messages read
  matched min_log_level=error, node=/bench_robot; the newest 3 are returned in stamp order.`,
  explains an empty result, and, when the 2000-message cap was hit, says the result is the
  newest of the first 2000 read (newer logs may be unread: use a narrower `node` or a higher
  `min_log_level`). `rate` is `null`
  (a replayed buffer has no meaningful rate).
- Mock: `/rosout` is a mock topic (10 fixture lines from six nodes) with the same rules.

**`peek_bag_samples`: `start_s`, `end_s`, `min_log_level`, `node`.**

- `start_s` and `end_s` are bag-relative seconds, zero at the bag's first recorded message
  (`BagAnalysis.start_ns`, the rosbag2 `starting_time`), applied to `recorded_ns` as the
  half-open interval `[start, end)` through the `rosbags` reader. Both default to the whole bag.
  `end_s` must exceed `start_s`; both must be finite and not negative. A range past the end of
  the bag returns no sample and a `note` ("start_s ... is past the end of the bag").
- The same log filter, applied after decoding, with the same rules for level and node.
  A bag read returns the FIRST `count` matches in range, in bag order. This is the opposite of
  the live rule (newest): the live stream has no beginning to start from, the bag does. Both
  tool descriptions say so. A filtered or ranged bag read can decode far more messages than it
  returns, so it stops at 20 s or when the call budget runs out, checked every 64 messages, and
  the `note` says `scan stopped after X s / N messages, K matches so far: narrow start_s/end_s
  or the filter`.
- `BagAnalysis.start_ns: int | None` (default `null`): record time of the first message, read
  from `metadata.yaml` (`starting_time`) or the `rosbags` reader; `null` when unreadable or when the
  bag holds no message. For one file of a split bag it is that file's own first message.
  A bag that starts at 0 (sim time) reports `0`.

**Adapter protocol.** `MiddlewareAdapter.sample_messages` gains keyword arguments
`min_log_level` and `node`; `peek_bag_samples` gains `start_s`, `end_s`, `min_log_level` and
`node` (all default `None`). CHANGELOG, "Changed".

**Code.** The pure rules are in `adapters/common/log_filter.py` (levels, node match, notes) and
`adapters/common/bag_range.py` (range validation, `[start, end)` in ns), shared by the live
adapter, the bag reader and the mock.

**Bench.** `bench_robot` logs WARN every second and ERROR every two; `/robot1/bench_lifecycle`
logs INFO every five seconds; the bag records `/rosout`. Rows (comparator section `logs`):
`error` + `/bench_robot` returns at least 3 messages, all level 40 and name `bench_robot`;
`warn` alone returns levels 30 and above only; `/bench_blocked` returns none and a note;
`/robot1/bench_lifecycle` matches `robot1.bench_lifecycle`; the bag `/rosout` at `error` has
at least 2; the bag `/clock` with `start_s` 2, `end_s` 4 and `count` 50 returns 50 samples
within the bounds computed from `metadata.yaml`; `analyze_bag.start_ns` equals the recorded
`starting_time`. The live rows use `timeout_s` 6, short enough that live lines alone give one or
two ERRORs, so at least 3 means the depth-2000 reader received the transient_local buffer on
that RMW. Each row prints its exact message count and a histogram of levels.

### 9.13 `tools/list` size: two compaction levers (0.8.0)

Additive and wire-compatible: no field is added, removed or retyped, and no payload changes.
`tools/list` went from 94,957 bytes (fifteen tools, after section 9.9) to 94,393 bytes with
`graph_diff` (sixteen tools), under the 100,000-byte test ceiling, which does not move. Sections
9.15 (+1,377) and 9.16 (+1,078) bring the 0.8.0 total to 96,848 bytes.

- **Lane notes.** The `**Duration**` sentence every locked tool carries is one sentence
  now: ``**Duration**: `ros2` CLI behind the ROS lock, one call at a time; ends within 45 s;
  `busy` error if the lock is held (retry).`` (DDS tools name the DDS binding and lock). The
  facts are the ones of section 1.7, and `tests/test_tool_descriptions.py` still requires
  `45 s`, `` `busy` ``, the lock name and, for `sample_messages`, `` `timeout_s` `` and
  `at most 40`.
- **Nullable fold, output schemas only.** `anyOf: [X, {"type": "null"}]` is served as
  `type: [X, "null"]` when `X` is a plain typed schema (a string, number, array or object with
  its own keywords). A `$ref` or a nested combinator is left as it was, and an `enum` of `X`
  gains `null` so the folded schema still accepts one. Input schemas are never folded: clients
  already read their `anyOf` form. The two forms accept exactly the same values, so a client
  that validates `structuredContent` against the `outputSchema` sees no difference; one that
  generates types from the schema reads `string | null` for what used to be an `anyOf`.
  `MessageSample.summary` (9.9) becomes `type: ["object", "null"]` with its `required` and
  `properties` beside it, which is the same set of accepted values.
- An output schema description that only says "Envelope returned by `<tool>`." is dropped, and
  a few `HealthReport` field descriptions are shorter (same facts).
- `tests/test_output_schema_validation.py` calls every tool in mock mode and validates the
  structured result against the schema `list_tools` serves, with `jsonschema`. It is the net
  under any further compaction.
- Reserve, if a later tool needs bytes: serve a subset of tools (`ros`, `dds`, `all`). It is not
  used in 0.8.0.

### 9.14 `graph_diff` (tool 16)

The sixteenth tool served (the slot numbered 16 in the plan stays reserved for `get_image`, which
needs rclpy). Additive, ROS lane, open-world, read-only. It answers "what changed since it last
worked". Inputs: `baseline` (string, default `previous`) and `bag_path` (string or `null`). It
returns `GraphDiff`.

**Calls.** Each call takes one snapshot of the current side, stores it, and compares it with the
baseline. The current side is the live graph, or the bag at `bag_path`. `baseline` is one string:

- `previous`: the last snapshot taken before this call. With none yet the call stores a snapshot
  and returns `baseline` and `baseline_id` `null`, no `changes`, and a `note` ("No baseline yet:
  snapshot snap-1 stored ...").
- `snap-N`: a snapshot id from `snapshot_ids`. An id that is not held raises an error that lists
  the held ids ("unknown snapshot id 'snap-9'; held snapshots: snap-1, snap-2"), and nothing is
  stored.
- anything else: a bag path (same validation as `analyze_bag`), snapshotted for this call and
  not kept in the ring. Its `id` in `baseline_id` is the path.

The baseline is resolved before the new snapshot is taken, so a bad value stores nothing.

**The ring.** Sixteen snapshots in memory, in the server process. Ids are `snap-N`, N counting up
from 1 for the life of the process and never reused; the oldest snapshot is dropped past sixteen.
A restart empties it. Nothing is written to disk.

**What a snapshot holds.**

| Side | Holds | Source |
| --- | --- | --- |
| live | nodes (full names), topics with type, publisher and subscriber counts, writer QoS | `list_nodes` and `list_topics` (the `ros2` CLI), `list_endpoints` read from the discovery cache |
| bag | topics with type, rate (`frequency_hz`), latching | `analyze_bag`; `rosbag2_internal` topics are left out |

Writer QoS is the set of `reliability/durability` pairs of the topic's writers (lowercase,
sorted, comma-separated), never the depth. It is present only when a DDS backend is active, read
without a binding call and without the DDS lock; otherwise `not_compared.qos` says so. A bag
holds latching only (`transient_local` or `volatile`).

**Comparisons.** Only what both sides can support is compared; the rest is named in
`not_compared` (key, then the reason), never silently skipped.

| `kind` | Compared when | `change`, `field` |
| --- | --- | --- |
| `node` | live against live | `added`, `removed` |
| `topic` | always | `added`, `removed` (`after` or `before` holds the message type) |
| `type` | always | `changed`, `message_type` |
| `qos` | both sides hold the same kind of QoS: live writer QoS (`writer_qos`) or bag latching (`latched`) | `changed` |
| `rate` | bag against bag | `changed`, `frequency_hz`; past 20 percent relative (exactly 20 percent is not a change) |
| `count` | live against live | `changed`, `publisher_count` or `subscriber_count` (strings in `before` and `after`) |

`added` means present in the current snapshot and absent from the baseline. When one side is a
bag, `note` says what that means: a bag holds only the recorded topics, so with a bag baseline
`added` is present live and absent from the bag. `changes` is sorted by kind (the order of the
table), then name. `added_count`, `removed_count` and `changed_count` count `changes`.

**Noise.** Endpoint counts on `/rosout` and `/parameter_events` move with every node and every
CLI call: a change in one of their counters is tallied in `builtin_changes_count` and never
appears in `changes`. A `subscriber_count` change in a snapshot taken less than 5 s after a
TopicForge `ros2` CLI call (from the runner's ring of spawned pids) carries "A TopicForge `ros2`
CLI reader may linger 2 s" in its `text`. A healthy graph diffed against itself gives zero
changes (bench row `31_graph_diff_steady`).

**Mock.** The ring starts with `snap-0`, built on the first call from the mock fixtures minus
three things: the node `/imu_driver`, the topic `/imu/data`, and the `/scan` writer QoS (it had
`reliable/volatile`, the fixture says `best_effort/volatile`). The first mock call therefore
reports exactly three changes (a node, a topic and a QoS), the second none. `MOCK_BAG_ANALYSIS`
(any well-formed bag path in mock mode) is accepted as a baseline.

**Fields.** `GraphSnapshotRef` has `id`, `source` (`live` or `bag`), `taken_ns`, `path` (`null`
for live), `node_count` (`null` for a bag), `topic_count`, `has_qos`, `has_rates`. `GraphChange`
has `kind`, `change`, `name`, `field` (`null` when added or removed), `before`, `after` (`null`
when not applicable) and `text`. `GraphDiff` has `snapshot_id`, `baseline_id`, `current`,
`baseline`, `changes`, the three counts, `not_compared`, `builtin_changes_count`, `snapshot_ids`
(oldest first), `mode_effective` and `note`.

**Read-only.** It sends nothing `list_nodes` and `list_topics` do not already send; the
discovery cache is read, not the binding; a bag is read through the existing path validation.

**Bench.** `calls_graph_diff.json` (run after `calls.json`): `30_graph_diff_first` (no baseline),
settle 3 s, `31_graph_diff_steady` (zero changes: the healthy line), `graph_change.py` started by
`drive.py` (`{"spawn": ...}`, stopped when the session ends), settle 5 s, `32_graph_diff_v2`
(exactly three changes: node `/bench_v2` added, topic `/scan_v2` added, `/cmd_vel_out`
`publisher_count` 1 to 2; any other change is a false alarm) and `33_graph_diff_bag` (`baseline`
is the recorded bag: `removed_count` 0, no `type` or `qos` change, `not_compared` names `nodes`
and `rates`). Comparator section `graph_diff`. Written for the four Docker cells; not run in the
session that added it.

### 9.15 Declared against real: URDF in `inspect_tf`, `params_file` in `get_node_info` (0.8.0)

Additive: no tool is added, no field changes, every new field has a default. The question is
"does the robot run what its description says", and both halves are answered from a topic and a
file the server reads, never by asking a node for anything new.

**`inspect_tf` and `/robot_description`.** After the TF capture, if the call budget allows, the
server reads one message of `/robot_description` (`std_msgs/msg/String`, latched, published by
`robot_state_publisher`): uncut, at most 6 s, and only when at least 2 s remain once a 3 s stop
reserve is kept back from the 45 s budget. The read is a plain `sample_messages` through the
adapter, so it follows the same QoS rule as any latched topic. The document is parsed by
`adapters/common/urdf.py` (`ElementTree`; links are the direct `<link name>` children of
`<robot>`, joints their `type`, `<parent link>` and `<child link>`). A document that declares a
`DOCTYPE` or an `ENTITY`, is not a `<robot>`, has no link, is not well-formed XML or exceeds
4,000,000 characters is refused with a note. Nothing about the URDF can make the call fail: an
absent topic, a silent publisher, a late answer or a refused document gives `urdf_source` `none`
and a `urdf_note`; the TF tree is the result and the URDF only a comparison.

New `TfReport` fields:

| Field | Meaning |
| --- | --- |
| `urdf_source` | `robot_description` when a URDF was read and compared (from the topic, or since 0.8.1 from the parameter of the same name), else `none` (default) |
| `urdf_link_count` | links in the URDF, `null` when none was read |
| `declared_frames_missing` | URDF links with no TF frame, in URDF order |
| `frames_not_in_urdf` | TF frames that are not a link, sorted. Informative: `map` and `odom` are legitimate |
| `urdf_note` | why `urdf_source` is `none`, or that no frame was captured so nothing was compared |

A link has a frame when a frame is named like it or `<prefix>/<link>` (a `frame_prefix`; a leading
`/` is ignored). One finding `declared_not_published` (`kind` stays an open set, 1.9) lists every
missing link in `frames`; its `text` says that `robot_state_publisher` puts fixed joints on
`/tf_static` and the others on `/tf`, and names the links under a non-fixed joint, which have a
frame only while `/joint_states` is published. With no TF frame captured at all nothing is
compared (no finding, a note), so an empty capture does not read as "every link is missing".
In 0.8.0 `/robot_description` was a topic only. Since 0.8.1, when no node publishes the topic,
`inspect_tf` reads the `robot_description` parameter of the first node named
`robot_state_publisher` (any namespace) with one `ros2 param dump`, the same parameter read as
`get_node_info`. `urdf_source` stays `robot_description` (a closed set does not grow between
breaks, section 1.9) and `urdf_note` says the URDF came from that node's parameter.
`docs/TOOLS.md` says that a robot needs `robot_state_publisher` for this.

**`get_node_info(params_file=...)`.** `params_file` is a path on the machine the server runs on, to
a ROS 2 parameter file (`.yaml` or `.yml`, a regular file, at most 1 MiB, read with
`yaml.safe_load`). It is read by the server and never passed to the `ros2` CLI or to the node;
nothing is written. A path that is empty, has a null byte or another extension raises an error
before any I/O; every other problem (missing file, not UTF-8, invalid YAML, too large, no section
for the node) is a `param_diff_note` with `param_diff` `null`, and the interfaces and parameters
of the node are returned as usual. The comparison is `adapters/common/param_diff.py`, done in the
service: the `MiddlewareAdapter` protocol does not change, and it works in mock mode.

- Sections of the file that apply to a node, least specific first, later wins: `/**` (or `**`),
  `/<namespace>/**`, the bare node name, the fully qualified name; each needs a `ros__parameters`
  mapping. Any other key with a wildcard is named in the note, never guessed. Names are flattened
  with `.` between levels, as `get_node_info` does.
- Equality: an integer and a float are equal when their values are; booleans, strings and `null`
  compare exactly (a boolean is never an integer); lists element by element with the same rules.
  A live value the node cut for its size is compared with the file value cut the same way. A
  document whose aliases expand past 100,000 values is refused.
- A name that looks like a secret (`password`, `secret`, `token`, `api_key`, `credential`) is
  never shown from the file: the entry is `masked` with `<masked>` on both sides.
- New `NodeInfo` fields, all `null` without `params_file`: `param_diff` (`null` when no comparison
  could be made, an empty list when everything agrees), `param_diff_summary`, `param_diff_note`.
  `ParamDiff` has `name`, `status` (`different`; `declared_only`: absent on the node; `masked`),
  `declared` and `live` (`null` for `declared_only`). Entries are sorted by name and capped at 200
  (the note counts the rest). Parameters that agree (`same`) and parameters only the node has
  (`live_only`) are counted in `param_diff_summary` (`"1 same, 3 live_only"`), not listed.
- The node parameter list stops at 500 entries (`get_node_info`); at that size the note warns
  that `declared_only` may be wrong.

**Mock.** `/robot_description` is a latched `std_msgs/msg/String` from `/robot_state_publisher`
(`list_topics` counts one more topic, `get_topic_info` and `sample_messages` serve it). Its URDF has
the links of the mock tree plus `gripper_link` on a revolute joint that nothing publishes, so mock
`inspect_tf` reports `declared_frames_missing` `["gripper_link"]`, `frames_not_in_urdf`
`["map", "odom"]` and one `declared_not_published` finding beside the `stale` one.

**Size.** `tools/list` grows by 1,377 bytes for the five `TfReport` fields,
the three `NodeInfo` fields, `ParamDiff`, the `params_file` input and two sentences of
description.

**Bench.** `publisher.py` latches the URDF (`base_link`, `base_laser`, `camera_link`,
`camera_optical_frame`, plus `arm_link`, never published) on `/robot_description` and declares
`scan_period` 0.1, `frame_id` `laser` and `max_range` 10.0 on `/bench_robot`;
`tests/integration/ros2/bench_params.yaml` states `max_range` 12.0, `frame_id` `laser` and
`extra_gain` 1.5. `calls_declared.json` (bench only) runs `03p_node_info_params`. Comparator
section `declared`: `urdf_source` `robot_description`, `declared_frames_missing` `["arm_link"]`,
`frames_not_in_urdf` `["map", "odom", "tool"]`, one `declared_not_published` finding, and
`param_diff` exactly `extra_gain` `declared_only` and `max_range` `different` (12.0 against
10.0), summary starting `1 same,`. Written for the four Docker cells; not run in the session that
added it.

### 9.16 DDS visibility: SROS2 environment, `endpoint_count`, `node_name` (0.8.0)

Additive: new optional fields, no input change. About 1,100 bytes of `tools/list`. Nothing here
says a bus is secured or unsecured: it reports environment variables and what discovery shows.

**`health_check`.** Four fields, all `null` unless the `ros2` CLI serves (`ros_backend` is
`ros2_cli`; the same rule as `rmw_implementation`, so the mock and a DDS-only setup say nothing
about an environment they do not run in), read from the server's own environment by the pure
`resolve_security` in `services/health.py`:

- `ros_security_enabled` (bool): `ROS_SECURITY_ENABLE` is exactly `true`, as rcl reads it.
- `ros_security_strategy` (`Enforce`, `Permissive` or `null`): `ROS_SECURITY_STRATEGY` when it
  holds one of the two documented values, `null` when unset or anything else.
- `ros_security_keystore_set` (bool): `ROS_SECURITY_KEYSTORE`, or the older
  `ROS_SECURITY_ROOT_DIRECTORY`, is non-empty. The path itself is never reported.
- `ros_security_note` (string or `null`): set only when `ros_security_enabled` is true:
  "TopicForge joins the domain without an identity: participants of secured nodes stay visible
  through SPDP, their endpoints and data do not". A server started without these variables
  while the robot has them reports `false`: the variables describe this process, not the graph.

`dds_security` stays `not_supported`.

**`ParticipantInfo.endpoint_count`** (int or `null`): writers plus readers the discovery cache
holds for the participant, ROS 2 plumbing included (a ROS 2 node always brings a dozen: its
parameter services, `/rosout`, `ros_discovery_info`). `null` when the backend keeps no endpoint
cache (mock excepted: it counts its fixtures; Fast DDS has never run). When an active participant
that is not the observer and not a TopicForge `ros2` CLI process has had `endpoint_count` 0 for
more than 10 s since first seen, `ParticipantListing.note` adds "N participant(s) announce no
endpoint TopicForge can see: an endpoint-less participant, or DDS Security hides them (TopicForge
has no identity on this domain)." Two causes, no verdict: the data cannot tell them apart.

**`EndpointInfo.node_name`** (string or `null`): the ROS 2 node that owns the endpoint, resolved
from the `ros_discovery_info` cache. Each message lists, per node, the gids of its readers and
writers; a gid is 24 bytes on Humble and 16 on Iron and later, and its bytes 0 to 15 are the RTPS
GUID of the endpoint (12-byte participant prefix, 4-byte entity id), which is the `guid` of the
endpoint. `null` for an endpoint no node claims (a plain DDS application, a participant whose
message was not seen, the TopicForge observer). It is the only link between an endpoint and a
node when every participant is called `/` (Fast DDS). The map outlives a participant that
announced an empty node list on shutdown, so departed endpoints keep their node.
`TopicSummary.writer_nodes` and `reader_nodes` list the distinct `node_name` of the listed writers
and readers, sorted (empty when none is known).

**Mock.** Participants count their fixture endpoints (`lidar_driver` 2, `nav_planner` 3,
`camera_driver` 1, the Dust participant 1) and the endpoints of the three that host a node carry
its name; the Dust endpoint has none.

**Bench.** `visibility` section of the bench truth (`05s_list_endpoints_scan` is a
`list_endpoints(topic="/scan")` call in `calls.json`): the `/scan` writer's `node_name` and
`writer_nodes` are `/bench_robot`, the participant that hosts `/bench_robot` has an
`endpoint_count` of at least 12, `ros_security_enabled` is `false` and `ros_security_note` is
`null`. Written for the four Docker cells; not run in the session that added it. RTI is not
covered. Since 0.8.1 the `sros2` job of `ros2-live.yml` (`run_bench.py --sros2`,
`tests/integration/ros2/sros2_check.py`) covers a bus with SROS2 enabled: one node with the
Enforce strategy, TopicForge without an identity sees its participant with `endpoint_count` 0 and
the note above, and `health_check` reports the four fields with and without the variables. Run
on 2026-10-23 on jazzy with Cyclone and Fast DDS: 4 of 4 checks passed in each cell.

### 9.17 The `diagnose-nav2` prompt and hidden topics (0.8.0)

A third MCP prompt, `diagnose-nav2` (optional `symptom` and `namespace`, both only focus the
text), with a plugin skill of the same name under `plugin/skills/` in the same wording. It adds
nothing to `tools/list` (prompts are listed apart) and no tool. The server `instructions` name
it next to the other two. It is a call order, not a diagnosis engine: the model reads the tool
outputs and says what they show.

**Order.** `health_check` (a `mock` server is the demo robot, which has no Nav2: say so),
`list_nodes` (the Nav2 servers are managed nodes, `lifecycle` true; the state is never read),
`get_node_info` of the `lifecycle_manager_*` (`parameters`: `node_names`, `autostart`,
`bond_timeout`), `sample_messages("/bond", count 50)` (a `bond/msg/Status` per bond end, `id`
the node name: a name of `node_names` that never appears is not bonded), `get_node_info` of
`bt_navigator` then `sample_messages("<action>/_action/status", count 1)` (latched
`action_msgs/msg/GoalStatusArray`, `status_list[].status` 1 accepted to 6 aborted),
`inspect_tf(map, base_link)`, `/rosout` filtered with `min_log_level` and `node`, and the
controller's velocity output while a goal executes. Count 50 is the tool's cap: with several
bonds at several messages per second each, 20 messages could miss a node.

**Hidden topics are readable.** `list_topics` does not list the `_action/status` and
`_action/feedback` topics of an action (the `ros2` CLI hides them), but `sample_messages` reads
any topic by name, and a latched one gives its last message. The prompt says so, because an
agent that trusts `list_topics` alone concludes there is no such topic. A server that has not
handled a goal since it started may hold no status message: the prompt tells the model to say
that, not to call it a failure.

**Read-only.** The text names no write verb (`tests/test_prompts.py` fails if a prompt contains
`service call`, `lifecycle set`, `action send_goal` or `topic pub`), and it ends with what
TopicForge cannot see: lifecycle state, costmaps, the behavior tree and its recoveries, whether
the robot moves.

**Bench.** The prompt is verified on its primitives, not on Nav2. `calls_nav_primitives.json`
(between `calls.json` and `calls_graph_diff.json`): `40_action_status` reads
`/bench_fib/_action/status` (an action server nothing calls; the bench publishes one empty
latched status by hand, since an idle server publishes none) and must return one sample with
`status_list` `[]`; `/bench_fib` must be in `action_servers` of `/bench_robot`; the status topic
must be absent from `list_topics`; `41_bond` reads `/bond` (`bond/msg/Status`, id `bench_robot`,
1 Hz) and every sample must carry the id. Comparator section `nav_primitives`. Written for the
four Docker cells; not run in the session that added it, and Nav2 itself was never run.

### 9.18 0.8.1: eval findings, URDF parameter, HTTP token

Additive. `tools/list` grows by 467 bytes, to 97,315 (measured like `test_tool_listing_stays_small`).

- `MismatchReport`, `NotMatchedPair` and `MatchedPair` gain `reader_node` and `writer_node`
  (string or `null`), the `node_name` of each endpoint (section 9.16).
- `detect_qos_mismatches` without `topic` leaves `ros_discovery_info` out (every ROS 2
  participant reads and writes it with one QoS, about N x N matched pairs); `topic` can still
  name it. Orphan topics that no near name explains are folded into one hint per side.
- `TfFrame.stale` is also true for an edge with a steady rate (5 transforms or more) silent for
  over ten of its periods, at least 1 s, even under `stale_after_s`, if it also stopped arriving for as long (0.11.4). The finding text says which
  limit applied.
- `restarts_by_name` leaves out the name `/` (the ROS 2 enclave every node shares on Fast DDS);
  those participants are counted in `restarts_note`, which points to `restarts_by_node`.
- `min_log_level` accepts any case and `warning`; the schema keeps the lower-case enum.
- `param_diff_summary` names the `same` and `live_only` parameters, up to ten each:
  `1 same (frame_id), 1 live_only (use_sim_time)`. Since 0.11.0 a sentence follows when
  `live_only` is not 0 (section 9.31).
- A filtered `/rosout` read that received nothing says so in one note.
- `inspect_tf` reads the URDF from the robot_state_publisher parameter when no node publishes
  `/robot_description` (section 9.15).
- HTTP transport: `TOPICFORGE_HTTP_TOKEN` and `--host` (SECURITY.md, docs/CLIENTS.md). No output
  change.

### 9.19 Node names on QoS pairs (0.9.0, fix)

No shape change. On a live DDS backend, `detect_qos_mismatches` fills `reader_node` and
`writer_node` from the same gid -> node map as `list_endpoints` (section 9.16). In 0.8.1 the QoS
scan built its endpoints without that map, so both fields were `null` on every pair even when
`list_endpoints` named the nodes. The mock already filled them, which is why the tests did not
see it. Comparator: section `visibility`, row "QoS pairs name the writer node" on
`06_detect_qos_mismatches`.

### 9.20 `tools/list` size: lane notes, field descriptions, ceiling (0.9.0)

Descriptions only, no shape change. `tools/list` goes from 97,315 to 95,391 bytes before
`diagnose` (measured like `test_tool_listing_stays_small`).

- **Lane notes.** The `**Duration**` sentence of section 9.13 is shorter:
  ``**Duration**: ROS lock, one call at a time, ends within 45 s; `busy` if held.`` (DDS lock for
  the DDS tools). Same facts; `test_tool_descriptions.py` still checks the lock, `45 s` and `busy`.
- **Read-only phrases.** "Read-only; no side effects." and its variants are gone from the ROS 2
  tool descriptions: every tool declares `readOnlyHint` (section 2). "**Read-only by
  architecture**" stays on the DDS tools, which join the bus.
- **Output field descriptions** are at most 120 characters, rewritten by hand with the same facts
  (`test_output_field_descriptions_stay_short`). Two lost a pointer only: `vendor` no longer names
  `vendor_source`, and `seen_count` no longer names `restarts_by_name`.
- **Ceiling.** The test ceiling moves from 100,000 to 105,000 bytes, and the comparator's
  `tools/list bytes` row with it. No known client breaks in that range; the clients that truncate
  do it near 40,000 characters, a line crossed since 0.7.0.

### 9.21 diagnose (tool 17, 0.9.0)

The seventeenth tool served (the slot numbered 18 in the plan; 16 stays reserved for `get_image`).
Additive: no existing tool changes shape. `tools/list` goes from 95,391 to 99,634 bytes (`diagnose`
is 4,267: description 775, input schema 449, output schema 2,842), under the 105,000 test ceiling
of section 9.20.

**Call.** `diagnose(scope="all", budget_s=30, node=null)`. `scope` is `all`, `graph` (nodes,
topics, parameter reads), `tf`, `dds` or `logs`; `budget_s` is 10..40; `node` is read first. Only
invalid input raises (an `AdapterError`, so `isError: true`); a failing check never does.

**Lane and budget.** ROS lane. The call holds the ROS lock for up to `budget_s`: other ROS tools
answer `busy` meanwhile, `health_check` does not. The internal deadline is
`min(now + budget_s, guard deadline - 2 s)`; a check that no longer fits is listed in
`checks_skipped` with reason `budget`. The tf window shrinks to what is left (an `info` says so).

**Sources.** Existing services only, no adapter method added: `list_nodes`, `list_topics`,
`get_node_info`, `inspect_tf` (`window_s` 8, `stale_after_s` 2), `sample_messages` (`/rosout`, 50,
`min_log_level` `error`, `timeout_s` 5: only lines logged while it listens), `detect_qos_mismatches`, `participant_events` (300 s),
`list_participants` and the health report. On the DDS side it never calls `peek_dds_samples` or
`topic_metrics`: the three DDS calls it makes are answered by the discovery caches
(`tests/test_diagnose.py` records the adapter methods called and fails on either).

**Checks, in execution order, and the severity table.** A `critical` exists only for a row below.

| Check | critical | warning | info |
|---|---|---|---|
| `environment` | - | - | mock mode; SROS2 enabled. A missing backend is a `checks_skipped` entry |
| `nodes` | - | a duplicated name; no node on a live graph | lifecycle nodes (state not read) |
| `topics` | - | - | subscribers without a publisher, one finding (normal for command inputs such as `/cmd_vel`); publishers without a subscriber, one finding (`/rosout` and `/parameter_events` left out) |
| `dds` | an `incompatible` QoS pair; a pair that never matches (partition, type name); a name that restarted 2 times or more in the window (0.11.4: 9.35) | a `risky` pair; a near-homonym topic hint; a name that restarted once; several active copies of a node (0.11.4) | participants that left; no endpoint visible |
| `tf` | - | `stale`, `two_parents`, `cycle`, `static_and_dynamic`; a URDF link with no frame | several roots; `urdf_note`; a window cut by the budget |
| `logs` | - | one per node that logged an `error` or `fatal` line (the newest line quoted) | no such line |
| `responsiveness` | the node named in `node` did not answer a parameter read in 6 s | another node did not answer in 3 s (the text says to confirm with `get_node_info(node, timeout_s=8)`) ; the node named in `node` is not on the graph (0.11.4) | nodes the budget did not reach, named |

`responsiveness` runs last, as the budget sink: nodes in the order named, lifecycle, then by name
(`_ros2cli_*` left out), 3 s each while the budget lasts. A writer without a reader is never above
`info`, and `ros_discovery_info` pairs stay out of the QoS scan.

**Skips.** An `AdapterError` inside a check, or a backend the health report says is absent (no
`ros2` CLI for the ROS checks, no DDS backend for `dds`), becomes a `checks_skipped` entry
`{check, reason}` carrying the message. A node whose read raises does not
stop the check: the others are still read, and it is named in a finding (sections 9.22 and 9.35).

**Output.** `Diagnosis`: `findings` sorted by severity (`critical`, `warning`, `info`), then
`check`, then `subject`, capped at 50 with `findings_total`; `critical_count`, `warning_count` and
`info_count` cover all findings; `checks_run`, `checks_skipped`, `budget_s`, `elapsed_s`,
`verdict`, `mode_effective`, `note`. A `Finding` has `severity`, `check`, `subject` (topic, node or
frame), `text`, `evidence` (`{tool, field, value}`, `value` cut at 200 characters) and
`suggested_fixes` (the `SuggestedFix` of section 3.1, copied from `detect_qos_mismatches`, empty
elsewhere; the forbidden-verb test covers the copy).

**Never healthy with a skip.** The verdict is one line and never says an all-clear while a check
was skipped or the scope left checks out: it starts `Incomplete sweep:` and names what did not
run. Only a full sweep with no skip and no critical or warning finding says `no critical or
warning finding in the N checks run; data flow itself is not observed`. The word "healthy" is
not used: discovery and `/rosout` show declared state, not data flow. On a live ROS 2-only setup
(no DDS backend) the `dds` check is always skipped, so the verdict is never the clean line.

**Mock.** The fixtures give one `critical` (the RELIABLE reader against the BEST_EFFORT writer on
`/dds/qos_mismatch`, with its fixes), warnings for the stale `map -> odom`, the URDF link
`gripper_link` and one per node with an error on `/rosout`, and three `info`; `checks_skipped` is
empty and `elapsed_s` is under 1 s (`test_the_mock_diagnosis_is_derived_from_the_fixtures`).

**Bench.** `calls_diagnose.json` (between `calls_nav_primitives.json` and `calls_graph_diff.json`,
bench only): `50_diagnose` (`budget_s` 40) and `51_diagnose_node` (`node` `/bench_blocked`). The
truth is the exact set of critical and warning findings the bench seeds (`stale` `map -> odom`,
`tool` with two parents, `arm_link`, the errors of `/bench_robot`, the blocked node: a `warning`
in `50`, or an `info` that names it if the budget did not reach it; a `critical` in `51`). Any
other critical or warning is a false alarm and fails the cell. Also required: `checks_skipped`
empty, `elapsed_s` within `budget_s`, counts that match the findings, a verdict that is not the
clean line. Comparator section: `diagnose`.

### 9.22 Unknown counts and parameter status (0.10.0)

Two optional fields, additive (1.9). `tools/list` goes from 99,634 to 99,971 bytes (measured like
`test_tool_listing_stays_small`).

- `TopicListItem.counts_unknown` (`list_topics`): `true` when `ros2 topic info` failed for the
  topic, so `publisher_count` and `subscriber_count` read `0` but are unknown, not an orphan. The
  key is left out of the payload when it is not set, to keep listings small. `diagnose` reports
  such topics in its `topics` check and leaves them out of the orphan findings.
- `NodeInfo.parameters_status` (`get_node_info`, section 8): `timeout`, `no_parameter_services`,
  `no_budget` or `failed` when `parameters` is `null`, else `null`. `diagnose` reports a node as
  unresponsive only on `timeout`.
- One narrowing of an enum that was never emitted: `health_check.dds_backend` no longer lists
  `fast` (0.9.0 removed the Fast adapter but kept the value in the enum). The `fast`
  vendor id on GUID prefixes stays.
- No shape change in `diagnose` (section 9.21), but these rules changed: restarts are counted
  within the 300 s window only and an active node is never reported as left; incompatible QoS
  pairs are folded into one finding per topic, writer and policy set; findings on the node named
  in `node` survive the 50 cap; one unreadable node no longer marks `responsiveness` as not run;
  the `/rosout` all-clear states its window. `get_node_info` starts no parameter read with under
  2 s to wait (`no_budget`), and `responsiveness` is reported as not run when no node could be
  read at all. A silent-node finding no longer quotes a wait; the wait granted is in its evidence.

### 9.23 Evaluation feedback (0.10.0)

Additive only (1.9). `tools/list` goes from 99,971 to 100,535 bytes.

- `diagnose` gains an optional input `params_file`, valid only with `node` and a scope that reads
  parameters (`all`, `graph`); anything else is an invalid input. Differences give one `warning`
  on check `responsiveness`, subject the node, naming parameters but no value. A comparison that
  could not be made or is incomplete, secret-named parameters included, gives an `info`. No new
  check name.
- `suggested_fixes` is no longer QoS only: silent nodes, stale TF edges, URDF links with no frame,
  restarts and `/rosout` errors carry one `kind: cli` fix, a command that only observes. Severity,
  check and subject of these findings do not change.
- An unnamed node is reported silent only after a second read timed out too, budget allowing.
- Restart-loop findings gain a sentence on the trend when the events show a pace: at least two
  starts more than 2 s apart. The loop counts as going on within twice its longest interval, with
  a floor of 60 s. The times are local (`observed_ns`) when known.
- `ParticipantEvent.node_names`: list, empty when the names are unknown. Resolved when the events
  are read, so it reflects the participant table at that moment.
- `qos_overrides` fix text: the YAML key is the real node name when known. Clients must not parse
  this text; it is meant for a human.


### 9.24 Evaluation and review follow-ups (0.10.0)

Additive only (1.9). `tools/list` goes from 100,535 to 101,117 bytes.

- `get_node_info` gains an optional input `param_diff_only` (bool, default false), valid only with
  `params_file`; without it the call is an invalid input. The result keeps `param_diff`,
  `param_diff_summary`, `param_diff_note` and the identity fields; the six interface lists are
  empty, `parameters` is `null` and `note` says so. `parameters_status` is kept (`null` when the
  read worked, so a `null` `parameters` with no status means "left out", not "unreadable").
  `parameters_note` is kept only when a status explains a failed read, and dropped otherwise (its
  masked-value and cut-value remarks describe `parameters`).
- `MessageSample.summary` gains a sixth shape, `summary_type` `goal_status`, for
  `action_msgs/msg/GoalStatusArray` (`<action>/_action/status`): `goal_count`, one count per
  status (`accepted`, `executing`, `canceling`, `succeeded`, `canceled`, `aborted`), `unknown`
  (status 0 or outside 0..6) and `note`. `null` when `status_list` was cut. `summary_type` was an
  enum in the 0.9 schema without saying it could grow; it is declared an open set from this
  version (its description says so), and this is the first value added. The advertised
  `summary_type` enum gains `goal_status`.
- `diagnose`, check `tf`, gains `info` findings (subject: the topic) when the `header.frame_id` of a
  stamped sensor topic is not among the frames of the TF capture. Up to three published topics of
  a stamped type (LaserScan, PointCloud2, Image, CompressedImage, Imu, Odometry, Range, NavSatFix,
  MagneticField) are sampled once. The step runs after every other check, on the budget they left
  (so it takes none from them), and only when the `topics` check ran and the TF capture saw frames
  and was neither truncated nor cut by the budget; otherwise it is silent and adds no
  `checks_skipped` entry (like the second read of a silent node). A sample whose `frame_id` was
  cut is not judged. The mock robot's IMU and camera now stamp `imu_link` and `camera_link`, the
  frames of its TF tree. Frames from `/tf_static` count
  as present. Never above `info`.
- Text only, not to be parsed: restart-loop findings that are still going add that the count is
  taken when the DDS check runs; QoS findings write `rt/scan (ROS /scan)`; the stale-edge text of
  `inspect_tf` says the figure is relative to the newest transform of that capture and grows
  between calls. `MismatchReport.topic`, `NotMatchedPair.topic` and `TfFrame.age_s` gain a field
  description saying the same.
- The `ros2 topic echo /rosout` fix of a restart loop is offered only for a name that is a ROS
  node and only when a `ros2` CLI serves; it is absent otherwise.

### 9.25 Bags without the CLI, and bag anomalies (0.10.0)

Additive except where stated (1.9). `tools/list` goes from 101,117 to 101,504 bytes.

- `BagAnalysis.reader` (`ros2_cli`, `rosbags` or `fixture`, optional): what produced the summary.
  `ros2_cli` is `ros2 bag info` (counts and duration are its own, `rosbags` adds start time,
  per-topic times and anomalies); `rosbags` is a read of the file alone; `fixture` is the mock.
  `peek_bag_samples` has no such field: its `mode_effective` is `live` for a real read and `mock`
  for fixtures.
- `analyze_bag` and `peek_bag_samples` no longer need `ros2`. A bag path is read with `rosbags`
  when `TOPICFORGE_MODE` is `auto` or `live` and the server fell back to the mock adapter (no
  `ros2` on PATH), when the backend is DDS-only, and, for `analyze_bag`, when `ros2 bag info`
  fails (the `note` then names the CLI error; if `rosbags` fails too, both reasons are in the
  error). **Behaviour change:** in that fallback a path that does not exist is an `AdapterError`;
  it no longer returns the fixture. Only an explicit `TOPICFORGE_MODE=mock` returns fixtures, for
  every path and whatever `TOPICFORGE_DDS_BACKEND` says. A read of a real bag has `mode_effective`
  `live`.
- `graph_diff` on such a fallback adapter refuses to compare a bag read from a file with the
  fixture graph (`AdapterError`); two bags read from files compare with `mode_effective` `live`.
- `storage_format` is the storage the CLI prints (`sqlite3`, `mcap`) on every path, and
  `bag_format` (`mcap`, `db3`, `bag`, `unknown`) is set on the CLI path too, both read from the
  file and from `metadata.yaml` for a directory. The `rosbags` path used to put `db3` in
  `storage_format`.
- A directory without `metadata.yaml` and a bare `.zstd` file give an `AdapterError` that says
  what to pass instead.
- File compression (`compression_mode: FILE` in `metadata.yaml`): `rosbags` would unpack the bag to
  a temporary directory when opening it, before any time limit. The CLI path never opens such a
  bag: `anomalies` is empty and `note` says they were not checked. The `rosbags`-only path and
  `peek_bag_samples` refuse it above 64 MiB compressed with an `AdapterError` and read it below.
  Message compression (`MESSAGE`) has no such cost: it is paid per message inside the time budget.
- One bounded pass reads the messages (time budget 8 s, and the call budget), then the detectors
  run under their own 5 s. It keeps record times, decodes `/clock` and `/tf` in full, and decodes
  the header stamp of at most 1,000 evenly spread messages per steady topic. A pass that runs past
  its budget has seen only the start of the bag: counts stay exact, per-topic rates become count /
  bag duration (`bag_duration`; `.db3` keeps its exact spans) and `note` says how much was covered
  and that the rest is not ruled out. Detectors cut by their budget say so in `note`. The 200 MiB
  size gate is gone. When the bag cannot be opened with `rosbags`, `anomalies` is empty and `note`
  says they were not checked.
- `anomalies` holds observations, never causes (a silence may be a loss, a paused recorder or a
  stopped node). Plain strings naming the topic or edge, the offset (`t=` seconds from the first
  message) and the sizes; at most 3 per topic or edge and 12 in all, then a line counting the
  rest. **Empty means none found by these checks, not clean**: a topic whose intervals are
  irregular (90th percentile above 2 x the median) is not judged, so sustained irregular loss goes
  unseen. Checks, each relative to the series' own rhythm:
  - `/clock stepped backward` (any step under -1 ms) and `/clock stepped forward` (a step above
    max(1 s, 20 x the usual step) that is also far above the sim-to-record ratio);
  - `<topic>: no message for X s from t=a to t=b` for a steady series (more than 30 intervals,
    90th percentile within 2 x the median) of a type expected to be steady (LaserScan, Image,
    CompressedImage, PointCloud2, PointCloud, Imu, JointState, NavSatFix, MagneticField, Range,
    CameraInfo, Odometry, and `/tf` as a whole): a gap above max(5 x its median period, 0.2 s).
    A series that stops early gives `no message since t=a, X s before the end of the data`.
    Time before the first message is not a gap. Commands, events, goals, latched topics, `/clock`,
    `/tf_static`, `/rosout`, `/parameter_events` and rosbag2 internals are not judged. Two or more
    series silent over the same span are one line: `K of N topics silent together for X s at t=a
    (...), a recording pause or a stall of the source (e.g. a simulator)`;
  - `/tf <parent>-><child>: no message for ...` for an edge of 20 messages or more, with a stable
    rhythm (90th percentile within 2 x the median) that spans at least 80% of the `/tf` span, and a
    gap above max(10 x its median period, 0.5 s). Edges that appear for part of the recording
    (visibility-gated) are not judged, and a silence of the whole `/tf` is the `/tf` line above;
  - `<topic>: header stamp stepped backward` on a steady topic, on the sampled stamps, compared
    within each `frame_id`, by more than max(0.5 s, 5 x its period); zero stamps are skipped. A
    topic whose connection records more than one publisher is not judged.
- The mock fixture's two canned anomaly strings are unchanged.

### 9.26 URDF through fields (0.10.0)

Additive (1.9), no new tool, no xacro. `tools/list` goes from 101,504 to 101,759 bytes.

- `inspect_tf` gains an optional input `urdf_path`: a server path to a `.urdf` file (a regular
  file of at most 1 MiB, read-only, never passed to the `ros2` CLI). It is compared with the TF
  frames instead of `/robot_description`, which is then not read. A path that is empty, has a null
  byte, ends in `.xacro` (xacro is never expanded or run: expand it and pass the `.urdf`) or has
  another extension raises an error before any I/O. Every other problem (missing file, not UTF-8,
  too large, DOCTYPE or ENTITY, no link, or xacro left in the parsed tree: an element or attribute
  in a xacro namespace under any prefix, an undeclared prefix, or `${` / `$(` in a value; a comment
  that mentions them does not count) is a
  `urdf_note` with `urdf_source` `none`; the TF tree is still the result. `urdf_source` stays
  `robot_description` when the file was compared (closed set, 1.9, as for the 0.8.1 parameter
  source) and `urdf_note` says the URDF came from the `urdf_path` file.
- Two new `TfFinding.kind` values (an open set, 1.9): `fixed_joint_on_tf` (a URDF `fixed` joint
  whose edge is seen on `/tf` and not on `/tf_static`) and `movable_joint_on_tf_static` (a
  `revolute`, `continuous` or `prismatic` joint whose edge is seen on `/tf_static` and not on
  `/tf`). One finding per kind; `frames` lists the child frames, and the text names each joint, its
  type and its parent, up to eight; `frames` holds the frame as published (with a `frame_prefix`
  if any). Neither is judged on a cut capture (`capped`, dropped messages) or one with no `/tf`
  sample. Low false-alarm rules: an edge belongs to a joint only when its
  parent and child both match the joint's links (a `frame_prefix` is ignored); a frame seen on both
  streams is `static_and_dynamic`, not a type mismatch; `floating`, `planar` and unknown joint types
  are never judged; a joint with no edge is `declared_not_published`; and `fixed_joint_on_tf` is
  silent when no fixed joint of the URDF is on `/tf_static` at all (`use_tf_static` false, or a
  static stream that was not read). A partial URDF judges only its own joints. A movable joint
  is not reported for being quiet on `/tf`, only for a static transform in its place.
- `diagnose`, check `tf`, turns `movable_joint_on_tf_static` into a `warning` and
  `fixed_joint_on_tf` into an `info` (lookups still work, and a driver or simulator may republish a
  fixed joint on `/tf`, which must not fail a healthy robot). Subject: the child frames. Each has
  one read-only `suggested_fixes` entry, `ros2 topic info /tf --verbose` or `... /tf_static
  --verbose`. `diagnose` has no `urdf_path`: it uses `/robot_description`.
- `graph_diff` snapshots hold a short SHA-256 of the text of `/robot_description`. A live snapshot
  reads that latched topic once, only when the topic has a publisher, with the bound of
  `inspect_tf` (at most 6 s, 3 s of the call budget kept back, skipped under 2 s); a bag snapshot
  reads the first message of that topic when the bag records it. A different hash is a `topic`
  change named `/robot_description`, `field` `sha256`, `before` and `after` the 12-character
  hashes. The hash is of a canonical form of the parsed XML (no comments, attributes sorted,
  layout whitespace dropped), so only a change of the model changes it; text that does not parse
  is not hashed. A hash unknown on a side (not read, read failed, no time, does not parse, or a
  bag without the topic) is never a change: `not_compared` gets a `robot_description` entry saying
  whether one side or neither is known, and why. Nothing is said when neither side has a robot
  description. The subscriber count of `/robot_description` is counted in `builtin_changes_count`,
  never listed: the read leaves an echo reader behind for a moment. Its publisher count is still a
  change.
  No schema field is added (`GraphChangeKind` is a closed set, so the change reuses `topic`).

### 9.27 Sampling backend of `sample_messages` (0.10.0)

Additive (1.9).

- `health_check.sampling_backend` (optional): what `sample_messages` runs on. `cli` is
  `ros2 topic echo`, `rclpy` is the sampling helper, `unavailable` is `TOPICFORGE_ROS_SAMPLER=rclpy`
  with a helper that cannot run. `null` when no ROS 2 half serves (mock, DDS-only).
  `health_check.sampling_backend_note` (optional) says why it is not the helper. `ros_backend`
  stays `ros2_cli` on all three: every other tool still uses the CLI.
- `TOPICFORGE_ROS_SAMPLER`: `auto` (default) runs the helper's check once at startup and uses the
  CLI when it fails, with the reason in the note (for example the import error of `rclpy` under
  another Python than the distro's). During a call, `auto` also retries on the CLI if the helper
  failed before delivering anything, when at least 1.5 s of the budget is left (else the helper's
  failure is the error): `sampling_backend` stays `rclpy` and the result's `note` starts with
  `Sampled with the `ros2` CLI for this call:` and the reason. `rclpy` does not fall back:
  `sample_messages` raises the reason, so a silent fallback cannot pass the bench. `cli` runs no
  check. The check imports `rclpy` and joins no domain; it takes at most about 7 s of startup (a
  5 s bound, then stopping it), and only when `ros2` is on PATH. It runs once: a cold import over
  the bound means `cli` until a restart, and `sampling_backend_note` says so.
- A helper that has not said it subscribed is stalled, not a silent topic. The bound is the whole
  budget under `rclpy`; under `auto` a third of it, between 1 and 5 s, to keep time for the CLI.
  The failure says `stalled before subscribing`, and never the notes about a silent topic.
- With `ROS_SECURITY_ENABLE=true`, a failed topic lookup says that secure discovery can outlast it
  and that a `ros2` daemon without this identity does not see secured topics: it may not mean the
  topic is absent. This holds on both backends, because the lookup is `ros2 topic info` on both.
- Interpreter: `TOPICFORGE_ROS_PYTHON`, then the shebang of `ros2`, then `python3` (`python` where
  there is none). An override that does not resolve is reported, not replaced.
- The output does not depend on the backend: the helper prints what `ros2 topic echo` prints
  (`message_to_yaml`), takes the same QoS, depth and array flags, and the same code decodes it,
  so `payload`, `_truncated_fields`, `stamp_source`, `summary`, `rate` and the log filter are the
  same. Two differences. `received_ns` is the wall clock when the helper received the message,
  not when the CLI printed it, which is closer to the arrival. A short result that comes from a
  helper exiting early says `the sampling helper exited early`, and its failure says `the sampling
  helper failed`, where the CLI says `the `ros2` CLI` and `ros2 topic echo`.
- The helper is one process per call, started by path, and only reads. Its node is
  `/_topicforge_sampler_<pid>`: hidden from `list_nodes` and `graph_diff` by its underscore, and
  its participant has `is_topicforge_cli` true at any age and on any host, since only TopicForge
  uses this name, so it never counts as a restart or as a node that left. `SECURITY.md` lists its
  entities.
- Stopping: the helper leaves on stdin EOF, at its own deadline and when it has `count` messages.
  The server closes its stdin and waits 1.2 s; the tree kill is the last resort, because a killed
  reader stays matched on its writers and slows the next start on that topic.

### 9.28 Decoding ROS 2 user topics behind a flag (0.10.0)

Additive (1.9), no new tool. `TOPICFORGE_DDS_DECODE=off|on`, default `off`; any other value aborts
startup. With the flag off every existing field and note is unchanged and no user-topic reader
exists; `TopicMetrics.frequency_basis` is `null` and `HealthReport.dds_decode` is `false`.
`dds_decode` is also `false` with the flag on when the Cyclone backend is not serving.

With the flag on, on the Cyclone backend:

- `peek_dds_samples` on a user topic returns decoded samples, in the shape of `peek_bag_samples`:
  `message_type` `pkg/msg/Name`, `payload` with `_decode_status`, `timestamp_ns` from the header
  or, without one, the writer's source timestamp (`stamp_source` `dds_source`), `received_ns` the
  polling slice that took the sample. At most 5 s, the writer's discovery included, and inside the
  45 s guard; `count` 0 creates no reader. Arrays over 4096 elements are cut and named in
  `_truncated_fields`; a serialized sample over 1 MiB is not decoded; decoded samples stop at
  256 KiB of JSON per call. `note` gives `N of M samples`, and tells a silent topic from a writer
  that never matched or an incompatible QoS.
- `topic_metrics` on a user topic reads for `min(window_s, 10)` s, at most 1000 samples, and answers
  from that read alone, not from the buffer. `frequency_basis` is `reader_arrivals`:
  `observed_frequency_hz` is `(N - 1) / span` of the times the samples arrived at this reader, on
  its monotonic clock at the 20 ms polling slice, since public `take()` gives no reception time.
  So it cannot be moved by a wall-clock jump or by writers on hosts with another clock (source
  timestamps were: a 10 Hz writer read as 5 Hz on WSL). Merged across writers, and a lower bound if
  the best-effort reader lost samples. No latency and no sequence numbers: the fields stay `null`,
  `0` and `false`. `status` is `ok` with a rate; `no_samples_yet`, with `samples_observed` and the
  reason in `note`, when the read gives fewer than 2 samples or they arrived together; or
  `unsupported_user_topic` with the reason in `note` when refused or when no endpoint is
  discovered. A builtin topic keeps its buffer, with `frequency_basis` `peek_cadence`.

Decoding is refused, with the reason in `note` and the empty result of the flag off, for: a name
without the `rt/` prefix; no discovered writer; writers disagreeing on the type or the type hash;
a type name that is not `pkg::msg::dds_::Name_`; a type not in the `rosbags` store (custom types);
a hash no store's definition has; heavy types (`Image`, `CompressedImage`, `PointCloud`,
`PointCloud2`, `DisparityImage`, `OccupancyGrid`, `OccupancyGridUpdate`, `GridCells`, `Path`,
`Mesh`, `Marker`, `MarkerArray`, `ImageMarker`, `InteractiveMarkerInit`,
`InteractiveMarkerUpdate`), for which `sample_messages` remains. Any other type is stopped at its
first sample over 1 MiB. A reader is created only after this check, so a wrong or absent type
never reaches the graph.

Which definitions: the writer's USER_DATA `typehash=RIHS01_...` (Iron and later) selects the store
with that hash. Without a hash (Humble) the store is `ROS_DISTRO`'s, else Humble. Each sample must
then be plain CDR (`00 00` or `00 01`), decode with `rosbags`, and re-serialize to the bytes
received, except at the alignment gaps of the type (Fast DDS leaves them uninitialized) and with
trailing bytes only up to the next 4-byte boundary; otherwise its payload is `_decode_status` `raw`
with `_decode_note`, never a value.

**What decoding without a hash cannot detect.** A type with the same name and the same layout but
another meaning: an int32 reads as a float32 of the same bytes, and a wider field reads as a
narrower one when its other bytes fall in a gap (a `uint32` where `PointField` has `uint8 datatype`,
followed by a 3-byte gap). So on Humble `note` and each sample's `_decode_note` say the definitions
are assumed, while `_decode_status` stays `full`: treat those values as probable, not proven. With
a hash neither applies and no such note appears.

The reader: one short-lived participant per read, EntityName `topicforge_reader`, one reader, no
writer, deleted at the end of the read, through public `take()` only. Best effort and volatile,
which matches reliable and best-effort writers; reliable and transient local only when every
writer is, so a latched sample arrives. A rate read is always volatile: history would count as a
burst. These participants, from this server or another, never reach `list_participants`,
`participant_events`, `list_endpoints`, `restarts_by_name` or `detect_qos_mismatches`, and
`diagnose` never reads user topics itself. The graph is another matter: a `ros2` command sees the
reader like anyone, so while a writer still counts it (below) `diagnose` can miss its info-level
line about a publisher without a subscriber.

Measured with `tests/integration/ros2/decode_check.py` on WSL, Jazzy Fast, Jazzy Cyclone and Humble
Fast: 15 of 15 `String`, `LaserScan` and `Odometry` samples equal to `ros2 topic echo`, field by
field; 10 Hz within 1 Hz for a 10 Hz writer; a silent topic in 5.0 s. Limits: the reader is visible while
it reads and a lazy publisher may wake (not tested); a Fast DDS writer still counts it for about
10.5-11 s after the read, a Cyclone writer for about 1 s, then 0, so `ros2 topic info` and
`list_topics` may count it in that time; SROS2, multi-host and Windows are not tested; Humble
Cyclone runs only in the bench's `decode` job.

### 9.29 Time windows in `sample_messages` (0.10.0)

Additive (1.9). New optional input `window_s` (0.5..30 s, default null: no change). No new output
field: what a window measures goes in the existing `rate` and `note`.

- The helper stays subscribed for `window_s` from the moment it sees a publisher on the graph,
  whatever `count` is. That took up to about 1.5 s on Fast DDS, which would otherwise count as silence. `count`
  caps the samples returned, spread evenly over what arrived (first and last included).
- `rate.message_count` is every message received in the window, not the samples returned.
  `rate.window_s` is the true span, from then to the end of the read: it can be below `window_s` when
  the call budget ran out or the publisher came late, and with no publisher it runs from the
  subscription to the deadline (no publisher announced: a 3 s wait). `note`
  says `N messages received over S s, M returned, spread evenly.`
- The rate is on the time of reception in the helper, which is the wall clock at that moment
  plus the monotonic clock since then, so a step of the wall clock during the window is not read as
  a gap. These are reception times in `rclpy`'s callback, not middleware timestamps.
  `sim_frequency_hz` counts what arrived between the first and last samples returned.
- Memory is bounded. The helper sends a message only when its position divides by a stride, which
  doubles when `2 * max(count, 2)` have been selected, oversized or not, and deserializes only those.
  Every other arrival is one small frame. So the server holds at most about `2 * count` message
  texts, each under the size cap, plus one integer per arrival, and a stream that mixes sizes can
  return fewer than `count`. A reader that cannot keep up loses messages, as any subscriber does: its
  depth is 5, and a burst during one decode can overflow it. `message_count` is what was received, a
  lower bound of what was published, and `note` says so.
- `timeout_s` does not cut a window: the call is lengthened to `window_s` plus the helper's start-up
  and discovery (3 s) plus the topic lookup, inside the 45 s budget.
- On the CLI backend (`TOPICFORGE_ROS_SAMPLER=cli`, or `auto` where the check failed) `window_s` is
  an error naming `TOPICFORGE_ROS_SAMPLER`. Under `auto` a helper that fails during the window is an
  error too: there is no fallback, since the CLI cannot do it. With `min_log_level` or `node` it is
  an error, and so is `count` 0. On a DDS-only setup `sample_messages` raises as before.
- With no announced publisher the short wait (3 s) starts after the lookup, and a helper that did not
  start in time gives an empty result with a note, not an error.
- Mock: 10 Hz, deterministic, `message_count` = 10 x `window_s`.
- Bags already have `start_s` and `end_s`.

### 9.30 `get_image` (tool 18, 0.10.0)

Additive (1.9). The slot reserved in section 9.21. Read-only annotations, open world, ROS lane.

- Input: `topic` and `max_edge` (16..2048, default 512). The whole call waits at most the default
  10 s of `sample_messages`, lookup included; there is no `timeout_s` yet, which keeps `tools/list`
  small and can be added.
- Output: `content` is one `image` block (`image/jpeg` or `image/png`) and one `text` block holding
  the same JSON as `structuredContent`: `topic`, `message_type`, `frame_id`, `stamp_ns`, `received_ns`,
  `encoding`, `width`, `height`, `returned_width`, `returned_height`, `mime_type`, `byte_count`,
  `sha256` (of the returned bytes), `mode_effective`. `frame_id` and `encoding` are publisher strings,
  cut at 256 characters.
- **The one exception to section 1.1.** An image is a content block, not a schema, so the handler
  builds a `CallToolResult` and this tool declares no `outputSchema`. `ImageInfo` is still a frozen
  model on the server. The shape above is held by this section and `tests/test_get_image.py`.
- `sensor_msgs/CompressedImage` passes through byte for byte. JPEG or PNG is told by the signature,
  not by the free-text `format`, which is returned as `encoding`. Anything else is an error, which
  includes `compressedDepth`, whose PNG comes after a header. `max_edge` does not apply. `width` and
  `height` come from the PNG or JPEG header. A header with no readable size, a zero size, more than
  16384 pixels on an edge or more than 2^26 pixels is an error. Only the header is read: a frame cut
  after it still passes.
- `sensor_msgs/Image` needs the `[image]` extra (Pillow); without it the error names the extra.
  `rgb8`, `bgr8`, `rgba8`, `bgra8` and `mono8` keep their pixels; `mono16` and `16UC1` are scaled
  from their own minimum and maximum to eight bits, so the gray levels are relative to that frame.
  Any other encoding is an error. The
  result is a PNG, resized when the longest edge is over `max_edge`, so a frame that fits comes back
  equal pixel for pixel.
- Cap on the returned bytes: 4 x `TOPICFORGE_MAX_SAMPLE_BYTES` (4 MiB by default), else an error. A
  message over 64 MiB is counted by the helper and never read. Image bytes count against the model's
  context; the cost of a real image in a real client has not been measured. The frame goes to the
  model, and its content is data, not instructions (`SECURITY.md`).
- It runs on the sampling helper only, reading raw CDR decoded here with `rosbags`, and has no CLI
  path: on `TOPICFORGE_ROS_SAMPLER=cli`, or `auto` where the check failed, it raises naming
  `TOPICFORGE_ROS_SAMPLER`. DDS-only raises. Mock returns one small deterministic PNG on an image
  topic, whatever `max_edge` is. Recorded images are not served: `peek_bag_samples` reads their fields.
- QoS follows the writers, as in `sample_messages`. Measured in WSL at 5 Hz with 6.2 MB frames, in
  frames received in 6 s: reliable writer and reader 27 to 28 of about 30 on Humble Fast, Jazzy Fast
  and Jazzy Cyclone; best-effort writer and reader 10, 6 and 20. Most best-effort frames of that
  size drop on Fast DDS, yet the first one still came within about 2 s in 9 calls of 9. Across
  a real network it may be worse: this was not measured.

### 9.31 Evaluation v5 follow-ups (0.11.0)

Additive (1.9), no new tool. `tools/list` goes from 102,979 to 103,252 bytes.

- `participant_events`: each event gains `is_topicforge_cli` (default `false`), true when its
  `node_names` hold a `/_ros2cli_<pid>` or `/_topicforge_sampler_<pid>` node: tooling, not a robot
  node. Name-based only, so a user's own `ros2` command is flagged too (`list_participants` matches
  the pids TopicForge spawned); an event whose node names are unknown stays `false`.
  The `ros2` daemon (`/_ros2cli_daemon_<domain>_<hash>`) stays `false`: one long-lived
  participant, not the churn of short CLI calls.
- `graph_diff`: `current` and `baseline` gain `taken_utc`, `taken_ns` as ISO 8601 UTC to the second;
  for a bag it is when the bag was read, not when it was recorded.
- `detect_qos_mismatches`: when `pairs_checked` is 0, `summary` ends with `No reader-writer pair
  with QoS in scope: nothing was compared.`, so an empty scan cannot read as a clean one.
- `analyze_bag.anomalies`: the line for topics silent together ends with `a recording pause or a
  stall of the source (e.g. a simulator)` instead of `possibly a recording pause` (section 9.25).
  A stall of the simulator was shown on the OmniSim bag: sim time advanced 0.096 s over a 2.13 s gap.
- `list_nodes` and `get_node_info`: the `duplicate_count` description says that 1 means unique.
- `get_node_info(params_file=...)`: when `live_only` is not 0, `param_diff_summary` ends with
  `: live_only means set on the node and absent from the file, not a difference`. In the v6
  evaluation an agent reported a `live_only` parameter as a gap.
  The field is free text: a client that compares it exactly sees a new value.
- `diagnose`: a restart loop reads `/<node> restarted at least N times in the last 300 s (N+1
  participants carried its name)`, a floor since the server sees only the lives after it joined,
  instead of `appeared with N+1 different participants`. The count itself was right: the v5
  evaluation compared it with the restarts at the end of the call, not at its start.

### 9.32 Evaluation v6 follow-ups (0.11.1)

No schema change, no new tool; `tools/list` is unchanged. Free-text values only:

- `inspect_tf`: a `urdf_path` that is not a `.urdf` file is refused with
  `urdf_path must be a .urdf file on disk; leave it out to read the latched /robot_description
  topic`. Two v6 agents passed `/robot_description` as a path.
- `get_node_info(param_diff_only=true)`: the note says `parameters` is null on purpose and is not
  a failed read.
- `graph_diff`: when there is a baseline, `note` starts with `Compared <baseline id> (baseline)
  with <current id>, stored by this call.`, so `previous` is never ambiguous.
- `get_node_info` and `diagnose`: a parameter timeout reads `did not answer within N s (this
  call's wait)`, N being the wait actually granted. `diagnose` waits up to 6 s for the node passed
  as `node` and 3 s (plus one retry) for the others, both capped by its remaining budget, and
  carries the text in the finding's evidence; `get_node_info` waits up to `timeout_s`, which the
  call budget can shorten.
- `graph_diff.note` is now set on every call with a baseline, although its schema description
  still says it may be `None` (left as is to keep `tools/list` unchanged).

### 9.33 Evaluation v7 follow-ups (0.11.2)

No schema change, no new tool. One parameter description changes, so `tools/list` grows from
103,252 to 103,285 bytes:

- `inspect_tf.urdf_path`: the description ends with `omit it to read that topic`
  (`/robot_description`). Agents in v6 and v7 passed the topic name as a path and asked for the
  hint in the schema, not only in the refusal.

### 9.34 Evaluation v8 follow-ups (0.11.3)

Additive only: one optional output field, two optional inputs, runtime text. `tools/list` grows
from 103,285 to 103,671 bytes.

- `diagnose.findings[].expected` (bool, default `false`): `true` on a condition that is usual on
  a healthy robot and listed for completeness: topics with a subscriber and no publisher, topics
  with a publisher and no subscriber. Severity is unchanged.
- `inspect_tf.findings_only` (bool, default `false`): `frames` is returned empty and `note` says
  how many frames were left out; counts, roots, findings, hints and the URDF fields stay.
- `inspect_tf.hints` gains a sentence when `map`, `odom`, `earth` or `world` are in
  `frames_not_in_urdf` (normal: odometry or localization publishes them). `urdf_note` is
  unchanged, so `diagnose` gains no finding from it.
- `detect_qos_mismatches.hints` gains a sentence when a pair involves a
  `/_topicforge_sampler_<pid>` node, naming it as TopicForge's sampling helper.
- `get_node_info` with `param_diff_only`: the note also says that the empty interface lists do
  not mean the node has none, and that live-only parameter names are in `param_diff_summary`.
- `health_check.dds_security`: description only (a TopicForge limit, not a robot fault).
- `participant_events.node` (optional): keep only the events whose `node_names` hold that node
  (leading `/` optional); `total` still counts every event and `restarts_by_name` stays whole.
- `inspect_tf.urdf_path` set to `/robot_description` (or without the slash) now reads that topic
  instead of being refused.
- `inspect_tf.hints` gains a sentence naming the non-stale dynamic frames whose `age_s` is at
  least half of `stale_after_s` (0.5 s minimum).
- `detect_qos_mismatches.summary` starts with "Nothing was compared ... not an all-clear" when
  `pairs_checked` is 0 (the sentence used to come last).
- `diagnose`: the `logs` check listens 10 s instead of 5 s when the `dds` check found a restart
  loop; restart texts read "N lives seen, each a new participant" instead of "N participants
  carried its name".

### 9.35 Defect fixes from the 0.11.3 review (0.11.4)

No schema changes shape. Values and texts that were wrong are corrected:

- `diagnose`, restarts: a restart is a participant that took over from another one of the same
  name, which ended first or, killed, had not timed out yet (30 s allowed). Copies that run side
  by side are not restarts: they give one `dds` finding, `warning` for a ROS node (`info` when the
  `nodes` check already reports the duplicate name, and for a plain DDS participant). When a copy
  started a moment ago and none has ended, the text names both causes, because a killed Fast DDS
  process stays listed for about 20 s. `restarts_by_name` and `restarts_by_node` (section 9.2)
  still count distinct GUIDs.
- `diagnose(node=...)`: a named node that cannot be read has its own finding with `subject`, a
  `warning` when it is not on the graph and an `info` otherwise, and it says when `params_file`
  was not compared.
- `diagnose`, `logs`: a child logger (`nav_planner.costmap`) is filed under its node; when the
  50-line cap is reached the counts read "at least".
- `graph_diff`: a topic with `counts_unknown` has no count in the snapshot, so it is no longer a
  change to or from 0; `not_compared` gains a `counts` entry naming such topics.
- `inspect_tf`: a post-dated transform no longer makes another live edge `stale` under the short
  limit. The call is an error when both echo processes fail, instead of an empty tree.
- `health_check.payload_decoding` is `enabled`, with a null note, under `TOPICFORGE_DDS_DECODE=on`.
- `topic_metrics`: on a builtin topic `observed_frequency_hz` is the rate of the peeks, whatever
  the number of entities each returned; `declared_frequency_hz` is found for every accepted form
  of the topic name.
- `peek_bag_samples`: `rate` is `null` under a log filter; payloads no longer list the constants of
  the message type as fields; an empty bag gives no sample and a note.
- `get_node_info` and `diagnose` with a `params_file` holding a value that does not fit its YAML
  type (`2024-13-01`), or merge keys that expand past the cap: a note instead of a bare error.
- `peek_bag_samples` description: it needs no `ros2` CLI (section 9.25), as it already behaved.
- `ParticipantEvent.node_names` keeps the last known nodes of a participant that is shutting down
  and already announces none. `diagnose` counts that life as ending now, so its restart count no
  longer drops until the participant leaves.
- `inspect_tf.hints`: a frame is named as falling behind only when it also stopped arriving, and
  the seconds given are the shorter of the two delays.
- `restarts_note` says that `restarts_by_name` proves nothing for unnamed participants, even when
  it is empty, and names `restarts_by_node` of `list_participants`.
