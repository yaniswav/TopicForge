# Changelog

All notable changes to TopicForge are documented in this file.

The format is based on [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.11.4] - 2026-12-23

Defects found by a review of 0.11.3. No new feature, no schema change (`docs/CONTRACT.md`
section 9.35). `tools/list` is 103,594 bytes.

### Fixed

- `diagnose` reported copies of a node running side by side as a critical restart loop. A restart
  now needs a participant that took over from another; copies are reported as copies.
- `diagnose(node=...)` gave a clear verdict for a node that is not on the graph. It is now a
  warning about that node.
- `diagnose` files the errors of a child logger under its node, and says when the 50-line cap may
  hide the errors of other nodes.
- `graph_diff` reported publisher and subscriber counts it could not read as a change to 0.
- `inspect_tf` could call a live frame stale when another publisher post-dates its transforms, and
  returned an empty tree when both `ros2 topic echo` processes failed.
- `health_check` said payload decoding was disabled with `TOPICFORGE_DDS_DECODE=on`.
- `get_node_info` and `diagnose` failed without a reason on a `params_file` with an invalid date
  or tag; nested merge keys are now bounded.
- `topic_metrics` overstated the rate on builtin topics, and missed the declared Deadline for a
  topic named `scan` or `/scan`.
- `analyze_bag` and `peek_bag_samples`: start time of an empty bag and of one file of a split bag,
  message constants listed as fields, a rate computed on filtered log lines only.
- `graph_diff` failed without a reason on a robot description nested too deeply.
- Documentation: what works without ROS 2 (DDS and bag tools; fixtures need
  `TOPICFORGE_MODE=mock`), `.env.example` is a reference and is not loaded, walkthrough outputs.
- Bench: `compare.py` could pass while some tool calls had returned an error.
- On Linux and macOS, a `ros2` command stayed running when the server was killed during a call.
- `diagnose` lowered the restart count for a moment while the node was shutting down.
- `inspect_tf` no longer names a live frame as falling behind when another publisher post-dates
  its transforms.
- `restarts_note` says that an empty `restarts_by_name` proves nothing for unnamed participants,
  and where ROS 2 restarts are counted.
- The source archive holds the package and its docs only. It shipped tests that cannot run without
  the rest of the repository, and stray READMEs.
- CI: the ROS 2 bench runs on every change under `src/topicforge/`.

## [0.11.3] - 2026-12-22

Follow-ups of the v8 agent evaluation. Additive only (`docs/CONTRACT.md` section 9.34).
`tools/list` is 103,671 bytes.

### Added

- `diagnose` findings carry `expected`: `true` for conditions that are usual on a healthy robot
  (topics with only a publisher or only a subscriber), so they are not read as faults.
- `inspect_tf` takes `findings_only` to leave out the per-frame list and keep the answer short.
- `participant_events` takes `node` to keep the events of one node.
- Evaluation bench: a `frame_no_tf` scenario (`/scan_edge` stamped with a frame no transform
  reaches), so the `diagnose` finding for it keeps a test now that `healthy` is clean.
- The DDS backend installs on Python 3.14: `cyclonedds` 11.1.1 ships the wheels.

### Changed

- `inspect_tf` says in `hints` that `map` and `odom` outside the URDF are normal.
- `detect_qos_mismatches` names `/_topicforge_sampler_<pid>` as TopicForge's own helper.
- `get_node_info` with `param_diff_only` says the empty interface lists are on purpose.
- The `dds_security` description says it is a TopicForge limit, not a robot fault.
- `inspect_tf` accepts `urdf_path="/robot_description"` as the topic, and names frames that fall
  behind without being stale yet.
