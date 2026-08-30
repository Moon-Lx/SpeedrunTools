# KH2FM Battle Timer Mod (kh2-battle-timer) — Installation Guide

A practice mod for the PC version of KINGDOM HEARTS HD 1.5+2.5 ReMIX (KH2FM)
that adds an **elapsed-time battle timer** for RTA practice. The game's own
native timer UI appears automatically in forced battles that award victory
bonuses (boss fights and forced mob fights).

---

## 1. Features

- When a battle starts, the native timer UI (the same one used in the 2nd Pete
  battle and Coliseum cups) appears at the top-left and **counts up in
  minutes'seconds"centiseconds** (caps at 99'59")
- **In-game time (IGT)**: the timer pauses automatically during pause menus
  and mid-battle cutscenes
- Stops on victory or defeat. **Continue → Retry restarts the count from 0**
- Runs entirely on the game engine's mission system — no resident tools or
  scripts required, frame-accurate timing
- Coverage: **162 battles** (all story bosses, forced mob fights such as the
  Day 1 Dusk fight, Sephiroth, Lingering Will, Absent Silhouettes,
  Organization XIII Replica Data, Cavern of Remembrance forced fights, etc.)
- Works with both the English and Japanese game versions (one mod contains
  files for both)

### Not covered (by design)

- Coliseum / minigames / Atlantica / Mushroom XIII
- **Battles that already display a native timer** (2nd Pete battle, Demyx
  battles, the Space Paranoids Data Space, the Spooky Cave, etc.) — use the
  native display there. See `対象外戦闘一覧_Excluded_Battles.md` (bilingual)
  for the full list

---

## 2. Requirements

| Item | Where to get it |
|---|---|
| KINGDOM HEARTS HD 1.5+2.5 ReMIX (PC) | Steam / Epic Games Store |
| OpenKH Mods Manager (includes panacea) | `openkh.zip` from https://github.com/OpenKH/OpenKh/releases |
| This mod | `kh2-battle-timer.zip` |

- Mods load through **panacea** (a file-redirection loader).
  **No game files are modified**; disabling the mod restores everything.
- Verified on the Steam English release (as of August 2026). The Japanese and
  Epic versions use the same mechanism but are untested.

---

## 3. Installation

### 3-1. Setting up OpenKH Mods Manager (first time only)

1. Extract `openkh.zip` to any folder (e.g. `C:\OpenKH`)
   — do NOT place it inside the game's installation folder
2. Run `OpenKh.Tools.ModsManager.exe`; the setup wizard starts.
   Page-by-page:

**(1) Game edition**
- Change "Game edition" to **PC Release** (default is OpenKH Game Engine)
- "Japanese version or Global version" → **Global** for the English release
  (Japanese for the JP release)
- "Select the launcher" → **Steam** (the default is Epic Games Store — Epic
  users keep it)
- Press **Detect Installations** and confirm the 1.5+2.5 folder field is
  filled (set it manually if not)
- The 2.8 field may stay empty → **Next**

**(2) Install OpenKH Panacea**
- Keep Game Collection on "KINGDOM HEARTS HD 1.5+2.5 ReMIX"
- **LuaBackend users: before pressing the button, do step 1 of §3-2 Case A (copy `DBGHELP.dll` to `LuaBackend.dll`)**
- Press **Install Panacea** → the page should now say
  "OpenKH Panacea is installed!" → **Next**
- (If it already says installed, just press Next. Do **not** press
  Remove Panacea)

**(3) Install Lua Backend**
- **Normally just press Next** (both if you don't use LuaBackend and if you
  set it up per §3-2 — the page may say "not installed" even then; that is
  harmless)
- Only check games and press "Install and Configure Lua Backend" if you want
  the wizard to manage LuaBackend for you. Never press
  "Uninstall Lua Backend"

**(4) Launch Games Directly (Steam)**
- Optional. **Normally just press Next**
- Only press "Create steam_appid.txt" if you want to launch the game straight
  from Mods Manager (Steam itself must be running, or the game crashes)

**(5) Set Game Data Location (extraction)**
- Check **KH2-43GB** (KH1/BBS/ReCoM are not needed for this mod)
- To save disk space, also check "**Skip Extracting Remastered Files**"
  (down to roughly 10GB; the warning about visual issues in image mods does
  not affect this mod — it ships its own HD images)
- Do **not** check "Skip Game Extraction" (non-Lua mods would stop working)
- Press **Extract game data** (can take tens of minutes) → **Next**

**(6) You're set!** → **Finish**

### 3-2. Using it together with LuaBackend Hook (important)

