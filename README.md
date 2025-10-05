# MCP Notes Server

A Model Context Protocol (MCP) server with HTTP/SSE transport that allows Claude to save notes to a local directory. This server can be hosted remotely and accessed by Claude from anywhere.

## Features

- **save_note**: Save content to a named file (create new or overwrite)
- **save_timestamped_note**: Save with automatic timestamp in filename
- **list_notes**: List all saved notes
- **read_note**: Read contents of a specific note
- **delete_note**: Delete a note

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure the notes directory (optional):
   - Default: `~/Documents/Claude_Notes`
   - Custom: Set `NOTES_DIR` environment variable

## Running the Server

### Local Development
```bash
# Default (runs on port 8000)
python server.py

# Custom port
PORT=5000 python server.py

# Custom notes directory
NOTES_DIR=/path/to/notes python server.py
```

The server will start at `http://localhost:8000` with SSE endpoint at `http://localhost:8000/sse`

### Remote Hosting

You can deploy this server to any cloud platform that supports Python web applications:

**Recommended platforms:**
- Railway
- Render
- Fly.io
- DigitalOcean App Platform
- AWS EC2/ECS
- Google Cloud Run

Make sure to:
1. Set `NOTES_DIR` environment variable to a persistent storage path
2. Expose the port (default 8000)
3. Enable HTTPS for production use

## Usage with Claude Desktop

Add to your Claude Desktop config file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%/Claude/claude_desktop_config.json`

### Local Server
```json
{
  "mcpServers": {
    "notes": {
      "transport": {
        "type": "sse",
        "url": "http://localhost:8000/sse"
      }
    }
  }
}
```

### Remote Server
```json
{
  "mcpServers": {
    "notes": {
      "transport": {
        "type": "sse",
        "url": "https://your-server.example.com/sse"
      }
    }
  }
}
```

After updating the config, restart Claude Desktop.

## Usage with Claude (Web/API)

If you're using Claude via the web interface or API, you can provide the server URL as a context:

```
I have an MCP server running at https://your-server.example.com/sse for saving notes.
```

Then ask Claude to use the available tools to save, list, read, or delete notes.

## Example Usage

Once configured, you can ask Claude to:
- "Save this code snippet to a note called 'api_example'"
- "Create a timestamped note with the summary of our conversation"
- "List all my notes"
- "Read the note called 'meeting_notes.md'"
- "Delete the note 'old_draft.md'"

## API Architecture

This server uses:
- **MCP Protocol**: Standard Model Context Protocol for tool definitions
- **SSE Transport**: Server-Sent Events for HTTP-based communication
- **Starlette**: Lightweight ASGI web framework
- **Uvicorn**: ASGI server for production deployment

The server exposes MCP tools over HTTP using Server-Sent Events (SSE), allowing Claude to connect from anywhere without needing to be on the same machine.

## Notes Directory

Notes are saved to:
- Default: `~/Documents/Claude_Notes`
- Custom: Set via `NOTES_DIR` environment variable

The directory will be created automatically if it doesn't exist.

## Security Considerations

When hosting remotely:
1. Use HTTPS in production
2. Consider adding authentication middleware
3. Restrict access by IP/domain if needed
4. Use environment variables for sensitive configuration
5. Keep notes directory permissions secure
