import base64
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = Path(__file__).resolve().parents[1]
KEY = bytes(range(32))
PREFIX = b"ENC1:"
PLAIN = "Test fixture: 中文\r\nSecond line\n".encode()


class GitCryptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "repo"
        self.root.mkdir()
        self.env = dict(os.environ)
        self.env["MDCRYPT_KEY"] = base64.b64encode(KEY).decode()
        self.env["GIT_CONFIG_NOSYSTEM"] = "1"
        self.env["GIT_CONFIG_GLOBAL"] = os.devnull
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.autocrlf", "false")
        shutil.copy(ROOT / ".gitattributes", self.root)
        shutil.copy(ROOT / ".gitignore", self.root)
        (self.root / "scripts").mkdir()
        shutil.copy(ROOT / "scripts/git_md_crypt.py", self.root / "scripts")
        self.git("add", ".gitattributes", ".gitignore", "scripts")
        self.git("commit", "-qm", "Bootstrap")

    def run_cmd(self, *args, data=None, ok=True, env=None, cwd=None):
        r = subprocess.run(args, input=data, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, cwd=cwd or self.root,
                           env=env or self.env)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr.decode(errors="replace"))
        else:
            self.assertNotEqual(r.returncode, 0)
        return r.stdout

    def git(self, *args, **kwargs):
        return self.run_cmd("git", *args, **kwargs)

    def cli(self, *args, **kwargs):
        return self.run_cmd(sys.executable, "scripts/git_md_crypt.py", *args, **kwargs)

    def write(self, path, contents):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(contents)

    def index(self, path):
        return self.git("show", ":" + path)

    def decrypt(self, blob):
        self.assertTrue(blob.startswith(PREFIX))
        payload = base64.b64decode(blob[len(PREFIX):], validate=True)
        return AESGCM(KEY).decrypt(payload[:12], payload[12:], None)

    def test_crypto_contract(self):
        a = self.cli("clean", "workspace/test.md", data=PLAIN)
        b = self.cli("clean", "workspace/test.md", data=PLAIN)
        self.assertNotEqual(a, b)
        self.assertEqual(self.decrypt(a), PLAIN)
        self.assertEqual(self.cli("smudge", data=a), PLAIN)
        self.assertEqual(self.cli("clean", "workspace/empty.md", data=b""), b"")
        self.assertEqual(self.cli("smudge", data=b""), b"")
        raw = bytearray(base64.b64decode(a[len(PREFIX):]))
        raw[-1] ^= 1
        self.cli("smudge", data=PREFIX + base64.b64encode(raw), ok=False)
        wrong = dict(self.env, MDCRYPT_KEY=base64.b64encode(b"x" * 32).decode())
        self.cli("smudge", data=a, env=wrong, ok=False)
        self.cli("clean", "workspace/test.md", data=PLAIN,
                 env=dict(self.env, MDCRYPT_KEY="bad"), ok=False)

    def test_scope_round_trip_and_idempotence(self):
        self.cli("init")
        protected = ["workspace/task.md", "workspace/sub/deep.md",
                     "spec/architecture.md", "docs/guide.md", "docs/sub/a b.md", "docs/sub/quote's.md", "spec/.md"]
        plain = ["README.md", "docs/info.json", "other/test.md", "workspace/test.txt"]
        for path in protected + plain:
            self.write(path, PLAIN)
        self.write("spec/empty.md", b"")
        self.git("add", ".")
        before = {p: self.index(p) for p in protected}
        for p, blob in before.items():
            self.assertEqual(self.decrypt(blob), PLAIN, p)
        for p in plain:
            self.assertEqual(self.index(p), PLAIN, p)
        self.assertEqual(self.index("spec/empty.md"), b"")
        self.git("add", ".")
        self.assertEqual({p: self.index(p) for p in protected}, before)
        self.cli("verify")
        self.git("commit", "-qm", "Encrypted fixtures")
        self.assertEqual(self.git("status", "--porcelain"), b"")
        for path in protected:
            (self.root / path).unlink()
        self.git("checkout", "--", *protected)
        for path in protected:
            self.assertEqual((self.root / path).read_bytes(), PLAIN)
            self.assertEqual(self.git("show", "HEAD:" + path), before[path])
        self.assertEqual(self.git("status", "--porcelain"), b"")

    def test_head_reuse_and_diff(self):
        self.cli("init")
        path = "workspace/example.md"
        self.write(path, b"old\n")
        self.git("add", path)
        original = self.index(path)
        self.git("commit", "-qm", "Old")
        self.write(path, b"new\n")
        diff = self.git("diff")
        self.assertIn(b"-old", diff)
        self.assertIn(b"+new", diff)
        self.git("add", path)
        changed = self.index(path)
        self.assertNotEqual(original, changed)
        self.assertEqual(self.decrypt(changed), b"new\n")
        self.assertIn(b"+new", self.git("diff", "--cached"))
        self.write(path, b"old\n")
        self.git("add", path)
        self.assertEqual(self.index(path), original)
        self.assertEqual(self.git("status", "--porcelain"), b"")

    def test_verify_rejects_staged_plaintext_but_not_prefix(self):
        self.cli("init")
        path = "docs/test.md"
        oid = self.git("hash-object", "-w", "--stdin", data=b"plaintext").strip().decode()
        self.git("update-index", "--add", "--cacheinfo", "100644", oid, path)
        self.cli("verify", ok=False)
        self.git("commit", "-qm", "Should fail", ok=False)
        oid = self.git("hash-object", "-w", "--stdin", data=b"ENC1:invalid").strip().decode()
        self.git("update-index", "--add", "--cacheinfo", "100644", oid, path)
        self.cli("verify")  # Intentionally a prefix check, not authentication.

    def test_clone_init_preserves_edits_and_restores_matching_ciphertext(self):
        self.cli("init")
        for path in ["workspace/match.md", "spec/edited.md", "docs/crlf.md"]:
            self.write(path, PLAIN)
        self.git("add", ".")
        self.git("commit", "-qm", "Fixtures")
        clone = Path(self.tmp.name) / "clone"
        self.git("clone", "-q", str(self.root), str(clone))
        self.assertTrue((clone / "workspace/match.md").read_bytes().startswith(PREFIX))
        (clone / "spec/edited.md").write_bytes(b"local edit")
        with (clone / "docs/crlf.md").open("ab") as f:
            f.write(b"\r\n")
        self.cli("init", cwd=clone)
        self.assertEqual((clone / "workspace/match.md").read_bytes(), PLAIN)
        self.assertEqual((clone / "docs/crlf.md").read_bytes(), PLAIN)
        self.assertEqual((clone / "spec/edited.md").read_bytes(), b"local edit")
        self.cli("init", cwd=clone)
        self.assertEqual((clone / "spec/edited.md").read_bytes(), b"local edit")
        self.git("add", "spec/edited.md", cwd=clone)
        self.cli("verify", cwd=clone)
        self.assertEqual(self.decrypt(self.git("show", ":spec/edited.md", cwd=clone)), b"local edit")
        self.git("config", "user.name", "Second Fixture", cwd=clone)
        self.git("config", "user.email", "second@example.invalid", cwd=clone)
        self.git("commit", "-qm", "Second clone edit", cwd=clone)
        self.assertEqual(self.decrypt(self.git("show", "HEAD:spec/edited.md", cwd=clone)), b"local edit")
        self.assertEqual(self.git("status", "--porcelain", cwd=clone), b"")

    def test_required_filter_and_wrong_key_init(self):
        self.cli("init")
        self.write("workspace/test.md", PLAIN)
        self.git("add", "workspace/test.md", env=dict(self.env, MDCRYPT_KEY="invalid"), ok=False)
        self.git("show", ":workspace/test.md", ok=False)
        self.git("add", "workspace/test.md")
        self.git("commit", "-qm", "Encrypted fixture")
        clone = Path(self.tmp.name) / "wrong-key-clone"
        self.git("clone", "-q", str(self.root), str(clone))
        raw = (clone / "workspace/test.md").read_bytes()
        self.cli("init", cwd=clone, env=dict(self.env, MDCRYPT_KEY=base64.b64encode(b"x" * 32).decode()), ok=False)
        self.assertEqual((clone / "workspace/test.md").read_bytes(), raw)
        self.git("config", "--get", "filter.mdcrypt.required", cwd=clone, ok=False)

    def test_protected_crlf_under_autocrlf(self):
        self.git("config", "core.autocrlf", "true")
        self.cli("init")
        path = "docs/windows.md"
        self.write(path, PLAIN)
        self.git("add", path)
        self.assertEqual(self.decrypt(self.index(path)), PLAIN)
        self.git("commit", "-qm", "Original CRLF")
        (self.root / path).unlink()
        self.git("checkout", "--", path)
        self.assertEqual((self.root / path).read_bytes(), PLAIN)
        self.assertEqual(self.git("status", "--porcelain"), b"")

    def test_plaintext_can_start_with_enc1_prefix(self):
        self.cli("init")
        path = "spec/example.md"
        self.write(path, b"old\n")
        self.git("add", path)
        self.git("commit", "-qm", "Old")
        self.write(path, b"ENC1:not encrypted, just text\n")
        self.assertIn(b"+ENC1:not encrypted", self.git("diff"))
        self.git("add", path)
        self.assertEqual(self.decrypt(self.index(path)), b"ENC1:not encrypted, just text\n")
        self.assertIn(b"+ENC1:not encrypted", self.git("diff", "--cached"))

    def test_hook_conflict_fails_without_overwrite(self):
        hook = self.root / ".git/hooks/pre-commit"
        hook.write_bytes(b"#!/bin/sh\nexit 0\n")
        self.cli("init", ok=False)
        self.assertEqual(hook.read_bytes(), b"#!/bin/sh\nexit 0\n")
        self.git("config", "--get", "filter.mdcrypt.required", ok=False)

    def test_key_file_precedence(self):
        self.write(".mdcrypt.key", base64.b64encode(KEY) + b"\n")
        env = dict(self.env)
        del env["MDCRYPT_KEY"]
        blob = self.cli("clean", "workspace/key.md", data=PLAIN, env=env)
        self.assertEqual(self.decrypt(blob), PLAIN)
        self.cli("clean", "workspace/key.md", data=PLAIN, env=dict(env, MDCRYPT_KEY="invalid"), ok=False)
        self.git("check-ignore", ".mdcrypt.key")


if __name__ == "__main__":
    unittest.main()