Panacea and LuaBackend Hook both operate under the same file name
(`DBGHELP.dll`), so they cannot coexist as-is. To use both, set up the
following arrangement:

- `DBGHELP.dll` = **the panacea loader** (installed by Mods Manager)
- `LuaBackend.dll` = **a copy of the LuaBackend Hook DLL** (loaded
  automatically by panacea)

**Case A: LuaBackend is already installed**

1. **Before** installing panacea, copy the game folder's `DBGHELP.dll`
   (at this point it is the LuaBackend DLL) to `LuaBackend.dll`
2. Install panacea from Mods Manager (= the "Install Panacea" button on
   wizard page (2), see §3-1; `DBGHELP.dll` is replaced by the panacea loader)

**Case B: installing LuaBackend fresh**

1. Take `DBGHELP.dll` from the release zip at
   https://github.com/Sirius902/LuaBackend/releases and copy it into the game
   folder **named `LuaBackend.dll`**
2. Also place the zip's `LuaBackend.toml` in the game folder and configure it
   (for the Steam version, switch each section's `game_docs` to the
   `"My Games/KINGDOM HEARTS HD 1.5+2.5 ReMIX"` line)

**Game folder layout** (sizes are approximate — useful for telling the DLLs apart):

```
[panacea only (no Lua)]
  DBGHELP.dll          ~400KB ... panacea loader
  panacea_settings.txt        ... panacea settings

[panacea + LuaBackend, complete setup]
  DBGHELP.dll          ~400KB ... panacea loader
  LuaBackend.dll       ~900KB ... copy of the LuaBackend Hook DLL
  LuaBackend.toml             ... LuaBackend settings
  lua54.dll                   ... LuaBackend runtime
  panacea_settings.txt        ... panacea settings
```

### 3-3. Installing the mod

1. In Mods Manager, use the add-mod button and choose the option to
   **install a mod from a zip archive**, then select `kh2-battle-timer.zip`
2. When **KH2FM Battle Timer** appears in the mod list, enable its checkbox
3. Run **Mod Loader → Build** (this can take a few minutes — the mod contains
   many files)
4. Launch the game normally (from Steam/Epic)
5. Enter any covered battle — if the timer appears at the top-left, you're done

### 3-4. Using it with the Japanese version

The mod already contains the Japanese files, so the same zip works.

1. Run the Mods Manager setup against the **Japanese installation folder**
   (`KINGDOM HEARTS -HD 1.5+2.5 ReMIX-JP`) and install panacea there
   (same wizard flow as §3-1 — the only difference is choosing **Japanese**
   on page (1))
   — if you use both versions, the easiest approach is to keep a second copy
   of OpenKH in another folder
2. If that install also uses LuaBackend, apply the fix from 3-2 there as well
3. Enable the mod → Build → launch

---

## 4. Updating / disabling / uninstalling

- **Disable temporarily**: untick the mod and Build again
- **Update**: install the new zip over the old one and Build
- **Full removal**: uninstall panacea (from the Mods Manager menu, or manually
  delete **`DBGHELP.dll` (the panacea loader) and `panacea_settings.txt`**
  from the game folder)
  - Note: if you were also using LuaBackend, removing panacea leaves nothing
    to load `LuaBackend.dll`. To keep using LuaBackend, **rename
    `LuaBackend.dll` back to `DBGHELP.dll`** (its original standalone setup)

---

## 5. Troubleshooting

| Symptom | Fix |
|---|---|
| No timer appears | Did you run Build? Is the battle in the excluded list (§1)? |
| The timer graphics look corrupted | Re-run Build. If it persists, report the battle name |
| The F2 console stopped opening | Apply the LuaBackend fix from §3-2 |
| Reinstalling panacea doesn't load mods | The game folder's `DBGHELP.dll` may still be the ~900KB LuaBackend one (the installer can skip replacing it). Copy `Apps\OpenKH.Panacea.dll` from your OpenKH folder into the game folder as `DBGHELP.dll` (keep the LuaBackend copy as `LuaBackend.dll`) |
| Conflicts with another mod | Mods that replace the **same mission files (msn)** — e.g. the Randomizer's GoA ROM — will conflict. Put the mod you want to win higher in the Mods Manager list |
| The game no longer boots | Disable all mods, Build, and retry to isolate; remove panacea if needed |

---

## 6. Notes

- For personal use. **Redistributing this mod (re-uploading or secondary
  distribution) without the author's permission is prohibited.**
- Battle balance and game progression are untouched — the mod only adds a
  display element to each mission definition.
- The timer may remain on screen during the victory-bonus screen; the
  measurement itself has already stopped.
