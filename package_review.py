"""Bundle public-facing review materials from an explicit allowlist."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
root=Path(__file__).resolve().parent
with ZipFile(root/"public"/"beta-review.zip","w",ZIP_DEFLATED) as archive:
    for name in ("RIOT_APPLICATION.md","BETA_HOSTING.md","integration.md","SECURITY.md","README.md","LAUNCH.md","release/audit.json","release/render-summary.json","release/TEST_RESULTS.md"):
        archive.write(root/name,name)
    for screen in sorted((root/"release/screens").glob("*.webp")):
        archive.write(screen,"screens/"+screen.name)
