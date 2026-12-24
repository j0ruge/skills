import json
import runpy
import tempfile
import unittest
from pathlib import Path


notice = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            "scripts/codex_retrofit_watch.py"))["notice"]


class CodexStopTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        manifest = self.home / "plugins/cache/chewiesoft-marketplace/demo/1.0/.claude-plugin/plugin.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text("{}")
        sid = "00000000-0000-0000-0000-000000000000"
        self.path = self.home / "sessions" / ("rollout-" + sid + ".jsonl")
        self.path.parent.mkdir()
        self.event = dict(hook_event_name="Stop", turn_id="a", session_id=sid, transcript_path=str(self.path))
        self.call = dict(type="custom_tool_call", input=r"C:\plugins\demo\1.0\skills\demo\SKILL.md")

    def check(self, items, expected=False, **kwargs):
        records = [dict(type="event_msg", payload=dict(type="task_started", turn_id="a"))]
        records.extend(dict(type="response_item", payload=x) for x in items)
        self.path.write_text("\n".join(map(json.dumps, records)))
        actual = notice({**self.event, **kwargs}, self.home)
        if expected:
            self.assertEqual(list(actual), ["systemMessage"])
            self.assertIn("$retrofit-watch:retrofit-watch demo", actual["systemMessage"])
        else:
            self.assertEqual(actual, {})

    def test_threshold_or_failure(self):
        self.check([self.call] * 5, True)
        self.check([self.call] * 4)
        self.check([self.call, dict(type="custom_tool_call_output", output="Exit code: 1")], True)
        self.check([dict(type="function_call", arguments="other")] * 5)

    def test_skip(self):
        for kw in (dict(stop_hook_active=True), dict(turn_id="b"), dict(agent_id="sub"),
                   dict(last_assistant_message="Aprova?"), dict(hook_event_name="SessionStart"),
                   dict(transcript_path=str(self.home / self.path.name))):
            self.check([self.call] * 5, **kw)
        self.check([self.call] * 5 + [dict(type="message", role="user",
                                          content=[dict(text="$retrofit-skill demo")])])
