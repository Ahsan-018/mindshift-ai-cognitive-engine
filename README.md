# MindShift 2.0

An offline cognitive training and adaptive interaction desktop application built with **Python** and **pygame-ce**, designed around responsive human-computer interaction (HCI), real-time difficulty adaptation, and divided-attention gameplay.

---

## Overview

**MindShift 2.0** is a local desktop cognitive training engine that pairs structured mental exercises with dynamic difficulty adaptation and telemetry tracking. Every session runs locally without requiring an internet connection or external media packs, storing player profiles, trial-by-trial performance, adaptation history, and unlocked achievements in a local SQLite database.

---

## Core Cognitive Modules & Modes

* **Training Modes:** Practice individual cognitive modules at your own pace with immediate per-trial feedback and session analytics.
* **Adaptive Mode:** Evaluates recent accuracy, response speed, error patterns, and round progression to offer contextual difficulty or format recommendations between rounds/waves.
* **Challenge Mode:** Higher-tempo rounds with stricter timing/lives constraints designed to test sustained focus and speed under pressure.
* **Dual-Task Missions (`games/dual_task.py`):** Divided-attention missions pairing a primary task with a live side-panel monitor and separate per-task metrics:
  * **Memory + Symbol:** Recall target grid tiles while monitoring the side panel and pressing `SPACE` on target symbols.
  * **Focus + Count:** Click matching arena targets while keeping a silent count of target flashes for end-of-wave reporting.
  * **Sequence + Signal:** Solve number sequences while responding to secondary signal flashes with `SPACE`.
* **Interactive Brand Emblem (`splash.py`):** Features a layered hexagonal cognitive-shift emblem with hover glow, click-pulse feedback, and smooth animation.

---

## Key Technical & HCI Features

* **Fixed `1280x720` Dark UI & 60 FPS Loop:** Locked 60 FPS frame cap using delta-time (`dt`) updates for consistent motion, timers, and animations across hardware setups.
* **Local SQLite Persistence (`mindshift.db`):** Tracks player profiles, session summaries, individual trial attempts, adaptive recommendations/decisions, and achievement progression.
* **Procedural Audio Synthesizer:** Real-time `numpy`-generated sound effects with zero external audio asset dependencies.
* **Accessible HCI Controls:**
  * **High-Contrast Mode** for stronger visual separation.
  * **3 Text Sizes** (`Small`, `Medium`, `Large`) with layout-safe spacing.
  * **Animation Toggle** to reduce motion or speed up transitions.
  * **Confirmation Dialogs** before exiting active sessions with unsaved progress.
  * **Full Keyboard Navigation** supporting `Tab`, `Shift+Tab`, `Enter`/`Space`, and `Esc`.

---

## Project Structure (High-Level)

* `core/` — Constants, application state flow, database layer, and adaptive tracking/recommendation logic.
* `games/` — Core training modules (`memory_matrix.py`, `focus_rush.py`, `logic_lab.py`) and `dual_task.py` missions.
* `ui/` — Screens (`splash.py`, dashboard, analytics, results, etc.) and reusable UI components.
* `utils/` — Scoring, session summaries, and helper utilities.

---

## Windows 10/11 + VS Code Setup

1. **Open Folder in VS Code**
   Open the `MindShift2` directory in VS Code via **File > Open Folder...** (`C:\Users\Ahsan\3D Objects\MindShift2`).

2. **Open Integrated Terminal**
   Press `Ctrl + ~` in VS Code to open the terminal inside the project root.

3. **Create and Activate a Virtual Environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
