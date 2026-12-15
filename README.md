# PASDUNET · STEIN computer

Edit `bundle/world.json` and `bundle/web/palettes/pasdu.json`. These are your source files. The old YGG releases inside bundle/ are retained as history, not the active website.

## Publish
From the repository root with Python installed:

    py -3 publish.py
    git add bundle/world.json bundle/web/palettes/pasdu.json docs
    git commit -m "Update Pasdunet"
    git push origin main

Review the source and generated release before committing. The publisher creates a new immutable revision under docs/packages/pasdu.computer/ and changes docs/bundle.json last. If nothing changed it does nothing. No compiler, STEIN source checkout, or copied runtime is needed. Do not hand-edit docs/packages/ or its hashes. Keep previous revisions. Runtime admission is the final semantic check.

## One-time GitHub Pages setup
Settings > Pages > Deploy from a branch > main > /docs. The stable bundle is https://evevioletrose-hash.github.io/pasdunet-stein-computer/bundle.json

[Open Pasdunet in STEIN](https://evevioletrose-hash.github.io/stein-web/pc/?bundle=https%3A%2F%2Fevevioletrose-hash.github.io%2Fpasdunet-stein-computer%2Fbundle.json)

Embed that same launch URL in your website. After Pages deploys a new revision, fresh boots get the new world. Running sessions and old personal checkpoints are not automatically migrated.

Current runtime accepts one startup palette and at most 64 KiB of aggregate package members. This publisher does not automatically include other assets or media.
