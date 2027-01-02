# Microsoft Copilot — Registry Installation

## OneDrive registry setup (human workstation)

Run the following on an authorized workstation with Git access, not inside Microsoft Copilot:

```bash
git clone -b f/core --separate-git-dir=bare-git-folder <repo_url> <repo_target>
```

- Replace `<repo_url>` with the approved registry repository URL and `<repo_target>` with the designated OneDrive `copilot-skills` directory.
- Run from a location outside the OneDrive sync root so `bare-git-folder` (the separate Git metadata directory, not a bare repository) stays outside OneDrive. Use a unique, unused directory for each clone.
- Verify that the clone is on branch `f/core` and that the intended `registry.yaml` and selected skill files are available in the authorized OneDrive location. Do not sync secrets or protected plaintext; follow repository encryption and organizational data-handling rules. Copilot must only read approved files, not the separate Git metadata.

After setup, apply the separate [instruction.md](instruction.md) in the supported Microsoft Copilot instruction surface.
