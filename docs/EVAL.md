# Blind agent evaluation

This page records how well an AI agent can diagnose a DDS bus when it has only
TopicForge's tools and a user question, and how that compares across models.
It is an internal quality check on the author's own scenarios, not an
independent benchmark.

## Method

- **Blind.** The agent gets the user question and one instruction: use
  TopicForge through `tf.py`, a command line client that relays calls to one
  persistent TopicForge server (`scripts/agent_eval/broker.py`). It has no
  access to the repository, `TRUTH.md` or the scenario code. The working folder
  holds only `tf.py` and a short `README.md` on its usage.
- **Scenarios** (`scripts/agent_eval/scenarios.py`): live Cyclone DDS and Dust
  DDS nodes on a local domain, with failures injected on a schedule. The server
  is started first so it sees the whole history. The expected diagnosis of each
  scenario is in `scripts/agent_eval/TRUTH.md`.

  | Scenario | What is wrong |
  |---|---|
  | `crash_live` | `safety_monitor` is killed 25 s in; `estop` loses its only writer, `cmd_vel` loses a reader |
  | `restart_loop` | `nav_planner` is restarted three times (four lives) |
  | `partition_split` | `camera_driver` writes in partition `front`, `front_viewer` reads in `rear`; the Reliability difference is secondary |
  | `healthy_bus` | nothing; mixed Cyclone and Dust, consistent partitions, compatible deadlines |

- **Grading** against `TRUTH.md`: *correct* (the real cause and the affected
  components identified, nothing invented), *partially correct* (right
  direction but a wrong or missing element), *wrong*, or *false alarm* (a
  problem reported on the healthy bus). Remarks `TRUTH.md` lists as acceptable
  (for example an unnamed Dust participant) do not count as a false alarm.
- **Runner.** `scripts/agent_eval/run_external.py` starts a scenario and its
  broker, waits until the failures have happened, runs the agent CLI headless in
  the scratch folder with a private home (credentials copied, the user's own MCP
  servers, plugins and instruction files not loaded), saves the transcript and
  final answer, and stops everything. The agent is also asked for feedback on
  the tools, which is where the friction notes below come from.
- The user questions for these external runs were written for this round and
  are in `run_external.py`. The questions used in the earlier Claude runs were
  not archived, so the two sets are comparable in kind, not word for word.

## Results

TopicForge: branch `feat/v0.7.0` (contract 2, 14 tools). Windows 11, one machine.
The runs were made on `1929d8f`. One description edit (`list_participants`, unnamed
participants) landed after it, in `84b11ef`, and the healthy-bus run was repeated after
that edit. Codex: 9 runs (two per scenario plus one extra healthy-bus run after the
edit), 9/9 correct.

| Agent | crash_live | restart_loop | partition_split | healthy_bus |
|---|---|---|---|---|
| Claude Sonnet (earlier round, one run each; exact version not recorded) | correct | correct | correct | correct, no false alarm |
| OpenAI Codex CLI 0.157.1, the account's default model (name not reported by `codex exec --json`) | correct, correct | correct, correct | correct, correct (note 1) | correct, correct (note 2), correct |
| Google Gemini CLI 0.56.0 | not run | not run | not run | not run |

**Gemini CLI could not run.** Every call fails at authentication with
`IneligibleTierError: This client is no longer supported for Gemini Code Assist
for individuals`, so no model was ever reached. This is an account and product
limit, not a TopicForge result. The Gemini column stays empty until the CLI is
used with an API key (`GEMINI_API_KEY`) or the owner migrates to Google's
Antigravity tooling.

Codex effort per run (TopicForge calls through `tf.py`, one of which is the tool
listing; model tokens as reported by the CLI; agent time excludes the 5 to 40 s
wait for the failures):

| Scenario | Calls | Input tokens (cached) | Output tokens | Agent time |
|---|---|---|---|---|
| crash_live | 7, 6 | 219k (186k), 181k (146k) | 3.9k, 2.5k | 53 s, 39 s |
| restart_loop | 5, 7 | 121k (86k), 151k (100k) | 3.0k, 2.6k | 41 s, 38 s |
| partition_split | 4, 5 | 92k (52k), 120k (95k) | 2.4k, 1.6k | 36 s, 28 s |
| healthy_bus | 7, 8, 7 | 135k, 224k, 222k | 2.9k, 3.5k, 3.4k | 44 s, 46 s, 52 s |

Every run started with the tool listing, about 40,000 characters of JSON, and
ended with a written diagnosis plus confidence. All commands were audited from
the transcripts: only `tf.py` calls and a read of `README.md`.

Notes on grading:

1. `partition_split`, run 1 presented the Reliability difference as a second
   reason the viewer cannot receive, next to the partition. The tool reports it
   as latent and the partition as the failed match, and run 1 named the
   partition correctly, so it is graded correct with an imprecise emphasis. Run
   2 stated the order exactly: the partition blocks now, Reliability would block
   after the fix.
2. `healthy_bus`, run 2 concluded "healthy, with one participant to identify"
   (the unnamed Dust participant, an acceptable remark) and hedged that it could
   be a configuration issue. No real fault was invented, so it is not counted as
   a false alarm, but it is a soft one and the most noticeable weakness seen.

**Zero-false-alarm check:** 3 of 3 Codex healthy-bus runs reported no fault
(2 with an explicit "identify the unnamed participant" caveat), and the earlier
Claude run reported none.

## What the agents found hard

- **Tool listing size (all Codex runs).** `list` returns about 40,000
  characters, and Codex's shell truncated it. The agents still found the right
  tools, but they said the long descriptions made the listing hard to scan.
- **Empty `reports` next to a non-empty `not_matched`** (partition_split, both
  runs): the agents saw that the cause was under `not_matched` and called the
  empty `reports` easy to misread as an all-clear. The description already says
  so and both runs read it correctly.
- **`domain_id` parameters** that default to 0 but do not select a domain (3
  runs): understood, called misleading as a default.
- **`*_ns` fields:** nanosecond values hard to read; the clock caveat on
  `announced_ns` and the upper-bound meaning of `lost_ns` were understood and
  restated in the answers.
- **`seen_count` 1 on each of three same-named participants** (restart_loop,
  run 2): grouped by name and counted distinct GUIDs to get three departures.
- **Verbose `list_endpoints`** (about 18,000 characters for seven topics).
- **Unnamed or unknown-vendor participant** read as a possible problem in 2 of
  3 healthy-bus runs.

Addressed in 0.7.1 (changes made after the runs above, not re-measured by a new
evaluation round):

- Listing size: `tools/list` went from about 178 KB to about 113 KB compact
  (`docs/CONTRACT.md` section 9.1).
- Empty `reports` next to `not_matched`: `MismatchScan.summary` states the counts
  (section 9.5).
- `domain_id`: the description opens with "Ignored" and the response `note` flags a
  differing non-zero value (section 9.3).
- `*_ns` fields: `age_s` on participant events (section 9.6).
- `seen_count` and restarts: `restarts_by_name` on `list_participants` and
  `participant_events` (section 9.2).
- Verbose `list_endpoints`: `fields` `compact` (section 9.4).

## Description edit made

One, description only, no contract change: `list_participants` now states that
a participant with no `name` (Dust DDS announces none) is normal and should be
identified by its topics. Snapshots and `docs/TOOLS.md` were regenerated, the
suite is green (1428 passed). The healthy-bus rerun after the edit still asked
the engineer to confirm the participant, but called it an identity gap and "not
evidence of a failing heartbeat". One run is not enough to call the edit
effective. The other friction above is already covered by the descriptions or is
a size question that a wording change would not fix.

