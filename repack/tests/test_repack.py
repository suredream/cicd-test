import json
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError

from repack.core import GitAssets, Invalid, Store, compile_instruction, initial, SCOPES
from repack.server import make_server


def sample():
    session = {"id": "s1", "title": "Design", "scopes": [{"name": "Clarify", "pause": True}, {"name": "Design"}, {"name": "Clarify"}], "questions": [{"text": "Database?", "answer": "No"}, {"text": "Risk?", "answer": ""}], "outputs": ["Specification"], "constraints": "Markdown", "assets": []}
    topic = {"id": "t1", "title": "Repack", "material": "A **composer**", "questions": [], "sessions": [session]}
    return topic, session


class CoreTests(unittest.TestCase):
    def test_compile_order_and_answers(self):
        t, s = sample()
        result = compile_instruction(t, s, GitAssets([]))
        self.assertEqual(result, compile_instruction(t, s, GitAssets([])))
        self.assertLess(result.index("1. **Clarify**"), result.index("2. **Design**"))
        self.assertIn("3. **Clarify**", result)
        self.assertIn("Stop and wait", result)
        self.assertIn("User input: No", result)
        self.assertIn("## Questions to answer\n\n- Risk?", result)

    def test_scope_groups_and_deselected_answers(self):
        groups = initial()["library"]["scope_questions"]
        self.assertEqual(set(groups), set(SCOPES))
        self.assertTrue(all(len(values) > 1 for values in groups.values()))
        t, s = sample()
        s["questions"].append({"text": "Excluded question", "answer": "Retained locally", "selected": False})
        result = compile_instruction(t, s, GitAssets([]))
        self.assertNotIn("Excluded question", result)
        self.assertNotIn("Retained locally", result)

    def test_legacy_workspace_load(self):
        with tempfile.TemporaryDirectory() as path:
            store = Store(path)
            state = initial()
            del state["library"]["scope_questions"]
            t, _ = sample()
            state["topics"] = [t]
            store.save(state)
            loaded = store.read()
            self.assertIn("Design", loaded["library"]["scope_questions"])
            self.assertEqual(loaded["topics"], state["topics"])

    def test_compile_invalid(self):
        t, s = sample()
        s["scopes"] = []
        with self.assertRaises(Invalid):
            compile_instruction(t, s, GitAssets([]))

    def test_store_and_revision(self):
        with tempfile.TemporaryDirectory() as path:
            store = Store(path)
            state = initial()
            t, _ = sample()
            state["topics"] = [t]
            saved = store.save(state)
            self.assertEqual(saved, store.read())
            with self.assertRaises(Invalid):
                store.save(state)

    def test_git_discovery_pinned_and_no_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def git(*args):
                return subprocess.check_output(["git", "-C", tmp, *args], stderr=subprocess.DEVNULL).decode().strip()
            git("init", "-b", "main")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            (root / "spec.md").write_text("original")
            (root / "locked.md").write_text("ENC1:ciphertext")
            git("add", "."); git("commit", "-m", "initial")
            original = git("rev-parse", "HEAD")
            git("branch", "design")
            (root / "spec.md").write_text("new")
            git("commit", "-am", "changed")
            assets = GitAssets([root])
            info = assets.files(str(root), "refs/heads/design")
            self.assertEqual(info["commit"], original)
            self.assertIn("spec.md", info["files"])
            a = {"repo": str(root), "ref": "refs/heads/design", "commit": original, "path": "spec.md", "mode": "inline"}
            t, s = sample(); s["assets"] = [a]
            self.assertIn("original", compile_instruction(t, s, assets))
            self.assertEqual(git("branch", "--show-current"), "main")
            self.assertEqual((root / "spec.md").read_text(), "new")
            with self.assertRaises(Invalid):
                assets.read(dict(a, path="locked.md"))
            with self.assertRaises(Invalid):
                assets.read(dict(a, path="../secret.md"))
            with self.assertRaises(Invalid):
                assets.files("/not-configured", "refs/heads/main")


class HTTPTests(unittest.TestCase):
    def test_http_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            server = make_server(tmp, port=0)
            thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
            base = f"http://127.0.0.1:{server.server_port}"
            def call(path, body=None, headers=None):
                return urlopen(Request(base+path, data=None if body is None else json.dumps(body).encode(), headers=headers or {"Content-Type": "application/json"}))
            try:
                with call("/") as r:
                    html = r.read().decode()
                    self.assertIn('id="main"', html)
                    self.assertNotIn('id="preview"', html)
                    self.assertIn('/selection.js', html)
                with call('/selection.js') as r:
                    self.assertIn('selectQuestions', r.read().decode())
                with call("/api/workspace") as r:
                    state = json.load(r)
                t, s = sample(); state["topics"] = [t]
                with call("/api/save", state) as r:
                    self.assertEqual(json.load(r)["revision"], 1)
                with call("/api/compile", {"topic": t, "session": s}) as r:
                    self.assertIn("Specification", json.load(r)["instruction"])
                with self.assertRaises(HTTPError):
                    call("/api/save", state, {"Content-Type": "application/json", "Origin": "https://other.invalid"})
                with self.assertRaises(HTTPError):
                    call("/api/save", state)
            finally:
                server.shutdown(); server.server_close(); thread.join()


if __name__ == "__main__":
    unittest.main()
