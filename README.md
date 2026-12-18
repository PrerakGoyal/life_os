# LifeOS — Personal Desktop Edition

A local-first Windows-friendly personal life planner inspired by the supplied planner screenshots. All data belongs to you. No account, subscription, API keys, internet connection, or third-party Python libraries are required to run it.

## Start on Windows
1. Extract the ZIP into a normal folder (not inside the ZIP).
2. Install Python 3.10+ from https://www.python.org/downloads/windows/ if necessary. Include Tcl/Tk and the Python launcher in the installation (normally enabled).
3. Double-click `Launch_LifeOS.bat`. Alternatively, open Command Prompt in the extracted folder and run `py -3 lifeos.py`.
4. The first launch opens an empty personal workspace. Add your own goals, habits and tasks. The display name defaults to Prerak and can be changed in Settings.

To avoid a console window, use the optional Windows EXE builder or launch using `pythonw.exe lifeos.py` from an installed Python environment. `Build_Windows_EXE.bat` installs PyInstaller into a private build environment and creates `dist\LifeOS.exe`. This optional build requires internet access and a Windows Python installation. The provided ZIP is source + launcher, not a prebuilt Windows executable. The Windows executable build was not run in this Linux test environment.

## Included
- Home: live daily completion counters, schedule, habit check-ins, goal progress.
- Plan: daily and weekly scheduled task lists, priorities, time blocks, unscheduled inbox and editing/rescheduling by date and time.
- Habits: daily/weekday frequency, numerical targets, historical check-ins, current streak and heatmap.
- Routines: daily/weekly/monthly checklists with separate persisted period logs.
- Goals: numeric targets, manual progress, linked task contributions and milestone tasks. Undoing a task reverses the contribution automatically.
- Notes: searchable plain-text notes with tags.
- Reset: saved weekly reflection and life satisfaction ratings.
- Your Year: annual heatmap, latest saved life wheel and goal overview.
- Workouts: weekly training log with session duration, type, status and exercise notes.
- Money: manual INR income and expense tracking and monthly balance.
- Projects, Bucket List, Meals, Library, Learning, Travel, Household, People and Challenges: lightweight editable collections with dates, status and details.
- Settings: theme, name, JSON export and SQLite database backups.

## Data and privacy
Windows database: `%LOCALAPPDATA%\LifeOS\lifeos.db`. On Linux/macOS, the fallback is `~/.local/share/LifeOS/lifeos.db`. It is created on first launch. Moving or deleting the app source does not erase it. Data is not encrypted; use operating system access controls and encrypted disk storage for sensitive information. To restore a database backup, close LifeOS, preserve a copy of the existing database, then replace `lifeos.db` at the path above with your backup. JSON export is for portability and inspection; there is no JSON import UI.

## Limitations
This is a functional first personal edition, not a pixel-perfect recreation. No drag-and-drop calendar, hourly grid, automatic recurring tasks, notifications, AI, multi-device sync, vision-board uploads, advanced fitness/meal/finance analytics, or automatic project dependencies. Time blocks are edited through the task form. The lightweight lifestyle collections are not specialised standalone applications. Habit frequencies are daily or weekdays. The app uses the computer's local date. Deleting records deletes associated logs; back up before deletion. Past task/habit analytics reflect current records and can change if records are edited/deleted. No claims of medical or financial advice.

## Verification
Run `python -m unittest -v` in this folder in a desktop session. The two automated tests cover database persistence, log upsert uniqueness and cascade deletion, goal contribution/undo, habit streak, routine period separation, and opening all 20 screens with sample records. Tests passed under Linux/Xvfb; native Windows execution and packaging were not independently verified.
