import os
import threading
import time
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
from mcp.server.fastmcp import FastMCP
from miio.vacuum import RoborockVacuum

VACUUM_IP = os.getenv("VACUUM_IP", "192.168.99.199")
VACUUM_TIMEOUT = int(os.getenv("VACUUM_TIMEOUT", "10"))

mcp = FastMCP("robot-vacuum", host="0.0.0.0", port=int(os.getenv("MCP_PORT", "8000")))

_lock = threading.Lock()
_client = None
_start_id = None

def vacuum():
    # The vacuum silently drops a request with an id it has seen in the last
    # few minutes, so every client starts from its own stretch of ids instead
    # of 1, and one client is reused for all calls to keep the ids increasing.
    global _client, _start_id
    if _client is None:
        if _start_id is None:
            _start_id = int(time.time()) % 8000 + 900
        else:
            _start_id += 300
        if _start_id > 9500:
            _start_id = 900
        _client = RoborockVacuum(
            VACUUM_IP,
            os.getenv("VACUUM_TOKEN", ""),
            start_id=_start_id,
            model=os.getenv("VACUUM_MODEL", "rockrobo.vacuum.v1"),
        )
        # this python-miio version has no timeout argument in the constructor
        _client._protocol._timeout = VACUUM_TIMEOUT
    return _client

def call(fn):
    global _client
    with _lock:
        # the library wraps the id back to 1 at 9999
        if _client is not None and _client._protocol.raw_id > 9700:
            _client = None
        for attempt in (0, 1):
            try:
                result = fn(vacuum())
                # the SDK sends a list without any text, so the client gets
                # an empty reply
                return {"result": result} if isinstance(result, list) else result
            except Exception as e:
                # a new client also means ids the vacuum has not seen yet
                _client = None
                if attempt:
                    return {"error": str(e), "ip": VACUUM_IP}

@mcp.tool()
def vacuum_status() -> dict:
    """Get vacuum status (battery, state, error, clean area/time)."""
    return call(lambda v: v.status())

@mcp.tool()
def vacuum_info() -> dict:
    """Get vacuum info (model, serial, version)."""
    return call(lambda v: v.info())

@mcp.tool()
def vacuum_start() -> dict:
    """Start / resume cleaning."""
    return call(lambda v: v.start())

@mcp.tool()
def vacuum_pause() -> dict:
    """Pause cleaning."""
    return call(lambda v: v.pause())

@mcp.tool()
def vacuum_stop() -> dict:
    """Stop cleaning."""
    return call(lambda v: v.stop())

@mcp.tool()
def vacuum_charge() -> dict:
    """Return to dock / charge (home)."""
    return call(lambda v: v.home())

@mcp.tool()
def vacuum_fan_speed(level: int) -> dict:
    """Set fan speed level."""
    return call(lambda v: v.set_fan_speed(level))

@mcp.tool()
def vacuum_raw(method: str, params: dict | list | None = None) -> dict:
    """Raw Miio command, e.g. get_status, get_prop, app_start, app_charge.
    params is a dict or a list (e.g. [0] for get_map_v1); omit for none."""
    return call(lambda v: v.send(method, params if params is not None else {}))

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
