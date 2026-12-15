# Pasdunet palette library

Package `pasdunet.palettes`, revision 1. Eight palettes, 56 swatches. Pasdu and HOL are byte-identical copies of the existing edition source leaves. Six new authored collections: FACE, Violent Rose, Scribblebeast, Ruined Garden, XIII, Limerence. All use exact normalized RGBA8 and the four common theme roles as slots 0-3; additional named inks are material/illustration colours, not new terminal roles. The web edition manifest is unchanged; the new source leaves are available for future opt-in themes.

Source of truth: `pasdu/web/palettes/*.json`. Sealed release: `pasdu/art/pasdunet-palettes.ygg`. Keep sealed bytes immutable. Manifest SHA256: `b6b1a5a8625b4b630c0b70c893d04a7612e03e3fda93c7df1c0a0cd044bd5320`.

From a STEIN workspace rooted at the worlds repository, select the local account, then:

```text
bundle load A:/pasdu/art/pasdunet-palettes.ygg
bundle list
palette face
colour face/
```

Use F3 on a palette-level completion or click the annotated resident header on FACE A5a. Use `theme use pasdunet.palettes:violent-rose/background pasdunet.palettes:violent-rose/panel pasdunet.palettes:violent-rose/accent pasdunet.palettes:violent-rose/text` to preview a theme. `theme off` restores defaults. A palette is passive art, not an automatic theme selection.

For a later release, use the existing Native `tools/atlas/seal_palettes.py` with the source directory, a fresh destination, package identity and a new revision. No edits in place to sealed files. The construction checked exact member hashes and RGBA values; actual Native verification/admission remains an owner witness.
