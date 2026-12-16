# PASDUNET · First Native Master

This branch adds only the authored computer definition and provisional MASTER2b recipe. Existing world, palette, publication files and Python publisher are unchanged. Revision 2 is selected because the existing publication is revision 1 at the branch base. If the publication has advanced independently, choose the next unused revision before sealing.

In the MASTER2b STEIN computer, mount the repository's bundle folder RO as A:, and the repository root RW as B: (or any separate writable output folder). Choose unused letters if occupied.

    package check A:/package-draft.json
    package seal A:/package-draft.json B:/pasdu-r2.ygg

The result is a fresh expanded directory, not an archive. No Python or external sealer is involved. The recipe names the existing palette at web/palettes/pasdu.json rather than duplicating or renaming it. Verify actual browser boot from a separately served candidate before changing the website. The existing hosted docs tree is a publication store, not a single exact expanded bundle; do not seal into it or overwrite revision 1. Future native publication-to-store automation is a separate feature. No change to the active site's pointer in this branch.
