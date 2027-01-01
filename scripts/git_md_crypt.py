#!/usr/bin/env python3
"""Local Git filters for authenticated encryption of selected Markdown paths."""
import argparse
import base64
import binascii
import os
from pathlib import Path
import shlex
import stat
import subprocess
import sys
import tempfile

PREFIX = b"ENC1:"
NONCE_SIZE = 12
TAG_SIZE = 16
PROTECTED_ROOTS = {"workspace", "spec", "docs"}


class CryptError(Exception):
    pass


def git(*args, check=True):
    result = subprocess.run(["git", *args], stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    if check and result.returncode:
        raise CryptError(f"Git command failed: {args[0]}")
    return result


def root_path():
    return Path(os.fsdecode(git("rev-parse", "--show-toplevel").stdout.rstrip(b"\r\n")))


def protected(path):
    parts = path.split("/")
    return path == "repack/spec.md" or len(parts) > 1 and parts[0] in PROTECTED_ROOTS and parts[-1].endswith(".md")


def load_key():
    if "MDCRYPT_KEY" in os.environ:
        try:
            encoded = os.environ["MDCRYPT_KEY"].encode("ascii")
        except UnicodeEncodeError as exc:
            raise CryptError("Invalid MDCRYPT_KEY encoding") from exc
    else:
        for candidate in (Path(".mdcrypt.key"), Path.home() / ".config/mdcrypt.key"):
            if candidate.exists():
                encoded = candidate.read_bytes().strip()
                break
        else:
            raise CryptError("Missing key: configure MDCRYPT_KEY, .mdcrypt.key or ~/.config/mdcrypt.key")
    try:
        key = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error) as exc:
        raise CryptError("Key must be valid Base64 encoding of 32 bytes") from exc
    if len(key) != 32:
        raise CryptError("Key must decode to exactly 32 bytes")
    return key


def aesgcm(key):
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError as exc:
        raise CryptError("Install the cryptography dependency first") from exc
    return AESGCM(key)


def strip_final_newline(data):
    if data.endswith(b"\r\n"):
        return data[:-2]
    if data.endswith(b"\n"):
        return data[:-1]
    return data


def encrypt(data, cipher):
    nonce = os.urandom(NONCE_SIZE)
    return PREFIX + base64.b64encode(nonce + cipher.encrypt(nonce, data, None))


def decrypt(blob, cipher):
    from cryptography.exceptions import InvalidTag
    if not blob.startswith(PREFIX):
        raise CryptError("Not ENC1 ciphertext")
    try:
        payload = base64.b64decode(strip_final_newline(blob)[len(PREFIX):], validate=True)
        if len(payload) < NONCE_SIZE + TAG_SIZE:
            raise CryptError("Malformed ENC1 ciphertext")
        return cipher.decrypt(payload[:NONCE_SIZE], payload[NONCE_SIZE:], None)
    except (ValueError, binascii.Error, InvalidTag) as exc:
        raise CryptError("Invalid or unauthenticated ENC1 ciphertext") from exc


def get_blob(revision):
    result = git("cat-file", "blob", revision, check=False)
    return result.stdout if result.returncode == 0 else None


def clean(path, data):
    if not data:
        return b""
    cipher = aesgcm(load_key())
    # Read Index before HEAD. Never trust a prefix without authenticating it.
    for revision in (":" + path, "HEAD:" + path):
        candidate = get_blob(revision)
        if candidate and candidate.startswith(PREFIX):
            try:
                if decrypt(candidate, cipher) == data:
                    return candidate
            except CryptError:
                pass
    return encrypt(data, cipher)


def smudge(data):
    if not data.startswith(PREFIX):
        # Historical plaintext and the empty-file exception remain readable.
        return data
    return decrypt(data, aesgcm(load_key()))


def staged_paths():
    raw = git("diff", "--cached", "--name-only", "--no-renames",
              "--no-textconv", "--no-ext-diff", "--diff-filter=ACMRT", "-z").stdout
    return [os.fsdecode(p) for p in raw.split(b"\0") if p]


def verify():
    bad = []
    for path in staged_paths():
        if not protected(path):
            continue
        blob = get_blob(":" + path)
        if blob is None or (blob and not blob.startswith(PREFIX)):
            bad.append(path)
    for path in bad:
        print(f"mdcrypt: protected staged file lacks ENC1 prefix: {path!r}", file=sys.stderr)
    return 1 if bad else 0


def index_entries():
    raw = git("ls-files", "--stage", "-z").stdout
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, oid, stage = meta.split()
        if stage == b"0" and mode in (b"100644", b"100755"):
            yield os.fsdecode(name), mode.decode("ascii"), oid.decode("ascii")


def git_config(key):
    result = git("config", "--get", key, check=False)
    return os.fsdecode(result.stdout).rstrip("\r\n") if result.returncode == 0 else None


