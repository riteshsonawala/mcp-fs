#!/usr/bin/env python3
import os
import asyncio
from pathlib import Path
from datetime import datetime
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Default notes directory
DEFAULT_NOTES_DIR = os.path.expanduser("~/Documents/Claude_Notes")

# Get notes directory from environment or use default
NOTES_DIR = Path(os.getenv("NOTES_DIR", DEFAULT_NOTES_DIR))

# Create the notes directory if it doesn't exist
NOTES_DIR.mkdir(parents=True, exist_ok=True)

# Create the MCP server
mcp_server = Server("mcp-notes")


@mcp_server.list_tools()
async def list_tools() -> list[Tool]:
    """List available note-taking tools."""
    return [
        Tool(
            name="save_note",
            description="Save a note to a file in the notes directory. Creates a new file or appends to an existing one.",
            inputSchema={
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Name of the file (with or without .md/.txt extension)",
                    },
                    "content": {
                        "type": "string",
                        "description": "The content to save",
                    },
                    "append": {
                        "type": "boolean",
                        "description": "Whether to append to existing file (true) or overwrite (false)",
                        "default": False,
                    },
                },
                "required": ["filename", "content"],
            },
        ),
        Tool(
            name="list_notes",
            description="List all notes in the notes directory",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        Tool(
            name="read_note",
            description="Read the contents of a specific note",
            inputSchema={
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Name of the file to read",
                    },
                },
                "required": ["filename"],
            },
        ),
        Tool(
            name="delete_note",
            description="Delete a specific note",
            inputSchema={
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Name of the file to delete",
                    },
                },
                "required": ["filename"],
            },
        ),
        Tool(
            name="save_timestamped_note",
            description="Save a note with automatic timestamp in filename (format: YYYY-MM-DD_HH-MM-SS_title.md)",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Title for the note (will be sanitized for filename)",
                    },
                    "content": {
                        "type": "string",
                        "description": "The content to save",
                    },
                },
                "required": ["title", "content"],
            },
        ),
    ]


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls for note-taking operations."""

    if name == "save_note":
        filename = arguments["filename"]
        content = arguments["content"]
        append = arguments.get("append", False)

        # Add .md extension if no extension provided
        if not Path(filename).suffix:
            filename += ".md"

        filepath = NOTES_DIR / filename

        try:
            mode = "a" if append else "w"
            with open(filepath, mode, encoding="utf-8") as f:
                if append:
                    f.write("\n\n---\n\n")
                f.write(content)

            action = "Appended to" if append else "Saved"
            return [TextContent(
                type="text",
                text=f"{action} note to: {filepath}"
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error saving note: {str(e)}"
            )]

    elif name == "list_notes":
        try:
            files = sorted(NOTES_DIR.glob("*"))
            if not files:
                return [TextContent(
                    type="text",
                    text=f"No notes found in {NOTES_DIR}"
                )]

            file_list = "\n".join([f"- {f.name} ({f.stat().st_size} bytes)" for f in files if f.is_file()])
            return [TextContent(
                type="text",
                text=f"Notes in {NOTES_DIR}:\n{file_list}"
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error listing notes: {str(e)}"
            )]

    elif name == "read_note":
        filename = arguments["filename"]
        filepath = NOTES_DIR / filename

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            return [TextContent(
                type="text",
                text=f"Contents of {filename}:\n\n{content}"
            )]
        except FileNotFoundError:
            return [TextContent(
                type="text",
                text=f"Note not found: {filename}"
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error reading note: {str(e)}"
            )]

    elif name == "delete_note":
        filename = arguments["filename"]
        filepath = NOTES_DIR / filename

        try:
            filepath.unlink()
            return [TextContent(
                type="text",
                text=f"Deleted note: {filename}"
            )]
        except FileNotFoundError:
            return [TextContent(
                type="text",
                text=f"Note not found: {filename}"
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error deleting note: {str(e)}"
            )]

    elif name == "save_timestamped_note":
        title = arguments["title"]
        content = arguments["content"]

        # Sanitize title for filename
        safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in title)
        safe_title = safe_title.replace(' ', '_')

        # Create timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"{timestamp}_{safe_title}.md"

        filepath = NOTES_DIR / filename

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"# {title}\n\n")
                f.write(f"*Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n\n")
                f.write(content)

            return [TextContent(
                type="text",
                text=f"Saved timestamped note to: {filepath}"
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error saving timestamped note: {str(e)}"
            )]

    else:
        return [TextContent(
            type="text",
            text=f"Unknown tool: {name}"
        )]


async def main():
    """Run the MCP server using stdio transport."""
    async with stdio_server() as (read_stream, write_stream):
        await mcp_server.run(
            read_stream,
            write_stream,
            mcp_server.create_initialization_options()
        )



if __name__ == "__main__":
    import sys
    print(f"Starting MCP Notes Server", file=sys.stderr)
    print(f"Notes directory: {NOTES_DIR}", file=sys.stderr)
    asyncio.run(main())

