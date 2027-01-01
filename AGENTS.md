# Repository instructions

## Mandatory Encryption Before Push

Follow MDCRYPT.txt and .gitattributes. Encrypt every nonempty Markdown file under
workspace/, spec/, and docs/, including nested directories. Empty protected files
stay empty. Never commit or push protected plaintext. Never commit encryption
keys or other secrets.

- Before editing protected files, install requirements-mdcrypt.txt, obtain the
  authorized key through an approved secret channel, and run
  `python3 scripts/git_md_crypt.py init` in each clone.
- Before committing, run `python3 scripts/git_md_crypt.py verify` and inspect
  the actual staged Git blobs. Include renames and copies into protected paths.
  The pre-commit hook checks only the ENC1: prefix for nonempty files. Confirm
  that each changed nonempty protected blob authenticates with the authorized
  key and decrypts to the intended content.
- Before pushing, check every outgoing commit for every ref, including merges
  and intermediate commits. Compare against the remote destination, or inspect
  all reachable commits for a new branch. Check every added or changed protected
  blob as above, even if later removed. Block the push on any violation.
- Use a pre-push hook to enforce the outgoing checks. Until installed, perform
  the same checks manually. Never bypass hooks or rely on the final tree alone.
- If required tools, keys, configuration, or verification are missing or fail,
  stop and ask the user. Never fall back to plaintext.
