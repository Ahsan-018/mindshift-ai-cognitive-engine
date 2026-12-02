# MindShift 2.0

An offline cognitive training & adaptive interaction desktop game built with Python and `pygame-ce`.

## Features (Phase 1)
- Fixed 1280x720 dark futuristic UI running at a locked 60 FPS cap with delta-time transitions.
- Local SQLite database (`mindshift.db`) storing player profiles, session histories, attempts, adaptations, and achievements.
- Procedural numpy audio synthesizer (no external audio assets required).
- Accessible HCI controls: High-Contrast mode, 3 dynamic text sizes (Small, Medium, Large), animation toggles, confirmation dialogs, and full keyboard navigation (`Tab`, `Shift+Tab`, `Enter`/`Space`, `Esc`).

## Windows 10/11 + VS Code Setup

1. **Open Folder in VS Code:**
   Open the `MindShift2` directory in VS Code (`File > Open Folder...`).

2. **Open Terminal (`Ctrl + ~`) and Create Virtual Environment:**
   ```powershell
   python -m venv .venv