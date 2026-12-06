# 🦋 Setup: Jaima Islam's Wisteria Mansion profile

1. **Make your profile repo.** On GitHub, create a **public** repository named exactly `jaimaSad23`, so it's `github.com/jaimaSad23/jaimaSad23`. GitHub shows its README on your profile.
2. **Upload everything** in this folder, keeping its layout:
   ```
   README.md
   assets/  (header, divider, title-skills, skills, title-missions, missions, title-garden, footer .svg)
   .github/workflows/snake.yml
   ```
   Easiest way: in the repo click **Add file → Upload files** and drag the files in. The `.github` folder is hidden on some computers. If it doesn't upload, click **Add file → Create new file**, name it `.github/workflows/snake.yml`, and paste in the file's contents.
3. **Start the contribution animation.** Go to the repo's **Actions** tab → *Generate Kocho contribution animation* → **Run workflow**. It creates an `output` branch with `snake-kocho.svg` and refreshes every 12 hours.
   If it fails with a permission error: Settings → Actions → General → Workflow permissions → **Read and write**.
4. **Customize.**
   - Skill icons: edit the `i=` list in the two skillicons URLs (all names: https://skillicons.dev).
   - Typing lines: edit the `lines=` part (use `+` for spaces, `;` between lines).

**Palette:** sakura pink `#f7a8c4` · lavender `#c8a2ff` · violet `#8e5bd6` · teal `#8fe3d8` · night `#1b0f2e`

**Training Records:** After uploading the updated files, go to Actions → Update Training Records → Run workflow. It saves two local SVG cards and refreshes them daily. No external stats-card service or personal access token is needed. If pushes are blocked, allow Actions read/write permissions and check branch protection. The cards show public repository statistics and language bytes from public non-fork repositories. The existing streak and activity images are unchanged.
