# PASDU / The Haunted Instrument

Private authoring source for the pasdu.net world. Edit `world.json` in STEIN; `pasdu.ygg` is the revision-1 sealed snapshot, not a mutable save. Its package identity is `pasdu.world`. Start in The Field. Try `examine face`, `greet face`, `north`, `east`, and `read handbook welcome`.

For a new sealed revision, use Native's `tools/atlas/seal_world.py` with the reviewed world document, a new destination folder, the same package identity and a new revision. Never edit sealed members in place. Only explicitly reviewed public snapshots should be copied to `pasdunet-web/face/worlds/pasdu.json`; do not publish the private repository or personal saves. Browser players have isolated session state. The current public WEB1 runtime still allows local authoring and download; a visitor-only grant boundary is future work.

Initial specimen follows the ATLAS v1 browser demo schema; native and browser admission remain owner witnesses.
