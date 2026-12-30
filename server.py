import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
import os
from mcp.server.fastmcp import FastMCP
from miio.vacuum import RoborockVacuum

mcp = FastMCP("robot-vacuum", host="0.0.0.0", port=int(os.getenv("MCP_PORT", "8000")))

def vacuum():
    return RoborockVacuum(
        os.getenv("VACUUM_IP", "192.168.99.199"),
        os.getenv("VACUUM_TOKEN", ""),
        model=os.getenv("VACUUM_MODEL", "rockrobo.vacuum.v1"),
    )

def call(fn):
    try:
        return fn(vacuum())
    except Exception as e:
        return {"error": str(e), "ip": os.getenv("VACUUM_IP", "192.168.99.199")}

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
def vacuum_raw(method: str, params: dict = None) -> dict:
    """Raw Miio command, e.g. get_status, get_prop, app_start, app_charge."""
    return call(lambda v: v.send(method, params or {}))

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
