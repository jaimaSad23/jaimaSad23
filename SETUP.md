# 🦋 Setup: Jaima Islam's Wisteria Mansion profile

1. **Make your profile repo.** On GitHub, create a **public** repository named exactly `jaimaSad23`, so it's `github.com/jaimaSad23/jaimaSad23`. GitHub shows its README on your profile.
2. **Upload everything** in this folder, keeping its layout:
   ```
   README.md
   assets/  (header, divider, title-skills, skills, title-missions, missions, title-garden, footer .svg)
   .github/workflows/snake.yml
   .github/workflows/training-records.yml
   scripts/update_stats.py
   ```
   Easiest way: in the repo click **Add file → Upload files** and drag the files in. The `.github` folder is hidden on some computers. If it doesn't upload, click **Add file → Create new file**, name it `.github/workflows/snake.yml`, and paste in the file's contents.
3. **Start the contribution animation.** Go to the repo's **Actions** tab → *Generate Kocho contribution animation* → **Run workflow**. It creates an `output` branch with `snake-kocho.svg` and refreshes every 12 hours.
   If it fails with a permission error: Settings → Actions → General → Workflow permissions → **Read and write**.
4. **Customize.**
   - Skill icons: edit the `i=` list in the two skillicons URLs (all names: https://skillicons.dev).
   - Typing lines: edit the `lines=` part (use `+` for spaces, `;` between lines).

**Palette:** sakura pink `#f7a8c4` · lavender `#c8a2ff` · violet `#8e5bd6` · teal `#8fe3d8` · night `#1b0f2e`

**Training Records:** Copy all files (including `scripts/` and `.github/`) into the repository root. The workflow runs on every push to main and daily. You can also run it manually in Actions → Update Training Records. It refreshes three local SVGs using GitHub public data; no personal access token is needed. The supplied cards are a public snapshot from Dec 6, 2026: language percentages initially represent primary languages by repository count, then switch to language bytes in non-fork public repositories after the first refresh. The activity graph starts with actual contributions through Dec 6. If the contribution API fails, the previous graph is kept and a warning appears in the workflow log. If pushes are blocked, check Settings → Actions → General → Workflow permissions and branch protection. Pull changes in GitHub Desktop after the workflow runs. The existing streak image and contribution animation are unchanged.

The README now uses `assets/mansion-records.svg` and `assets/language-records.svg` (new names to avoid stale image caches). Older `github-stats.svg` and `top-languages.svg` files can be left unused or deleted. If you still see old placeholders, verify the new README and both new SVGs are committed on main, then run Update Training Records manually.
