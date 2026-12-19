# AF Hub

Curated public file hub for the Almost Friday animation test, so ChatGPT, Codex and others can read project files by direct link.

- Dashboard: `index.html`. File list for tools: `manifest.json` (path, version, date, size, SHA-256, direct URL).
- Files live in versioned folders under `files/`. Add a new version as a new folder; never edit or delete an existing file. A check on every push fails if a file under `files/` is changed or removed.
- Not here on purpose: raw or full podcast audio, zips, the whole working archive. Large media stays on Google Drive and is linked from the dashboard once shareable.
- Cloudflare Pages caps each file at 25 MB.
