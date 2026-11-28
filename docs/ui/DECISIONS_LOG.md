# Interface redesign: decisions log

One line per choice the specification leaves open (specification preamble).

1. "This folder" of the work order is the git repository `emometria-release` (the only checkout on branch `study2`, holding the package zip); `../emometria-ui` therefore sits next to it in `Emometria_releases/`.
2. Version 3 of the specification arrived during step 1; it was extracted over `docs/ui/` before any file of `docs/ui/` had been written, so nothing was lost, and step 1 includes `OUTPUT_INVENTORY.md`.
3. Fonts: Inter 4.1, Source Serif 4 (4.005) and JetBrains Mono 2.304 were downloaded from their official releases (SIL Open Font Licence 1.1); only the weights used are bundled (Inter 400 to 700, Source Serif 4 400, 600, 700, JetBrains Mono 400 and 500), each folder with its licence file.
4. Colours: the tokens of Section 4.1 are the core. The mock-ups also use lighter and darker steps of the same hues (borders, tracks, text on ink, for example `#11396C` for the active rail item); these are kept as named supporting tokens in `ui/tokens.py`, so that every colour still comes from that module and the mock-ups are reproduced exactly.
5. Ground colour: the mock-ups use both `#F3F5F8` and `#F3F6FA` for the window; the token value `#F3F5F8` is used everywhere.
6. Pixel sizes of the mock-ups are applied as pixel sizes; Qt fonts take whole pixels, so 14.5 px is drawn at 15 px and 11.5 px at 12 px.
7. Card shadow: CSS draws two shadows; Qt allows one effect per widget, so one soft shadow (blur 28, offset 8, ink at 7 percent) is used.
8. Flags are drawn at 3:2 as the specification asks (official ratios differ). The coat of arms of Mexico is a simplified emblem (eagle, cactus, wreath), which reads as the flag at 30 x 20 px; the other five flags carry their full design (the United States with 50 stars, India with the 24-spoke chakra, Ethiopia with the pentagram and rays).
9. Settings: the 1.0.0 store and key names are kept (QSettings "Emometria"/"Emometria"); new keys are added next to them. `EMOMETRIA_SETTINGS_FILE` points the store at an INI file; tests and the screenshot tool use it so that the user's real settings and keys are never read or changed.
10. A stored 1.0.0 output folder that the archive guard refuses (the old default `results/`) is not used; the folder for new runs falls back to `runs/` and the guard's message is shown on the Setup screen (Section 10 item 1).
11. PI request relayed on 28 November 2026 by the Study 2 agent: the single "Test both keys, free" button of Section 6.1 and the Setup mock-up is replaced by one "Test" button beside each key. Each key is saved as it is typed (and again when its Test is pressed), stays saved, and is tested alone with the same free calls; its result (works, rejected, not set, could not reach the provider) stays beside its own field.
12. Mode cards of the Setup screen are focusable frames (Space or Enter selects), because a Qt push button cannot hold the multi-line card layout.
13. Prompt sets: the folder `prompt_sets/` is created next to `prompts/` only when the user saves a first set; it is not in `.gitignore` (which this package may not change), so the merge notes propose an ignore line.
