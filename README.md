# FileSystem MCP Server

A small [MCP](https://modelcontextprotocol.io) server built with FastMCP. It lets an MCP client create, read, write and list files inside one workspace folder, over stdio.

## Project structure

| File | Purpose |
|---|---|
| `server.py` | Server definition, path check and tools |
| `main.py` | Entry point, runs the server over stdio |
| `requirements.txt` | Dependencies |

## Requirements

- Python 3.10 or newer
- `fastmcp`

## Setup (Windows)

```powershell
cd C:\PythonFiles\Trails\FileSystem
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```powershell
python main.py
```

The server waits for an MCP client on stdin/stdout, so seeing no interactive prompt is normal.

## Connect a client

Example for Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "filesystem-demo": {
      "command": "C:\\PythonFiles\\Trails\\FileSystem\\.venv\\Scripts\\python.exe",
      "args": ["C:\\PythonFiles\\Trails\\FileSystem\\main.py"]
    }
  }
}
```

## Tools

All paths are relative to the workspace.

| Tool | Arguments | Behaviour |
|---|---|---|
| `create_directory` | `path` | Creates the folder and any missing parents |
| `create_file` | `path` | Creates an empty file, fails if it already exists |
| `write_file` | `path`, `content` | Writes UTF-8 text, **overwrites** existing files |
| `read_file` | `path` | Returns the file's text (UTF-8) |
| `list_directory` | `path` (default `.`) | Lists folders first, then files |

## Security

`safe_path()` resolves each path and rejects anything outside the workspace.

**Warning:** the workspace is currently the project folder itself, so a client can overwrite `server.py` or `main.py`. Use it only with clients you trust.

## Planned improvements

- Move the workspace to a separate `workspace/` subfolder
- Require an explicit flag to overwrite files
- Limit the size of files returned by `read_file`
- Pin the `fastmcp` version and extend `.gitignore`
