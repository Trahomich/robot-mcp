# robot-mcp

MCP server for Xiaomi Mi Robot Vacuum (rockrobo.vacuum.v1) via Miio protocol.

```bash
docker compose up -d
```

MCP endpoint (streamable HTTP): `http://192.168.99.45:8000/mcp`

Tools: `vacuum_status`, `vacuum_prop`, `vacuum_start`, `vacuum_pause`,
`vacuum_clean`, `vacuum_charge`, `vacuum_stop`, `vacuum_fan_speed`.

Note: the vacuum's Miio TCP 80 must be awake (not docked/sleeping);
otherwise tools return an error.