- `detect_qos_mismatches` says first when nothing was compared.
- `diagnose` listens to `/rosout` for 10 s when it found a restart loop (the 5 s window missed the
  loop's error half of the time), and its restart text counts lives instead of participants.

## [0.11.2] - 2026-11-23

Follow-ups of the v7 agent evaluation. No schema change (`docs/CONTRACT.md` section 9.33).
`tools/list` is 103,285 bytes.

### Changed

- The `urdf_path` description of `inspect_tf` says to leave it out to read `/robot_description`.

### Fixed

- Evaluation bench: `/scan_edge` was stamped with `edge_laser`, a frame no transform reaches,
  while the `healthy` truth says the TF tree is clean. Agents took that `info` finding for the one
  fault (v7, 5 of 5 runs). It now uses `base_laser`. The line that wraps the agent prompts is
  kept in `scripts/agent_eval/README.md`.

## [0.11.1] - 2026-11-17

Wording follow-ups of the v6 agent evaluation. No schema change (`docs/CONTRACT.md` section 9.32).

### Changed

- A `urdf_path` that is not a `.urdf` file is refused with a hint that leaving it out reads
  `/robot_description`.
- `param_diff_only` says that the null `parameters` is on purpose.
- `graph_diff` names the two snapshots it compared in `note`.
- A parameter timeout says the wait was this call's own.

## [0.11.0] - 2026-11-12

Follow-ups of the 0.10.0 agent evaluation (v5) and of the OmniSim run. No new tool; the schema changes are
additive (`docs/CONTRACT.md` section 9.31). `tools/list` is 103,252 bytes (0.10.0: 102,979), under
the 105,000 ceiling. Evaluation v6 is in `docs/EVAL.md`.

### Added

- `participant_events` marks `ros2` CLI and sampling-helper participants (tooling, not the robot)
  with `is_topicforge_cli`. On events the match is by node name, so a user's own `ros2` command
  is marked too (`docs/CONTRACT.md` section 9.31).
- `graph_diff` gives each snapshot a readable `taken_utc`.

### Changed

- `detect_qos_mismatches` says when no pair was compared, so an empty scan cannot read as clean.
- `analyze_bag` no longer calls a group silence "possibly a recording pause": a stall of the
  source, such as a simulator, gives the same gap.
- `duplicate_count` says that 1 means unique.
- `param_diff_summary` says that `live_only` parameters are not differences.
- `diagnose` counts a restart loop in restarts, not in participants.
- Agent evaluation: `calls.jsonl` stamps a call when it starts (`t`) and ends (`t_end`), so the
  restart ground truth matches what `diagnose` saw.

## [0.10.0] - 2026-11-09

The largest release so far. `get_image` is tool 18. `sample_messages` runs on a short-lived
rclpy helper when one can start, with the `ros2` CLI as the fallback, and gains time windows.
The bag tools read real files without the CLI and report anomalies. ROS 2 user topics can be
decoded behind `TOPICFORGE_DDS_DECODE`, off by default. `diagnose` takes the feedback of the
0.9.0 agent evaluation, URDF checks arrive as fields, and `publish.yml` tests the built wheel
before publishing. One behaviour change: outside an explicit `TOPICFORGE_MODE=mock`, a missing
bag path is an error instead of fixture data. The rest is additive, apart from the narrowed
value declared in `docs/CONTRACT.md` section 9.22 (sections 9.22 to 9.30 cover this release). `tools/list` is 102,979 bytes (0.9.0: 99,634), under the 105,000
ceiling.

### Added

- `sample_messages` can run on a sampling backend other than `ros2 topic echo`: a short-lived
  helper process, one per call, under the distro's own Python, so a server on another Python
  (`uvx --python 3.12` on Humble) still works. It prints the same text with the same QoS and array
  flags, so the output is the same code path. `TOPICFORGE_ROS_SAMPLER=auto|cli|rclpy` selects it
  and `TOPICFORGE_ROS_PYTHON` names the interpreter. `auto` falls back to the CLI and says so in
  `note`, `rclpy` fails instead. New `health_check.sampling_backend` and `sampling_backend_note`; `ros_backend` stays
  `ros2_cli`. Everything else stays on the CLI (`docs/CONTRACT.md` section 9.27).
- `TOPICFORGE_DDS_DECODE=on` (default `off`) decodes ROS 2 user topics on the Cyclone backend:
  `peek_dds_samples` returns decoded samples and `topic_metrics` a real publish rate
  (`frequency_basis`), from a bounded read on a short-lived participant TopicForge never reports
  as a robot event. Fail-closed: the writer's type hash when it sends one, plain CDR only, the
  bytes read back; heavy types, custom types and writers of different types get a note
  and no sample. Without a hash (Humble) each sample says its definitions are assumed. New `health_check.dds_decode`. Each read adds a visible subscriber, and a lazy
  publisher may wake (`docs/CONTRACT.md` section 9.28). With the flag off every existing field is
  unchanged.
- `sample_messages` takes an optional `window_s` (0.5..30 s) on that helper: it stays subscribed for
  the whole window, `rate` covers what the reader received (`rate.message_count`, `rate.window_s`,
  a lower bound that the `note` states), and `count` caps the samples returned, spread evenly over
  what arrived. `count` 0 with `window_s` is an error. Memory stays bounded on
  high-rate topics. The CLI backend refuses it (`docs/CONTRACT.md` section 9.29).
- `get_image`, tool 18 in the slot reserved since 0.9.0: one live frame of a `sensor_msgs/Image` or
  `CompressedImage` topic as MCP image content, with a JSON text next to it (topic, stamp, frame_id,
  encoding, sizes, SHA-256). A compressed frame passes through byte for byte, if its header gives a
  plausible size. A raw frame in rgb8, bgr8, rgba8, bgra8, mono8, mono16 or 16UC1 is resized to
  `max_edge` (default 512) through the new optional `[image]` extra (Pillow), which the plugin, the
  bundle and the Gemini extension install. It runs on the sampling helper only and has no CLI path; it declares no output
  schema, the one exception to typed outputs (`docs/CONTRACT.md` section 9.30).
- `analyze_bag` and `peek_bag_samples` read a real bag without the `ros2` CLI, with `rosbags`: in
  `auto` or `live` when the server fell back to the mock adapter, with a DDS-only backend, and
  for `analyze_bag` when `ros2 bag info` fails. `TOPICFORGE_MODE=mock` keeps fixtures. New
  `BagAnalysis.reader` (`ros2_cli`, `rosbags`, `fixture`); `storage_format` and `bag_format` are
  read from the file on every path; a directory without `metadata.yaml` and a bare `.zstd` file
  give a clear error (`docs/CONTRACT.md` section 9.25).
- `analyze_bag` reports anomalies for real, as observations and not causes: `/clock` steps,
  silences of steady sensor and state topics (including a topic that stops early) and of `/tf`
  edges, several topics silent together as one line, and backward header stamps, with thresholds
  relative to each topic's own rhythm. Empty means none found by these checks, not clean. The scan is bounded (8 s); a cut scan is said in `note`, and `anomalies` is empty with
  a `note` when the bag could not be read. The 200 MiB size gate on per-topic times is replaced
  by that time budget.
- `diagnose(params_file=...)`, with `node`: compares the named node's live parameters with a
  parameter `.yaml` and folds the differences into one `responsiveness` warning. Values are left
  out, and secret-named parameters are not compared. An incomplete comparison gives an `info`. A
  scope that reads no parameters refuses the input.
- `diagnose` findings other than QoS carry `suggested_fixes` too: one read-only `ros2` command
  that observes the problem. They never repair anything.
- `diagnose` restart-loop findings say whether the node is still restarting, judged against the
  loop's own pace with a floor of 60 s, and how long ago the last start was.
- `ParticipantEvent.node_names` in `participant_events`: the participant's ROS node names, when
  known.
- `TopicListItem.counts_unknown` in `list_topics`: `true` when `ros2 topic info` failed for that
  topic, so its `0`/`0` counts are unknown rather than an orphan. Omitted when not set.
  `diagnose` reports such topics instead of reading them as unconnected.
- `NodeInfo.parameters_status` in `get_node_info`: why `parameters` is `null`, one of `timeout`,
  `no_parameter_services`, `no_budget`, `failed`; `null` when the parameters were read.

- `get_node_info(param_diff_only=true)`, with `params_file`: returns only the comparison, the
  interface lists and `parameters` left out.
- `GoalStatusArray` summary (`summary_type` `goal_status`) on `sample_messages` of
  `<action>/_action/status`: goals per status. The `diagnose-nav2` prompt and skill use it.
- `diagnose` reports, as an `info` on check `tf`, a stamped sensor topic (up to three) whose
  `header.frame_id` is not in the TF tree. Runs last on leftover budget; silent when the budget or the TF capture does not allow it.

- `inspect_tf(urdf_path=...)`: compares the TF frames with a local `.urdf` file (1 MiB at most,
  read-only, never expanded: a `.xacro` path is refused) instead of `/robot_description`, and
  skips that read. Unreadable files are a `urdf_note`. `urdf_source` stays `robot_description`
  (a closed set does not grow between breaks).
- `inspect_tf` findings `fixed_joint_on_tf` (a URDF fixed joint seen only on `/tf`) and
  `movable_joint_on_tf_static` (a revolute, continuous or prismatic joint seen only on
  `/tf_static`), with a low false-alarm design; `diagnose` turns them into `tf` warnings with a
  read-only `ros2 topic info` fix (`docs/CONTRACT.md` section 9.26).
- `graph_diff` hashes a canonical form of `/robot_description` (no comments, sorted attributes,
  no layout whitespace): a changed robot model is a `topic` change on `/robot_description` (field
  `sha256`); a hash unknown on a side, and why, is in `not_compared`. Its subscriber count is
  counted as builtin noise. `fixed_joint_on_tf` is an `info` in `diagnose`, and neither joint
  finding is raised on a cut capture.

### Fixed

- `diagnose` reports a node as unresponsive only on a parameter-read `timeout`, not when it
  offers no parameter service, the budget ran out or the dump failed.
- `diagnose` counts restarts within the 300 s window only, and never reports a node that is still
  active as having left.
- `diagnose` folds incompatible QoS pairs into one finding per topic, writer and policy set.
- `diagnose`: findings about the node named in `node` survive the 50-finding cap, one unreadable
  node no longer marks the whole `responsiveness` check as not run, and the `/rosout` all-clear
  states the window it listened to.
- `diagnose` reads an unnamed node a second time before reporting it silent, if the budget
  allows: a blind agent saw one such warning on a healthy robot, gone on the next sweep.
- `get_node_info` no longer starts a parameter read with less than 2 s left in the call budget
  (it returns `no_budget`), so a read cut short by the budget is not mistaken for a blocked
  executor; the silent-node finding no longer quotes the requested wait. `diagnose` lists
  `responsiveness` as not run when the budget let it read no node at all, does not count
  undated departures as restarts, and keeps never-matching pairs of the named node under the cap.

### Changed

- `diagnose` offers the `/rosout` command of a restart loop only for a ROS node with a `ros2` CLI.
  A loop still going says its count is taken when the DDS check runs (it may differ on a later call).
- QoS findings and the `topic` field descriptions of the QoS reports show the ROS name next to a
  DDS `rt/` name. The stale TF text and `age_s` say what the age is measured against.
- README: the telemetry transport is a local log only, with no HTTP endpoint and none planned.
- The ground-truth comparator counts a `/rosout` missing from the bag truth as zero, and the
  layer test sees `importlib.import_module("topicforge.services...")` and `__import__`.
- QoS `qos_overrides` fixes use the real node name as the YAML key when it is known (`/ns/node:`,
  checked against rclpy on Jazzy); `<node_name>` remains when it is not.
- `inspect_tf` says in its description that a slow publisher needs a longer `window_s`, and its
  `age_s` and `last_stamp_ns` descriptions say null and 0 are normal for a static transform.
- `publish.yml` runs in stages: `build` (on a tag, also checks that `mcpb/manifest.json` and
  `server.json` carry the tag's version), then `smoke` (Ubuntu and Windows, Python 3.10 and 3.14:
  installs the built wheel, checks its version against the tag, lists the 18 tools over stdio in
  mock mode and calls `health_check`; one cell also installs the sdist), then `publish`, which
  uploads that exact `dist` artifact. The `.mcpb` is packed in its own job, so an npm failure no
  longer blocks PyPI. `publish` and the MCP Registry job (after it) are the only jobs with
  `id-token: write`. Publishing jobs run only on a tag push: a manual `workflow_dispatch`, even
  on a tag, runs `build`, `smoke` and the bundle packing only.
- Internal layering: adapters no longer import the service layer. The bag reader moved from
  `services/bag_service.py` to `adapters/common/bag_read.py` (`BagService` stays in
  `services/bag_service.py` as a thin facade), and `services/bag_stats.py` and
  `services/summaries/` moved to `adapters/common/`.
- Tool descriptions moved to `tools/descriptions.py` and tool registration is split in four
  groups; `tools/list` is byte-identical. `Ros2CliAdapter` is split into `parsers.py`,
  `sampler.py` and `node_reader.py`.
- The serving branch of `main()` is covered by a test.

### Removed

- `fast` from the `health_check.dds_backend` schema enum (0.9.0 kept it but never emitted it).
  The `fast` vendor id on GUID prefixes stays.
- Fast DDS leftovers in `adapters/common`: `fast_extract_guid`, `fast_extract_hostname`,
  `fast_extract_topic_name`, `fast_extract_vendor_id`, `is_removal`, `fast_qos_to_profile` and
  the `qos_endpoints` module (`detect_mismatches_across_endpoints`); also `mock_qos_for` and
  `echo_parser._is_int`. Four production `assert` statements became explicit checks.

## [0.9.0] - 2026-11-02

### Added

- `diagnose`, the seventeenth tool: one bounded sweep of the ROS 2 graph and the DDS bus that
  answers "is anything wrong". It runs `environment`, `nodes`, `topics`, `dds`, `tf`, `logs` and
  `responsiveness` (a parameter read per node, the `node` argument first) from the existing
  services, within `budget_s` (10..40, default 30), and returns findings ranked `critical`,
  `warning`, `info` with evidence and, for QoS, the `suggested_fixes` of `detect_qos_mismatches`.
  A check that errors or runs out of budget is listed in `checks_skipped` and the verdict then
  says the sweep is incomplete: it never reads as an all-clear. It holds the ROS lock for up to
  `budget_s`. `tools/list` is 99,634 bytes (`diagnose` 4,267) against the 105,000 ceiling. The
  bench gains `50_diagnose` and `51_diagnose_node` and a comparator section that requires the
  exact set of seeded findings (`docs/CONTRACT.md` section 9.21).

### Changed

- `tools/list` is 95,391 bytes (-1,924): shorter lane notes, no duplicated "Read-only" phrase,
  and every output field description at most 120 characters, with a test that keeps it so. The
  `tools/list` test ceiling moves from 100,000 to 105,000 bytes to make room for `diagnose`
  (`docs/CONTRACT.md` section 9.20).

### Removed

- The fastdds-based DDS adapter (`adapters/dds_fast/`, 487 lines). It never ran against a bus,
  and its `fastdds` binding is not on PyPI, so no user could install it. Fast DDS participants
  are still observed through the `cyclone` backend by standard RTPS discovery, as the CI bench
  and the OmniSim kit show. `TOPICFORGE_DDS_BACKEND=fast` is now refused at startup with that
  route, and `auto` only probes `cyclonedds`. `health_check.dds_backend` keeps `fast` in its
  schema enum but never emits it. `demo-fast.yml` (a C++ Fast DDS publisher seen by Cyclone)
  stays.

### Fixed

- `detect_qos_mismatches` on a live DDS backend now fills `reader_node` and `writer_node`. 0.8.1
  built the scan's endpoints without the gid -> node map that `list_endpoints` uses, so both
  fields stayed `null` on every pair (seen on Fast DDS in the OmniSim kit). Both tools now build
  their endpoints through one snapshot method. The Docker bench checks the writer node on the
  scan's pairs (`docs/CONTRACT.md` section 9.19).

## [0.8.1] - 2026-10-26

The 0.8.0 evaluation findings, a URDF read from the robot_state_publisher parameter, an optional
HTTP bearer token, a Docker image and a SROS2 bench cell. Additive only (`docs/CONTRACT.md`
section 9.18). `tools/list` is 97,315 bytes (+467).

### Added

- HTTP transport: `TOPICFORGE_HTTP_TOKEN` (at least 32 printable characters, environment only)
  makes every request carry `Authorization: Bearer <token>`, compared in constant time, else
  `401`. `--host` may bind an address other than loopback only with a token; such a bind lifts
  the DNS-rebinding allow-list. Plain HTTP: SECURITY.md says what the token does not cover.
- `inspect_tf` reads the URDF from the `robot_description` parameter of the node named
  `robot_state_publisher` when no node publishes `/robot_description`; `urdf_note` names the node.
- `reader_node` and `writer_node` on `detect_qos_mismatches` reports, `not_matched` and
  `matched` pairs.
- A root `Dockerfile`: a stdio image on `ros:jazzy-ros-core` with the `ros2` CLI and Cyclone DDS,
  non-root. Live graphs need Linux `--network host`; docs/CLIENTS.md has the Docker Desktop
  limits.
- Bench: a `sros2` job (`run_bench.py --sros2`) with one node under SROS2 Enforce. Run on jazzy
  with Cyclone and Fast DDS, 4 of 4 checks in each.
- Eval harness: `restarts_at_first_call` in the `restart_loop` summary, counted at the agent's
  first call rather than at `READY`.

### Changed

- `inspect_tf`: an edge with a steady rate silent for over ten of its periods (at least 1 s) is
  stale even under `stale_after_s`. With the defaults, the evaluation's `tf_stale` read as healthy.
- `restarts_by_name` leaves out the name `/` that every ROS 2 node shares on Fast DDS; the note
  points to `restarts_by_node`.
- `min_log_level` accepts `WARN`, `Error` and `warning`.
- `detect_qos_mismatches` without `topic` leaves `ros_discovery_info` out, and folds orphan
  topics into one hint per side instead of one hint each.
- `param_diff_summary` names the `same` and `live_only` parameters.
- A filtered `/rosout` read that received nothing says so, instead of mixing the no-match advice
  with the latched-topic advice.

## [0.8.0] - 2026-10-21

Graph diff, declared-against-real checks, DDS visibility and a Nav2 prompt. It also carries the
0.7.3 work (schema compaction, clock fields, `/rosout` filters, bag ranges, lifecycle nodes),
which was never published on its own: see "Folded in from 0.7.3" below. Additive only
(`docs/CONTRACT.md` section 9). Validated on the Docker ROS 2 bench (Humble and Jazzy,
rmw_fastrtps and rmw_cyclonedds) and by a blind evaluation of 14 runs (`docs/EVAL.md`).

### Added

- `graph_diff`, the sixteenth tool: "what changed since it last worked". Each call snapshots the
  ROS 2 graph (nodes, topics, types, publisher and subscriber counts, writer QoS when a DDS backend
  is up) or a bag (`bag_path`: topics, types, rates, latching), keeps it in an in-memory ring of 16
  (`snap-N` ids, emptied on restart, nothing written to disk) and compares it with `baseline`:
  `previous`, a snapshot id or a bag path, in one string. The result is a sorted list of node,
  topic, type, qos, rate and count differences with what could not be compared named in
  `not_compared` (nodes and counts only live against live, rates only bag against bag, writer QoS
  only with a DDS backend). Endpoint-count noise on `/rosout` and `/parameter_events` is tallied in
  `builtin_changes_count`, never reported. ROS lane, read-only, open world. `docs/CONTRACT.md`
  section 9.14.
- The mock robot ships a `snap-0` baseline derived from its fixtures minus a node, a topic and a
  QoS: the first mock call reports exactly three changes, the second none, and the mock bag is
  accepted as a baseline.
- Bench: `drive.py` gains `{"spawn": PATH}` (the
  process is stopped when the session ends), `tests/integration/ros2/graph_change.py` adds the
  node `/bench_v2`, the topic `/scan_v2` and a second `/cmd_vel_out` writer, and
  `scripts/ground_truth/calls_graph_diff.json` runs the first, steady, v2 and bag calls. The
  comparator gets a `graph_diff` section: the steady graph must give zero changes, the v2 graph
  exactly three, a bag baseline no removal and no type or QoS change.
- The `diagnose-nav2` prompt (the third, with optional `symptom` and `namespace`) and the plugin
  skill of the same name: a read-only call order for a Nav2 stack (node list and lifecycle flags,
  `lifecycle_manager` parameters, `/bond` heartbeats, the hidden latched `_action/status` topics
  read with `sample_messages`, `inspect_tf` map to base_link, filtered `/rosout`, the controller's
  velocity output) and a list of what TopicForge cannot see (lifecycle state, costmaps, the
  behavior tree). No tool added, 0 bytes in `tools/list`. `docs/CONTRACT.md` section 9.17. Nav2
  itself was not run: the prompt is verified on its primitives, not on a real stack.
- Bench for those primitives: the image adds
  `example_interfaces` and `bond`, `publisher.py` serves a never-called action `/bench_fib` and
  publishes `/bond` (`bond/msg/Status`, id `bench_robot`, 1 Hz), `calls_nav_primitives.json` runs
  `40_action_status` and `41_bond`, and the comparator gets a `nav_primitives` section (one latched
  sample with an empty `status_list`, the action in `get_node_info.action_servers`, the status
  topic absent from `list_topics`, the bond id on every `/bond` sample).
- DDS visibility (lot C), without any verdict on security. `health_check` reports
  `ros_security_enabled`, `ros_security_strategy`, `ros_security_keystore_set` (never the path)
  and, when enabled, `ros_security_note` (a secured node's participant stays visible through SPDP,
  its endpoints and data do not), all `null` without the `ros2` CLI. `ParticipantInfo.endpoint_count`
  counts the endpoints seen per participant, and `list_participants` notes the ones with none for
  more than 10 s, naming both causes (endpoint-less, or hidden by DDS Security). `EndpointInfo.node_name`
  names the ROS 2 node of each endpoint, read from the `ros_discovery_info` gids (bytes 0 to 15 of
  the 24-byte or 16-byte gid are the endpoint GUID), and `TopicSummary.writer_nodes` and
  `reader_nodes` roll it up: the answer to "who writes `/scan`" when every Fast DDS participant is
  called `/`. `tools/list` grows by 1,078 bytes. `docs/CONTRACT.md` section 9.16. Bench:
  a `visibility` section checks the `/scan` writer is `/bench_robot`, its
  participant has at least 12 endpoints and the security fields are `false` and `null`. No SROS2
  cell yet.
- Declared against real (lot B), `docs/CONTRACT.md` section 9.15. `inspect_tf` reads the latched
  `/robot_description` after the capture and compares the URDF links with the TF frames:
  `urdf_source`, `urdf_link_count`, `declared_frames_missing`, `frames_not_in_urdf`, `urdf_note`
  and a `declared_not_published` finding (a link nothing publishes, with a reminder that a
  non-fixed joint needs `/joint_states`). It needs `robot_state_publisher` (a topic; a URDF held
  only as a parameter is not read) and a missing or refused document is a note, never an error.
  `get_node_info` takes `params_file`, a server-side ROS 2 parameter YAML (`.yaml`/`.yml`, 1 MiB,
  `yaml.safe_load`, never sent to the CLI or the node, nothing written) and returns `param_diff`
  (`different`, `declared_only`, `masked`), `param_diff_summary` and `param_diff_note`; secrets
  are never echoed from the file. The comparison runs in the service, so the `MiddlewareAdapter`
  protocol is unchanged, and it works in mock mode. The mock robot publishes `/robot_description`
  with a `gripper_link` nothing publishes (`list_topics` gains one topic). `tools/list` grows by
  1,377 bytes. Bench: the publisher
  latches a URDF with an unpublished `arm_link` and declares three parameters,
  `bench_params.yaml` disagrees on `max_range` and adds `extra_gain`, `calls_declared.json` runs
  `03p_node_info_params`, and the comparator gets a `declared` section.
- Evaluation tooling for the 0.8.0 campaign (lot E; results in `docs/EVAL.md`, "0.8.0
  campaign (v2)"). `scripts/agent_eval/tf.py list --brief` prints one line per tool (name, inputs
  with `*` on required ones, first sentence): 2,309 bytes against 35,514 for the full listing on
  the mock server; `list --tool NAME` prints one tool in full and `--host` reaches a broker on
  another machine. `broker.py` gains `--server-cmd` (any command that starts TopicForge, such as
  `/opt/tfenv/bin/topicforge` in the bench image), `--mode`, `--dds-backend`, repeatable `--env`
  and `--calls-log` (one JSON line per request, so the runner counts an agent's tool calls itself);
  it still listens on 127.0.0.1 unless `--host 0.0.0.0` is given. `publisher.py --fault NAME`
  turns the bench robot into a clean robot with one fault: `healthy`, `blocked_executor`,
  `tf_stale`, `qos_mismatch` (a best_effort `/scan_edge` writer against a reliable
  `/edge_viewer`), `restart_loop` (a node that dies every 6 s and is started again),
  `declared_drift` and `graph_v1_v2`; the faults live in the bench, TopicForge stays read-only, and
  `publisher.py` without the flag is unchanged. `scripts/agent_eval/ros2_scenarios.py` starts one
  scenario (broker, robot, companions) and writes the agent's workspace and prompt, with a
  `--variant prompt` that adds the text of `inspect-ros2-robot` or `diagnose-nav2`; the expected
  diagnoses are in `scripts/agent_eval/TRUTH_ROS2.md`. The image copies `scripts/agent_eval`.

### Changed

- `tools/list` is 96,848 bytes with sixteen tools (118,884 with fifteen in 0.7.2), under the
  100,000-byte test ceiling. `graph_diff` itself costs nothing net: two levers pay for it (`docs/CONTRACT.md`
  section 9.13, wire-compatible): the `**Duration**` lane note is one sentence, and
  `anyOf: [X, null]` is served as `type: [X, "null"]` in output schemas only. A new test validates
  every mock result against the output schema the server serves.
- The ROS lane now serves eight tools (`graph_diff` joins the seven `ros2` CLI tools). The
  `MiddlewareAdapter` protocol is unchanged.
- Bench: `test_a_short_latched_result_hints_count_one` waits 6 s instead of 3 (it got no sample once
  on a loaded Jazzy and Fast DDS runner).

### Folded in from 0.7.3 (never published separately)

#### Added

- `list_nodes` flags lifecycle (managed) nodes: `NodeListItem.lifecycle`, plus
  `NodeListing.lifecycle_count`, `lifecycle_note` (set when the service list failed, never a
  silent false) and `by_namespace` (distinct node names per namespace). `NodeInfo.lifecycle`
  likewise. A node is lifecycle when it serves `<full_name>/get_state` of type
  `lifecycle_msgs/srv/GetState`; the state is never read. Costs one extra
  `ros2 service list -t` (`docs/CONTRACT.md` section 9.10). The mock `camera_driver` is a
  lifecycle node, which adds the topic `/camera_driver/transition_event` to the mock graph.
  The bench gains `/robot1/bench_lifecycle` and the comparator rows for both fields.
- `TopicRate` clock fields on `sample_messages` and `peek_bag_samples` (`docs/CONTRACT.md`
  section 9.11): `clock_basis` (`wall`, `sim`, `none`, `mixed`), `stamp_age_median_s` and
  `stamp_age_p95_s` (arrival minus stamp, wall-stamped topics only) and `stamp_regression_count`.
  Additive, all with defaults. The bench gains `/imu/data`, `/pose_mixed` and `/stamps_regress`.
- `sample_messages` filters `/rosout` (`rcl_interfaces/msg/Log`) with `min_log_level`
  (`debug` .. `fatal`) and `node` (`/ns/name`, `name` or `ns.name`; exact or child logger, never a
  prefix). A Log topic is read with a depth-2000 reader to receive the 10 s transient_local
  buffer; with a filter the call streams until `timeout_s`, filters after decoding and returns the
  NEWEST `count` matches in stamp order, with a `M of N matched` note. A filter on any other topic
  is an error. `docs/CONTRACT.md` section 9.12.
- `peek_bag_samples` gains `start_s` / `end_s` (bag-relative seconds on the record time,
  `[start, end)`) and the same log filter (the FIRST `count` matches in range, bag order), and
  `analyze_bag` returns `start_ns`, the record time of the bag's first message. The mock gains a
  `/rosout` topic and bag topic. The bench logs WARN/ERROR/INFO, records `/rosout`, and the
  comparator gets a `logs` section.

#### Changed

- `MiddlewareAdapter.sample_messages` gains keyword arguments `min_log_level` and `node`, and
  `peek_bag_samples` gains `start_s`, `end_s`, `min_log_level` and `node` (all default `None`),
  like `capture_tf` in 0.7.2. Custom adapters must accept them.
- `tools/list` shrinks from 118,884 to about 95 KB (94,957 bytes, `docs/CONTRACT.md` section 9.9),
  about 5 KB under the new 100,000-byte test ceiling, which is the headroom left before
  `graph_diff`. Additive: `MessageSample.summary` is
  advertised as an open object keyed by `summary_type` (the five strict shapes are still built
  and validated by the server, and documented in `docs/TOOLS.md`), and `default` keywords are
  dropped from output schemas only. Payloads are unchanged.
- The ground-truth comparator checks the `tools/list` size (< 100,000 bytes).
- The mock graph gained `/camera_driver/transition_event` and `/rosout`, so mock `list_topics`
  totals change (two more topics).
- A filtered bag read (`peek_bag_samples` with a log filter or a range) stops after 20 s or when
  the call budget runs out and says so in `note`. A bag that starts at 0 (sim time) reports
  `start_ns` 0, not `null`. The live `/rosout` depth-2000 reader is used only when a log filter
  is set; an unfiltered read behaves as in 0.7.2.

#### Fixed

- `inspect_tf`: the `no_path` finding for unknown frames named every requested frame, even one
  that exists ("No frame named camera_optical_frame or base_laser was seen"). Its text and
  `frames` now list only the missing ones, like `path_note`.

## [0.7.2] - 2026-10-18

TF tree inspection, ROS 2 node names on DDS participants, and a flag for the `ros2` CLI
processes TopicForge itself spawns. Additive only: no field or input was renamed, removed or
retyped (`docs/CONTRACT.md` section 9). Validated on the Docker ROS 2 bench (Humble and Jazzy,
rmw_fastrtps and rmw_cyclonedds).

### Added

- `inspect_tf`, the 15th tool (additive, `docs/CONTRACT.md` section 9.8): rebuilds the TF tree
  from `/tf_static` (latched, read once) and `/tf` (listened to for `window_s`, 1 to 20 s) and
  returns `TfReport`: every frame with its parent, `kind` (static, dynamic, both), `age_s`,
  `stale`, and two rates (`observed_frequency_hz` on wall time, `sim_frequency_hz` on header
  stamps), the `roots`, and `findings` (`stale`, `two_parents`, `disconnected`,
  `static_and_dynamic`, `cycle`, `no_path`). Ages are measured on the stamps against the newest
  `/tf` stamp, so they hold on sim time; `real_time_factor` says when the robot runs on
  `/clock`. `source_frame` and `target_frame` give the chain between two frames in `path`.
  ROS lane, `ros2` CLI only (a DDS-only setup raises the usual error); the mock serves a fixed
  tree with one stale frame. The mock `/tf` sample no longer carries `base_link -> laser`,
  which moved to the new mock topic `/tf_static`.
- `list_participants` fills `node_names` (and `node_names_source` `ros_discovery_info`) on
  the Cyclone backend: a fourth reader on `ros_discovery_info` plus a hand-written XCDR1
  decoder (`adapters/common/ros_discovery.py`) that accepts the 24-byte (Humble) and
  16-byte (Jazzy and later) gid. Checked on the Docker ROS 2 bench (Humble and Jazzy, rmw_fastrtps
  and rmw_cyclonedds). Mock participants get names from the mock node fixtures.
- `ParticipantInfo.is_topicforge_cli`: the `ros2` CLI processes TopicForge itself spawns
  (right after `get_node_info` they stay on the bus 0.3-2 s, so a 7-participant bus
  listed 8) are flagged, never hidden, and the listing `note` explains them. Matched by
  `_ros2cli_<pid>` node name, or (only when the participant's hostname is known and is this
  machine's) Fast DDS GUID pid bits or Cyclone `__Pid`, against a 30 s ring of pids recorded
  by the process runner; a participant announcing another host is never flagged. Limit: on
  Windows `ros2.exe` spawns a child process, so the recorded pid rarely matches and the flag
  mostly falls back to the time-correlation note (`may be its ghosts`).
- `ParticipantListing.restarts_by_node`: `restarts_by_name` keyed by ROS 2 node name.

### Changed

- `MiddlewareAdapter` gains `capture_tf(window_s)` (needed by `inspect_tf`). Third-party
  adapters implementing the protocol must add it; DDS-only ones can raise the DDS-only error
  (`DDS_ONLY_ERROR_MSG`).

### Fixed

- Ground-truth comparator (`scripts/ground_truth`, tooling only: no change to the MCP tools or
  the output contract). Two real OmniSim runs on 0.7.1 showed false FAILs that were the host's
  or the harness's doing, not TopicForge's: wall-clock frequency rows are now WARN at most when
  the kit's real-time factor is under 0.5 or the wall/sim ratios of the kit and TopicForge
  differ by more than 25 percent (simulated-time rows still gate); `/parameter_events` and
  `/rosout` writer/reader counts are no longer compared; `ros2` CLI participants started by
  TopicForge itself (`is_topicforge_cli` or a `_ros2cli_` node name) are ignored and reported.
  `drive.py` now runs the DDS calls before `get_node_info` and settles 3 s before them and at the end.

## [0.7.1] - 2026-10-14

QoS fix suggestions and agent-friction fixes from the blind evaluation (`docs/EVAL.md`). Additive only: no field or
input was renamed, removed or retyped (`docs/CONTRACT.md` section 9).

### Added

- `detect_qos_mismatches` fills `suggested_fixes` (output contract 2, additive; see
  `docs/CONTRACT.md` section 3.1): "diagnose, propose the exact fix, verify". Each QoS
  mismatch report and each `partition` split gets up to one fix per side that can change
  (`MismatchReport.suggested_fixes`, and the new `NotMatchedPair.suggested_fixes`), with its
  tradeoff and a `verify_with` call. A ROS 2 topic with a Reliability or Durability finding
  gets a `qos_override` parameter-file entry; every other case gets a `dds_profile` (Fast DDS
  XML plus the cyclonedds-python equivalent, since Cyclone DDS has no XML QoS profile).
  Covered: Reliability, Durability, Deadline, Liveliness, Ownership, LatencyBudget and
  Partition; other findings get a hint instead. Identical findings on a topic share the
  first report's fixes. Text only: TopicForge never applies a fix, and a test fails any
  suggestion containing a stop, remove or write verb.
- `list_participants` and `participant_events`: `restarts_by_name` (`{name: {lives,
  departures}}` for names seen with several GUIDs or lost) and `restarts_note`, so an agent
  no longer counts GUIDs to find a restart loop.
- `participant_events`: `age_s` on each event, seconds between the event and the response
  (`null` in mock mode).
- `detect_qos_mismatches`: `summary`, a one-line reading of the scan that says when pairs are
  not matched and no data flows, even with an empty `reports`.
- `list_endpoints`: optional input `fields` (`full` default, or `compact`) with the output
  fields `fields` and `qos_summary`; compact replaces each `qos` by a one-line summary and
  drops `type_id`, `announced_ns` and `ros_topic_note`.

### Changed

- `tools/list` is about 37 percent smaller (about 178 KB to 113 KB compact), because some
  clients truncated it: tool and field descriptions are shorter, and the generated schema
  titles and nested-model docstrings are no longer served. Names, types, defaults and
  constraints are unchanged. The long explanations moved to `docs/CONTRACT.md` section 9.
- `domain_id` on `list_participants`, `participant_events`, `topic_metrics` and
  `list_endpoints`: the description now opens with "Ignored", and a non-zero value that
  differs from the domain joined at startup adds an explicit sentence to the response `note`
  (the response `domain_id` already named the observed domain).

### Fixed

- `scripts/ground_truth/compare.py` counts only active DDS participants: the `ros2` CLI
  processes that `get_node_info` starts stay listed with status `left` and inflated the count
  (found on the OmniSim kit run of 2026-10-14 on 0.7.0: 76 checks passed, 0 failed).

## [0.7.0] - 2026-10-12

Breaking release: output contract 2 (see `docs/MIGRATION-0.7.md`), the move to the MCP SDK
2.x, and a tool surface of 14 tools (`list_nodes` and `get_node_info` are new).

### Breaking

Output contract 2 (`health_check.contract_version` is 2; 0.6.x is implicitly 1). The tool
list and the input defaults are unchanged except where noted. `docs/CONTRACT.md` is the
specification and `docs/MIGRATION-0.7.md` expands this list.

One object per tool, never a bare list:

- `list_topics`: `list[TopicInfo]` -> `TopicListing {topics, returned, total, truncated,
  mode_effective, note}`.
- `list_participants`: `list[ParticipantInfo]` -> `ParticipantListing {participants, returned,
  total, truncated, domain_id, mode_effective, note}`.
- `participant_events`: `list[ParticipantEvent]` -> `ParticipantEventListing {events,
  returned, total, truncated, domain_id, mode_effective, note}`. The silent 200-event cap is
  now `truncated` plus a `note`.

Topic models:

- `TopicInfo` splits: `list_topics` returns `TopicListItem` (`name`, `message_type`,
  `publisher_count`, `subscriber_count`, no QoS, no `mode_effective`); `get_topic_info`
  returns `TopicInfo`.
- `TopicInfo.qos_reliability` and `qos_durability` (publishers only) -> `publisher_qos` and
  `subscription_qos` (`{reliability, durability, endpoint_count}`, `mixed` when the endpoints
  of a side disagree), each with a `_note` when it is `null`. A topic with subscribers only
  no longer reports nothing.
- `TopicInfo` gains `publisher_nodes` and `subscriber_nodes` (fully qualified node names read
  from `ros2 topic info --verbose`) and a `note`.
- Removed because no adapter ever filled them: `TopicInfo.reader_count`, `writer_count` and
  `qos_profile`; `BagAnalysis.samples_decoded_count`, `participants_recorded` and
  `recording_duration_ns`.

Renames (unit suffixes, `_reason` -> `_note`):

- `BagAnalysis.duration_seconds` -> `duration_s`.
- `TopicMetrics.window_seconds` -> `window_s`, `window_seconds_actual` -> `window_actual_s`,
  `frequency_hz_observed` -> `observed_frequency_hz`, `frequency_hz_declared` ->
  `declared_frequency_hz`.
- Tool inputs: `topic_metrics.window_seconds` -> `window_s`, `participant_events.lookback_seconds`
  -> `lookback_s`.
- `EndpointListing.departed_endpoints` -> `departed_endpoint_count`,
  `excluded_observer_endpoints` -> `excluded_observer_endpoint_count`, `total_discovered` ->
  `total`.
- `HealthReport.dds_inactive_reason` -> `dds_inactive_note`, `payload_decoding_reason` ->
  `payload_decoding_note`.

`list_endpoints`:

- `EndpointInfo.topic` -> `dds_topic` (raw name, `rt/scan`) plus `ros_topic` (`/scan`, `null`
  with `ros_topic_note` for a DDS topic that is not a ROS 2 topic). `TopicSummary.topic` ->
  `dds_topic` plus `ros_topic`.
- New input `include_internal` (default false): the ROS 2 service and action endpoints
  (`rq/`, `rr/`, `rs/`, `rp/`, `ra/` and `ros_discovery_info`) are hidden unless it is true;
  `hidden_internal_endpoint_count` says how many were left out.
- `EndpointInfo.activity` (always `null`) and `activity_note` (the same sentence on every
  endpoint) are removed; the sentence is stated once in the new root-level `hints`.
- `EndpointInfo.domain_id` and `mode_effective` are removed (the listing carries them once).

Nested items no longer repeat the envelope: `mode_effective` is removed from
`ParticipantInfo`, `ParticipantEvent`, `EndpointInfo` and `MismatchReport`.

`stamp_source` (every `MessageSample`) is required and has five values: `header`, `payload`,
`recorded`, `dds_source`, `none`. It was nullable with four. `peek_dds_samples` now says
`dds_source` (builtin discovery topics, from the announcement timestamp) or `none`.

`sample_messages.timeout_s` accepts 1..40 (see Changed).

Configuration and Python API:

- `TOPICFORGE_DDS_BACKEND` accepts `mock`, `cyclone`, `fast` and `auto` only. `opendds` and
  `dust` (stub adapters that never served) and the long-rejected `rti`, `opensplice`, `coredx`
  and `intercom` now fail at startup with an error that names the valid values.
  `health_check.dds_backend` no longer returns `opendds` or `dust`.
- `RosAdapter` (an alias of `MiddlewareAdapter`) is removed from `topicforge.adapters`.

### Added (contract 2)

- `health_check`: `contract_version` (2), `rmw_implementation` and `rmw_source` (`env`,
  `distro_default` or `none`; `ros2_cli` is reserved), and a `note`. The RMW comes from
  `RMW_IMPLEMENTATION` or the default of `ROS_DISTRO`, never from the running graph.
- A `note` on `get_topic_info`, `detect_qos_mismatches`, `topic_metrics` and `health_check`.
- `analyze_bag` topics gain `kind`: `user`, `rosbag2_internal` (`/events/write_split`) or
  `ros_builtin` (`/parameter_events`, `/rosout`).
- Reserved optional fields: `ParticipantInfo.node_names` and `node_names_source` (empty and
  `none` until a tool fills them), `MismatchReport.suggested_fixes` (empty).
- `tests/test_contract_shape.py` (every tool returns one object and one text block),
  `tests/test_field_names.py` (no `_seconds`, `_sec`, `_ms`, `_hertz`, `_reason` and similar
  suffixes in any input or output field).

### Added

- Ground-truth comparator in CI (`scripts/ground_truth/`): one `compare.py`, two producers of
  ground truth. The OmniSim kit (external, manual, kept as confirmation) and the Docker bench
  publisher, which now writes its own `ground_truth.json` in the same schema subset
  (`tests/integration/ros2/ground_truth.py`: topics, types, endpoint counts and QoS, the
  synthetic 541-beam scan and its sector minima, configured rates, `use_sim_time` per node,
  RMW and distro). `drive.py` is the parameterised MCP stdio driver and `calls.json` the
  default call list (graph calls before any sampling). Every `ros2-live.yml` matrix cell
  (Humble/Jazzy x Fast DDS/Cyclone) runs both after the integration tests, fails on any FAIL
  or SHAPE row, prints the measured rate `interval_cv` values (the `STABLE_CV` evidence for
  `docs/CONTRACT.md` section 4) and uploads `COMPARISON.md`, `comparison.json` and the raw
  results as an artifact. `compare.py` also reads a bag with `rosbags` (`--bag-truth`) to
  check `analyze_bag` and `peek_bag_samples` independently.
- Two tools, additive: `list_nodes` and `get_node_info` (the surface is now fourteen tools).
  - `list_nodes` -> `NodeListing {nodes, returned, total, truncated, duplicates,
    mode_effective, note}`: one `ros2 node list` call, names, namespaces and the full names used
    by more than one node (`duplicate_count`).
  - `get_node_info(node, timeout_s)` -> `NodeInfo`: publishers, subscribers, service servers and
    clients, action servers and clients (each `{name, type}`) from `ros2 node info`, then the
    parameters from `ros2 param dump` (YAML on stdout, never an output option, so nothing is
    written to disk) and `use_sim_time`. `timeout_s` is 1..20, default 8. A node that does not
    answer its parameter read in time gives `parameters` null and a `parameters_note` (its
    executor is probably blocked): a finding, not an error. A value whose name contains
    password, secret, token, api_key or credential is masked; a value over 2048 characters or
    128 list elements (a robot description) is cut and flagged; the dump is capped at 1 MiB.
    A name used by several nodes is flagged in `duplicate_count` and `note`. An unknown node
    raises an error that lists close matches.
  - Both run the `ros2` CLI in the ROS lane; DDS-only setups raise a clear error. The only
    request TopicForge ever sends is a parameter read (list/get) (SECURITY.md).
  - The `inspect-ros2-robot` prompt and plugin skill gain the node step.
- Per-type message summaries and an observed rate with a verdict on `sample_messages` and
  `peek_bag_samples` (additive; no new input, no new tool).
  - `MessageSample.summary`: `laser_scan` (beam count, angle geometry, finite / `inf` /
    `-inf` / `nan` counts, closest obstacle, front / left / right / rear sector minima by
    bearing in the sensor frame), `odometry` (speed, angular z, position, yaw), `imu` (roll,
    pitch, yaw, angular velocity and acceleration norms, orientation validity), `image`
    (size, encoding, step, buffer length) and `point_cloud2` (point count, layout). `null`
    for any other type. Units are meters, radians and seconds with no unit suffix
    (docs/CONTRACT.md section 4).
  - The summary is computed on the whole message even when `payload` is cut: a scan is
    streamed uncut (`--full-length`, up to 4 MiB per message while streaming), summarized,
    then cut to `max_array_length` as before; `Image` and `PointCloud2` never read their
    buffers; a bag scan is decoded whole.
  - `SampleResult.rate`: `message_count`, `window_s`, mean / median / max interval,
    `interval_cv`, `observed_frequency_hz` (wall clock: `received_ns`, or `recorded_ns` for a
    bag), `sim_frequency_hz` (from the messages' own stamps), `trailing_gap_s` and a
    `verdict`: `silent`, `insufficient`, `intermittent`, `stable`, `jittery` or `erratic`.
    Thresholds confirmed at 0.2 and 0.5 on both bases; the `jittery` note gives the longest
    gap as a multiple of the median. Physical quantities carry no unit suffix (CONTRACT 1.4).
  - `peek_bag_samples` now returns non-finite floats as the strings `nan`, `inf`, `-inf`
    (they could not be written as JSON numbers).
  - Mock mode: `/scan` is a 720-beam scan in a walled room, and `/imu/data` is a new mock
    topic.
- MCP prompts `diagnose-dds-bus` (optional `topic`, `symptom`) and `inspect-ros2-robot`
  (optional `topic`, `bag_path`), the plugin skills in client-neutral wording, and server
  `instructions` in the `initialize` result (read-only guarantee, which tool first,
  `contract_version`) for clients that do not show prompts. They are snapshotted in
  `tests/contract/_prompts.json`.
- `tests/test_tool_descriptions.py`: no history words (`v0.x`, `Phase`, `ceiling`, `TODO`,
  `since 0.`) in any tool or field description, and every tool that takes a lane lock states
  its 45 s bound.
- `docs/MIGRATION-0.7.md`: every old field and its new name, with before and after JSON.
- Optional local HTTP transport: `topicforge --transport streamable-http --port N` serves the
  tools on `http://127.0.0.1:N/mcp`. stdio stays the default. The bind address is fixed to
  127.0.0.1 (no flag changes it) and DNS-rebinding protection is on (loopback `Host` and
  `Origin` only). There is no authentication: use an SSH tunnel to reach a robot. See
  `docs/CLIENTS.md`.
- `docs/CONTRACT.md`: the output contract (one object per tool, a single `note`, no silent
  null, suffix vocabulary, enum casing by layer, non-finite floats, reserved optional fields,
  rate verdicts) and the complete list of renames and splits.
- `docs/TOOLS.md`: tool reference generated from the served tools.
- Golden snapshots of every tool (`tests/contract/*.json`), generated by
  `scripts/contract/snapshot_tools.py`, and `tests/test_contract_snapshots.py`, which fails
  with a diff on any change to a description, schema or annotation and when `TOOLS.md` is
  stale.

### Removed

- The `opendds` and `dust` stub adapters (`topicforge.adapters.dds_opendds`,
  `dds_dust`), their tests and the `requires_opendds` / `requires_dust` markers. The Pro tier
  and `topicforge_pro` hook were already gone in 0.5.3: no code, setting or documentation
  mentions `TOPICFORGE_LICENSE_KEY` any more.
- The `RosAdapter` alias (see Breaking).

### Changed

- Tool descriptions state present behaviour only, name the lock they take and their worst-case
  duration (45 s, lock wait included), and the description of `SampleResult.count` no longer
  contradicts itself on the maximum of 50.
- Moved to the MCP Python SDK 2.x: the dependency is now `mcp>=2.3,<3` (it was `mcp>=1.0.0,<2`).
  `FastMCP` became `MCPServer`; the server reports `name` and `version` through the
  constructor, which replaces the private-attribute workaround of 0.6.4. Handlers, tool
  names, parameters and the stdio transport are unchanged. The SDK brings new dependencies
  (`mcp-types`, `httpx2`, `opentelemetry-api`, `anyio`, `pydantic>=2.12`). The served schemas
  differ only where the SDK serializes differently (see the golden snapshot commit).
- Tool calls are serialized per backend (`topicforge.tools.guard`): the 2.x SDK runs
  synchronous handlers in worker threads, and neither the Cyclone binding nor the `ros2` CLI
  adapter can take overlapping calls. There are two locks: a ROS lane (six tools: `list_topics`,
  `get_topic_info`, `list_nodes`, `get_node_info`, `sample_messages`, `analyze_bag`) and a
  DDS lane (six tools: `list_participants`, `detect_qos_mismatches`, `peek_dds_samples`,
  `participant_events`, `topic_metrics`, `list_endpoints`), so a slow `sample_messages` no longer delays a DDS call.
  `health_check` and `peek_bag_samples` take no lock.
- A tool call has a wall budget of 45 s, lock wait included. A call that waited for its lane
  runs with the time that is left (the `ros2` timeouts shrink accordingly), and one that cannot
  start with at least 5 s left fails at once with `busy: another ros call is running, retry`
  (or `dds`) instead of waiting. At most 16 calls queue per lane.
- `sample_messages` `timeout_s` now accepts 1..40 (it was 1..45), so that the timeout plus
  stopping the CLI and decoding stays under the 45 s budget. The default is unchanged (10).
- `health_check` `sim_clock_published` no longer runs `ros2 topic info /clock`: it reports
  what the last `list_topics` (or `get_topic_info` on `/clock`) saw, `null` before the first
  graph read and two minutes after it. This is what lets `health_check` always answer.
- CI builds the wheel and installs it into a fresh venv on Ubuntu and Windows.

### Fixed

- `rosbags` 0.11.6 is excluded: it builds message definitions with `PosixPath` and fails
  on Windows for types with nested arrays, which broke opening some bags there.
- The server can no longer freeze on a hung `ros2` CLI. Every `ros2` call now goes through one
  process runner (`adapters/ros2_live/process_runner.py`) instead of `subprocess.run`: the
  process starts in its own kill unit (Windows Job Object with a `taskkill /T` fallback, POSIX
  process group with SIGINT then SIGKILL), runs under a hard deadline, and its whole tree is
  killed at the deadline, so the stock `ros2` launcher can no longer leave an orphan holding
  the output pipes. Output is capped at 8 MiB per stream. Error messages are unchanged.
- `health_check` always answers, also while a `sample_messages` call is running.
- The server no longer blocks the asyncio event loop during a long tool call (a 45 s
  `sample_messages`, a hung `ros2` CLI): handlers run in worker threads, so the transport
  keeps answering pings and cancellations.
- `AdapterError` messages still reach the client as `isError` text. The 2.x SDK keeps the
  text of any exception other than `ToolError` on the server, so every handler now
  re-raises `AdapterError` as `ToolError` with the same message. Unexpected exceptions
  stay redacted ("Error executing tool X") and leak no traceback.
- `rate.observed_frequency_hz` on `received_ns` no longer counts the start-up drain of `ros2 topic echo` (up to 5 queued messages printed at once, which read `/clock` at 91 Hz for 50 Hz): the leading run of near-zero intervals is set aside and reported in the new additive `startup_burst_count`; the ground-truth comparator gates FAIL and STABLE_CV on 10 messages spanning 0.9 s.

## [0.6.4] - 2026-10-08

### Added

- `plugin/` is now also an Agent Plugins 1.0.0 package (open standard used by Cursor and
  other clients): `plugin/plugin.json` and `plugin/mcp.json` next to the Claude files,
  with the same pinned `uvx` launch and fixed env defaults (no per-user configuration in
  that format). A repo-root `.cursor-plugin/marketplace.json` points Cursor at `plugin/`.
  The version-consistency test covers the new files.

### Fixed

- `peek_bag_samples` no longer fails with "requires the `rosbags` library" for a plain
  `pip install topicforge`, `uvx topicforge` or the Claude / Agent plugin: `rosbags` was
  only in the `[bags]` extra, which none of those select.
- `sample_messages` on `/clock` (`rosgraph_msgs/Clock`), `/tf` and `/tf_static`
  (`tf2_msgs/TFMessage`) and `/rosout` (`rcl_interfaces/Log`) returned `timestamp_ns` 0 and
  `stamp_source` `none` although the time is in the body. It now reads `clock`,
  `transforms[0].header.stamp` (only when the list is not empty) and `stamp`. Messages
  with a top-level `header.stamp` are unchanged. `peek_bag_samples` applies the same rule,
  so these topics no longer fall back to the bag record time. The mock `/tf` samples follow it.

- The MCP `initialize` handshake reported the `mcp` library version (for example 1.30.0) as
  `serverInfo.version`; it now reports TopicForge's own version.

### Changed

- `rosbags` (pure Python, wheels for linux-aarch64 and CPython 3.14 for all of its
  dependencies) is now a core dependency, `>=0.11.3` as before. `topicforge[bags]` stays
  as an empty alias so existing install commands keep working.
- `stamp_source` accepts one additive value, `payload`: the time comes from the message
  body (`Clock`, `TFMessage`, `Log`) rather than a `header`. Existing values are unchanged.
- The error raised when `rosbags` cannot be imported now gives the reinstall command.

## [0.6.3] - 2026-10-07

### Added

- Platform-aware DDS message: when the Cyclone backend is requested but the binding is
  missing, `dds_inactive_reason` (and the server log) now says why in plain words, for
  example "`cyclonedds` has no prebuilt wheel for linux-aarch64 / Python 3.14", and what
  to do (build it against the Cyclone C library, or use mock). A server that falls back
  to the mock fixtures because of this reports the reason in `health_check` too. Field
  names are unchanged.
- CI: a `ubuntu-24.04-arm` job that installs the package without a Cyclone wheel and
  checks that the server starts and `health_check` explains, and Python 3.14 in the test
  matrix (the suite runs there with the binding absent).

- MCP `ToolAnnotations` on all twelve tools (`title`, `readOnlyHint=true`,
  `destructiveHint=false`, `idempotentHint=true`, per-tool `openWorldHint`),
  built by one shared helper in `tools/annotations.py`, and
  `tests/test_tool_annotations.py`, which fails if any tool lacks them.

### Changed

- `cyclonedds` is now a core dependency, restricted by an environment marker to the
  platforms where it ships prebuilt wheels (Python 3.10-3.13 on Linux x86_64, Windows
  AMD64 and macOS), so `uvx topicforge` and `pip install topicforge` bring the DDS
  binding with no extra. Other platforms (Linux aarch64, Python 3.14, Windows ARM64)
  install cleanly without it. `topicforge[dds]` and `topicforge[dds-cyclone]` stay as
  aliases. The default `TOPICFORGE_DDS_BACKEND` is still `mock`.
- The Claude plugin launches `uvx --python 3.12 --from topicforge==0.6.3 topicforge`
  without an extra; its dependencies are declared in the new `plugin/pyproject.toml`
  (a lock, `plugin/uv.lock`, is generated once the release is on PyPI). The version
  consistency test covers both files.
- Documented launch commands, the Cursor and VS Code install links and the MCP Bundle
  now use `topicforge==X` instead of `topicforge[dds]==X`.
- `SECURITY.md`: new section "Read-only guarantee: architecture, declaration,
  proof" (including the limits of passivity on a DDS domain and the ros2 CLI),
  Popen streaming with process-tree kill documented, any MCP client named, and
  a remote-access paragraph.

## [0.6.2] - 2026-10-06

### Added

- [docs/CLIENTS.md](docs/CLIENTS.md): ready-to-paste local stdio configs for Claude
  Code, Claude Desktop, Cursor, VS Code / Copilot, Windsurf / Devin, Cline, Roo Code,
  Continue, Zed, JetBrains, Codex CLI, Gemini CLI, Goose, LM Studio, Amazon Q / Kiro
  and Warp, with one-click install links for Cursor and VS Code, and a note on why
  ChatGPT web and a hosted endpoint are out of scope. Linked from the README.
- `gemini-extension.json` and `GEMINI.md`: install in Gemini CLI with
  `gemini extensions install https://github.com/yaniswav/TopicForge`.
- `mcpb/`: an MCP Bundle (`uv` server type, no vendored dependencies) for one-click
  Claude Desktop install. The release workflow packs it and attaches it to the GitHub
  release.
- `publish.yml` publishes `server.json` to the official MCP Registry after the PyPI
  publish succeeds (pinned, checksum-verified `mcp-publisher`, GitHub OIDC), so the
  registry no longer lags behind PyPI.
- `tests/test_version_consistency.py`: fails when the package, `server.json`, plugin,
  Gemini extension, MCP Bundle and the pins in `docs/CLIENTS.md` disagree.

## [0.6.1] - 2026-10-06

### Added

- A Claude plugin bundle in `plugin/`: the TopicForge MCP server (started with
  `uvx`, version pinned) and two skills, `diagnose-dds-bus` and
  `inspect-ros2-robot`. Install with `claude plugin marketplace add
  yaniswav/TopicForge`.
- [docs/VALIDATION.md](docs/VALIDATION.md): the OmniSim team's external validation
  against a simulated robot's ground truth, published as approved by them.
- `MessageSample.recorded_ns`: the bag record time of a `peek_bag_samples` sample.
- `MessageSample.stamp_source` value `recorded`: `timestamp_ns` is the bag record
  time because the message has no top-level header.
- `HealthReport.sim_clock_published` (live ROS 2 only, else null): whether `/clock`
  has a publisher, a hint that nodes may run on simulated time.

### Changed

- `peek_bag_samples` `timestamp_ns` is now `header.stamp` when the message has a
  top-level header (`stamp_source` `header`), else the bag record time (`stamp_source`
  `recorded`). It used to be the bag record time for every message, with
  `stamp_source` null. The tool description says it returns the first `count`
  messages, not the last.
- CI: `actions/checkout` v7, `actions/setup-python` v7, `actions/cache` v6. Jobs
  that run tests or the demos use `ubuntu-24.04` instead of `ubuntu-latest`.

### Fixed

- `peek_bag_samples` payloads no longer carry `__msgtype__` in every nested object
  nor a top-level `_msgtype`; the message type stays at the sample level.

## [0.6.0] - 2026-10-05

`sample_messages` (live) rewritten after the OmniSim team's report (count
ignored, empty results on latched topics, wrong timestamps and shifted columns
on simulated time).

### Breaking

- `sample_messages` payloads are nested named fields (`payload.header.stamp.sec`,
  `payload.ranges`) instead of positional `col_0`, `col_1`, ... columns. The
  verbatim row under `_raw_text` is gone: it is present only when a message could
  not be parsed.
- `_truncated_after_columns` and `_truncated_columns` are replaced by
  `_truncated_fields`, a list of dotted field paths (`["ranges", "intensities"]`)
  for arrays, strings or bytes cut at `max_array_length`. A cut array no longer
  carries the CLI's `'...'` element.
- `nan`, `inf` and `-inf` floats are returned as the strings `"nan"`, `"inf"`,
  `"-inf"`.
- `MiddlewareAdapter.sample_messages` returns a `SampleResult` instead of a list
  of `MessageSample` and takes `timeout_s`. `parse_csv_echo` and `parse_echo_yaml`
  are removed.
- `pyyaml>=6` is a runtime dependency.
- A failing `ros2 topic echo` (non-zero exit with no message, or a CLI that cannot
  be started) raises an MCP error instead of returning an empty list. `count` 0 now
  validates the topic in live mode too, as it already did in the mock.

### Added

- `sample_messages` parameter `timeout_s` (1..45, default 10): a wall deadline for
  the whole call, topic lookup included. The call returns within about `timeout_s`
  plus 2 s (stopping the CLI, decoding what arrived).
- `MessageSample.stamp_source` (`header` or `none`) and `received_ns` (wall clock
  when TopicForge read the message).
- A short result carries a `note` (`N of M messages within T s`) that tells "no
  publisher is announced" from "a publisher exists but nothing arrived in time",
  hints `count` 1 for a latched topic, and gives the exit code and stderr when the
  CLI exited early.
- A message over the per-message size cap (`TOPICFORGE_MAX_SAMPLE_BYTES`, 1 MiB) is
  dropped while it streams and counted in the `note`, so a large `Image` no longer
  costs tens of seconds of YAML decoding. Decoding uses libyaml when available and
  stops at the call deadline.
- `count` above 50 is capped with a note, and the tool schema declares the
  maximum.

### Fixed

- `sample_messages` honours `count`: it streams `ros2 topic echo` and stops at
  `count` messages or the deadline, then stops the process tree (SIGINT then
  SIGKILL on POSIX, `taskkill /F /T` on Windows) (OmniSim D3). The echo is
  started with explicit `--qos-reliability` and `--qos-durability` taken from the
  publishers, so a latched (`transient_local`) topic is no longer returned empty
  because the CLI picked its QoS against a cold daemon.
- Stopping the CLI kills the whole process tree even when the launcher already
  exited (POSIX: always signals the process group; Windows: a Job Object), so no
  orphan `ros2` process keeps running. The CLI is started with UTF-8 output.
- The mock `sample_messages` matches the live shape: headerless messages have
  `timestamp_ns` 0 and `stamp_source` `none`.
- `timestamp_ns` is the top-level `header.stamp` whatever its value, so a
  simulated clock (seconds since the simulation start) no longer falls back to 0
  and shifts every following column by two (OmniSim D4).

## [0.5.6] - 2026-10-02

Fixes from a live run of 0.5.3 and 0.5.5 against OmniSim's simulated
Clearpath Husky (ROS 2 Humble, Fast DDS, Cyclone backend for the DDS tools),
reported with ground truth by the OmniSim team.

### Added

- `sample_messages` takes `max_array_length` (1..65536, default 128, null for no
  cut) and `arrays_summary_only`. A cut is listed under `_truncated_after_columns`
  in the sample and in `note`.
- Size caps on returned samples: 1 MiB per message and 4 MiB per call
  (`TOPICFORGE_MAX_SAMPLE_BYTES` sets the per-message cap). Over-cap messages are
  dropped and `note` says so. `peek_bag_samples` is capped the same way, and its
  arrays are cut at 4096 elements.
- `BagTopicStats` gains `first_timestamp_ns`, `last_timestamp_ns`,
  `frequency_basis` (`topic_span` or `bag_duration`) and `latched`.
- `TopicInfo.qos_durability`; `qos_reliability` and `qos_durability` are filled
  by `get_topic_info` from the publishers' QoS (`mixed` when they disagree).
- `HealthReport.dds_inactive_reason` says why `dds_backend` is `none`.
- A real Humble rosbag2 bag from the OmniSim team as a test fixture
  (`tests/fixtures/bags/omnisim_humble/`).

### Changed

- `list_topics` (live) uses one `ros2 topic list -v` call for publisher and
  subscriber counts instead of one `ros2 topic info` per topic, falling back to
  the per-topic calls if the output is not recognized. It leaves QoS null.
- `rosbags>=0.11.3` is required (0.10 reads a bare `.db3` as ROS 1 and returns
  message definitions and QoS as plain strings).
- A latched topic gets no rate only when its messages span under 1 second (a
  start-up burst such as `/tf_static`); a latched topic published over a longer
  span keeps its rate. `latched` is unchanged.
- `analyze_bag` reads per-topic times of an `.mcap` bag only up to 200 MiB and
  5 s; past either it keeps `bag_duration` rates and says so in the new
  `BagAnalysis.note`.
- The `policies_checked` entry for History reads "History (risky only, where
  announced)".
- `max_array_length` also cuts strings and bytes to that many characters plus
  `...`; those cells are listed under `_truncated_columns`.
- `QosProfile.history` is now optional, and a new `history_note` explains why it
  is missing. DDS discovery does not carry History (the builtin endpoint data has
  no such member), so TopicForge reports it only for its own endpoints and for
  Cyclone DDS peers that set something other than the default. For Fast DDS, RTI
  and unknown-vendor endpoints it is `null`; for a Cyclone peer, KEEP_LAST depth 1
  is also `null` because the binding fills missing QoS with that default. Clients
  that assumed `history` is always a string must handle `null`.
- A discovered endpoint that announced no History keeps its reliability,
  durability and the other policies; before, the whole `qos` became `null`.
- `detect_qos_mismatches` judges the KEEP_ALL-vs-KEEP_LAST History risk only
  where both sides announced History; elsewhere one hint states that discovery
  does not carry it, instead of a warning on every pair.

### Fixed

- `sample_messages` with `arrays_summary_only` shifted every CSV column after an
  array: `<sequence type: float, length: 541>` contains a comma and was split in
  two. It is one cell now.
- `sample_messages` returned no samples and no explanation when the echo timed
  out (for example a large message with `max_array_length` null); `note` now says
  so.
- `list_topics` reported 0 publishers and 0 subscribers for a topic missing from
  `ros2 topic list -v`; it now asks `ros2 topic info` for that topic.
- `peek_bag_samples` converted a whole numpy array to a list before cutting it
  at 4096 elements; it now converts only the part it keeps.
- Fast DDS endpoints no longer report a History taken from the binding's
  defaults: `detect_qos_mismatches` treats it as not announced, like the other
  vendors. This path has never run against a real Fast DDS bus.
- The `tests/fixtures/bags` bag is left out of the sdist.
- `peek_bag_samples` failed on every Humble `.db3` bag with "Bag contains no
  type definitions". The reader now gets the type definitions of the distro the
  bag records, or Humble, and `note` says which. `LaserScan.ranges` and other
  numeric arrays now come back as lists, not a numpy repr string.
- `analyze_bag` rates were count / whole-bag duration, 0.1 to 0.7 percent off on
  periodic topics and meaningless on latched ones (`/tf_static` showed 0.06 Hz,
  `/rosout` 0.37 Hz). They are now `(n - 1) / (last - first)` per topic, read
  from the bag when it is readable locally, and latched topics are flagged.
- `get_topic_info` returned `qos_reliability: null` on every topic although the
  CLI prints Reliability and Durability per endpoint.
- `peek_dds_samples('/scan')` reported the topic as not discovered while
  `rt/scan` and `scan` worked; it now resolves the name like the other DDS tools
  and says which topic matched.
- The "DDS module is not active" error said to install the Cyclone binding even
  when it was installed. It now states the actual cause: backend not selected,
  binding missing, or adapter failed to start. README wording aligned.
- CSV `...` truncation cells from `ros2 topic echo` no longer count as data
  columns.
- `ros2` output is decoded as UTF-8 on Windows instead of cp1252.
- `detect_qos_mismatches` no longer calls service, action, `rosout`,
  `parameter_events` or `ros_discovery_info` topics typos of each other (for
  example `get_parametersRequest` vs `set_parametersRequest`), and no longer
  reports them as orphans. Only plain `rt/` topics and bare DDS names are compared.
- The "differs by N edits" hint is now only given between a writer-only name and
  a reader-only name; a topic with both sides is never suggested as a typo.

## [0.5.5] - 2026-10-02

Tool outputs were reworked after testing them with LLM agents on the author's
16 test scenarios (live DDS buses with planted faults).

### Breaking

- `detect_qos_mismatches` returns a `MismatchScan` envelope instead of a bare
  list. Migrate by reading `["reports"]` where you used the list.

### Added

- `list_endpoints`, the twelfth tool: every announced DDS writer and reader with
  owning participant, structured QoS and a per-topic roll-up that flags orphans
  (`no_reader`, `no_writer`). Cyclone and mock only.
- Continuous discovery tracking on Cyclone, so a node restarted three times
  shows as 3 `lost` and 4 `discovered` events dated by DDS, not by poll time.
- `announced_ns`, `lost_ns`, `time_source` and related timestamp fields on
  `participant_events` and `list_participants`.
- `health_check` reports `now_ns`, tracker status and an observed-domain note.
- `QosProfile` gains Liveliness, Ownership, Partition, LatencyBudget,
  DestinationOrder and DataRepresentation.
- `peek_dds_samples` on builtin discovery topics returns structured endpoint
  and participant fields instead of a raw repr string.
- Topic filters accept `rt/x` and `x` interchangeably; a filter that matches
  nothing returns the known topics.
- `detect_qos_mismatches` also reports `matched` and `not_matched` pairs, hints
  (near-miss topic names, path suffixes, type id differences), and the policies
  it did and did not check.

### Changed

- `detect_qos_mismatches` checks Partition first (with `*` and `?` wildcards),
  then type names, then the RxO rules; Liveliness, LatencyBudget, Ownership,
  DestinationOrder and DataRepresentation join Reliability, Durability and
  Deadline.
- `topic_metrics` and `peek_dds_samples` on a user topic say they have no data
  instead of returning zeros or a placeholder.
- Tool descriptions no longer carry internal history.

### Fixed

- Infinite durations are `None` instead of 9223372036854775807.
- Races between the tracker and tool calls could mark a live participant lost
  or keep endpoints of a departed one.
- Concurrent cyclonedds calls could corrupt the heap on Windows; every binding
  call now takes one lock.
- A failing tracker no longer adds 3 s to every tool call.
- An unreadable QoS duration is treated as unknown, not infinite.
- Typo hints stay bounded on a bus with a thousand topics.

### Known limits

- A hung writer (alive, no data) cannot be observed without a data probe.
- A crash and a clean leave look the same; `lost_ns` is an upper bound.
- A participant that cycles faster than the history depth between two tracker
  passes can be missed.
- The Fast DDS backend has never run on a bus; `list_endpoints` is not
  supported there.
- DDS Security is not supported, and user-topic payload decoding is disabled.

## [0.5.4] - 2026-10-02

First run of the DDS code against a live bus (Windows 11, a Python / Cyclone DDS
participant and a Rust / Dust DDS participant). It exposed four defects that
left the DDS module non-functional on Cyclone; all are fixed and tested.

### Fixed

- `list_participants` reports the participant name and hostname on Cyclone
  (both were always null).
- Participant GUIDs were never read, so every participant collapsed onto one
  `unknown` entry.
- Vendors were never identified. The vendor id is now read from the GUID prefix;
  Dust DDS and RTI by default still report `unknown`.
- The OMG vendor-id table mapped Fast DDS and Cyclone to the wrong ids (now
  `01.0F` and `01.10`). The Fast DDS side is verified statically only.
- `ParticipantInfo.vendor` also accepts `rti_micro`, `opensplice`, `opendds`,
  `coredx`, `intercom` and `dust`.
- `detect_qos_mismatches` never reported anything on Cyclone because policy
  class names were not normalized.
- A stopped participant never disappeared; departed participants and endpoints
  are now dropped.
- The Cyclone adapter leaked a reader per tool call and waited 2 s each; it now
  keeps one reader per builtin topic.
- `peek_dds_samples` on `DCPSPublication` / `DCPSSubscription` listed endpoints
  of participants that had left, and now includes the endpoint `type_name`.
- Example role nodes published below their rate on Windows.

### Added

- `examples/dds/`: fourteen runnable examples (concepts and use cases), all
  passing on a live bus.
- `scripts/integration/`: a demo driver, twelve interop programs (Cyclone, Dust,
  Fast DDS, RTI, OpenSplice), one-command setup scripts and CI workflows. Only
  Cyclone Python and Dust Rust / Python / C have been run, on Windows.

### Removed

- The docker / scenario integration rig, replaced by the demo driver.

## [0.5.3] - 2026-10-01

Fixes from an independent senior review of the whole repository (five
parallel reviewers, then an adversarial pass that tried to refute each
finding; 14 of 14 medium-or-higher findings held). Nothing here was
validated against a live DDS bus: none is available, which is itself one of
the findings.

### Security

- **Dependency confusion in published extras.** `[dds]`, `[dds-fast]`,
  `[all]` and `[dds-all-oss]` depended on `fastdds`, and `[dds-dust]` on
  `dust-dds-python`. Neither name exists on PyPI. The install failed, and
  because the names are unclaimed anyone could have registered them: users
  following the documented `pip install topicforge[dds]` would then have run
  that code. Those extras are removed; `[dds]` now means Cyclone only. The
  metadata of 0.3.0 to 0.5.2 is immutable on PyPI, so those releases have
  been yanked: `pip install topicforge` no longer selects them, although an
  exact pin such as `topicforge==0.5.2` still installs one.
- **Removed the automatic `topicforge_pro` plugin hook.** At startup the
  server imported any installed package named `topicforge_pro` and handed it
  the full MCP server instance, so a third-party package with that
  (unclaimed) name could have registered write tools and bypassed the
  read-only-by-architecture guarantee. The hook never registered a single
  tool. `TOPICFORGE_LICENSE_KEY` is no longer read by the core.

### Fixed

- **`health_check` reported the configured mode, not the real one.** With
  `TOPICFORGE_MODE=live` and no `ros2` CLI, the server fell back to mock
  fixtures while `health_check` (and telemetry) still said `live`. The
  health service now reads the adapter that was actually built.
- **An explicit DDS backend was silently ignored without ROS 2.** In the
  default `auto` mode, `TOPICFORGE_DDS_BACKEND=cyclone` on a host without
  the `ros2` CLI produced mock fixtures, which is exactly the DDS-only user
  the module targets. An explicit backend (`cyclone`, `fast` or `auto`) is
  now honoured with or without ROS 2; only `TOPICFORGE_MODE=mock` forces
  mock. A missing binding falls back with an explicit warning.
- **`auto` could pick a stub and lose the real backend.** `pyopendds` exists
  on PyPI; when importable, `auto` chose the OpenDDS stub, which always
  reports unavailable, and the server ended on mock even with Cyclone
  installed. The auto chain now only tries `fast` then `cyclone`.
- **A broken DDS environment crashed startup.** A failing
  `DomainParticipant` (for example an invalid `CYCLONEDDS_URI`) or a native
  library that fails to load raised past `build_adapter`, which documents
  that it never raises. Both now degrade with a logged cause.
- **Latent infinite loop in Cyclone reads.** cyclonedds `read_iter` resets
  its timeout on every received sample, so `list(reader.read_iter(...))`
  never returned on a topic publishing faster than the timeout. It was only
  unreachable because of the decoding bug below; fixing that bug alone would
  have frozen the server on any active topic. Every `read_iter` is now
  bounded with `islice`.
- **`topic_metrics` counted samples that were never received.** On Fast DDS
  each `peek_dds_samples` on a user topic fabricated a placeholder sample and
  recorded it, so the reported frequency was the user's call rate. Fallback
  paths no longer record anything.

### Changed

- **User-topic payload decoding is disabled.** It never worked: on Cyclone
  the call to `get_types_for_typeid` used the wrong arity and its tuple
  result was not unpacked, both errors swallowed at DEBUG level; on Fast the
  decoder returned `None` unconditionally. Rather than ship a repair that has
  never run, `peek_dds_samples` now states plainly that it reports topic
  presence without decoding the payload. The three builtin DCPS topics are
  unaffected. Re-enabling it needs a real bus to validate against.
- **`topic_metrics` scope stated honestly.** It only has data for the
  builtin discovery topics, its observed frequency reflects how often
  `peek_dds_samples` is called rather than the publish rate, and
  `frequency_hz_declared` is not populated. The tool description says so.
- **Python 3.10 is supported** (was 3.11+). ROS 2 Humble on Ubuntu 22.04
  ships Python 3.10, so the documented Humble setup paths could not install
  the package. No 3.11-only syntax or dependency was in use.
- **Tool descriptions served to the LLM** no longer describe Cyclone as a
  stub, no longer list RTI as a selectable backend, and the DDS tools'
  `topic` parameter now documents that builtin topics such as
  `DCPSParticipant` carry no leading `/` (the previous schema said every
  name must start with `/`, contradicting the validator).
- **Integration tests are deselected by default** (`-m "not integration"` in
  `addopts`). The scenarios runner is still a dispatch shell that spawns no
  publisher and validates nothing; its test is now a strict `xfail` instead
  of failing every run on any machine with `cyclonedds` installed.
- **CI** tests Python 3.10 too, enforces the 85 percent coverage floor that
  was configured but never applied, and resolves every extra against PyPI on
  each change so an orphan package name cannot ship again. The weekly
  upstream watch also resolves the documented extras.

### Removed

- Extras `[dds-fast]`, `[dds-opendds]`, `[dds-dust]`, `[dds-all-oss]`. Fast
  DDS remains usable with `TOPICFORGE_DDS_BACKEND=fast` once its Python
  binding is built from eProsima's sources.
- `TOPICFORGE_DDS_BACKEND` values `rti`, `opensplice`, `coredx`, `intercom`.
  They now fail with an explicit configuration error. RTI, CoreDX and other
  vendors are still observed on the bus through standard RTPS discovery, and
  `rti` remains a valid observed-participant vendor tag.

### Correction to the 0.5.1 notes

- 0.5.1 stated that sequence gaps are now "counted per writer". The buffer
  supports it, but no adapter ever passes a writer GUID, so in practice all
  samples of a topic still share one counter. The statement was wrong.

## [0.5.2] - 2026-08-22

Documentation and metadata only. No code, no schema, and no dependency
changes. `pip install topicforge` behaves identically to 0.5.1.

### Added

- **`server.json`: MCP Registry metadata.** Declares the server as
  `io.github.yaniswav/topicforge` (the `io.github.<user>/` prefix is
  required by the registry's GitHub-namespace authentication) and points
  at the PyPI package, with the four user-facing environment variables
  described so MCP clients can render configuration hints. Validated
  against the registry's published JSON schema.
- **PyPI ownership marker in `README.md`.** The registry verifies
  ownership of a PyPI package by looking for an `mcp-name: <server name>`
  string in the package description, which is generated from the README
  at build time. The marker is an HTML comment, so it does not render.

### Why this release exists

The marker only reaches PyPI when a distribution is built and published.
0.5.1 shipped before the marker was added, so its published description
does not carry it and registry validation would reject the submission.
Cutting this version is the mechanical prerequisite for listing
TopicForge in the official MCP Registry. There is no functional change
to install.

## [0.5.1] - 2026-08-22

### Fixed (hotfix; MCP SDK 2.0 incompatibility)

- **Hard-pinned `mcp < 2`: TopicForge was uninstallable from 2026-07-28
  to 2026-08-22.** The MCP Python SDK released `2.0.0` on 2026-07-28
  alongside the `2026-07-28` protocol revision. That release removes the
  `mcp.server.fastmcp` module entirely (`mcp/server/` now ships `auth`,
  `lowlevel`, and `mcpserver`), so `server/app.py`'s
  `from mcp.server.fastmcp import FastMCP` raises `ImportError` against
  it. The dependency was declared as an unbounded `mcp>=1.0.0`, so every
  fresh `pip install topicforge` resolved to `2.0.0` and produced a
  server that could not start. Local development and CI both masked the
  break: the dev environment had `mcp 1.27.1` already installed, and
  the last CI run predates the SDK release. Pinning `<2` restores
  installability on the 1.x line; migrating to the 2.x API
  (`FastMCP` -> `MCPServer`, transport options moved from the
  constructor to `.run()`, stateless protocol) is tracked separately and
  is deliberately **not** bundled into this hotfix.

### Note on scope

- This release also publishes the external-audit work (Lots 0-5,
  2026-07-08) that had accumulated under `[Unreleased]`. The Cyclone
  `take_iter` -> `read_iter` change documented below is still **validated
  by static analysis only** (`ruff` + `py_compile`); it has not been
  exercised against a real multi-vendor DDS bus. It ships here because
  leaving the package uninstallable was the larger harm: a broken
  install affects every user, while this change can only affect users
  running the Cyclone backend against a live bus. Real-bus validation
  remains open.

### Changed

- **DDS pure logic extracted for testability (Lot 0, external audit
  2026-07-08).** The QoS-profile normalizers (`_cyclone_qos_to_profile` /
  `_fast_qos_to_profile`) and the discovery-sample field extractors
  (`_extract_guid` / `_extract_vendor_id` / `_extract_hostname` /
  `_extract_topic_name` / `_is_removal`) were moved out of
  `adapters/dds_cyclone/adapter.py` and `adapters/dds_fast/adapter.py`
  (which import their vendor binding at module top level and were therefore
  never exercised by the test suite) into the binding-free
  `adapters/common/qos_normalize.py` and `adapters/common/dds_introspection.py`.
  The adapters import them back under their original private names, so every
  call site is unchanged (verified by `ruff check` static analysis, since the
  adapters are not importable without their SDKs). `fast_qos_to_profile`
  takes the binding's int->str enum maps as parameters so it stays
  import-free. This is the highest-value item from the audit: the QoS
  normalization feeds `detect_qos_mismatches` (the flagship DDS diagnostic)
  and was previously untestable and untested.

### Added

- `tests/test_dds_qos_normalization.py` and `tests/test_dds_introspection.py`
  drive the extracted logic with synthetic duck-typed objects (no
  `cyclonedds` / `fastdds` needed), including regression guards for the
  "renamed policy key silently yields no QoS profile -> no mismatch ever
  reported" failure mode. The extracted modules are now ~91-92% covered.
- `pytest-cov` and `rosbags` added to the `[dev]` extra, plus `[tool.coverage]`
  config with a `fail_under = 85` floor (the two binding-only adapter shells
  are `omit`ted as structurally unreachable without their SDKs). Adding
  `rosbags` un-skips the real `.db3` bag-analysis I/O test.

### Fixed

- `tests/test_bag_service.py` bag-generation helper updated for the current
  `rosbags` API (`Writer(..., version=Writer.VERSION_LATEST)`; typestore keyed
  by `std_msgs/msg/String`, not `std_msgs__msg__String`). The test was
  previously auto-skipped and had gone silently stale. Un-skipping it in CI
  surfaced the drift.
- **`topic_metrics` frequency was wrong (Lot 2, audit C5).** It divided the
  sample count by `(now - oldest_sample)` (folding in idle time since the
  last peek) and counted N intervals instead of N-1. Now measured as
  `(N-1) / (newest - oldest)` over the samples' own arrival span; samples
  surfaced by a single opportunistic peek share one timestamp (span 0) and
  correctly yield `frequency_hz_observed = null` instead of a fabricated rate.
- **`topic_metrics` sequence-gap count exploded on multi-writer topics,
  publisher restarts, and counter wrap (Lot 2, audit C6).** Gaps are now
  counted per writer (new best-effort `MetricsSample.writer_guid`), so
  independent writers' counter offsets are not read as phantom gaps, and a
  single jump wider than 10 000 is treated as a reset/wrap discontinuity
  rather than that many losses.
- **QoS Deadline false negative (Lot 2, audit C3/P1-3).**
  `detect_qos_mismatches` now flags a reader that requests a finite Deadline
  against a writer that offers none: an absent deadline is the infinite
  (loosest) period and cannot satisfy a finite request. The previous rule
  required both sides non-null and silently missed this incompatibility.
- **`LifecycleBuffer` participant map was unbounded (Lot 3, audit P1-4 / M1 /
  P1).** Only the event ring was capped; the participant dict grew one entry
  per GUID ever seen (a churny bus mints a fresh RTPS GUID on each node
  restart), and `list_participants` returned every tombstone forever. Now
  capped at `MAX_PARTICIPANTS = 4096`, evicting `"left"` tombstones first then
  the oldest-inserted entry. The docstring's "Bounded" claim is now true.
- **`MetricsBuffer` topic map was unbounded (Lot 3, audit P2-5).** Per-topic
  rings were capped but the number of topic keys was not; now capped at
  `MAX_TOPICS = 4096`, oldest-inserted topic evicted on overflow.
- **OpenDDS stub `is_available()` always returns False (Lot 4, audit S1).** A
  stub that advertised availability (when a `pyopendds` module happened to be
  importable) could be auto-selected by the factory, after which every tool
  call raised. Now consistent with the Dust stub.
- **`iter_field_names` mis-decoded a string `__slots__` (Lot 4, audit C2).**
  `__slots__ = "value"` was exploded into `['v','a','l','u','e']`; a bare
  string slot is now treated as a single field name.
- **`decode_field_value` recursion is depth-capped at 32 (Lot 4, audit M6).**
  A pathologically deep decoded object graph collapses to `repr()` instead of
  risking `RecursionError`.
- **`_encode_raw_bytes` slices before hex-encoding (Lot 4, audit M5).** A large
  raw payload no longer allocates its full 2x-size hex string only to truncate
  it to the 4096-char preview.

### Added (Lot 4; test hardening)

- End-to-end test that a failing tool call surfaces as an MCP error
  (`ToolError`) rather than being masked as a success: pins the thin-handler
  contract (CLAUDE.md section 8, audit test-gap #4).
- Test pinning that every canonical vendor tag is a valid
  `ParticipantInfo`/`ParticipantEvent.vendor` Literal (guards against
  vendor-map <-> schema drift, audit P2-3). Scenario allowlist `_KNOWN_TOOLS`
  now includes the 11th tool `peek_bag_samples`.

### Removed (Lot 4)

- Dead `annotate_full` / `annotate_partial` imports and the `_ = (...)`
  unused-suppressor from `services/bag_service.py`.

### Documentation (Lot 1; reconcile the strategic source of truth)

- **`docs/product-plan.md` realigned on the shipped 11-tool surface (audit
  M6/P1-6).** Sections 1 and 4 said "five typed tools today" / DDS "roadmapped"
  while six DDS/observability tools had shipped across v0.2.0-v0.4.0. Section 11's
  risk register carried a self-imposed governance gate ("any 9th tool needs
  an explicit re-scope discussion documented in this register before code
  lands") that was crossed during v0.4.0 without the discussion being
  recorded. Added a retroactive re-scope decision closing that gap: the three
  ceiling-breaking tools are accepted, the new ceiling is 11 tools, a 12th
  needs a documented re-scope.
- **User-topic `raw` decode honesty (audit C1).** README and the
  `peek_dds_samples` tool description no longer imply the `raw` fallback
  preserves the payload in `_raw_bytes_hex`: on the current user-topic raw
  path that field is empty (a `raw` status means "present but not decoded").
  Capturing the on-wire CDR bytes is stated as roadmapped rather than done.

### Changed (Lot 5; DDS adapter deduplication)

- **QoS-mismatch endpoint pairing deduplicated (audit D1/M7/P2).** The ~40
  identical lines in each adapter's `detect_qos_mismatches` (group endpoints by
  topic, pair reader x writer, build `MismatchReport`) moved to the binding-free
  `common/qos_endpoints.detect_mismatches_across_endpoints`, unit-tested without
  a binding. Each writer's QoS profile is now parsed once per topic instead of
  once per reader (fixes the O(readers x writers) re-parse). Both adapters
  delegate to it.
- **Shared `validate_domain_id` (`common/dds_helpers`).** The identical 0..232
  bound check in all four DDS adapter constructors (Cyclone, Fast, OpenDDS,
  Dust) is now defined once.
- **Cyclone discovery/sample reads switched from `take_iter` to `read_iter`
  (audit A1/P1-5).** Destructive `take` drained the builtin discovery cache,
  risking spurious lost / re-discovered participant flapping across polls;
  `read` is non-destructive: the correct choice for read-only observability.
  **Warning: Requires real-bus validation on `scripts/integration/` before release**:
  the read-vs-take semantics cannot be exercised without `cyclonedds` installed
  (the adapter is not importable in the unit environment; these edits are
  validated only by `ruff` static analysis + `py_compile`).

Baseline: 399 -> 485 passed, 24 -> 23 skipped, ruff clean, coverage 89.12%.

## [0.5.0] - 2026-05-21

### Sprint v0.5.0: Polish + validation (pre-marketing-publication)

> Branch `feat/v0.5.0-polish-and-validation`. Three sub-milestones
> (5.1 real validation, 5.2 audit closure + error polish, 5.3 docs +
> examples + repo polish). No new MCP tool, no schema change. Last
> sprint before marketing publication ; the next version bump is
> the maintainer's manual `release` commit + tag.

#### Changed (sub-milestone 5.1; Real validation)

- **CI matrix expanded** (`.github/workflows/ci.yml`) from
  `ubuntu-latest x {3.11, 3.12}` to `{ubuntu-latest, windows-latest} x
  {3.11, 3.12, 3.13}` (6 cells, `fail-fast: false`). Windows-latest
  coverage closes the largest unverified surface: TopicForge's primary
  dev environment is Windows per `CLAUDE.md` section 7 and was previously only
  hand-validated. Python 3.13 added now that wheels are stable across
  the dependency footprint.
- **`pyproject.toml` classifiers** widened with `Programming Language ::
  Python :: 3.13`.

#### Changed (sub-milestone 5.2; AdapterError polish)

- **`DDS_ONLY_ERROR_MSG`** (`adapters/common/dds_helpers.py`) rewritten
  with the v0.4.0 `CompositeAdapter` remediation path explicit, and
  with every affected ROS2 tool name listed inline. Substring
  `"DDS observability only"`, `"TOPICFORGE_DDS_BACKEND"`,
  `"TOPICFORGE_MODE"` preserved: existing `pytest.raises(match=...)`
  contracts honored. New token assertions added :
  `"CompositeAdapter"`, the 4 affected tool names.
- **CycloneDDS adapter errors** (`adapters/dds_cyclone/adapter.py`)
  enriched with the underlying exception type, the active domain id,
  the topic name (where relevant), and common-cause diagnostic hints
  (`CYCLONEDDS_URI` misconfiguration, multicast firewall, domain
  mismatch). Three sites : participant discovery, endpoint discovery,
  sample peek.
- **Fast DDS participant-init error** (`adapters/dds_fast/adapter.py`)
  enriched with an ABI-mismatch diagnostic: Fast DDS 2.6.x Python
  binding wheels frequently desynchronize with system-installed Fast
  DDS native libraries, and the v0.4.0 wording masked the cause behind
  a bare `"returned None"`. New message points at the pyproject pin
  (`fastdds>=2.6.1,<3`) and the `FastDDS_DEFAULT_PROFILES_FILE` env
  var as the two likely culprits.
- **`BagService` IO errors** (`services/bag_service.py`) wrap the
  rosbags-side exception class name into the AdapterError message so
  the LLM caller can pivot on `PermissionError` / `IsADirectoryError`
  / etc. without inspecting `__cause__`.
- **`_ROSBAGS_REQUIRED_MSG`** rewording: clarifies that `analyze_bag`
  has a v0.3.0 text-parse fallback while `peek_bag_samples` does not.

#### Closed (sub-milestone 5.2; audit triage)

- **`docs/projet-file/audit-followup-triage-v0.2.0.md` refreshed**
  against the current tree (was last touched pre-v0.3.0). Strict
  B-class : 3 items now CLOSED (B6 in v0.2.0, B9 in v0.3.0, B10 in
  v0.5.0). 6 items remain DEFER (B1-B5 hosted-context security
  hardening ; B7, B8 wire-contract decisions for v0.6+).
- **`TODO(roadmap, audit-2026-05-14)` at `services/inspector.py:76`
  retired as WONT-FIX-by-design**: the `list_topics` Inspector gate
  is intentionally empty (no MCP-level args to validate). The comment
  block is now a permanent design note rather than a roadmap pointer.

#### Added (sub-milestone 5.2; regression tests)

- **5 new tests** in `tests/test_dds_helpers.py` and
  `tests/test_bag_service.py` (regex-token assertions, not exact
  wording): pin the polished message contract without locking the
  exact prose. Baseline grows from 394 to 399 passed ; 24 skipped
  unchanged ; ruff clean.

#### Changed (sub-milestone 5.3; Documentation cascade)

- **`README.md`**: CI badge added ; tagline refreshed from "v0.3.0"
  to "v0.4.0" framing emphasising observability + bag analysis ; the
  3-row DDS tool mini-table grew into a 6-row table listing every
  DDS / observability tool with its sub-milestone of origin ;
  `peek_dds_samples` scope rewritten around `_decode_status` (full /
  partial / raw) ; telemetry contract field description switched from
  "five MVP tools" to "eleven MCP tools" ; `TOPICFORGE_DDS_BACKEND`
  Literal values listed in the config reference ; Roadmap section
  pruned of items that shipped in v0.4.0 (Composite adapter, XTypes
  Cyclone push).
- **`docs/DDS_QUICKSTART.md`**: header bumped to v0.4.0+ ; section 4
  "Single-adapter limitation (v0.3.0)" replaced by "Composite adapter
  (v0.4.0 Phase 1+)" with the new routing table ; section 5 documents the
  v0.4.0 Phase 1.5 best-effort XTypes story (no more
  `AdapterError` on user topics) ; section 6 "What's next" pruned of shipped
  items ; section 7 Troubleshooting updated.
- **`docs/TESTING.md`**: "five MCP tools" -> "eleven MCP tools" in the
  three documented occurrences ("Pick your path" table row, the lead
  paragraph, Path 1 header). New v0.4.0 tool-surface callout above
  the path picker.

#### Added (sub-milestone 5.3; new docs and examples)

- **`docs/MIGRATION_v0.3_to_v0.4.md`** (new, sibling to the existing
  `MIGRATION_v0.2_to_v0.3.md`). 8 sections : new tools, env vars and
  extras, soft-breaking schema widening (`ParticipantInfo` +4 fields,
  `BagAnalysis` +4 fields, `HealthReport.ros_backend`, `dds_backend`
  widening, `AdapterName` widening, new `TopicMetrics` /
  `ParticipantEvent` schemas), `CompositeAdapter`, `peek_dds_samples`
  user-topic story, protocol expansions, plus a quick checklist.
- **`docs/TROUBLESHOOTING.md`** (new). One section per polished
  AdapterError message, plus the cross-cutting "ROS2 CLI not found on
  PATH" / `auto` fallback to mock case. Each section quotes the
  message and lists the diagnostics in order.
- **`examples/`** (new). 4 mock-mode-runnable walkthroughs covering
  the headline value props :
  - `01-discover-ros2-stack.md`: `health_check` + `list_topics` +
    `get_topic_info` + `sample_messages`
  - `02-debug-qos-mismatch.md`: `list_participants` +
    `detect_qos_mismatches` + `peek_dds_samples` (canonical
    Reliability mismatch story)
  - `03-analyze-recording.md`: `analyze_bag` + `peek_bag_samples`
    post-mortem inspection
  - `04-monitor-topic-frequency.md`: `topic_metrics` +
    `participant_events` with the opportunistic-fill caveat
  Each example pairs an MCP-client prompt with the expected tool
  calls and a short LLM-facing synthesis.

#### Added (sub-milestone 5.3; repo polish)

- **`CONTRIBUTING.md`** (new). What contributions land easily vs hard,
  development setup, the `make check` contract, mock-first
  development convention, layer separation, pure-parser convention,
  commit conventions.
- **`SECURITY.md`** (new). Local-trust threat model, the
  read-only-by-architecture stance, vulnerability disclosure email,
  response SLAs, supported version policy.
- **`.github/ISSUE_TEMPLATE/bug_report.yml`** (new): structured form
  with version, mode, OS, Python, repro, env vars, troubleshooting
  check.
- **`.github/ISSUE_TEMPLATE/feature_request.yml`** (new):
  problem-first framing, tier disambiguation (OSS / Pro), explicit
  read-only-by-architecture acknowledgment.
- **`.github/ISSUE_TEMPLATE/config.yml`** (new): disables blank
  issues, links to `SECURITY.md`, `docs/TROUBLESHOOTING.md`,
  `docs/DDS_QUICKSTART.md`.
- **`.github/PULL_REQUEST_TEMPLATE.md`** (new): summary, test plan,
  backward-compatibility checklist (covers the 11-tool cap, schema
  additive-only invariant, telemetry 6-field contract, env var docs,
  public API removal flag).

#### Notes

- **Backward compat preserved.** Zero schema changes, zero new tools,
  zero env-var renames. The `DDS_ONLY_ERROR_MSG` substring tokens
  pinned by existing tests (`"DDS observability only"`,
  `"TOPICFORGE_DDS_BACKEND"`, `"TOPICFORGE_MODE"`) are preserved
  intact ; v0.4.0 producers and clients keep working byte-for-byte.
- **CHANGELOG entry deferred to release time.** This branch leaves
  `pyproject.toml` at `0.4.0`, `__version__` at `"0.4.0"`, and the
  `## [Unreleased]` heading populated with the polish notes above.
  The version bump and `v0.5.0` tag are the maintainer's manual
  steps after final review.

## [0.4.0] - 2026-05-15

### Sprint v0.4.0: Phase 3 (bag analysis multi-format)

> Branch `feat/v0.4.0-phase3-bag-analysis-mcap-db3-rosbag`. Three
> sub-milestones (3.1 CDR refactor, 3.2 bag_service + enriched
> analyze_bag, 3.3 peek_bag_samples). v0.3.0 stays the live PyPI
> version ; no version bump in this branch: manual maintainer step
> after final review.

#### Refactored (sub-milestone 3.1; CDR decoder commun)

- **6 vendor-agnostic helpers extracted** from `dds_cyclone/adapter.py`
  into `adapters/common/cdr_decoder.py`: `decode_dynamic_sample`,
  `iter_field_names`, `decode_field_value`, `dynamic_type_name`,
  `extract_seq_from_payload`, `extract_publish_ns_from_payload`. The
  Cyclone module keeps `_underscore` aliases pointing at the new
  common functions, so every pre-Phase-3 call site keeps working
  without rewrites.
- **22 new pure-logic tests** (`tests/test_cdr_decoder.py`) pin the
  extracted contract in isolation. The 22 Phase 1.5 XTypes Cyclone
  tests (gated by `requires_cyclonedds`) remain green through the
  full pipeline on hosts with the SDK installed. The refactor is
  transparent.

#### Added (sub-milestone 3.2; BagService + enriched analyze_bag)

- **`BagService`** (`services/bag_service.py`): facade wrapping the
  `rosbags` library (Apache 2.0, pure-Python). Two methods:
  `analyze(path)` (stats + format detection) and `peek_samples(path,
  topic, count)` (decoded samples via the shared cdr_decoder).
  Lazy import of rosbags ; methods raise a clear AdapterError when
  the library is absent (caller can fall back to v0.3.0 text-parse
  behavior on the analyze path ; sample peek requires the library).
- **`BagAnalysis` schema enriched** (`models/schemas.py`) with four
  **additive optional fields**:
  - `bag_format: Literal["mcap","db3","bag","unknown"] | None`:
    container format detected from the file extension
  - `samples_decoded_count: int`: total decoded sample count
    (analyze keeps this at 0 ; peek_bag_samples does the decoding)
  - `recording_duration_ns: int | None`: recording duration in ns
    from the bag's index when readable
  - `participants_recorded: list[ParticipantInfo]`: DDS participants
    embedded in the bag container (MCAP can ; .db3 / .bag generally
    don't; empty list is the common case)
- **`MOCK_BAG_ANALYSIS` updated** with deterministic enriched values.
  New `MOCK_BAG_SAMPLES` dict + `mock_bag_samples_for(topic, count)`
  helper for the upcoming peek_bag_samples tool.
- **`[bags]` pyproject extra** (`rosbags>=0.9`): NOT bundled in
  `[all]` for granular install. New `requires_rosbags` pytest
  marker.

#### Added (sub-milestone 3.3; peek_bag_samples MCP tool)

- **`peek_bag_samples(path, topic, count) -> SampleResult`**: the
  11th MCP tool, third explicit ceiling break. Returns up to
  `count` decoded samples for `topic` from a recorded bag file.
  Distinct from `peek_dds_samples` (live bus) and `sample_messages`
  (ROS2 graph live peek): this tool is **post-mortem inspection**.
  Same `SampleResult` shape across all three tools so LLM
  consumers read one envelope. Each sample's `_decode_status`
  annotation carries over from the shared cdr_decoder.
- **`MiddlewareAdapter` protocol** gains
  `peek_bag_samples(path, topic, count) -> SampleResult`. All
  existing adapters implement it: Mock via fixtures, Ros2CliAdapter
  via `BagService`, Cyclone / Fast / OpenDDS / Dust raise their
  existing roadmap errors (DDS-only adapters don't do bag analysis).
- **CompositeAdapter** delegates `peek_bag_samples` to the ROS half
  (bag analysis is ROS-native; MCAP is the canonical ROS2
  recording format).
- **10 new tests** in `tests/test_peek_bag_samples.py` (tool-level
  via Inspector + MockAdapter). Plus extensions to
  `test_composite_adapter`, `test_factory`, `test_opendds_adapter`,
  `test_dust_adapter`, `test_tools_integration` (MVP_TOOLS grows
  from 10 -> 11).
- **`docs/projet-file/mcp-02-spec.md` section 2**: ceiling note updated
  to 11 tools.

#### Notes (Phase 3)

- **Bag analysis is offline-only.** `analyze_bag` and
  `peek_bag_samples` read files ; they do not introspect the live
  bus. For live introspection use the existing tool set
  (`list_topics`, `peek_dds_samples`, etc.).
- **rosbags requirement.** `BagService.peek_samples` strictly requires
  `pip install topicforge[bags]`: no silent fallback for sample
  peek. `analyze_bag` retains the v0.3.0 `ros2 bag info` text-parse
  fallback on Ros2CliAdapter when rosbags is absent ; the enriched
  fields populate at their safe defaults in that path.
- **Backward compat.** Every v0.3.0 / Phase 1 / 1.5 / 2 test passes
  unchanged. BagAnalysis additive fields preserve the wire contract
  for v0.3.0 consumers ignoring them.
- **The version bump and tag are deliberate manual maintainer
  steps** after Phase 3 review. This branch leaves `pyproject.toml`
  at `0.3.0`, `__version__` at `"0.3.0"`, and the
  `## [Unreleased]` heading intact.

### Sprint v0.4.0: Phase 2 (temporal metrics + real-bus rig)

> Branch `feat/v0.4.0-phase2-metrics-and-realbus-testing`. Two
> sub-milestones (2.1 metrics, 2.2 real-bus rig). v0.3.0 stays the
> live PyPI version ; no version bump.

#### Added (sub-milestone 2.1; topic_metrics)

- **`topic_metrics(topic, window_seconds, domain_id)` MCP tool**
  (the 10th; second explicit ceiling break after `participant_events`
  in Phase 1). Returns a `TopicMetrics` payload with
  `samples_observed`, `frequency_hz_observed` (and `_declared` from
  QoS Deadline when known), `sequence_gaps_count`, `latency_ns_p50` /
  `_p95` / `_p99`, and boolean availability flags for each
  conditional metric. Window range: 1..3600 seconds, default 60.
- **`MetricsBuffer`** (`adapters/common/metrics_buffer.py`): pure-
  Python logic, RLock-protected per-topic deque with
  `MAX_SAMPLES_PER_TOPIC=1000` drop-oldest cap. Pure-Python percentile
  computation (no NumPy dependency added). Sequence gap counting
  tolerates out-of-order arrivals and dedupes duplicates.
- **`TopicMetrics`** Pydantic schema (`models/schemas.py`): frozen,
  `extra="forbid"`, every field documented with the
  None/zero-on-unavailable semantics that surfaces partial data
  cleanly to LLM callers.
- **Cyclone + Fast adapter integration**: `_peek_builtin` and
  `_peek_user_topic` paths now call `self._metrics.record(...)` for
  each sample they surface. Sequence number and publish timestamp
  extracted best-effort from the decoded payload via two new helpers
  in `dds_cyclone/adapter.py`. **Opportunistic fill caveat**: neither
  `cyclonedds` nor `fastdds` 2.6.x Python bindings expose
  at-sample-receive callbacks, so the metrics buffer accumulates
  ONLY as `peek_dds_samples` is exercised. Tool description surfaces
  this to the LLM.
- **Mock fixture** (`/dds/heartbeat_10hz`, 100 samples spaced 100 ms
  apart with synthetic 50 ms latency and sequence 0..99) plus a
  singleton topic and a cross-domain topic for filter testing.
- **~30 new tests**: `tests/test_metrics_buffer.py` (~22 pure-logic
  tests covering the helpers, ring overflow, multi-topic isolation,
  domain filtering, thread-safety smoke) + `tests/test_topic_metrics.py`
  (~12 tool-level tests via Inspector + MockAdapter).

#### Changed (sub-milestone 2.1)

- **`MiddlewareAdapter` protocol** gains `topic_metrics(topic,
  window_seconds, domain_id)`. All existing adapters implement it:
  Cyclone + Fast via the new buffer, Mock via fixtures, Ros2CliAdapter
  / OpenDDS stub / Dust stub raise their existing roadmap errors.
- **`AdapterName` Literal** unchanged (no new vendor) ; `MVP_TOOLS`
  test set grows from 9 to 10.

#### Added (sub-milestone 2.2; real-bus rig)

- **`tests/integration/`**: six scenario JSON files exercising
  the multi-vendor OMG-DDS-RTPS claim against real publishers:
  `multi_vendor_basic`, `lifecycle_tracking`, `qos_mismatch_detection`,
  `xtypes_decode`, `topic_metrics_frequency`,
  `topic_metrics_sequence_gaps`. Each scenario declares
  `required_vendors` so the runner can skip cleanly when a binding
  is missing.
- **`tests/integration/test_scenarios_schema.py`**: pure-Python
  validation of every scenario's structure. Runs in default
  `make check` (8 tests). No SDK, no Docker required.
- **`tests/integration/test_real_bus.py`**: parametrized integration
  tests, marked `@pytest.mark.integration` ; **gated out of the
  default pytest invocation**. Runs only with `pytest -m integration`
  or the labeled CI workflow.
- **`scripts/integration/scenarios_runner.py`**: Python entry point
  that probes locally installed DDS bindings, dispatches scenarios,
  and reports pass/fail per assertion. Pragmatic partial-run: missing
  vendors are skipped with a clear `[skipped]` log rather than failing
  the whole batch (D6).
- **`scripts/integration/publishers/`**: per-vendor minimal publishers
  (`cyclone_publisher.py`, `fast_publisher.py`, `opendds_publisher.py`).
  Symmetric CLI surface: `--topic`, `--rate-hz`, `--duration-s`,
  `--domain`, `--gap-at-seq`. OpenDDS publisher is a documented
  scaffold (no PyPI binding yet).
- **`scripts/integration/run-local.{sh,ps1}`**: standalone entry
  points for Linux/macOS and Windows. No Docker required.
- **`scripts/integration/docker-compose.yml` + per-vendor Dockerfiles**:
  full multi-vendor rig for CI runs and maintainer validation.
  Cyclone + Fast images build against the OSS PyPI bindings ; OpenDDS
  image documents the BYO path. `topicforge` observer image installs
  from repo source plus `[dds]` extra.
- **`.github/workflows/integration.yml`**: manual label trigger
  (`integration-tests`). Runs schema validation, builds the compose
  stack, sleeps 30 s for discovery, runs `pytest -m integration`,
  tears down. Default `ci.yml` is untouched.
- **New pytest marker** `integration`: added to `pyproject.toml`
  alongside the existing `requires_*` markers.

#### Notes (sub-milestone 2.2)

- **Validation reality.** The OSS-CI default pipeline lint-validates
  scenario JSON structure, YAML/PowerShell/bash syntax, and the
  runner's dispatch logic. It does NOT pull / build / run Docker
  images. The maintainer validates the live publisher path locally
  before merging Phase 2.2 ; the integration CI workflow is the
  shared validation surface once an SDK-rich runner host is
  available.
- **OpenDDS publisher is a scaffold.** `pyopendds` is not on PyPI as
  of 2026-05-14: the publisher script exits with an actionable
  error message, and the scenarios runner skips OpenDDS scenarios
  cleanly. Scenarios requiring OpenDDS (`multi_vendor_basic`) still
  run partial coverage of the other vendors.
- **Real-bus assertion evaluation is structural at Phase 2.2.** The
  runner dispatches scenarios and reports per-assertion status, but
  the full per-assertion verification logic (parsing TopicForge tool
  outputs, comparing against scenario `expect` clauses) is the
  maintainer's follow-up. The scaffold is ready to receive that
  wiring without re-touching the surrounding files.

### Sprint v0.4.0: Phase 1 (DDS observability core)

> Internal-only ; the branch `feat/v0.4.0-phase1-observability-core` is
> merging to `main` between v0.3.0 and v0.4.0. **No version bump in
> this section**: `pyproject.toml`/`__version__` stay at `0.3.0` until
> Phase 3 closes.

#### Added

- **`CompositeAdapter` (`adapters/composite.py`).** New wrapper that
  routes the 4 ROS2 protocol methods to a `Ros2CliAdapter` and the 3
  DDS methods (+ `participant_events`) to a DDS adapter, so a single
  process serves all 9 tools when `TOPICFORGE_MODE=live` and
  `TOPICFORGE_DDS_BACKEND=cyclone|fast` are configured together. The
  `name` collapses to `"ros2_cli+cyclone"` or `"ros2_cli+fast"` ;
  `effective_mode` reports `"live"` when either half is live.
- **Participant lifecycle tracking.** `ParticipantInfo` gains four
  additive optional fields: `first_seen_ns`, `last_seen_ns`, `status`
  (`active`/`left`/`unknown`), `seen_count`. v0.3.0 producers and
  fixtures remain valid because every new field has a safe default.
- **`LifecycleBuffer`** (`adapters/common/lifecycle.py`): RLock-protected
  ring buffer (cap 200 events, drop-oldest) shared by Cyclone (polling
  reconciliation) and Fast DDS (listener callbacks). Pure logic, no DDS
  dependency ; testable without any SDK installed.
- **`participant_events` MCP tool (the 9th).** New read-only tool that
  returns DDS participant `discovered`/`lost` events over a configurable
  window (default 300s, range 1..86400, hard cap 200 events, newest
  first). Breaks the 8-tool ceiling documented in
  `docs/projet-file/mcp-02-spec.md`, section 2 ; acknowledged in this Phase 1
  scope.
- **`HealthReport.ros_backend`** (`Literal["mock","ros2_cli","none"]`,
  default `"none"`). Symmetric to the existing `dds_backend` ; lets
  clients distinguish the ROS and DDS halves of a composed runtime.

#### Changed

- **Factory decision tree** (`services/factory.py`). Live mode now
  attempts to build both a ROS2 CLI adapter and a DDS adapter and
  wraps them in a `CompositeAdapter` when both succeed. Graceful
  degradation paths preserved: DDS missing -> ROS2 CLI alone (v0.3.0
  behavior) ; ROS2 CLI missing -> DDS-only adapter ; neither
  available -> MockAdapter.
- **`MiddlewareAdapter` protocol** (`adapters/base.py`). Gains
  `participant_events(domain_id, lookback_seconds)`. All adapters
  implement it: Mock returns deterministic fixtures, Cyclone and Fast
  read from their `LifecycleBuffer`, Ros2CliAdapter raises
  `AdapterError(_DDS_MODULE_INACTIVE_MSG)`. `AdapterName` Literal
  widened with the two composite tags.
- **`CycloneDdsAdapter.list_participants`** now feeds the
  `LifecycleBuffer` (polling delta reconciliation per call) and
  returns enriched `ParticipantInfo` snapshots with lifecycle fields.
  Discovery-sample mapping unchanged ; the returned shape is a
  superset of v0.3.0.
- **`FastDdsAdapter._DiscoveryListener`** now feeds the
  `LifecycleBuffer` from `on_participant_discovery` callbacks
  (arrival AND removal events captured natively, no polling
  reconciliation needed).

#### Notes

- **Cyclone lifecycle caveat.** Cyclone's lifecycle log is updated only
  when `list_participants` (or any internal poll of the
  `DCPSParticipant` builtin reader) is called. A participant that
  joined and left between two tool calls is invisible. The
  `participant_events` tool description makes this explicit.
- **Backward compatibility.** Zero v0.3.0 tests regress. Pydantic
  `extra="forbid"` is preserved on every model ; the four new
  `ParticipantInfo` fields have safe defaults so producers built
  against v0.3.0 schemas keep working. `ParticipantEvent` is a new
  model. Clients ignoring it continue to work.

#### Added (continued; sub-milestone 1.3)

- **`peek_dds_samples` on user-defined topics.** v0.3.0 raised an
  `AdapterError` pointing at the v0.3.x roadmap for any non-builtin
  topic ; v0.4.0 Phase 1 returns best-effort decoded samples. The
  payload may carry three reserved keys:
  - `_decode_status`: `"full"` (every IDL field decoded) /
    `"partial"` (some fields decoded, others opaque) /
    `"raw"` (binding could not resolve the dynamic XTypes; bytes
    preserved as hex).
  - `_decode_note`: short diagnostic explaining the non-`full` status.
  - `_raw_bytes_hex`: hex-encoded serialized payload preview (capped
    at 4096 hex chars ; `_raw_bytes_truncated=True` flags clipping).
- **`adapters/common/xtypes.py`**: adapter-agnostic helpers
  (`annotate_full`, `annotate_partial`, `annotate_raw`) so Cyclone and
  Fast DDS produce identical wire output regardless of binding
  capabilities. Pure logic, testable without any SDK.
- **Mock fixtures**: two new user-topic exemplars
  (`/dds/ddsforge/example` returns `_decode_status="full"` ;
  `/dds/ddsforge/opaque` returns `_decode_status="raw"`) so the
  payload shape can be exercised end-to-end without a DDS bus.

#### Changed (continued; sub-milestone 1.3)

- **`CycloneDdsAdapter.peek_dds_samples`**: user topics now go
  through `_peek_user_topic`. The path probes builtin DCPS
  Subscription / Publication readers to confirm the topic is on the
  bus (raises `AdapterError` if not), then attempts
  `cyclonedds.dynamic` dynamic decode ; on failure (most cases at
  v0.4.0 Phase 1; full decode lands in a Phase 1+ patch) returns a
  single annotated raw-bytes sample with `_decode_status="raw"`.
- **`FastDdsAdapter.peek_dds_samples`**: symmetric shape via
  `_peek_user_topic`. Fast DDS 2.6.x dynamic XTypes is partial, so
  the raw-bytes fallback is the common path ; the wire shape is
  identical to Cyclone's. Same `AdapterError` on unknown topic.
- **`peek_dds_samples` tool description** updated to remove the stale
  `"v0.2.0 stub"` wording and document the user-topic decoding story
  (full / partial / raw status, `_raw_bytes_hex` shape, binding
  caveats per backend).

### Sprint v0.4.0: Phase 1.5 (auto-detect + OSS expansion + Pro framing)

> Same `[Unreleased]` line. Phase 1.5 is the bridge between Phase 1 (DDS
> observability core) and Phase 2 (Pro tier launch). Branch
> `feat/v0.4.0-phase15-auto-detect-and-oss-expansion`. No version bump.

#### Added (sub-milestone 1.5.1; auto-detect + XTypes push)

- **8-vendor DDS auto-detect chain** in `Settings.effective_dds_backend`.
  Priority order: `rti > opensplice > coredx > intercom (Pro) > opendds
  > fast > cyclone > dust (OSS) > mock`. The chain probes each vendor's
  Python module via `importlib.util.find_spec` and returns the first
  hit. Pro vendors are probed against `topicforge_pro.adapters.<vendor>`
  rather than the upstream SDK directly: the OSS core never imports a
  commercial vendor binding.
- **`DdsBackend` / `ResolvedDdsBackend` Literals widened** with 5 new
  vendor values: `opensplice`, `coredx`, `intercom`, `opendds`, `dust`.
- **`HealthReport.dds_backend` Literal widened** symmetrically. Soft-
  breaking on the producer side ; strict JSON-schema clients pinned to
  v0.3.0 will reject the new values unless their schema regenerates.
- **`AdapterName` Literal widened** with the 5 new vendor tags and 6
  new composite tags (`ros2_cli+rti`, `ros2_cli+opensplice`, etc.).
- **Cyclone XTypes pipeline**. `_try_dynamic_decode_cyclone` no longer
  always returns None: it probes `cyclonedds.dynamic` entry points,
  resolves a type id via `DCPSPublication`, builds a typed reader, and
  decodes samples field-by-field with per-construct granularity.
  Fallback to `annotate_raw` when any step fails. Real-bus validation
  awaits user feedback ; the v0.4.0 Phase 1 plumbing is now a
  best-effort path rather than always-fallback.
- **Fast DDS `TypeObjectFactory` probe** in `_try_dynamic_decode_fast`.
  The Fast DDS 2.6.x dynamic XTypes Python surface is incomplete, so
  the probe currently returns None and the raw-bytes fallback fires ;
  the structural change makes the v0.5 decode patch a small follow-up.

#### Added (sub-milestone 1.5.2; OSS adapter expansion)

- **`OpenDdsAdapter`** (`adapters/dds_opendds/`): stub. Probes
  `pyopendds` via `find_spec` ; `is_available()` reports False when the
  binding is absent (always, in 2026-05-14, since the package is not on
  PyPI). All 8 protocol methods raise `AdapterError(_OPENDDS_ROADMAP_MSG)`.
- **`DustDdsAdapter`** (`adapters/dds_dust/`): even thinner stub.
  `is_available()` always False ; Dust DDS is Rust-native with no
  maintained Python binding.
- **`[dds-opendds]` and `[dds-dust]` pyproject extras** as placeholder
  pins (`pyopendds>=0.1`, `dust-dds-python>=0.1`). Neither package is
  on PyPI today ; the extras anchor the auto-detect probe and will
  resolve cleanly when upstream releases.
- **`[dds-all-oss]` union extra**: `topicforge[dds] + dds-opendds +
  dds-dust` for users explicitly opting into the stubs.
- **New pytest markers** `requires_opendds`, `requires_dust`: auto-skip
  when bindings are absent (same convention as `requires_cyclonedds`).

#### Added (sub-milestone 1.5.3; pro/ scaffold + docs)

- **`tests/test_pro_hook.py`**: exercises `_try_register_pro` with a
  fake `topicforge_pro` module injected via `sys.modules`. Three test
  cases: package absent -> False, package present + register succeeds ->
  True + side-effect captured, register raises -> False + error logged.
  Locks in the OSS-side contract that the Pro plugin must implement.
- **`docs/pro.md` rewritten** with the corrected tier framing: OSS =
  community DDS adapters (Cyclone, Fast; OpenDDS / Dust stubs) + base
  ROS2 introspection ; Pro = commercial DDS adapters (RTI Connext,
  OpenSplice [legacy], CoreDX, InterCOM) + URDF / Bag Anomaly /
  Multi-bag Diff diagnostics. Pricing terms preserved at $12/$19.

#### Changed (sub-milestone 1.5.3)

- **README.md install section** enriched. Documents the 8-vendor auto-
  detect chain and the OSS/Pro tier split. Removed the stale "v0.3.0
  limitation: single adapter at a time" since Phase 1 shipped the
  composite adapter ; the README now describes the actual behavior.

#### Notes

- **Pro tier scaffold lives in `pro/` (gitignored).** The Phase 1.5
  branch ships RtiConnextAdapter + OpenSplice stub + license skeleton
  + register.py in the working tree under `pro/`, but `.gitignore`
  excludes the folder entirely: none of those files are committed.
  The maintainer copies them to a private backup repo before launching
  the `topicforge-pro` PyPI package.
- **Backward compatibility**: zero v0.3.0 + Phase 1 test regressions.
  `TOPICFORGE_DDS_BACKEND=mock | cyclone | fast | rti | auto` continue
  to resolve as before ; the 5 new vendor values are additive.
- **No 10th MCP tool.** Phase 1.5 is structural / docs only: the
  9-tool surface (8 v0.3.0 + `participant_events` from Phase 1) is
  preserved exactly.
- **Pyopendds and dust-dds-python pins are placeholders.** A user
  running `pip install topicforge[dds-opendds]` today will see an
  install failure ; this is expected and the extras exist to anchor
  the auto-detect framework for the day the upstream packages ship.

## [0.3.0] - 2026-05-14

### Strategic

- **OMG DDS-RTPS multi-vendor positioning.** TopicForge is now framed as a read-only DDS-RTPS observer that joins the bus via one of two OSS Python participants (Eclipse CycloneDDS or eProsima Fast DDS) and observes every conformant vendor on the domain (RTI Connext, OpenDDS, CoreDX, Dust DDS in Rust, etc.) regardless of host language. See `docs/dds-interop-matrix.md` for the canonical statement and `docs/projet-file/references/omg-dds-interop-2025-05-08.xlsx` for the OMG May 2025 interop reference. The earlier v0.2.0/v0.3.0 phasing (Cyclone-only at v0.3.0, RTI at v0.3.0+) is collapsed: multi-vendor OSS lands together at v0.3.0 ; RTI Pro defers to v0.4.0+.

### Added

- **Real `CycloneDdsAdapter`**: replaces the v0.2.0 stub with actual CycloneDDS discovery via `cyclonedds.builtin.BuiltinDataReader` on the DCPS participant/subscription/publication builtin topics. QoS extracted via `Policy.*` class-name introspection. `take_iter(timeout=...)` for bounded discovery. Lazy-imported via `services.factory`.
- **`FastDdsAdapter`** (`adapters/dds_fast/`): new parallel OSS adapter built on the `fastdds` Python bindings (BSD-licensed, eProsima). Duck-typed listener subclass aggregates discovery callbacks under an RLock. Bounded `discovery_wait_ms=1500` warm-up after participant creation. `close()` releases the participant via `factory.delete_participant`.
- **`adapters/common/dds_helpers.py`** contains vendor-neutral helpers: `canonicalize_vendor_id` (OMG vendor_id -> canonical tag), `format_guid` (16-byte GUID -> `xxxxxxxx.xxxxxxxx.xxxxxxxx.xxxxxxxx` canonical text), `DDS_ONLY_ERROR_MSG` (shared remediation message). Pure functions, no DDS dependency.
- **Pyproject extras refactor**: `[dds-cyclone]` (Cyclone only), `[dds-fast]` (Fast only), `[dds]` (both; union of v0.2.0 `[dds]` behavior plus fastdds).
- **`TOPICFORGE_DDS_BACKEND=fast`**: new accepted value alongside `mock | cyclone | rti | auto`.
- **3rd mock participant** with `vendor="fast"` exercises the multi-vendor positioning in mock mode.
- **New pytest marker** `requires_fastdds`: auto-skips without the binding.
- **35+ new tests**: `tests/test_dds_helpers.py`, `tests/test_fast_adapter.py`, `tests/test_dds_cross_vendor.py` (parametrized on both adapters), 6 analyzer edge cases in `tests/test_qos_analyzer.py`, 4 new health tests for DDS field population.

### Changed

- **`ParticipantInfo.vendor` Literal widened** to include `"fast"`. **Strict JSON-schema clients pinned to v0.2.0 will reject `vendor:fast` unless their schema is regenerated.** Standard MCP clients reading tool descriptions dynamically are unaffected.
- **`HealthReport.dds_backend` Literal widened** to include `"fast"`. Same soft-breaking caveat.
- **`AdapterName` Literal widened** to include `"fast"` (internal type; no wire impact).
- **`DdsBackend` / `ResolvedDdsBackend`** widened to include `"fast"`.
- **`Settings.effective_dds_backend` auto resolution** now prefers Fast DDS > Cyclone DDS > Mock (was Cyclone > Mock in v0.2.0). v0.2.0 users with only `cyclonedds` installed see no change: Fast is unimportable on their host. Users with both SDKs installed will see Fast selected. Reflects the OMG May 2025 interop matrix.
- **`HealthService.report()`** now populates `dds_backend`, `dds_domain_id`, `middleware_available`: previously returned schema defaults regardless of configuration (v0.2.0 latent bug). `middleware_available` is checked via `importlib.util.find_spec` on the active backend's Python module.
- **`Ros2CliAdapter._DDS_MODULE_INACTIVE_MSG`** updated to mention both `pip install topicforge[dds-cyclone]` and `pip install topicforge[dds-fast]` remediation paths.
- **`Inspector` DDS topic validator relaxed**: `detect_qos_mismatches` and `peek_dds_samples` now accept DDS-native topic names (no leading `/` required, `::` separators allowed) via a new `_validate_topic_name_dds`. The strict ROS2 validator stays in place for the 5 ROS2 graph methods. Resolves audit-2026-05-14 "Refactor opportunities" #5.

### Removed

- **`CycloneDdsAdapter` v0.2.0 stub**: `_NOT_IMPLEMENTED_MSG` and the corresponding `test_dds_surface_raises_stub_error_in_v020` test removed. The 3 DDS methods now serve real results when cyclonedds is installed.

### Notes

- **OMG-DDS-RTPS interoperability** is the protocol guarantee that makes multi-vendor observation work: see `docs/dds-interop-matrix.md` and `docs/projet-file/references/omg-dds-interop-2025-05-08.xlsx`.
- **v0.3.0 `peek_dds_samples` limitation**: full-fidelity on the 4 builtin DCPS topics (`DCPSParticipant`, `DCPSSubscription`, `DCPSPublication`) ; arbitrary user topics raise an `AdapterError` with a v0.3.x roadmap pointer (XTypes/IDL discovery is the missing piece, both for Cyclone via `cyclonedds.dynamic.get_types_for_typeid` and for Fast DDS via XTypes remote type lookup).
- **`pip install topicforge[dds]` in v0.3.0** now pulls BOTH `cyclonedds` and `fastdds` (was Cyclone only in v0.2.0). Use `[dds-cyclone]` or `[dds-fast]` for single-vendor installs. See `docs/MIGRATION_v0.2_to_v0.3.md`.
- **Fast DDS pin**: `fastdds>=2.6.1,<3`. Fast DDS 3.x binding wheels for Python 3.11+ on Windows / Linux are not yet stable. Bump when upstream cuts stable 3.x wheels.
- **No code change to the 5 ROS2 tools**: `health_check`, `list_topics`, `get_topic_info`, `sample_messages`, `analyze_bag` behave identically to v0.2.0. The `mode_effective` wire contract is unchanged ; `health_check` now populates DDS fields correctly.
- **Full migration guide**: `docs/MIGRATION_v0.2_to_v0.3.md`.

## [0.2.0] - 2026-05-14

### Strategic

- **Mono-MCP pivot (2026-05-14).** The 3-to-5-MCP pack draft is collapsed into a 2-product strategy: TopicForge umbrella (this product; covers ROS2 today and grows a DDS observability module starting with v0.2.0), and **DatasetForge** (Vision Dataset Inspector, the standalone second product). The previously-planned standalone DDS-MCP product is cancelled: its spec is reframed as the TopicForge DDS module spec at `docs/projet-file/mcp-02-spec.md`. Motif: solo-maintenance cost of two parallel repos was the binding constraint, and ROS2 / DDS are the same problem shape (typed pub/sub graph introspection) under the same `MiddlewareAdapter` superset.

### Added

- **DDS module: 3 new MCP tools.** `list_participants(domain_id)`, `detect_qos_mismatches(topic)`, `peek_dds_samples(topic, count)`. All read-only ; surface DDS-layer introspection distinct from the ROS2 graph tools. `peek_dds_samples` is deliberately separate from `sample_messages`: different layer, different semantics, distinct tool description so an LLM picks the right one in a mixed setup.
- **`MiddlewareAdapter` protocol** in `adapters/base.py`: superset of the historical `RosAdapter`. Covers both ROS2 graph methods and the new DDS methods under one contract. `RosAdapter` retained as a backward-compat alias (`RosAdapter = MiddlewareAdapter`).
- **`CycloneDdsAdapter`** (`adapters/dds_cyclone/`): lazy-imported only when `TOPICFORGE_DDS_BACKEND=cyclone` and the optional `cyclonedds` extras are installed (`pip install topicforge[dds]`). **v0.2.0 ships a protocol-compliant stub**: the lazy import, `is_available()`, and routing all work ; the 3 DDS methods raise `AdapterError` with a v0.2.x roadmap pointer. The real CycloneDDS discovery (builtin topics, QoS pair extraction, typed reader for samples) lands in a v0.2.x patch. The mock backend (`TOPICFORGE_DDS_BACKEND=mock`, the default) exposes a working DDS surface against deterministic fixtures in the meantime.
- **3 new Pydantic schemas**: `QosProfile` (Reliability / Durability / History / Deadline at MVP), `ParticipantInfo` (GUID, vendor, hostname, domain_id), `MismatchReport` (incompatible_policies + severity). All frozen, `extra="forbid"`.
- **Pure analyzer** `adapters/common/qos_analyzer.detect_mismatches`: module-level pure function, testable against synthesized QoS pairs without any DDS middleware installed.
- **Environment variables**:
  - `TOPICFORGE_DDS_BACKEND`: `mock | cyclone | rti | auto`, default `mock`. The DDS module is opt-in ; existing ROS2-only setups behave unchanged.
  - `TOPICFORGE_DDS_DOMAIN_ID`: DDS domain id observed (0..232), default `0`.
- **Mock fixtures enriched**: 2 deterministic DDS participants, two-topic scenario (`/dds/well_matched` and `/dds/qos_mismatch`) exercising `detect_qos_mismatches` end-to-end.
- **`pyproject.toml` extras**: `[dds]` pulls `cyclonedds>=0.10` ; `[all]` aliases `[dds]`. `pip install topicforge` keeps the core + mock only (zero install impact on ROS2-only users).

### Changed

- **`TopicInfo` schema soft-breaking.** Three additive optional fields (`reader_count: int | None`, `writer_count: int | None`, `qos_profile: QosProfile | None`): all default `None`. Producer side: code constructing `TopicInfo` directly is unaffected (defaults compile). **Strict MCP clients that validated v0.1.x responses against the `TopicInfo` schema with `additionalProperties: false` will reject v0.2.0 responses unless their schema is regenerated. Standard MCP clients that read tool descriptions dynamically are unaffected.**
- **`HealthReport` schema soft-breaking**, same shape. Three additive optional fields (`dds_backend`, `dds_domain_id`, `middleware_available`) with safe defaults (`"none"`, `None`, `False`).
- **`RosAdapter` renamed to `MiddlewareAdapter`** in `adapters/base.py`. The old name remains as an alias (`RosAdapter = MiddlewareAdapter`) ; existing imports `from topicforge.adapters import RosAdapter` still type-check. The `Ros2CliAdapter.name` value moves from `"live"` to `"ros2_cli"`: internal tag, separate from the MCP-wire `mode_effective` field which keeps its `Literal["mock", "live"]` contract.
- **`Settings`** gains `dds_backend` and `dds_domain_id` fields with safe defaults (`"mock"`, `0`). Existing `Settings(...)` constructors are unaffected.
- **`Ros2CliAdapter` DDS methods raise `AdapterError`** with a clear remediation path (`pip install topicforge[dds]` + `TOPICFORGE_DDS_BACKEND=cyclone`). This is the v0.2.0 MVP limitation D6 (single-adapter-at-a-time) ; a composite adapter that delegates per-tool is a v0.2.x roadmap item.

### Internal

- `parse_topic_info` and `parse_bag_info` parsers : `mode_effective` kwarg typed as `EffectiveMode` (`Literal["mock", "live"]`) rather than the broader `AdapterName`, cleanly separating the wire-facing mode from the implementation tag.
- New pytest marker `requires_cyclonedds` for tests that need the SDK. Auto-skips otherwise via `pytest.importorskip`.

### Notes

- **`cyclonedds` is optional.** Default installs (`pip install topicforge`) are unchanged from v0.1.2 in dependency footprint. Only `pip install topicforge[dds]` pulls the bindings (`cyclonedds>=0.10`).
- **No code change to the 5 ROS2 tools**: `health_check`, `list_topics`, `get_topic_info`, `sample_messages`, `analyze_bag` behave identically to v0.1.2. The wire contract (`mode_effective: Literal["mock", "live"]`) is unchanged.
- **v0.2.0 MVP limitation**: single adapter at a time. Users select ROS2 introspection (default) or DDS observability via `TOPICFORGE_DDS_BACKEND=cyclone`, not both simultaneously. The unselected half raises `AdapterError` with a remediation pointer. A composite adapter delegating per-tool category is a v0.2.x roadmap item.

## [0.1.2] - 2026-05-13

### Fixed

- `sample_messages` now returns real publish-time timestamps in live mode for `Header`-stamped messages. The live adapter previously shelled out to `ros2 topic echo --once`, which does not emit timestamps, so `MessageSample.timestamp_ns` was always `0`. The invocation is now `ros2 topic echo --csv --once`, whose flattened CSV exposes `header.stamp.sec` and `header.stamp.nanosec` as the first two columns for any `Header`-stamped message; the new `parse_csv_echo` parser reconstructs `timestamp_ns = sec * 1_000_000_000 + nanosec` and strips those two columns out of the payload. **Headerless message types** (e.g. `std_msgs/String`, `geometry_msgs/Twist`) still return `timestamp_ns=0`: they carry no embedded timestamp. Surfacing the rmw **receive** timestamp (rather than the publish-time `header.stamp`) for arbitrary message types remains a roadmap item tied to the future `rclpy`-backed adapter.

### Added

- **`mode_effective` on every tool response (schema, soft-breaking additive).** `TopicInfo`, `SampleResult`, and `BagAnalysis` now carry a required `mode_effective: Literal["mock", "live"]` field. A new `effective_mode` property on the `RosAdapter` protocol is the single source of truth; `Ros2CliAdapter` returns `"live"`, `MockAdapter` returns `"mock"`, services thread it through at result construction time. **Producer side**: Python code constructing these models directly must now supply `mode_effective`: models are `frozen=True, extra="forbid"` with no default. **Client side (over MCP)**: additive. An MCP client consuming JSON sees one extra key per response and is unaffected unless it strictly validates against the v0.1.1 schema with a no-extra-keys assumption.
- **DDS-MCP spec** (`docs/projet-file/mcp-02-spec.md`). Strategic draft for MCP 02 at the time: safety-first read-only DDS observability across middleware vendors (CycloneDDS OSS, RTI Connext Pro tier). Five tools, `MiddlewareAdapter` protocol, mock + cyclone + rti + auto modes. Reviewer notes appended (2026-05-13): wrong cross-reference in section 11 flagged. (Reframed the next day as a TopicForge module after the mono-MCP pivot; see [0.2.0] Strategic section.)
- **DatasetForge spec** (`docs/projet-file/mcp-03-spec.md`). Vision Dataset Inspector spec, re-slotted to MCP 03 after competitive-landscape audit that surfaced zero non-ROS DDS-MCP projects and made a standalone DDS-MCP the stronger MCP 02 candidate. Reviewer notes appended (2026-05-13): contradictory section 11 phrasing and two implicitly-resolved open questions flagged.

### Changed

- **Safety-first read-only repositioning.** README and `docs/product-plan.md`, section 1, now lead with "read-only by architecture, not by configuration" as the primary identity. Pack candidate list updated: MCP 02 reframed to a non-ROS DDS observability MCP (later folded into TopicForge itself by the 2026-05-14 multi-vendor reframe; see v0.3.0 entry); DatasetForge slides to MCP 03. Strategic context in `docs/product-plan.md`, sections 4 and 8 (DDS-complete horizon).
- **Internal API.** `Inspector.sample_messages` now returns a `SampleResult` envelope (previously a `list[MessageSample]`). The MCP-facing tool handler is reduced to a thin pass-through. No effect on the tool's wire-level response shape (handlers already wrapped the list into `SampleResult`), but flagged here for anyone importing `Inspector` directly outside this repo.

### Internal

- Docstring fix in `parse_csv_echo`: the example output now shows post-strip payload keys as `col_0`, `col_1` (the parser re-indexes from `col_0` after dropping the two timestamp columns), matching the existing test in `tests/test_live_adapter_parse.py`.

## [0.1.1] - 2026-05-13

### Added

- **Opt-in anonymous usage telemetry** behind `TOPICFORGE_TELEMETRY=on` (default: off). When enabled, each MCP tool call emits a single event with six fields only: `tool_name`, `latency_ms`, `mode`, `version`, `session_id` (random UUID per process, never persisted), and `success`. No topic names, message bodies, bag paths, hostnames, or environment data ever leave the process. See the README "Telemetry" section for the full payload contract and opt-out instructions.
- `src/topicforge/telemetry/` module with `TelemetryClient`, `TelemetryEvent`, and an `instrument()` decorator that wraps tool handlers with timing + emit. When telemetry is off, `instrument()` is the identity function: zero overhead and zero possibility of a network call in the OFF code path.
- Pluggable `Transport` callable; v0.1.1 ships a structured-log transport. A future S3-backed HTTP endpoint will plug in without touching tool handlers.
- 29 telemetry tests covering: default-off behaviour, env var parsing (`on`/`1`/`true`/`yes`/`enabled` vs anything else), payload shape and key allowlist, payload privacy (user input never leaks), session id stability and per-process uniqueness, transport-exception isolation, decorator signature preservation, and end-to-end verification that the OFF code path never invokes the transport.

### Changed

- `Settings` gained a `telemetry_enabled: bool` field.
- `build_app(...)` accepts optional `telemetry` and `telemetry_transport` parameters for test injection.
- `register_tools(...)` now takes a `TelemetryClient`.
- `.env.example` documents `TOPICFORGE_TELEMETRY`.
- README adds a `Telemetry` section and updates the Security model note to reflect opt-in telemetry availability.

## [0.1.0] - 2026-05-12

Initial MVP release of TopicForge: ROS Topic Inspector & Bag Analyzer MCP server.

### Added

- Five read-only MCP tools exposed over FastMCP: `health_check`, `list_topics`, `get_topic_info`, `sample_messages`, and `analyze_bag`.
- `RosAdapter` protocol in `adapters/base.py` defining the contract every backend implements.
- Mock adapter (`adapters/ros2_mock/`) with deterministic fixtures modeling a small differential mobile robot equipped with a LIDAR and an RGB camera.
- Live adapter (`adapters/ros2_live/`) built on subprocess wrappers around the `ros2` CLI, with pure module-level parsers tested independently of any ROS2 install.
- Three runtime modes selectable via `TOPICFORGE_MODE`: `mock`, `live`, and `auto`. The `auto` resolution lives in `Settings.effective_mode`; the live-to-mock fallback when the adapter cannot start lives in `services/factory.py`.
- Windows-first cross-platform support: executable resolution via `shutil.which` (handles `ros2.cmd` / `ros2.bat` shims), `subprocess.run` called with absolute paths and never `shell=True`, all filesystem paths via `pathlib.Path`.
- Pydantic v2 schemas in `models/` configured with `extra="forbid"` and `frozen=True`, returned as the structured payload of every tool.
- Pytest suite that runs entirely without a ROS2 environment, covering services, mock adapter, and live-adapter parsers.
- Build, lint, and tooling configuration: Python 3.11+, `mcp >= 1.0.0` (FastMCP), `pydantic >= 2.6`, pytest, ruff, hatchling.
- Licensed under the MIT License.

### Notes

- The write path (publishing, commanding robots) is intentionally out of scope for the MVP.
- `analyze_bag` in live mode parses `ros2 bag info` text output; deeper anomaly detection remains mock-only for now.

[Unreleased]: https://github.com/yaniswav/TopicForge/compare/v0.11.3...HEAD
[0.11.3]: https://github.com/yaniswav/TopicForge/compare/v0.11.2...v0.11.3
[0.11.2]: https://github.com/yaniswav/TopicForge/compare/v0.11.1...v0.11.2
[0.11.1]: https://github.com/yaniswav/TopicForge/compare/v0.11.0...v0.11.1
[0.11.0]: https://github.com/yaniswav/TopicForge/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/yaniswav/TopicForge/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/yaniswav/TopicForge/compare/v0.8.1...v0.9.0
[0.8.1]: https://github.com/yaniswav/TopicForge/compare/v0.8.0...v0.8.1
[0.8.0]: https://github.com/yaniswav/TopicForge/compare/v0.7.2...v0.8.0
[0.7.2]: https://github.com/yaniswav/TopicForge/compare/v0.7.1...v0.7.2
[0.7.1]: https://github.com/yaniswav/TopicForge/compare/v0.7.0...v0.7.1
[0.7.0]: https://github.com/yaniswav/TopicForge/compare/v0.6.4...v0.7.0
[0.6.4]: https://github.com/yaniswav/TopicForge/compare/v0.6.3...v0.6.4
[0.6.3]: https://github.com/yaniswav/TopicForge/compare/v0.6.2...v0.6.3
[0.6.2]: https://github.com/yaniswav/TopicForge/compare/v0.6.1...v0.6.2
[0.6.1]: https://github.com/yaniswav/TopicForge/compare/v0.6.0...v0.6.1
[0.6.0]: https://github.com/yaniswav/TopicForge/compare/v0.5.6...v0.6.0
[0.5.6]: https://github.com/yaniswav/TopicForge/compare/v0.5.5...v0.5.6
[0.5.5]: https://github.com/yaniswav/TopicForge/compare/v0.5.4...v0.5.5
[0.5.4]: https://github.com/yaniswav/TopicForge/compare/v0.5.3...v0.5.4
[0.5.3]: https://github.com/yaniswav/TopicForge/compare/v0.5.2...v0.5.3
[0.5.2]: https://github.com/yaniswav/TopicForge/compare/v0.5.1...v0.5.2
[0.5.1]: https://github.com/yaniswav/TopicForge/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/yaniswav/TopicForge/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/yaniswav/TopicForge/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/yaniswav/TopicForge/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/yaniswav/TopicForge/compare/v0.1.2...v0.2.0
[0.1.2]: https://github.com/yaniswav/TopicForge/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/yaniswav/TopicForge/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/yaniswav/TopicForge/releases/tag/v0.1.0
