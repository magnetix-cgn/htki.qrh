# HTKI QRH Agent Instructions

Read and verify https://htki.de/rules/ and https://htki.de/rules/domain-whitelist.json before work.
This repository owns the maintained HTKI Rules source and public Rules tree.
Edit scripts/rules/source.html, then generate rules/index.html and rules/rules.json together.
Preserve existing IDs, rule meaning, bilingual text, public URLs and revision history.
Increment the visible Rules version/date for content changes and create a focused commit.
Run the generator consistency check and tests before the existing guarded push.
Use the existing /home/magnetix/projects/xvx/xvx-venv/bin/python on ChaosFrame; do not create an environment.
Use scripts/deploy/deploy-to-ai.sh --rules-only from the exact clean pushed release.
Never deploy surrounding website files, change access controls or edit live source directly.
Verify actual HTTPS bytes before claiming a live release. Keep private data and runtime artifacts out of Git.
New documentation and source comments must be in English. Preserve the existing published German Rules.
Open proposals remain proposals until reviewed, approved, released and publicly verified.
Keep the existing HTKI-QRH-001 task/flight reference and report actual acceptance and publication status.