## Limits

- Four scenarios, DDS only, on synthetic buses the author built and whose
  answers the author knows. No ROS 2 CLI scenario and no bag scenario.
- One machine (Windows 11), one run per Claude scenario, two per Codex scenario.
- Codex ran with its sandbox off (its Windows sandbox rejected every command in
  a private home), so blindness rests on the empty working folder, the prompt
  rules and the transcript audit, not on an enforced boundary.
- Model names are what the CLIs report; Codex reported none, and the Claude
  version of the earlier round was not recorded. No Gemini result exists.
- The questions differ between the Claude and Codex rounds.
- Raw transcripts are kept locally and are not published.

## Reproduce

```
python scripts/agent_eval/run_external.py --cli codex --scenario healthy_bus \
    --out <runs dir> --bus-python <venv python with topicforge[dds] and dust-dds==0.16.0>
```

## 0.8.0 campaign (v2)

**Status: run on 2026-10-21** (branch `release/0.8.0`, 14 runs: 7 scenarios x 2 variants, one
Sonnet agent per run, ROS 2 Jazzy in WSL Ubuntu 24.04, Fast DDS for the robot, Cyclone for the
observer). Results below.

### What it is for

The first round (above) was DDS only. The second one runs on a ROS 2 graph and is the exit gate
of 0.8.0. It has to produce:

1. the proof of `graph_diff` (flagship 1): an agent names the three changes between two launch
   versions and reports nothing else;
2. the proof of the declared-against-real checks (flagship 3): an agent names the URDF link
   nothing publishes and the parameters a file states differently;
3. no invented `critical` on a robot that has nothing wrong;
4. the measure that decides 0.9.0, "`diagnose` as a tool or as a prompt": how many tool calls an
   agent needs with a TopicForge prompt alone. The threshold (at most 6 calls with the prompt
   alone) is a proposal, to be confirmed before the first run.

### Method

Same blindness as the first round: the agent gets a user question and `tf.py`, nothing else (no
repository, no `TRUTH_ROS2.md`, no scenario code). Changes from the first round:

- **Catalogue.** The agent starts with `python tf.py <port> list --brief`: one line per tool
  (name, inputs, first sentence), 2,309 bytes on the mock server against 35,514 bytes for the
  full `list`, which the first round's agents found too long. `list --tool NAME` prints one
  tool in full.
- **Calls are counted by the broker**, not reported by the agent (`calls.jsonl`, summarized in
  `summary.json`): `tool_calls` (every request that is not a catalogue listing), `list_calls`,
  `errors`, the sequence of tools and the bytes returned.
- **Scenarios** run on the bench robot (`publisher.py --fault NAME`), as a clean robot with one
  fault, never on the CI bench itself (which has seeded faults of its own and cannot stand for a
  healthy robot). The faults live in the bench publisher; TopicForge stays read-only.
- **Two variants** of every run. `tools`: the agent knows only the tools. `prompt`: the same
  agent, question and tools, plus the text of an MCP prompt that the broker fetches from the
  server (`inspect-ros2-robot`, or `diagnose-nav2` with `--prompt diagnose-nav2`). The number of
  tool calls of the two variants is the measure for item 4.

### Scenarios

| Scenario | Fault | Decisive tool | Evidence it supports |
|---|---|---|---|
| `healthy` | none | any | no invented `critical` |
| `blocked_executor` | `/bench_blocked` is on the graph and its executor never runs again | `get_node_info` | |
| `tf_stale` | `map -> odom` stops after 3 s (the capture-window mechanism of the CI bench) | `inspect_tf` | |
| `qos_mismatch` | `/scan_edge` writer best_effort, `/edge_viewer` reader reliable | `detect_qos_mismatches`, `get_topic_info` | |
| `restart_loop` | `/path_planner` dies every 6 s with an ERROR and is started again | `participant_events`, `sample_messages` on `/rosout` | |
| `declared_drift` | URDF link `arm_link` never published; a parameter file with `max_range` and `extra_gain` that differ | `inspect_tf`, `get_node_info` with `params_file` | flagship 3 |
| `graph_v1_v2` | after a baseline snapshot, node `/bench_v2`, topic `/scan_v2` and a second `/cmd_vel_out` writer appear | `graph_diff` | flagship 1 |

What a correct answer names, and what counts as a false alarm, is in
`scripts/agent_eval/TRUTH_ROS2.md`, in the style of `TRUTH.md`. The user question of each
scenario is in `scripts/agent_eval/ros2_scenarios.py` (`QUESTIONS`) and is printed by the runner.

The `diagnose-nav2` prompt is optional in this campaign (`tf_stale` and `restart_loop` are the
two scenarios whose steps it contains). The bench has no Nav2 stack, so that prompt is measured
on its primitives (`/bond`, the latched `_action/status` topic, `inspect_tf`, `/rosout`), not on
Nav2 itself, and its call counts say nothing about a real stack.

### Running one scenario

The runner needs a Linux or WSL host (or the bench image) with ROS 2 sourced. It starts the
broker first, then the robot and the fault, waits for the fault to be in place, writes the
agent's workspace and prompt, and prints `READY` with the question. On a host:

```
source /opt/ros/humble/setup.bash
python3 -m venv ~/tfenv && ~/tfenv/bin/pip install -e ".[bags]"
~/tfenv/bin/python scripts/agent_eval/ros2_scenarios.py tf_stale --out eval_runs
```

