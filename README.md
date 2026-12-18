# LifeOS Desktop 2.0 — Personal Edition

An offline, local-first Windows-friendly personal planner. Version 2 builds on the original LifeOS 1.0 code and retains the same database schema and location. No account, subscription, API key, cloud connection, or mandatory third-party Python package is required.

## Upgrade from 1.0
1. Close the old application. Back up your database using Settings > Back up SQLite database (recommended).
2. Extract this ZIP to a new folder, separate from v1.
3. Double-click `Launch_LifeOS.bat`. Python 3.10+ with Tkinter is required (standard Python Windows installer).
4. Your tasks, goals, logs, notes and preferences are read from the existing `%LOCALAPPDATA%\LifeOS\lifeos.db`. Nothing is imported or deleted automatically. On Linux/macOS the fallback is `~/.local/share/LifeOS/lifeos.db`.

For a new installation, follow steps 2–3. The workspace starts empty. The sample records in the preview are illustrative, not injected into your database.

## What's new
- Persistent navigation shell, eased 120ms page slide-in, button hover feedback, scroll position retained during same-page updates, optional motion disable in Settings. Ctrl+K focuses quick capture; Ctrl+N opens the task form.
- Planner: hourly daily and seven-column weekly schedule, time blocks, top priorities, task list and inbox. Drag existing time blocks to new times/dates (15-minute increments; duration preserved). Select the arrow beside an inbox or task-list item, then click an empty timeline slot to schedule it. Double-click/right-click a block or click a task title to edit or change its date/time. Scroll the schedule using its own scrollbar. Overlapping blocks can obscure one another; use task list to edit them.
- Routines: three-column checklist cards and seven-day completed daily-step chart. Weekly/monthly routines retain their separate period histories and are excluded from the daily-step chart.
- Goals: filter by life area, visual cards, progress bar, linked next actions and optional cover images. Completion/undo still updates linked goal contributions.
- Habits: filterable responsive heatmap, hover date details and click a cell to open historical check-in. Future dates do not count toward completion. Supports existing daily/weekday schedules and numerical targets.
- Your Year: annual heatmap, saved life wheel and year-specific image vision board. Images are embedded locally in SQLite so backups include them.
- Workouts: weekly seven-day card view, one-click done/planned toggle, completed session/time/active-day totals, duration chart and exercise notes.
- All original 20 screens, including Home, notes, weekly review, finance and lightweight lifestyle collections, remain available.

## Images
PNG/GIF are supported by built-in Tkinter. For JPEG/WebP and automatic photo resizing, optionally install Pillow using `py -3 -m pip install Pillow`. The included `Enable_Photo_Support.bat` does the same. This optional step requires internet. Uploaded images are copied into the database; choose files under 20 MB. Large images can increase backup size.

## Standalone Windows EXE
`Build_Windows_EXE.bat` installs PyInstaller (and Pillow for photo support) in an isolated build environment and creates `dist\LifeOS.exe`. Internet is needed for the build only. This ZIP contains source and launch/build scripts, not a precompiled Windows EXE. Native Windows execution and EXE building were not verified in the Linux test environment.

## Local data and privacy
The database is not encrypted. Use OS access controls and encrypted storage for sensitive information. Settings includes SQLite backup and JSON export. To restore a backup: close LifeOS, preserve a copy of the current database, then replace `lifeos.db` with your backup. JSON export is not an import mechanism. Do not run v1 and v2 concurrently against the same database. Deleting a record removes its associated logs. V1 can still read its original record types; the new vision board and covers only appear in v2.

## Known limits
This is an upgraded Tkinter desktop app, not an exact recreation or native GPU-rendered interface. Animation is limited to page slide-ins and hover feedback. Calendar blocks do not have collision-aware column layout or drag-to-resize; edit the task form to resize. Inbox scheduling uses select-and-click, not drag from the sidebar. No automatic task recurrence, notifications, AI, sync, rich-text notes, advanced nutrition tracking or specialised finance integrations. Lifestyle collections remain simple records. The original routine log system records checklist IDs; changes to a routine's steps may change how older logs are interpreted.

## Testing
Run `py -3 -m unittest -v` in the extracted folder with a desktop available. Seven automated tests passed under Linux/Xvfb: v1 storage/log persistence and goal undo, all 20 screen smoke checks, actual canvas drag, move identity/duration, inbox placement, persistent navigation and page transitions, and vision record persistence. Native Windows verification remains pending.
