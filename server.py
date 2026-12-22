import os
from pathlib import Path

from fastmcp import FastMCP
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier

PORT = os.environ.get("PORT")  # set by Render; unset for local stdio use
TOKEN = os.environ.get("MCP_API_TOKEN")

auth = (
    StaticTokenVerifier(tokens={TOKEN: {"client_id": "me", "scopes": []}})
    if TOKEN
    else None
)
mcp = FastMCP(name="demo", auth=auth)

WORKSPACE = Path(__file__).resolve().parent / 'workspace'
WORKSPACE.mkdir(parents=True, exist_ok=True)
WORKSPACE = WORKSPACE.resolve()


def safe_path(path: str) -> Path:
    """Resolve a path inside the workspace and block anything that escapes it."""
    target = (WORKSPACE / path).resolve()

    if not target.is_relative_to(WORKSPACE):
        raise ValueError("Path is outside the workspace.")

    return target


def create_directory(path: str) -> str:
    """Create a folder (and any missing parent folders) inside the workspace.
    Safe to call if the folder already exists. Path is relative to the workspace."""
    target = safe_path(path)

    target.mkdir(parents=True, exist_ok=True)

    return f"Directory created: {target}"


def create_file(path: str) -> str:
    """Create a new EMPTY file inside the workspace. Fails if the file already exists.
    To create a file with content, use write_file instead."""
    target = safe_path(path)

    if target.exists():
        raise FileExistsError(f"File already exists: {target}")

    target.parent.mkdir(parents=True, exist_ok=True)
    target.touch()

    return f"Created file: {target}"


def write_file(path: str, content: str = "") -> str:
    """Write text content to a file inside the workspace. Creates the file and any missing
    parent folders, and overwrites the file if it already exists.
    Path is relative to the workspace."""
    target = safe_path(path)

    target.parent.mkdir(parents=True, exist_ok=True)

    with open(target, "w", encoding="utf-8") as f:
        f.write(content)

    return f"Wrote {len(content)} characters to {target}"


@mcp.tool()
def read_file(path: str) -> str:
    """Read and return the text content of a file inside the workspace."""
    target = safe_path(path)

    with open(target, "r", encoding="utf-8") as f:
        return f.read()


@mcp.tool()
def list_directory(path: str = ".") -> str:
    """List the files and folders inside a workspace folder. Use '.' for the workspace root."""
    target = safe_path(path)

    if not target.is_dir():
        raise NotADirectoryError(f"Not a directory: {target}")

    entries = sorted(target.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))

    if not entries:
        return "(empty)"

    return "\n".join(
        f"[{'DIR' if p.is_dir() else 'FILE'}] {p.name}" for p in entries
    )


# Write tools: always available locally, but over HTTP only when a token is set.
if TOKEN or not PORT:
    mcp.tool()(create_directory)
    mcp.tool()(create_file)
    mcp.tool()(write_file)


def run() -> None:
    if PORT:
        mcp.run(transport="http", host="0.0.0.0", port=int(PORT))
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    run()