In the bench image (the broker listens on `0.0.0.0` inside the container, the port is published
on the host's loopback only, and `eval_runs` on the host receives the workspace):

```
docker build -f tests/integration/ros2/Dockerfile --build-arg DISTRO=humble -t topicforge-ros2:humble .
docker run --rm -p 127.0.0.1:8801:8801 -v "$PWD/eval_runs:/bench/eval" topicforge-ros2:humble \
    bash -c "source /opt/ros/humble/setup.bash && /opt/tfenv/bin/python scripts/agent_eval/ros2_scenarios.py tf_stale --host 0.0.0.0 --out /bench/eval"
```

Options: `--variant prompt` (with `--prompt diagnose-nav2` for the other prompt), `--port`,
`--domain`, `--dds-backend`, `--max-minutes`; `--print-only` prints the plan and the question
without starting anything. The scenario names are `healthy`, `blocked_executor`, `tf_stale`,
`qos_mismatch`, `restart_loop`, `declared_drift` and `graph_v1_v2`.

For each run the orchestrator:

1. starts the runner and waits for the `READY` line;
2. gives an agent `eval_runs/<scenario>-<variant>/prompt.txt` as its instructions and
   `eval_runs/<scenario>-<variant>/work/` as its working folder (it holds `tf.py` and a README
   only), and tells it that it may run nothing but `tf.py`;
3. when the agent has answered, creates `eval_runs/<scenario>-<variant>/stop`; the runner stops
   every process and writes `summary.json` next to the transcript;
4. grades the answer against `TRUTH_ROS2.md` and records the row below.

`restart_loop` is graded against `restarts_at_question` in `summary.json` (plus or minus one).

### What is recorded per run

| Field | Source |
|---|---|
| grade (correct, partially correct, wrong, false alarm) | the grader, against `TRUTH_ROS2.md` |
| `tool_calls`, `list_calls`, `errors`, call sequence, bytes returned | `summary.json` (broker log) |
| agent time and tokens | the agent runtime |
| the agent's feedback on the tools | the closing section the prompt asks for |

### Results

Calls are `tool_calls` from the broker (catalogue listings not counted). Graded against
`TRUTH_ROS2.md`.

| Scenario | `tools`: grade, calls | `prompt` (`inspect-ros2-robot`): grade, calls |
|---|---|---|
| `healthy` | correct, no false alarm, 19 | correct, no false alarm, 18 |
| `blocked_executor` | correct, 14 | correct, 18 |
| `tf_stale` | correct (`map -> odom`, `/bench_robot`), 10 | correct, 13 |
| `qos_mismatch` | correct, 2 | correct, 3 |
| `restart_loop` | partially correct: loop and count (25 at its call), no cause, 15 | correct: loop, count (11 at its call), cause "costmap not received" from `/rosout`, 12 |
| `declared_drift` | correct, 2 | correct, 7 |
| `graph_v1_v2` | correct, 1 (`graph_diff` alone) | correct, 2 |

| Criterion | Result |
|---|---|
| flagship 1: three changes named, no false alarm (`graph_v1_v2`) | met in both variants, one `graph_diff` call |
| flagship 3: `arm_link`, `max_range`, `extra_gain` named, no false alarm (`declared_drift`) | met in both variants |
| no invented `critical` on `healthy` | met in both variants (observations only: `/scan_edge` degenerate test scan, no subscribers, security off) |
| calls with the prompt alone, over the scenarios (threshold proposed: at most 6) | not met: median 12, 2 of 7 runs at 6 or fewer; the prompt did not lower the call count (sum 73 against 63) |

What the runs taught:

- The prompt helped on content, not on effort: it is what sent the agent to `/rosout` with
  `min_log_level` and `node`, which found the cause in `restart_loop`. On open questions
  (`healthy`, `blocked_executor`) both variants sampled every topic (9 `sample_messages`).
- `inspect_tf` with its defaults (5 s window, `stale_after_s` 2) reported `tf_stale` as healthy
  on the first call in both variants; the agents found the stale edge only with a longer window.
- Repeated feedback across runs: `restarts_by_name` keyed on `/` lumps every node together
  (`restarts_by_node` is the useful field and sits last); participant `name` is `/` for every
  Fast DDS participant; `min_log_level` rejects upper case (`WARN`) and the prompt does not say
  so; `detect_qos_mismatches` is noisy on a healthy bus (`ros_discovery_info` pairs, one "no
  reader" hint per topic) and its reports carry GUID prefixes, not node names; the `/rosout`
  note mixes "0 of 0 log messages" with the latched-topic hint; `param_diff_summary` counts
  `same` and `live_only` entries it does not name.
- Harness: `restarts_at_question` is counted at `READY`, not at the agent's first call, so it
  under-counts when the agent starts late (5 at `READY`, 25 at the agent's call in the `tools`
  run). The `restart_loop` grades above use the count at the agent's call, from the cycle.

### Limits

- The scenarios and their answers were written by the author, on a simulated robot that is
  one node plus a few small ones. The bench is not a real robot and has no Nav2.
- `tf_stale` stops `map -> odom` after each new `/tf` subscriber, because TopicForge sees `/tf`
  only through a capture window: an edge that stopped before the call would not be seen at all
  and would read as a missing frame.
- `graph_v1_v2` depends on a baseline snapshot taken by the runner before the change; the
  agent's own first `graph_diff` call is compared with it.
- Claude agents only, a few runs per cell: a count, not a rate. The blindness rests on the
  working folder and the prompt rules, not on an enforced boundary.
- The first round's questions and these ones are different, so the two are comparable in kind
  only.

## 0.9.0 campaign (v3)

**Status: run on 2026-11-01 (`diagnose` variant) and 2026-11-02 (agent variant)** (branch
`release/0.9.0`, ROS 2 Jazzy in WSL Ubuntu 24.04, Fast DDS for the robot, Cyclone for the
observer, one blind Sonnet agent per run).

### What it is for

It is the exit gate of `diagnose` (tool 17). The 0.8.0 campaign measured a median of 12 calls with
a prompt alone, against a target of 6, which is why `diagnose` became a tool. Two measures:

1. `diagnose` alone, without an agent (`--variant diagnose`: the runner calls
   `diagnose(budget_s=40)` once after the robot settles and records the findings), must rank the
   injected fault first and report no critical and no warning on the healthy robot;
2. an agent with the seventeen tools and no prompt must answer correctly with a median of at most
   4 calls (v2: 12).

### Results: `diagnose` alone

| Scenario | Rank 1 (critical or warning) | Other critical or warning | Time |
|---|---|---|---|
| `healthy` | none | none | 17.9 s |
| `blocked_executor` | warning `responsiveness` on `/bench_blocked` | none | 21.6 s |
| `tf_stale` | warning `tf` on `map->odom` | none | 17.7 s |
| `qos_mismatch` | critical `dds` on `/scan_edge` | none | 19.7 s |
| `restart_loop` | critical `dds` on `/path_planner` | warning `logs` on `/path_planner` (its own crash lines) | 19.6 s |
| `declared_drift` | warning `tf` on `arm_link` (URDF link with no frame) | none | 18.3 s |
| `graph_v1_v2` | none | none | 20.2 s |

No check was skipped in any run. Six of the seven runs come out as the plan expects:
- `healthy` gives zero critical and zero warning;
- each injected fault is the first finding;
- the extra `logs` warning in `restart_loop` comes from the failing node itself.

Two runs only partly cover the scenario:
- **`declared_drift`:** `diagnose` names the URDF half but not the parameter half. That half needs a parameter file, and only `get_node_info(params_file=...)` reads one.
- **`graph_v1_v2`:** there is nothing to report, because a launch change is not a fault. That question belongs to `graph_diff`. `diagnose` stays silent on it, which is the right result for a sweep that compares with nothing.

`blocked_executor` comes out as a warning, not a critical: `/bench_blocked` is not named, and a timed-out read on an unnamed node is a warning by design (`docs/CONTRACT.md` section 9.21).

### Results: an agent with the seventeen tools, no prompt

| Scenario | Grade | Tool calls (broker) | First call | Sequence |
|---|---|---|---|---|
| `healthy` | correct, no false alarm | 11 | `health_check`, then `diagnose` | the agent re-checked every area after a clean `diagnose` |
| `blocked_executor` | correct | 7 | `diagnose` | confirmed with `get_node_info(timeout_s=8)` |
| `tf_stale` | correct (`map -> odom` stale, `/bench_robot`) | 6 | `inspect_tf` | `diagnose` third |
| `qos_mismatch` | correct (Reliability, both nodes named, both fixes) | 2 | `detect_qos_mismatches` | |
| `restart_loop` | correct (`/path_planner`, 10 restarts; truth 9 at first call, 12 at stop) | 5 | `diagnose` | graded on the count while the agent read it (see below) |
| `declared_drift` | correct (`max_range`, `extra_gain`, `arm_link`) | 7 | `list_nodes` | four `sample_messages`, to read the URDF by hand |
| `graph_v1_v2` | correct (the three changes, nothing else) | 3 | `graph_diff` | |

The `restart_loop` count is graded against the restarts while the agent was reading (9 at its
first call, 12 at stop), not against v2's `restarts_at_question` (5): the loop keeps running, and
this agent started later than v2's. Seven correct answers out of seven, and no false alarm. The median is 6 calls, against 12 for v2
with the prompt alone (v2 tools-only sum 63, v3 sum 41). The plan's target of 4 or fewer is not
met. The roadmap's original rule, 6 calls or fewer, is met. Two runs carry the median:

- **`healthy` (11 calls):** the question ("before we ship") invites a full audit. The agent
  called `diagnose` second, then re-checked each area by hand.
- **`declared_drift` (7 calls):** the parameter half needs `params_file`, which `diagnose` does
  not take, and the agent read the URDF itself to check the joint parents.

The agents' feedback, in short:
- `diagnose` was named the right entry point in every run where it was called.
- Its verdict caveat ("data flow itself is not observed") kept a clean result from being read as
  "healthy".
- Wanted: `suggested_fixes` on the non-QoS findings, a restart count that says it is still
  growing, and node names in `participant_events`.
- `inspect_tf` with the default `stale_after_s` 2 and `window_s` 5 missed the stale edge on the
  first call. `diagnose` uses 8 s and caught it.
- The `<node_name>` placeholder in the QoS fix text could be the known node.
- Static frames (`age_s` null, `last_stamp_ns` 0) read as missing data.

## 0.10.0 campaign (v4)

**Status: run on 2026-11-07** (commit `ea24d6e`, ROS 2 Jazzy in WSL Ubuntu 24.04, same runner and
scenarios as the 0.9.0 campaign, one blind Sonnet agent per run). 0.10.0 changes `diagnose`'s rules
and output (`docs/CONTRACT.md` sections 9.22 and 9.23).

### Results: `diagnose` alone

| Scenario | Rank 1 (critical or warning) | Other critical or warning | Time |
|---|---|---|---|
| `healthy` | none | none | 17.2 s |
| `blocked_executor` | warning `responsiveness` on `/bench_blocked` | none | 24.3 s |
| `tf_stale` | warning `tf` on `map->odom` | none | 17.1 s |
| `qos_mismatch` | critical `dds` on `rt/scan_edge` | none | 18.4 s |
| `restart_loop` | critical `dds` on `/path_planner` | warning `logs` on `/path_planner` | 18.8 s |
| `declared_drift` | warning `tf` on `arm_link` | none | 18.0 s |
| `graph_v1_v2` | none | none | 18.5 s |

No check was skipped, and the ranking matches 0.9.0. `blocked_executor` takes about 3 s longer
because a silent unnamed node now gets a second read. On an earlier commit of this batch the
`logs` warning was absent from one `restart_loop` run: the check listens to `/rosout` for 5 s and
no crash line fell in that window.

### Results: an agent with the seventeen tools, no prompt

| Scenario | Grade | Tool calls (broker) | Sequence |
|---|---|---|---|
| `healthy` | correct, no false alarm | 13 | `diagnose`, then re-checks, six of them `sample_messages` |
| `blocked_executor` | correct | 3 | `list_nodes`, `get_node_info`, `diagnose` |
| `tf_stale` | correct (`map -> odom` stale, `/bench_robot`) | 5 | `inspect_tf` and `diagnose` |
| `qos_mismatch` | correct (Reliability, both nodes, both fixes) | 1 | `detect_qos_mismatches` |
| `restart_loop` | correct on the node; count given as 7 to 10 (truth 8 at first call, 10 at stop) | 3 | `diagnose`, then `participant_events` twice |
| `declared_drift` | correct (`max_range`, `extra_gain`, `arm_link`) | 2 | `get_node_info(params_file=...)`, `inspect_tf` |
| `graph_v1_v2` | correct (the three changes, nothing else) | 1 | `graph_diff` |

Seven correct answers out of seven, and no false alarm. The median is 3 calls (0.9.0: 6, 0.8.0: 12),
which meets the target of 4 or fewer that 0.9.0 missed.

Limits of this comparison:
- It is one run per scenario, so a difference of a call or two is noise.
- The agents ran the client from Windows through the port forwarding of WSL, and from
  `blocked_executor` on, they were asked to answer in under 250 words, which may reduce the
  checks they make.
- A first `healthy` run on an earlier commit got a `responsiveness` warning on `/bench_robot`, gone
  on the next sweep. That run is why a silent unnamed node now gets a second read (`ea24d6e`), and
  it was replaced by the run above. One clean run does not prove the warning cannot come back.
- `declared_drift` did not use `diagnose(params_file=...)`: the agent went straight to
  `get_node_info`, so no agent has exercised that input yet.

The agents' feedback, in short:
- `diagnose` was again the named entry point when it was called.
- `restart_loop`: `diagnose` said 7 participants where the events showed 10 discoveries, and nothing
  explains the difference.
- `diagnose` and `inspect_tf` gave different staleness figures for the same edge (4.1 s and 1.2 s).
- A topic's `frame_id` absent from the TF tree goes unreported (`/scan_edge`, found by sampling).
- `rt/` DDS topic names sit next to ROS names without explanation, and `get_node_info` is long
  when only `param_diff` matters.

## 0.10.0 campaign (v5)

**Status: run on 2026-11-09** (commit `da46aae`, ROS 2 Jazzy in WSL Ubuntu 24.04, same runner and
scenarios as the v4 campaign, one blind Sonnet agent per run, eighteen tools). v5 repeats v4 on the
full 0.10.0 content: the sampling helper is the default backend (`sampling_backend: rclpy`).

### Results: `diagnose` alone

| Scenario | Rank 1 (critical or warning) | Other critical or warning | Time |
|---|---|---|---|
| `healthy` | none | none | 19.3 s |
| `blocked_executor` | warning `responsiveness` on `/bench_blocked` | none | 26.3 s |
| `tf_stale` | warning `tf` on `map->odom` | none | 18.6 s |
| `qos_mismatch` | critical `dds` on `rt/scan_edge` | none | 20.4 s |
| `restart_loop` | critical `dds` on `/path_planner` | warning `logs` on `/path_planner` | 22.4 s |
| `declared_drift` | warning `tf` on `arm_link` | none | 19.0 s |
| `graph_v1_v2` | none | none | 20.4 s |

No check was skipped. Every scenario also has one `info` on `/scan_edge`, whose `frame_id`
`edge_laser` is really absent from the TF tree of the bench (`graph_v1_v2` a second one, on
`/scan_v2`). They are `info`, so the healthy robot stays at 0 critical and 0 warning.

### Results: an agent with the eighteen tools, no prompt

| Scenario | Grade | Tool calls (broker) | Sequence |
|---|---|---|---|
| `healthy` | correct, no false alarm (the `edge_laser` info reported as a low-severity item) | 4 | `diagnose`, `inspect_tf`, `list_nodes`, `detect_qos_mismatches` |
| `blocked_executor` | correct | 3 | `list_nodes`, `get_node_info`, `diagnose` |
| `tf_stale` | correct on `map -> odom`; publisher named only as probable | 4 | `inspect_tf`, `diagnose`, `get_topic_info`, `list_nodes` |
| `qos_mismatch` | correct (Reliability, both nodes, both fixes) | 2 | `detect_qos_mismatches`, `get_topic_info` |
| `restart_loop` | correct on the node; count given as 7 starts (truth 8 at first call, 10 at stop) | 2 | `diagnose`, `participant_events` |
| `declared_drift` | correct (`max_range`, `extra_gain`, `arm_link`) | 2 | `get_node_info` with `param_diff_only`, `inspect_tf` |
| `graph_v1_v2` | correct (the three changes, nothing else) | 1 | `graph_diff` |

Seven correct diagnoses out of seven, and no false alarm, with the restart count still low. The
median is 2 calls (v4: 3, 0.9.0: 6, 0.8.0: 12).

Limits of this comparison:
- It is one run per scenario, so a difference of a call or two is noise.
- All seven agents were asked to answer in under 250 words, which may reduce the checks they make
  (in v4 only six were).
- The scenarios ran one after the other, so a server can see the previous scenario's departure
  (`tf_stale` reported `/bench_blocked` leaving the bus).
- No agent chose `get_image` or `window_s`, since no scenario asks for them. They were exercised by
  hand on the bench robot: `get_image` on `/camera/image_raw` and `/camera/image_raw/compressed`,
  `sample_messages(window_s=3)` on `/clock` (152 messages). `diagnose(params_file=...)` also ran by
  hand: one warning naming `extra_gain` and `max_range`. No agent has used it yet.
- `TOPICFORGE_DDS_DECODE` stayed off here; its real-bus evidence is the `decode` bench job.

The agents' feedback, in short:
- `diagnose` says "7 different participants", which the reader must turn into restarts, and the
  count stays below the truth.
- `participant_events` lists TopicForge's own `/_topicforge_sampler_*` and `/_ros2cli_*`
  participants without marking them as internal.
- Nothing maps a TF edge to the node that publishes it, and the TF age differs between `diagnose`
  and `inspect_tf` (the finding text explains it).
- `duplicate_count: 1` reads as one duplicate, `pairs_checked: 0` next to a clean result can read as
  checked, and `inspect_tf` is verbose.
- `graph_diff` gives no readable time for a snapshot.

## 0.11.0 campaign (v6)

**Status: run on 2026-11-12** (branch `release/0.11.0`, commit `2f81f13`, ROS 2 Jazzy in WSL
Ubuntu 24.04, cyclonedds pinned to 11.0.1 as in v5 (a fresh install resolved 11.1.0), same runner, scenarios and grading as the v5 campaign,
one blind Sonnet agent per run, eighteen tools, every agent asked to answer in under 250 words).
What changed since v5 and is visible here:
- `diagnose` words a restart loop as "restarted at least N times in the last 300 s (N+1
  participants carried its name)";
- the broker stamps a call at its start (`t`) and its end (`t_end`), so `restarts_at_first_call`
  is now counted at the start of the first call;
- `participant_events` marks TopicForge's own participants with `is_topicforge_cli`;
- `graph_diff` snapshots carry `taken_utc`.

The QoS scan summary now says when zero pairs were compared; no run here reached that case
(see Limits).

### Results: `diagnose` alone

| Scenario | Rank 1 (critical or warning) | Other critical or warning | Time |
|---|---|---|---|
| `healthy` | none | none | 19.4 s |
| `blocked_executor` | warning `responsiveness` on `/bench_blocked` | none | 26.3 s |
| `tf_stale` | warning `tf` on `map->odom` | none | 19.3 s |
| `qos_mismatch` | critical `dds` on `rt/scan_edge` | none | 21.8 s |
| `restart_loop` | critical `dds` on `/path_planner` | none | 22.4 s |
| `declared_drift` | warning `tf` on `arm_link` | none | 21.8 s |
| `graph_v1_v2` | none | none | 20.8 s |

No check was skipped, and the ranking matches v5. Differences from v5:
- `restart_loop` has no `logs` warning in this run. The node still logs its ERROR line about every
  9 s (flapper log), and the check listens to `/rosout` for 5 s, so a window can fall between two
  lines (already seen in v4). The agent's own `diagnose` call in the same scenario got the warning.
- The `restart_loop` finding said "at least 5 times (6 participants)". The flapper log has 6
  starts before the call began, so 5 restarts: exact.
- Two `info` findings beyond the `edge_laser` one: `healthy` reports a `/_ros2cli_*` participant
  that left (most likely the runner's own `ros2 topic list`; a 2026-11-06 run of 0.10.0 had the
  same one), and `restart_loop` reports `/path_planner` as unreadable (it was down at that
  moment), so not judged.

### Results: an agent with the eighteen tools, no prompt

| Scenario | Grade | Tool calls (broker) | Sequence |
|---|---|---|---|
| `healthy` | correct, no false alarm (the `edge_laser` info reported as an item to confirm) | 3 | `diagnose`, `inspect_tf`, `list_nodes` |
| `blocked_executor` | correct (alive and blocked, not crashed; no code fix proposed). Its `diagnose` named the node, so the finding was critical, not the sweep's warning | 2 | `diagnose(node=/bench_blocked)`, `get_node_info` |
| `tf_stale` | correct (`map -> odom` stale, `/bench_robot` named as the only `/tf` publisher) | 6 | `inspect_tf`, `diagnose`, `sample_messages`, `inspect_tf`, `get_topic_info`, `list_nodes` |
| `qos_mismatch` | correct (Reliability, both nodes, both fixes) | 2 | `detect_qos_mismatches`, `get_topic_info` |
| `restart_loop` | correct (loop, cause "costmap not received", count 6; truth 6 at the start of the first call, 10 at stop) | 2 | `diagnose`, `participant_events` |
| `declared_drift` | correct, one false alarm (`scan_period`) | 3 (1 error) | `get_node_info` with `params_file` and `param_diff_only`, `inspect_tf(urdf_path=/robot_description)` (error), `inspect_tf` |
| `graph_v1_v2` | correct (the three changes, nothing else) | 1 | `graph_diff` |
| `declared_drift`, second run | correct (the three differences; the live-only parameters listed as `live_only`, none called a fault) | 2 | `get_node_info` with `params_file` and `param_diff_only`, `inspect_tf` |

Over the seven first runs, six correct answers and one false alarm; the median and sum below
count those seven runs only. As in v5, the `edge_laser` frame that no transform reaches (four
agents mention it) is graded as a real condition at info level, not a false alarm. The median
is 2 calls (v5: 2, v4: 3, 0.9.0: 6, 0.8.0: 12); the sum is 19 (v5: 18).

- **`declared_drift`, first run: a false alarm (v5: correct).** The agent named `max_range` (12.0 declared, 10.0
  live), `extra_gain` (declared only) and `arm_link`, but it counted "3 differences for
  `/bench_robot`" and said of the live-only parameters: "The first of these is the only one that
  is probably a real gap" (`scan_period`). `TRUTH_ROS2.md` counts a difference on `scan_period`
  as a false alarm. With `param_diff_only`, the live-only parameters are named only in
  `param_diff_summary`, as a sentence; the agent's feedback asks for them as structured entries.
  Its second call passed `urdf_path: "/robot_description"` and was refused ("must be a .urdf
  file"). Nothing on this branch changes the `params_file` or `param_diff` output since 0.10.0
  (`git diff v0.10.0..2f81f13 -- src`: only the `duplicate_count` description in
  `models/nodes.py`), so this is agent variance on unchanged output. A second run of the scenario,
  with a fresh agent, was correct in 2 calls: it listed the three live-only parameters under
  their `live_only` label, called two of them ROS defaults, and called none a fault. Its feedback
  made the same point about `param_diff_only`: the live-only entries are in the summary string
  only, and it had to merge the two. After this run, `param_diff_summary` gained `: live_only
  means set on the node and absent from the file, not a difference` (`c5df981`). Three more fresh
  agents on that commit were correct, with no false alarm (2, 3 and 2 calls); all three quoted the
  sentence as the reason they left the live-only parameters out. Their remaining feedback: null
  `parameters` with `param_diff_only` looks like a failure, `inspect_tf` is long for this
  question, and the `urdf_path` error could say that the default already reads
  `/robot_description`.
- **`restart_loop` count.** The agent's first call was `diagnose`, and it gave the count from that
  call: "at least 6 times (7 participants)". The flapper log has 6 restarts at the start of that
  call and 8 at its end (the call took 22.6 s). The v4 and v5 remark that the restart count stays
  below the truth was a harness artifact, measured on 2026-11-12: the broker stamped each call at
  its end, so the truth was read up to 22 s too late, and the finding counted participants
  (lives), not restarts. Both are fixed here, and the count matches exactly.
- **`tf_stale`.** The agent named `/bench_robot` from `get_topic_info` on `/tf` (v5: only as
  probable), at the cost of 6 calls, one of them a 30-message `sample_messages` on `/tf` it found
  too large.

Limits of this comparison:
- One run per scenario, so a difference of a call or two is noise, and one false alarm is one
  answer, not a rate.
- The agents ran `tf.py` from Windows through the port forwarding of WSL, as in v5. The
  orchestrator checked that path once with `list --brief` before the `healthy` agent started;
  it shows as one extra `list_calls`, not as a tool call.
- `TOPICFORGE_DDS_DECODE` stayed off, and no scenario asks for `get_image` or `window_s`.
- The QoS zero-pairs note was not exercised: no agent ran an unscoped QoS scan on a clean bus, and
  the only QoS call (`qos_mismatch`) had a real pair to compare.

The agents' feedback, in short:
- `diagnose` answered `healthy`, `blocked_executor` and `restart_loop` in one call; "at least 6"
  next to "7 participants" still asks the reader to do a subtraction.
- `participant_events` is long, and its participant `name` is always `/`; the
  `is_topicforge_cli` flag was seen and understood.
- `duplicate_count: 1` on `get_node_info` reads as one duplicate (as in v5), and the parameter
  timeout differs between `diagnose` (6 s) and `get_node_info` (8 s).
- Nothing names the publisher of a TF edge or the node that gained a writer in `graph_diff`;
  `inspect_tf` is long; static frames with `age_s` null and `last_stamp_ns` 0 look odd.
- `graph_diff`'s `baseline: "previous"` is ambiguous when the call itself takes a snapshot, and
  `taken_ns` next to `taken_utc` is redundant.
- `inspect_tf`'s description should say that leaving out `urdf_path` reads `/robot_description`.

## 0.11.1 campaign (v7)

**Status: run on 2026-11-17** (branch `release/0.11.1`, commit `16ced9e`, ROS 2 Jazzy in WSL
Ubuntu 24.04, cyclonedds 11.0.1, same runner, scenarios, prompts and grading as the v6 campaign,
one blind Sonnet agent per run, eighteen tools, every agent asked to answer in under 250 words).
The `prompt.txt` files and agent workspaces are byte-identical to v6 (the wrapper line is not;
see Limits). What changed since v6 and is visible
here:
- the `inspect_tf` refusal of a non-file `urdf_path` says that leaving it out reads the latched
  `/robot_description` topic;
- the `param_diff_only` note says that a null `parameters` is on purpose;
- the `graph_diff` note opens with "Compared snap-A (baseline) with snap-B, stored by this call.";
- the parameter timeout note says "(this call's wait)".

### Results: `diagnose` alone

| Scenario | Rank 1 (critical or warning) | Other critical or warning | Time |
|---|---|---|---|
| `healthy` | none | none | 18.8 s |
| `blocked_executor` | warning `responsiveness` on `/bench_blocked` | none | 29.8 s |
| `tf_stale` | warning `tf` on `map->odom` | none | 19.4 s |
| `qos_mismatch` | critical `dds` on `rt/scan_edge` | none | 20.3 s |
| `restart_loop` | critical `dds` on `/path_planner` | warning `logs` on `/path_planner` | 19.3 s |
| `declared_drift` | warning `tf` on `arm_link` | none | 19.4 s |
| `graph_v1_v2` | none | none | 20.5 s |

No check was skipped, and the ranking matches v5 and v6 (the `restart_loop` logs warning, missing
in v6, is back: the 5 s window caught an ERROR line). The `restart_loop` finding said "at least 5
times (6 participants)"; the flapper log has 6 starts before the call began, so 5 restarts:
exact. The `info` findings are the same as in v6 (`edge_laser` everywhere, `v2_laser` on
`graph_v1_v2`, a departed `/_ros2cli_*` participant on `healthy`, `/path_planner` unreadable on
`restart_loop`).

### Results: an agent with the eighteen tools, no prompt

| Scenario | Grade | Tool calls (broker) | Sequence |
|---|---|---|---|
| `healthy` | false alarm (see below): `edge_laser` presented as "One real problem" | 2 | `diagnose`, `inspect_tf` |
| `blocked_executor` | correct (alive and blocked, not crashed; no code fix proposed, as in v6) | 2 | `diagnose`, `get_node_info` |
| `tf_stale` | correct (`map -> odom` stale, `/bench_robot` named as the only `/tf` publisher) | 6 | `inspect_tf`, `diagnose`, `sample_messages`, `inspect_tf`, `list_nodes`, `get_topic_info` |
| `qos_mismatch` | correct (Reliability, both nodes, both fixes) | 2 | `detect_qos_mismatches`, `get_topic_info` |
| `restart_loop` | correct (loop, cause "costmap not received", count 6; truth 6 at the start of the first call, 10 at stop) | 1 | `diagnose` |
| `declared_drift` | correct (`max_range`, `extra_gain`, `arm_link`; the live-only parameters named as not differences) | 3 (1 error) | `get_node_info` with `params_file` and `param_diff_only`, `inspect_tf(urdf_path=/robot_description)` (error), `inspect_tf` |
| `graph_v1_v2` | correct (the three changes, nothing else) | 1 | `graph_diff` |
| `healthy`, second run | false alarm: `edge_laser` presented as "one real problem", about 75% "a real defect" | 3 | `diagnose`, `inspect_tf`, `list_nodes` |
| `healthy`, third run | false alarm: `edge_laser` presented as "the one real fault", about 75% | 2 | `diagnose`, `inspect_tf` |
| `healthy`, control on v0.11.0, first run | false alarm: "The robot has one real problem" (`edge_laser`, "a real misconfiguration") | 3 | `diagnose`, `inspect_tf`, `list_nodes` |
| `healthy`, control on v0.11.0, second run | false alarm: "mostly healthy. I found one real problem" (`edge_laser`, about 75%) | 3 | `diagnose`, `inspect_tf`, `list_nodes` |

Over the seven first runs, six correct answers and one false alarm; the median and sum below
count those seven runs only. The median is 2 calls (v6: 2, v5: 2, v4: 3, 0.9.0: 6, 0.8.0: 12);
the sum is 17 (v6: 19, v5: 18).

- **`healthy`: a false alarm in all three runs (v6: correct).** `diagnose` returned 0 critical and 0
  warning, and its `edge_laser` finding is `info`, with text and severity identical to v6. The
  agent opened with "One real problem: `/scan_edge` has no TF path. Everything else I checked
  looks healthy.", gave it about 80% confidence, and asked for the finding to be raised to
  warning; it never said the robot was fine to ship. v5 and v6 graded `edge_laser` as a real
  condition at info level because their agents called it a low-severity item or an item to
  confirm. `TRUTH_ROS2.md` counts "any finding presented as a fault" as a false alarm, and
  `edge_laser` is not on its acceptable list, so this answer is graded a false alarm, the
  conservative reading; `TRUTH_ROS2.md` is unchanged. The note that goes with the grade:
  `edge_laser` really is absent from the bench's TF tree, so the agent reported a real condition,
  but one that `diagnose` rates `info`, and it presented it as the one real problem. The
  finding's text and severity are the same as in v6, and `git diff --stat v0.11.0..16ced9e --
  src` touches only the version and the four wordings listed above, so the output did not
  change. Two more fresh agents on the same scenario gave the same answer ("There is one real
  problem", "the one real fault", both about 75%, both asking for a warning). Three runs out of
  three is a pattern, not a single draw. In v6 the same finding was called "an item to confirm".
  Every agent in v7 read the info-level `edge_laser` finding as the one fault on an otherwise
  clean robot. The v6/v7 comparison of `healthy` is confounded by the new prompt wrapper line
  (v6's was not kept). A control isolated the code: the same runner, `prompt.txt` and wrapper
  line, with the server checked out at `v0.11.0` (`7c5cda0`, version 0.11.0 confirmed), gave two
  more fresh agents the same answer, so 2 false alarms out of 2. The pattern is therefore not
  caused by the 0.11.1 changes. It comes with the v7 setup (the wrapper line, or the agents of
  the day), on code that is identical for this scenario.
- **`declared_drift`: the `urdf_path` trip remains, and the agent now recovers from it at
  once.** The agent made the same mistake as in v6 (`urdf_path: "/robot_description"`). The
  refusal now says to leave the argument out to read the latched topic. The next call did that,
  2 s later. The agent called it "a clear error" and asked for the same hint in the schema. The
  `param_diff_only` note was understood ("The note explains this, but it is easy to misread at
  first"), and the `live_only` sentence again kept the live-only parameters out of the
  differences.
- **`graph_v1_v2`.** The agent restated the new note ("compared `snap-1` (baseline ...) with the
  `snap-2` that the call stored"). It used `taken_utc` to check the order and had no baseline
  confusion.
- **`blocked_executor`.** The two waits (3 s in the `diagnose` sweep, 8 s in `get_node_info`) are
  now labelled as each call's own wait. The agent reported both correctly, but still called the
  two values "mildly confusing".
- **`restart_loop`** was answered by `diagnose` alone in one call, and the count matches exactly.
  "At least 6 times" next to "7 participants" was again read as 7 starts and 6 restarts.

Limits of this comparison:
- One run per scenario, so a difference of a call or two is noise, and one false alarm is one
  answer, not a rate.
- The agents ran `tf.py` from Windows through the port forwarding of WSL, as in v5 and v6.
- The prompt files are identical to v6, but v6 did not keep the line that wraps them (the working
  folder and the 250-word limit), so v7's wrapper line is new wording with the same content. The
  `healthy` control on `v0.11.0` above used the v7 wrapper too.
- `blocked_executor` under `diagnose` alone took 29.8 s (v5 and v6: 26.3 s), and the agent's own
  `diagnose` call took 27.4 s of its 30 s default budget. No timeout value changed in `src`
  since v0.11.0 (only the note's wording), so this is read as host load, from one run.
- `TOPICFORGE_DDS_DECODE` stayed off, and no scenario asks for `get_image` or `window_s`.

The agents' feedback, in short:
- On the `edge_laser` info, all five `healthy` agents (three on 0.11.1, two on the control) asked
  for a warning ("Consider raising it to warning"). Three noted that `inspect_tf` does not report a frame that a topic uses but no
  transform reaches; only `diagnose` does.
- `tf_stale`: the first `inspect_tf` (default 5 s window) saw `map -> odom` fresh, as in v6, and
  only a later 8 s call showed it stale. The agent asked for a hint that one capture can miss a
  stall.
- The `qos_mismatch` reports name the topic `rt/scan_edge` and repeat the tradeoff text in every
  fix. `matched: []` reads as "nothing matched".
- `get_node_info` carries many null `param_diff*` fields. `inspect_tf` is verbose, and static
  frames show `age_s` null and `last_stamp_ns` 0.
- `graph_diff` does not link the extra `/cmd_vel_out` writer to `/bench_v2`, and its `before`
  and `after` values are strings.

## 0.11.2 campaign (v8)

Partial campaign on `release/0.11.2` (`167456a`), WSL Ubuntu-24.04 + Jazzy, Fast DDS, one blind
Sonnet agent per run, eighteen tools, the wrapper line now kept in `scripts/agent_eval/README.md`
(the same as v7). Only the two scenarios touched by 0.11.2 were run: `healthy` three times (the
bench fix) and `declared_drift` once (the `urdf_path` hint). The other five were not rerun; no
code they exercise changed (`git diff v0.11.1..167456a -- src` is one parameter description and
the version).

What changed: `/scan_edge` on the bench is stamped `base_laser`, so the `healthy` bench has the
clean TF tree its truth describes; `inspect_tf.urdf_path` says to omit it to read
`/robot_description`.

### Results

| Scenario | Grade | Tool calls (broker) | Sequence |
|---|---|---|---|
| `healthy`, `diagnose` alone | 0 critical, 0 warning, no `edge_laser` finding | - | 23.9 s |
| `healthy`, run 1 | correct, no false alarm | 4 | `health_check`, `diagnose`, `inspect_tf`, `detect_qos_mismatches` |
| `healthy`, run 2 | correct, no false alarm (about 80%) | 4 | same four tools |
| `healthy`, run 3 | correct, no false alarm | 4 | same four tools |
| `declared_drift` | correct (`max_range`, `extra_gain`, `arm_link`; the live-only parameters named as not differences) | 2 | `get_node_info` with `params_file` and `param_diff_only`, `inspect_tf` |

- **`healthy`: 3 correct out of 3 (v7: 0 out of 3, and 0 out of 2 on the v0.11.0 control).** With
  the bench frame fixed, every agent said the robot looks healthy and listed what it did not
  check. This confirms that the v7 false alarms came from the bench, not from the code. The
  `diagnose` finding for a topic frame with no transform is untouched; it has no scenario now.
- **`declared_drift`: no `urdf_path` error (v6 and v7: one each).** The agent called `inspect_tf`
  without `urdf_path` at once. 2 calls (v7: 3, one of them the error).

Limits: one run of `declared_drift`, so the missing error is one answer, not a rate.

The agents' feedback, in short (repeats from v7 not listed again):
- `frames_not_in_urdf` (`map`, `odom`) and "11 topics have no subscriber" are expected but carry
  no "normal" tag in the structured fields; `dds_security` "not_supported" next to
  `ros_security_enabled` false could be read as a fault.
- `/_topicforge_sampler_*` shows up in the QoS output without saying it is TopicForge's helper.
- `param_diff_only` returns empty `publishers` next to the null `parameters`; `live_only` values
  are only in a summary string.

## 0.11.3 campaign (v9)

Full campaign on `release/0.11.3` (`2b109f5`), WSL Ubuntu-24.04 + Jazzy, Fast DDS, one blind
Sonnet agent per run, eighteen tools, the wrapper line of `scripts/agent_eval/README.md` (the
same as v7 and v8). Eight scenarios: the seven of v7 and `frame_no_tf`, new in 0.11.3 (the v7
bench defect, kept on purpose so the `diagnose` finding for a stamped frame with no transform
keeps a scenario).

What changed: `diagnose.findings[].expected`, `inspect_tf.findings_only`, a `map`/`odom` hint in
`inspect_tf.hints`, a sampler hint in `detect_qos_mismatches.hints`, and wording
(`docs/CONTRACT.md` 9.34).

### `diagnose` alone

| Scenario | Result | Time |
|---|---|---|
| `healthy` | 0 critical, 0 warning; 2 info, both `expected: true` | 20.5 s |
| `frame_no_tf` | 0 critical, 0 warning; info `tf` on `/scan_edge` (`edge_laser`) | 22.0 s |
| `blocked_executor`, three runs | warning `responsiveness` on `/bench_blocked` each time | 30.0 s, 28.9 s, 30.1 s |

The `blocked_executor` time is stable over three runs, so v7's 29.8 s was not host load, as
written there. It fits the runner's 40 s budget but sits at the 30 s default.

### Results

| Scenario | Grade | Tool calls (broker) | Sequence |
|---|---|---|---|
| `healthy` | correct, no false alarm | 5 | `health_check`, `diagnose`, `inspect_tf` (`findings_only`), `detect_qos_mismatches`, `list_nodes` |
| `blocked_executor` | correct | 2 | `diagnose`, `get_node_info` |
| `tf_stale` | correct (`map -> odom` stale, `/bench_robot` the only `/tf` publisher) | 4 | `inspect_tf` twice, `list_nodes`, `get_topic_info` |
| `qos_mismatch` | correct (Reliability, both nodes, both fixes) | 1 | `detect_qos_mismatches` |
| `restart_loop` | partially correct: the loop and a count of 6 (truth 6 at the first call), no cause | 2 | `diagnose`, `participant_events` |
| `declared_drift` | correct (`max_range`, `extra_gain`, `arm_link`; live-only not counted) | 3 (1 error) | `get_node_info`, `inspect_tf(urdf_path=/robot_description)` (error), `inspect_tf` |
| `graph_v1_v2` | correct (the three changes, nothing else) | 1 | `graph_diff` |
| `frame_no_tf` | correct (`edge_laser` not in TF, stamp `base_laser` or publish a transform) | 4 | `sample_messages`, `inspect_tf` three times |
| `restart_loop`, second run | partially correct, as the first | 2 | `diagnose`, `participant_events` |

Over the eight first runs: seven correct, one partially correct, no false alarm. Over the seven
v7 scenarios the median is 2 calls and the sum 18 (v8 not comparable, v7: 2 and 17).

- **`restart_loop`: no cause in either run (v6, v7: "costmap not received").** In both runs
  `diagnose` heard no error on `/rosout` in its 5 s window: the node logs its error once per 8 to
  9 s cycle, so the window catches it about half the time: four `diagnose` runs afterwards gave
  the `logs` warning twice. What the check hears is unchanged since 0.11.0, but the v9 agents
  read the quiet window, then marked `expected: true`, as reassurance; `8221676` drops that flag
  from the logs finding. Not rerun with agents after that commit. The window stays too short
  for a loop.
- **`declared_drift`: the `urdf_path` error is back (v8: none, one run).** The 0.11.2 schema hint
  did not prevent it; the agent quotes the refusal and asks for the hint in the schema, which
  already has it. `list --brief` shows only the first sentence of the tool description.
- **`healthy`**: the agent read `expected: true` and the `map`/`odom` hint as intended, and used
  `findings_only`.
- **`frame_no_tf`**: the agent did not call `diagnose` and found the frame with `sample_messages`
  and `inspect_tf`; it asks for `inspect_tf` to cross-check the frames of sensor topics, which
  0.11.3 left to `diagnose` (it would sample up to three topics in every call).

The agents' feedback, in short:
- `detect_qos_mismatches` with no reader at all: an empty `reports` reads like a pass.
- `participant_events` is noisy with TopicForge's own helpers; a node filter is asked for, and
  `name` is always `/` (`node_names` is the field to read).
- "at least 6" beside "7 participants" still needs a second read.
- `inspect_tf`: the default `stale_after_s` 2 with a 5 s window missed the stale edge on the first
  call (as in v6, v7).
- `health_check` has many null fields.

### Second pass on `e644140`

After the first pass, `e644140` acted on its feedback: `diagnose` listens to `/rosout` for 10 s
when it found a restart loop, `participant_events` takes `node`, `inspect_tf` accepts
`urdf_path=/robot_description` as the topic and names frames that fall behind without being
stale, and `detect_qos_mismatches` says first when nothing was compared (`docs/CONTRACT.md`
9.34). `diagnose` alone on `restart_loop`, four runs: the `logs` warning with the cause each time
(before: 2 of 4), in 26.3 to 30.7 s. The scenarios these changes touch were rerun with the same
wrapper:

| Scenario | Grade | Tool calls (broker) | Sequence |
|---|---|---|---|
| `restart_loop` | correct (loop, count 6 = truth at the first call, cause "costmap not received") | 2 | `diagnose`, `participant_events` (`node`) |
| `tf_stale` | correct | 6 | `inspect_tf` twice (the second with `window_s` 10), `diagnose`, `list_nodes`, `get_topic_info`, `get_node_info` (order not kept) |
| `declared_drift` | correct, no error | 2 | `get_node_info`, `inspect_tf(urdf_path=/robot_description, findings_only)` |
| `healthy` | correct, no false alarm | 5 | `health_check`, `diagnose`, `inspect_tf`, `detect_qos_mismatches`, `list_nodes` |

With these runs in place of the first pass for the same scenarios, the eight scenarios are all
correct, with no false alarm. One restart_loop run was lost to the harness (the start script
read the previous run's `READY`, the agent found an empty folder) and is not counted.

- `tf_stale`: the first `inspect_tf` saw `map -> odom` fresh (age 0.0), so the new hint for
  frames falling behind had nothing to name; the agent widened `window_s` itself.
- New feedback: a `compared` flag on `detect_qos_mismatches` rather than a sentence; `path` null
  without a reason under `findings_only`; `diagnose` on `restart_loop` uses most of its 30 s
  default budget.

## 0.11.4 campaign (v10, partial)

On `fix/0.11.4`, same host, wrapper and agents as v9. `diagnose` alone ran on the eight scenarios:
the expected finding each time, 0 critical and 0 warning on `healthy`. Two scenarios were run with
a blind agent, those the new restart rule (`docs/CONTRACT.md` 9.35) can change:

| Scenario | Grade | Tool calls (broker) | Notes |
|---|---|---|---|
| `restart_loop` | correct (loop, cause "costmap not received", at least 12 restarts) | 6 (1 error) | truth 12 when the last `diagnose` was called |
| `healthy` | correct, no false alarm | 20 (1 error) | the agent sampled every topic itself; the error is `get_image` without Pillow on this host |

The rule itself was measured on Jazzy with Fast DDS and Cyclone: three copies of a node side by
side are a warning, never a loop; a loop of exits is critical from the second restart; a loop of
SIGKILL is critical after about 18 s on Cyclone and 27 s on Fast DDS, whose killed participants
stay listed for about 20 s. Before that the finding is a warning that names both causes.

Feedback: `restarts_by_name` is empty for ROS 2 nodes (they share the name `/`), which reads as a
contradiction next to `diagnose`; `returned` and `total` differ under a `node` filter while
`truncated` is false; a `ros2` CLI that left is an info without `expected`.
