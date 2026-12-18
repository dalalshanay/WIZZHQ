"""Exercise the release launcher through the MCP SDK in an isolated Git checkout."""
import asyncio
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SOURCE = Path(__file__).resolve().parents[1]


async def exercise(session, root):
    await session.initialize()
    tools = {tool.name: tool for tool in (await session.list_tools()).tools}
    assert set(tools) == {"memory_search", "memory_save", "memory_update", "memory_read",
                          "memory_delete", "skillset_list", "skillset_load"}
    assert tools["memory_delete"].annotations.destructiveHint
    assert tools["memory_search"].annotations.readOnlyHint

    async def call(tool_name, fail=False, **args):
        result = await session.call_tool(tool_name, args)
        assert bool(result.isError) == fail, (tool_name, args, result.content)
        if not fail:
            return result.structuredContent or json.loads(result.content[0].text)

    sets = await call("skillset_list")
    assert {"coding", "frontend", "research"} <= sets.keys()
    for name, spec in sets.items():
        selected = await call("skillset_load", name=name)
        assert list(selected["instructions"]) == spec["skills"]
        assert 5 <= len(spec["skills"]) <= 7
        for skill, body in selected["instructions"].items():
            assert f"name: {skill}\n" in body
    await call("skillset_load", name="../skills", fail=True)
    prompt = await session.get_prompt("skillset", {"name": "coding"})
    assert "coding" in prompt.messages[0].content.text
    assert "auto" in (await session.get_prompt("skillset", {"name": "auto"})).messages[0].content.text
    path = "projects/orbit.md"
    old = await call("memory_save", path=path, text="An offline browser.")
    await call("memory_save", path=path, text="Overwrite", fail=True)
    assert (await call("memory_search", query="OFFLINE"))["matches"][0]["path"] == path
    assert (await call("memory_read", path=path))["revision"] == old["revision"]
    updated = await call("memory_update", path=path, text="A browser for developers.", revision=old["revision"])
    await call("memory_update", path=path, text="Stale", revision=old["revision"], fail=True)
    await call("memory_delete", path=path, revision=old["revision"], fail=True)
    await call("memory_delete", path=path, revision=updated["revision"])
    await call("memory_read", path=path, fail=True)
    profile = await call("memory_read", path="user.md")
    await call("memory_delete", path="user.md", revision=profile["revision"], fail=True)
    await call("memory_save", path="misc/setup.md", text="Use small tests.")
    await call("memory_search", query="", fail=True)
    for bad in ("/etc/passwd", "misc/../../outside.md", "projects/a/b.md", "misc/a.txt"):
        await call("memory_save", path=bad, text="Reject this", fail=True)
        await call("memory_read", path=bad, fail=True)
    folder = root / ".wizzhq/memory"
    assert (folder / "misc/setup.md").stat().st_mode & 0o777 == 0o600
    outside = root / "outside.md"
    outside.write_text("Untouched")
    (folder / path).symlink_to(outside)
    await call("memory_read", path=path, fail=True)
    (folder / path).unlink()
    os.link(outside, folder / path)
    await call("memory_read", path=path, fail=True)
    (folder / path).unlink()
    (folder / "projects").rmdir()
    (folder / "projects").symlink_to(root, target_is_directory=True)
    await call("memory_read", path="projects/outside.md", fail=True)
    (folder / "projects").unlink()
    (folder / "projects").mkdir()
    assert outside.read_text() == "Untouched"
    assert not (root / "orbit.md").exists()
    await call("memory_save", path="misc/huge.md", text="X" * 65537, fail=True)
    await call("memory_save", path="misc/empty.md", text="  ", fail=True)
    assert not (folder / "misc/empty.md").exists()
    assert not (root / "memory").exists()
    assert not (root / ".wizzhq/memory.json").exists()


async def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "test HQ"
        root.mkdir()
        for name in ("scripts", "skills", "skillsets", "memory.example"):
            shutil.copytree(SOURCE / name, root / name)
        for name in ("wizzhq", "pyproject.toml", "uv.lock", ".gitignore"):
            shutil.copy2(SOURCE / name, root / name)
        subprocess.run(["git", "init", "-q", root], check=True)
        params = StdioServerParameters(command=str(root / "wizzhq"), cwd=tmp,
                                       env={"UV_OFFLINE": "1", "UV_LINK_MODE": "copy", "GIT_ALLOW_PROTOCOL": "file"})
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await exercise(session, root)
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                read = await session.call_tool("memory_read", {"path": "misc/setup.md"})
                assert not read.isError and "Use small tests." in read.content[0].text
    print("MCP stdio and local persistence checks passed.")


if __name__ == "__main__":
    asyncio.run(main())
