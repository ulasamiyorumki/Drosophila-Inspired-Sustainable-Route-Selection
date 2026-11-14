# Project Setup & GitHub Collaboration Guide (macOS + Windows)

**Project:** Drosophila-Inspired Sustainable Route Selection  
**GitHub repository:** https://github.com/ulasamiyorumki/Drosophila-Inspired-Sustainable-Route-Selection

This guide explains how to install Visual Studio Code, download the project, open it, and collaborate through GitHub on **macOS and Windows**.

---

## 1. Install Visual Studio Code

1. Open the official website: https://code.visualstudio.com/
2. Download the installer for your operating system.
3. Install and open Visual Studio Code.

> Use **Visual Studio Code**, not Visual Studio.

## 2. Check whether Git is installed

In VS Code, open **Terminal → New Terminal** and run:

```bash
git --version
```

If a Git version appears, continue to Step 3.

### If you use macOS

If Git is unavailable, run this in Terminal:

```bash
xcode-select --install
```

Follow the installation prompts, then run `git --version` again.

### If you use Windows

If Git is unavailable:
1. Download **Git for Windows** from https://git-scm.com/download/win
2. Install it using the recommended/default options.
3. Restart VS Code.
4. Open a new terminal and run `git --version` again.

If VS Code's terminal still cannot find Git, restart VS Code or your computer.

---

## 3. Download the repository

Open **Terminal → New Terminal** in VS Code.

### macOS

Run:

```bash
git clone https://github.com/ulasamiyorumki/Drosophila-Inspired-Sustainable-Route-Selection.git ~/Desktop/Drosophila-Inspired-Sustainable-Route-Selection
```

### Windows (PowerShell terminal)

Run:

```powershell
git clone https://github.com/ulasamiyorumki/Drosophila-Inspired-Sustainable-Route-Selection.git "$HOME\Desktop\Drosophila-Inspired-Sustainable-Route-Selection"
```

The project will be downloaded to a folder on your Desktop.

### Open the project in VS Code

In VS Code, select **File → Open Folder...**, then open:

- **macOS:** `Desktop/Drosophila-Inspired-Sustainable-Route-Selection`
- **Windows:** `Desktop\Drosophila-Inspired-Sustainable-Route-Selection`

If the folder already exists, do not run `git clone` again. Open the existing folder and follow Step 5 to update it.

**Private repository:** If GitHub reports that the repository cannot be found or access is denied, ask the project owner to grant your GitHub account access.

---

## 4. Read the project documentation

1. Open `README.md` in VS Code.
2. Read the research question, scope, workflow, and data sources.
3. Confirm your assigned task, expected output, and deadline with the team.
4. Follow the project-specific setup instructions if the project later requires additional libraries or tools.

The project evaluates a Drosophila-inspired route-selection model against conventional route-selection methods. Do not assume the model will automatically outperform them. Distance, estimated travel time, and estimated CO₂ are evaluation measures; estimated emissions must not be described as measured values.

**Current implementation:** M2-v2 is the active exploratory LIF SNN; the M1/C1–C7 material in the main README and older experiment documents is historical. Read the current implementation summary in `docs/nine_class_snn_review_2026-11-14.md` and the M2 parameter ledger in the `Assumptions` tab of `Mapping Tablosu/Drosophila_Mapping_ve_Minimum_SNN.xlsx`. M2 runs through `Source/Model/m2_nine_class_snn.py`; each `select_route()` call records the run and candidate results in `Source/Database/route_selection.sqlite3`.

---

## 5. Get the latest changes with `git pull`

Before starting work, open a terminal in the project folder.

### Move into the project folder

**macOS:**

```bash
cd ~/Desktop/Drosophila-Inspired-Sustainable-Route-Selection
```

**Windows PowerShell:**

```powershell
cd "$HOME\Desktop\Drosophila-Inspired-Sustainable-Route-Selection"
```

Then run:

```bash
git status
git pull
```

- `git status` shows your local changes and current branch.
- `git pull` downloads and merges changes from the remote repository into your current branch.

If you have uncommitted changes, inspect `git status` before pulling. If Git reports a conflict, do not randomly delete files; ask the team for help.

---

## 6. Create a branch for your task

Whenever possible, work on a separate branch instead of directly changing `main`.

Create a branch (replace the example name with a short description of your task):

```bash
git switch -c task/short-task-name
```

Example:

```bash
git switch -c task/test-scenarios
```

Check the current branch:

```bash
git branch --show-current
```

If the branch already exists, switch to it rather than creating it again:

```bash
git switch task/test-scenarios
```

Agree with your teammates before multiple people work on the same branch.

---

## 7. Upload your changes with Git

### 7.1. Review the changes

```bash
git status
git diff
```

### 7.2. Stage only the files you intend to share

Example:

```bash
git add README_TEAM_SETUP_MAC_WINDOWS.md
```

Replace the filename with the files you actually changed. Review `git status` before committing. Do not use `git add .` without checking what it will include.

### 7.3. Create a commit

```bash
git commit -m "Describe your change"
```

Example:

```bash
git commit -m "Add route test scenarios"
```

### 7.4. Push your branch to GitHub

For the first push of a new branch:

```bash
git push -u origin task/short-task-name
```

Replace the branch name with your own. For later pushes from that branch, this is usually enough:

```bash
git push
```

If the team uses Pull Requests, open GitHub, create a Pull Request from your branch, and ask a teammate to review it. Follow the team's rules before merging anything into `main`.

---

## 8. Recommended routine for every work session

1. Open the project folder in VS Code.
2. Run `git status`.
3. Switch to your task branch.
4. Run `git pull` if appropriate and your local changes are safe.
5. Complete your assigned work.
6. Save and review changes with `git diff`.
7. Stage the intended files, commit, and push.
8. Open or update a Pull Request if required.
9. Tell the team what is complete and what remains.

---

## 9. Common problems

### `git: command not found`

- **macOS:** run `xcode-select --install`.
- **Windows:** install Git for Windows from https://git-scm.com/download/win, then restart VS Code.

### The destination folder already exists

Do not clone over it. Open the existing project folder and run `git status`; if appropriate, run `git pull`.

### `Repository not found` or access denied

Check the URL. If the repository is private, the project owner must grant your GitHub account access.

### `Your local changes would be overwritten by merge`

Run `git status` and review your changes. Commit or safely preserve them before pulling. If unsure, ask the team for help.

### Merge conflict

Git will identify conflicting files. Open them in VS Code, compare both versions, and agree with the teammate involved before resolving. Save the resolved files and check `git status`.

### Accidentally worked on the wrong branch

Avoid reset or force commands. Run `git status` and ask for help before trying to move or discard changes.

---

## 10. Team safety rules

- Never commit passwords, API keys, access tokens, or personal data.
- Do not commit local virtual environments or temporary files.
- Do not overwrite or delete another teammate's work.
- Avoid `git push --force` and `git reset --hard` unless the project owner explicitly guides you.
- Document data sources and assumptions.
- Clearly label estimated CO₂ values as estimates.

---

## 11. Final checklist

- [ ] Visual Studio Code is installed.
- [ ] `git --version` works.
- [ ] The repository is downloaded to the Desktop.
- [ ] The project folder opens in VS Code.
- [ ] I have read `README.md`.
- [ ] I can access the GitHub repository.
- [ ] I know my task, expected output, and deadline.
- [ ] I created or switched to my task branch.
- [ ] I reviewed my changes before committing.
- [ ] I pushed my branch and opened a Pull Request if required.

If you get stuck, send the exact error message and mention which step you were following to the project owner or software team.
