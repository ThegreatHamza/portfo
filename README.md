# Hamza Mohamed Mahamoud · Web developer, AI agents and automation

Bilingual (English / French) portfolio and CV of Hamza Mohamed Mahamoud: web apps, AI agents and automations,
built and deployed from Djibouti.

Live: https://hamza-mahamoud.vercel.app (English) · https://hamza-mahamoud.vercel.app/fr/ (French)

## What's inside
- `data/profile.json`: **single source of truth** for the site and the CVs, in both languages
- `tools/build.py`: generates `index.html` (EN), `fr/index.html` (FR) and both CV PDFs
- `cv/Hamza-Mohamed-Mahamoud-CV-Dev-EN.pdf`, `cv/Hamza-Mohamed-Mahamoud-CV-Dev-FR.pdf`: A4, one page
  (`Hamza-Mohamed-Mahamoud-CV.pdf` at the root is a copy of the English CV so old links keep working)
- `styles.css`, `script.js`: static site, no framework
- `img/`: app screenshots, portrait, social preview · `fonts/`: self-hosted Bricolage Grotesque

## Design
The hero plays one real automation (Telegram request → AI model on OpenRouter → Google Docs → Gmail) once on load.
Colours come from the Djibouti flag and are used as signals: blue for data moving, green for done or live.

## Update the content
1. Edit `data/profile.json`.
2. Run `python3 tools/build.py` (needs Google Chrome or Chromium for the PDFs; `--no-pdf` skips them).
3. Commit and push: Vercel redeploys automatically.

The civil engineering portfolio lives in a separate repo: https://github.com/ThegreatHamza/MyCivilPortfolio
Contact: hamzamohamedmoud@gmail.com · +253 77 23 07 24
