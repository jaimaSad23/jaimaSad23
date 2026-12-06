# Butterfly Mansion — installation

1. Create a public repository named exactly after your GitHub username, with a README.
2. Clone it using GitHub Desktop (File > Clone repository) and open the local folder.
3. Extract this ZIP. Copy the contents of the extracted `Butterfly_Mansion_Jaima` folder into the cloned repository root. Include the hidden `.github` folder; do not copy the surrounding folder itself. If you already have a README, back it up before replacing it.
4. In GitHub Desktop, review the changes, commit them, then push origin.
5. Open the repository on github.com, go to Actions > Butterfly contribution animation > Run workflow. If Actions is disabled, enable it. The workflow updates the contribution calendar daily. If git push is denied, check Settings > Actions > General and your branch rules; allow the workflow to write to the repository. No personal access token is required for the intended public-data workflow.
6. Edit README.md to personalize your biography, skill badges and project links.

The original butterfly/petal GIF is local and loops without scripts. SVG divider and calendar use SMIL animation, which may be static on some viewers. GitHub's surrounding interface and native contribution graph cannot be restyled by a README. The calendar uses the contribution data available to the workflow token; private contributions may be omitted. No official anime artwork is included. This package has not been deployed to a live GitHub account.

To edit or regenerate the animated banner, open scripts/make_banner.py and edit NAME, TITLE or TAGLINE. Install Pillow with `python -m pip install pillow` and run `python scripts/make_banner.py`. This is optional: the GIF is already included.
