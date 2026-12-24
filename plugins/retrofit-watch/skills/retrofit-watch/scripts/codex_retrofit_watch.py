#!/usr/bin/env python3
"""Codex Stop adapter. No writes, network calls, prompts or automatic changes."""
import json
import os
import re
import sys
from pathlib import Path

def notice(event, home):
    if (event.get("hook_event_name") != "Stop" or event.get("stop_hook_active")
            or event.get("agent_id") or not event.get("transcript_path")):
        return {}
    sid, turn = event.get("session_id"), event.get("turn_id")
    if not sid or not turn or not re.fullmatch(r"[0-9a-f-]{36}",sid):
        return {}
    path = Path(event["transcript_path"]).resolve()
    if not path.is_relative_to((home/"sessions").resolve()) or not path.name.endswith("-"+sid+".jsonl"):
        return {}
    cache = home / "plugins/cache/chewiesoft-marketplace"
    allowed = {p.name for p in cache.iterdir()
               if re.fullmatch("[a-z0-9-]+", p.name) and p.is_dir()
               and any(p.glob("*/.*-plugin/plugin.json"))}
    allowed -= {"skill-quality-audit","retrofit-skill","retrofit-watch"}
    if not allowed:
        return {}
    with path.open("rb") as f:
        f.seek(max(0,os.fstat(f.fileno()).st_size-8*1024*1024))
        if f.tell():
            f.readline()
        lines = f.read(8 * 1024 * 1024).splitlines()
    calls, used, failed = 0, set(), False
    for line in reversed(lines):
        try:
            item = json.loads(line)
        except ValueError:
            continue
        p = item.get("payload",{})
        typ = p.get("type")
        if typ == "task_started":
            if p.get("turn_id") != turn:
                return {}
            break
        if item.get("type") != "response_item":
            continue
        if typ in ("function_call_output","custom_tool_call_output"):
            failed |= bool(re.search(r'Exit code: [1-9]|"exit_code":\s*[1-9]|Script (?:error|failed):',str(p.get("output",""))))
        if typ in ("function_call","custom_tool_call"):
            calls += 1
            text = str(p.get("input") or p.get("arguments") or "").replace("\\","/")
            text = re.sub("/+","/",text)
            if "retrofit-skill/" in text or "retrofit-watch/" in text:
                return {}
            for name in allowed:
                if re.search(r"(?:^|/)"+re.escape(name)+r"/(?:[0-9.]+/)?skills/[\w-]+/(?:SKILL\.md|scripts/)",text,re.I):
                    used.add(name)
        elif typ == "message" and p.get("role") == "user":
            text = " ".join(c.get("text","") for c in p.get("content",[]) if isinstance(c,dict))
            if re.search(r"\$retrofit-(skill|watch)\b",text):
                return {}
            used.update(n for n in allowed if re.search(r"\$"+re.escape(n)+r"(?![\w-])",text))
    else:
        return {}
    if not used or (calls < 5 and not failed) or (event.get("last_assistant_message") or "").rstrip().endswith("?"):
        return {}
    return {"systemMessage":"Retrofit-watch: revise as lições deste turno com " + " ou ".join("$retrofit-watch:retrofit-watch "+n for n in sorted(used)[:3]) + "."}

if __name__ == "__main__":
    try:
        result = notice(json.load(sys.stdin),Path(os.environ.get("CODEX_HOME") or Path.home()/".codex"))
    except (OSError,ValueError,TypeError,AttributeError,KeyError):
        result = {}
    print(json.dumps(result))
