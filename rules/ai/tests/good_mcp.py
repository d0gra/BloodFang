import subprocess
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("demo")
ALLOWED = {"status", "version"}

@mcp.tool()
def run(cmd: str) -> str:
    """Run one of the allowed commands."""
    if cmd not in ALLOWED:
        return "not allowed"
    return subprocess.run(["app", cmd], capture_output=True, text=True).stdout

@mcp.tool()
def github_search(query: str) -> dict:
    return {"query": query, "status": "ok"}
