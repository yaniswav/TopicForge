# TopicForge plugin for Claude

TopicForge is a read-only MCP server for ROS 2 and DDS. This plugin bundles the server with three short skills so Claude can inspect a robot stack and diagnose a DDS bus. It cannot publish, command a robot, or change QoS: the server has no write path.

## What is included

- MCP server `topicforge`, started with `uvx` from the `topicforge` package on PyPI (version pinned to 0.11.4). It exposes eighteen read-only tools: `health_check`, `list_topics`, `get_topic_info`, `list_nodes`, `get_node_info`, `sample_messages`, `analyze_bag`, `peek_bag_samples`, `list_participants`, `list_endpoints`, `detect_qos_mismatches`, `participant_events`, `peek_dds_samples`, `topic_metrics`, `inspect_tf`, `graph_diff`, `diagnose`, `get_image`. Pillow is installed next to it (`--with`), for raw camera images.
- Skill `diagnose-dds-bus`: what to call, and in which order, when nodes do not talk, a topic gets no data, or a node crashed or restarts.
- Skill `inspect-ros2-robot`: listing topics, sampling messages and reading bags, including large arrays and simulation time.
- Skill `diagnose-nav2`: the call order for a Nav2 stack that does not start, aborts goals or does not move the robot (lifecycle managers, bonds, goal status, TF, logs), and what TopicForge cannot see there.
- The server itself also offers the three procedures as MCP prompts (`diagnose-dds-bus`, `inspect-ros2-robot`, `diagnose-nav2`) and short server instructions, for clients that load MCP prompts instead of skills. The skills use output contract 2 (`health_check.contract_version` is 2, 0.7.0 and later).

## Requirements

- [`uv`](https://docs.astral.sh/uv/) on PATH, which provides `uvx`. The first start downloads the package and the Cyclone DDS binding, so it can take a little while.
- A local MCP server: it runs on your machine, in Claude Code and in Cowork sessions that run on your computer. It does not run in claude.ai chat.
- ROS 2 on PATH is optional. Without it, with the default `cyclone` backend, the server is DDS-only: `health_check` reports `mode: live` and `ros_backend: none`, the ROS 2 graph tools return an error, the DDS tools work and the bag tools read real files. Fixtures (a fictional demo robot) need `TOPICFORGE_MODE=mock`, or no `ros2` and no DDS backend (backend `mock`, or a Cyclone binding that cannot load).

## Install

From a marketplace, once the plugin is listed:

```
/plugin install topicforge
```

Meanwhile, from this repository (Claude Code):

```
claude plugin marketplace add yaniswav/TopicForge
claude plugin install topicforge@topicforge
```

Or load the folder for one session: `claude --plugin-dir ./plugin`.

## Configuration

Claude Code asks for two options when the plugin is enabled:

| Option | Default | Meaning |
| --- | --- | --- |
| `dds_backend` | `cyclone` | `cyclone` joins the DDS bus as a read-only participant. `mock` selects no DDS backend (fixtures are served only when `ros2` is not found either). `auto` picks the best available. |
| `dds_domain_id` | `0` | The one DDS domain observed (0 to 232). Fixed at startup. |

The server runs with `TOPICFORGE_MODE=auto`: live ROS 2 when `ros2` is on PATH; otherwise DDS-only, or fixtures when no DDS backend comes up. Cowork does not prompt for options and uses the defaults. To use other settings there, edit `.mcp.json`.

Without DDS, set `dds_backend` to `mock`, or use the standalone install `uvx topicforge`.

## Other clients (Agent Plugins)

This folder is also an [Agent Plugins](https://agent-plugins.org) 1.0.0 package, so Cursor and other compatible clients can load it: `plugin.json` is the manifest, `mcp.json` declares the server and `skills/` holds the three skills (shared with the Claude format above). The Claude files (`.claude-plugin/plugin.json`, `.mcp.json`) are left alone.

The Agent Plugins format has no user-configuration prompt, so `mcp.json` uses fixed defaults: `TOPICFORGE_MODE=auto`, `TOPICFORGE_DDS_BACKEND=cyclone`, `TOPICFORGE_DDS_DOMAIN_ID=0`. To change them, edit the `env` block of `mcp.json` in the installed copy (backend `mock` selects no DDS backend, `auto` picks the best available; domain 0 to 232, fixed at startup) and restart the server.

## Privacy

The server reads the local ROS 2 graph and the DDS discovery traffic on the machine and network it runs on, and returns the result to the Claude session. It makes no outbound network calls. Anonymous telemetry exists but is off by default and is not enabled by this plugin. See the main [README](https://github.com/yaniswav/TopicForge#telemetry) for the telemetry contract and [SECURITY.md](https://github.com/yaniswav/TopicForge/blob/main/SECURITY.md).

## Limits

TopicForge sees what DDS discovery announces. It cannot see whether data flows, a writer that is alive but silent, other DDS domains, or secured (DDS Security) endpoints. The skills tell Claude to say so.

## Links

- Project: https://github.com/yaniswav/TopicForge
- Site: https://topicforge.horizonvista.xyz
- Issues: https://github.com/yaniswav/TopicForge/issues
- License: MIT
