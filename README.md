# MCP Notes Server

A Model Context Protocol (MCP) server that allows Claude to save its outputs as notes to a local directory.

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

## Usage with Claude Desktop

Add to your Claude Desktop config file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "notes": {
      "command": "python",
      "args": ["/Users/ritesh/Projects/mcp-fs/server.py"],
      "env": {
        "NOTES_DIR": "/Users/ritesh/Documents/Claude_Notes"
      }
    }
  }
}
```

Replace paths with your actual paths. The `NOTES_DIR` environment variable is optional.

## Example Usage

Once configured, you can ask Claude to:
- "Save this code snippet to a note called 'api_example'"
- "Create a timestamped note with the summary of our conversation"
- "List all my notes"
- "Read the note called 'meeting_notes.md'"

## Notes Directory

Notes are saved to:
- Default: `~/Documents/Claude_Notes`
- Custom: Set via `NOTES_DIR` environment variable

The directory will be created automatically if it doesn't exist.