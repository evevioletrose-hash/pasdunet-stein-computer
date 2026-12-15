# PUB1 · The Publishing Hand

The permanent entry point is **pasdu/publish.ps1** in stein-worlds. Use it from any working directory.

From the stein-worlds checkout:

    .\pasdu\publish.ps1

Preview is read-only: compare parsed world/presentation JSON against the clean local public main checkout, ignoring formatting and CRLF. If identical, no seal, no copy, no commit. For changes, report planned revision. To prepare:

    .\pasdu\publish.ps1 -Prepare

Defaults are the sibling stein-odin and pasdunet-web checkouts; override using -NativeRoot or -PublicRoot. For the qualified WEB2a laboratory:

    .\pasdu\publish.ps1 -Prepare -NativeRoot F:\Lanae\Laboratory\web2a

Prepare requires a clean public main at origin/main, allocates/reuses a local sealed revision, verifies it with stage.py, copies only declared edition files, creates publication.json (source seal plus public byte hashes), and stages those specific paths. It prints the commands for reviewing, committing and pushing. It never commits, pushes, rebuilds WASM, or edits the live runtime. It also never commits the private world/release on your behalf.

World revisions are discovered from local release folders and public history/receipt. The current public revision 3 predates receipts and is recovered from its commit subject. Presentation-only changes reuse the matching local sealed public revision. If missing, recover that release rather than silently mint a revision. Legacy CRLF seals remain intact; public projection hashes are separate. Git index bytes are checked after add. If a failure occurs after a new seal or copying, inspect the reported working tree/index before retrying; prepared files are not automatically discarded. Retired public palette files are reported, not deleted.

Author in STEIN or the site, return to the intended starting state, download the snapshot into pasdu/world.json, edit palettes/edition if desired. Review private source before publishing. Browser admission and actual Pages deployment remain separate witnesses. Current world sealing limit 64 KiB. This is a narrow Pasdu publisher, not a global STEIN publishing service.

Keep reviewed private source and releases in stein-worlds (git add/commit there separately); exact bytes under releases/ are protected by .gitattributes. Never publish the private repository. Source-only PUB1 candidate until owner runs preview and prepare.

## Script shelf

- pasdu/publish.ps1 — everyday publication entry point.
- pasdu/web/stage.py — verified edition staging from a chosen sealed bundle.
- Native tools/atlas/seal_world.py — lower-level world sealing.
- Native tools/build-web.ps1 — compile the browser runtime; only needed for engine updates.
