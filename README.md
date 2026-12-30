# robot-mcp

MCP server for Xiaomi Mi Robot Vacuum (rockrobo.vacuum.v1) via Miio protocol.

```bash
docker compose up -d --build
```

MCP endpoint (streamable HTTP): `http://192.168.99.45:8000/mcp`

Tools: `vacuum_status`, `vacuum_info`, `vacuum_start`, `vacuum_pause`,
`vacuum_stop`, `vacuum_charge`, `vacuum_fan_speed`, `vacuum_raw`
(`params` is a dict or a list, e.g. `[0]` for `get_map_v1`).

The server keeps one Miio client (UDP 54321) for all calls: the vacuum
silently drops a request with an `id` it has seen in the last few minutes,
and python-miio starts every new client from `id=1`. Every client therefore
starts from its own stretch of ids, and a failed call is retried once with
a new client. If the vacuum still does not answer, tools return
`{"error": "No response from the device"}`.