def hook_spec():
    if git_config("core.hooksPath") is not None:
        raise CryptError("Existing core.hooksPath; integrate verify into your existing hook manually")
    path = Path(os.fsdecode(git("rev-parse", "--path-format=absolute",
                               "--git-path", "hooks/pre-commit").stdout.rstrip(b"\r\n")))
    python = shlex.quote(Path(sys.executable).as_posix())
    content = ("#!/bin/sh\n# Managed by mdcrypt\n"
               'cd "$(git rev-parse --show-toplevel)" || exit 1\n'
               f"exec {python} scripts/git_md_crypt.py verify\n").encode("utf-8")
    if path.is_symlink() or (path.exists() and path.read_bytes() != content):
        raise CryptError("Existing pre-commit hook; refusing to overwrite it. Integrate verify manually.")
    return path, content


def atomic_replace(path, original, replacement):
    # Do not touch symlinks or overwrite a file changed since inspection.
    if path.is_symlink() or not path.is_file() or path.read_bytes() != original:
        raise CryptError(f"Working file changed during init: {str(path)!r}; rerun init")
    mode = stat.S_IMODE(path.stat().st_mode)
    fd, name = tempfile.mkstemp(prefix=".mdcrypt-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(replacement)
        os.chmod(name, mode)
        if path.is_symlink() or path.read_bytes() != original:
            raise CryptError(f"Working file changed during init: {str(path)!r}; rerun init")
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def init():
    cipher = aesgcm(load_key())
    if git_config("filter.mdcrypt.process") is not None:
        raise CryptError("Existing process filter would override clean/smudge")
    hook_path, hook_content = hook_spec()
    python = shlex.quote(Path(sys.executable).as_posix())
    command = f"{python} scripts/git_md_crypt.py"
    config = {
        "filter.mdcrypt.clean": command + " clean %f",
        "filter.mdcrypt.smudge": command + " smudge",
        "filter.mdcrypt.required": "true",
        "diff.mdcrypt.textconv": command + " diff",
        "diff.mdcrypt.cachetextconv": "false",
    }
    for key, expected in config.items():
        current = git_config(key)
        if current is not None and current != expected:
            raise CryptError(f"Existing incompatible Git setting: {key}; refusing to overwrite it")

    # Preflight all matching ciphertext before changing files/configuration.
    # Never reset or checkout files blindly: local modifications must survive.
    pending = []
    for name, mode, oid in index_entries():
        if not protected(name):
            continue
        path = Path(name)
        if path.is_symlink() or not path.is_file():
            continue
        blob = get_blob(oid)
        if not blob or not blob.startswith(PREFIX):
            continue
        current = path.read_bytes()
        if strip_final_newline(current) == strip_final_newline(blob):
            pending.append((path, current, decrypt(blob, cipher), mode, oid))

    for key, value in config.items():
        git("config", "--local", key, value)
    hook_path.parent.mkdir(parents=True, exist_ok=True)
    if not hook_path.exists():
        with hook_path.open("xb") as handle:
            handle.write(hook_content)
    hook_path.chmod(hook_path.stat().st_mode | stat.S_IXUSR)
    for path, original, replacement, mode, oid in pending:
        atomic_replace(path, original, replacement)
        # Reset only the stat cache to prevent an initial ciphertext-size
        # entry from making Git report the restored plaintext as modified.
        name = path.as_posix()
        if (name, mode, oid) not in index_entries():
            raise CryptError(f"Index changed during init: {name!r}; rerun init")
        git("update-index", "--cacheinfo", mode, oid, name)
    print(f"mdcrypt initialized; restored {len(pending)} matching ciphertext file(s).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    clean_parser = commands.add_parser("clean")
    clean_parser.add_argument("path")
    commands.add_parser("smudge")
    diff_parser = commands.add_parser("diff")
    diff_parser.add_argument("file")
    commands.add_parser("verify")
    args = parser.parse_args()
    try:
        # Textconv paths may be absolute or relative to Git's invocation directory.
        if args.command == "diff":
            source = Path(args.file).absolute()
            data = source.read_bytes()
            root = root_path()
            os.chdir(root)
            # Git provides the actual working-tree path for worktree content
            # and a temporary file for stored blobs. Plain Markdown may itself
            # begin with ENC1:; do not parse a working file as ciphertext.
            try:
                relative = source.relative_to(root).as_posix()
            except ValueError:
                relative = ""
            sys.stdout.buffer.write(data if protected(relative) else smudge(data))
        else:
            os.chdir(root_path())
            if args.command == "init":
                init()
            elif args.command == "verify":
                return verify()
            elif args.command == "clean":
                sys.stdout.buffer.write(clean(args.path, sys.stdin.buffer.read()))
            elif args.command == "smudge":
                sys.stdout.buffer.write(smudge(sys.stdin.buffer.read()))
    except (CryptError, OSError) as exc:
        print(f"mdcrypt: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
