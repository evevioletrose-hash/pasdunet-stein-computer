# PASDUNET · STEIN computer

Edit the authored files in `bundle/`: world.json, computer.json, web/palettes/pasdu.json and package-draft.json. Older releases within bundle/ are historical, not the active website.

## Master inside STEIN

Open the Native computer with MASTER2b or newer. Mount bundle/ RO and a separate output location RW. Choose available drive letters. For example, source B: and repository root C:.

    package check B:/package-draft.json
    package seal B:/package-draft.json C:/pasdu-r2.ygg

Use a new revision number in package-draft.json and a fresh destination each time content changes. The recipe contains typed bindings, not hashes. STEIN constructs the hashes, manifest and root descriptor and verifies the resulting directory. MASTER3a's Package Workshop is the proposed graphical front door once qualified. Existing published revisions must never be overwritten.

## Publish an already mastered release

After testing the sealed candidate in STEIN PC, use Explorer (or any exact-byte copy tool) to copy the sealed revision directory into docs/packages/pasdu.computer/, retaining older revisions. For the first Native master:

- Copy pasdu-r2.ygg/packages/pasdu.computer/2/ to docs/packages/pasdu.computer/2/ (destination must not exist).
- Copy pasdu-r2.ygg/bundle.json over docs/bundle.json **after** copying the complete revision.
- Do not edit any of the sealed files; docs/** is byte-preserved by Git attributes.
- Review, commit the authored files and docs/ together, then push to main normally. Never force push or stage the temporary output folder unless intentionally retaining it.

No Python publisher or new seal required. The original publish.py is a historical interim tool and not part of the Native workflow; do not run it after changing the member layout. Automated publication into a multi-revision store is a separate STEIN feature, not yet implemented.

## One-time GitHub Pages setup

Settings > Pages > Deploy from a branch > main > /docs. Stable entry:
https://evevioletrose-hash.github.io/pasdunet-stein-computer/bundle.json

[Open Pasdunet in STEIN](https://evevioletrose-hash.github.io/stein-web/pc/?bundle=https%3A%2F%2Fevevioletrose-hash.github.io%2Fpasdunet-stein-computer%2Fbundle.json)

Embed this same launch URL. Fresh boots fetch the newly published pin after Pages deploys; running sessions and earlier personal checkpoints remain independent. Current runtime supports one startup palette and 64 KiB aggregate payload.
