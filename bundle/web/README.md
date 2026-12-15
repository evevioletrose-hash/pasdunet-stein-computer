# PASDUNET / Web edition 1

Source presentation for WEB2a. No published runtime here. The world is supplied by an explicitly selected sealed ATLAS bundle, not the mutable authoring save. `stage.py` checks the supported single-root package manifest and member hashes, then writes only the declared palette leaves, edition manifest and world into a fresh output folder. It is a narrow staging helper, not full YGG verification or native semantic admission. Review all staged public content before publishing; never publish this private repo. The browser loads original palette leaves and resolves four roles with Native's shared colour reader.

Run from the repository root: `py -3.13 pasdu/web/stage.py pasdu/pasdu.ygg <fresh-runtime>/editions/pasdu`. Use `face.html?edition=editions/pasdu/edition.json`. Current WEB1 public runtime cannot read this edition; qualify WEB2a first. For subsequent world changes seal a fresh revision before staging. No automated push, no change to the sealed revision.
