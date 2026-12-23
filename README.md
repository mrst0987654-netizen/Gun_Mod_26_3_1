# Gun Mod (Fabric, Minecraft 26.3)

Waffen-Mod: Sniper, Pistole, Schrotflinte, Sturmgewehr, Railgun, Minigun und RPG.
Jedes Rezept wird freigeschaltet, sobald man eine seiner Zutaten einsammelt.

## Bauen
Der GitHub-Workflow (`.github/workflows/build.yml`) startet bei jedem Push auf `main`
oder manuell unter **Actions -> Run workflow**. Die fertige Jar liegt danach unter **Artifacts**
(die Datei ohne `-sources` im Namen benutzen).

Modelle (`*_3d.json`), die gemeinsame Farbpalette (`gun_palette.png`) und die PNG-Texturen werden vor dem Build von `tools/generate_assets.py` erzeugt.
Lokal vorher einmal `python3 tools/generate_assets.py` ausfuehren, dann `gradle build` im Ordner `sniper-mod`.
