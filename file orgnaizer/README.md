# Smart File Organizer

Smart File Organizer is a Python command-line tool that scans a directory and its subdirectories, then groups files into extension folders such as `.pdf`, `.png`, and `.txt` at the root of the selected directory. It uses the final extension of each filename and treats extension case consistently, so `PHOTO.PNG` goes into `.png`.

## Features

- Recursively scans the selected directory.
- Offers a preview mode and a mode that moves files.
- Handles filename collisions by adding a numeric suffix such as `report_1.pdf`.
- Skips symbolic links and files already in their destination folders. Reports files without extensions and leaves them in place.
- Reports extension counts, renamed files, skipped files, successful moves, and errors.

## Technologies Used

- Python 3
- `pathlib` for path validation, recursive scanning, and destination paths
- `shutil` for file moves
- `sys` for exit status on invalid input or scan errors

## Installation

Install Python 3 and Git, then clone the repository and enter the project folder.

```sh
git clone https://github.com/Adii2610/Mini-Project.git
cd "Mini-Project/file orgnaizer"
```

The project uses only the Python standard library, so there are no packages to install.

## How to Run

```sh
python main.py
```

If your system exposes Python as `python3`, run `python3 main.py` instead.

1. Enter `1` for **Dry Run** or `2` for **Organize Files**.
2. Enter the path to the directory you want to scan. For example, enter `test` to preview the included sample folder from the project directory.
3. Review the console report for file movements, skips, and errors.

## Dry Run Mode

Dry Run prints the source and planned destination for each eligible file, including any collision-safe filename. It creates no directories and moves no files. Select this mode first to see how files from different subdirectories will be grouped.

## Example Output

This excerpt shows a dry run for a sample folder containing one PDF in a subdirectory.

```text
===== SMART FILE ORGANIZER =====

Select Mode:
1. Dry Run
2. Organize Files
Enter your choice: 1
Enter your directory path: C:\demo
[DRY RUN] C:\demo\incoming\report.pdf -> C:\demo\.pdf\report.pdf

...

========== DRY RUN SUMMARY ==========
Total files scanned      : 1
Total folders scanned    : 1
Files eligible           : 1
Extensionless files      : 0
Already organized files  : 0
Duplicate filenames      : 0
Files successfully moved : 0
Failed entries           : 0
Planned file movements   : 1

Dry Run completed. No changes were made.
==========================================
```

## Safety Instructions

- Test on a copy of your files and review a dry run before selecting **Organize Files**.
- Choose a specific folder containing files you intend to reorganize. Avoid targeting an entire drive, a system folder, or a repository root.
- Organize mode moves files out of their original subdirectories and has no built-in undo. If a move fails, earlier successful moves remain in place. Check the report before running again.

## Concepts Learned

- Validating command-line input and filesystem paths
- Traversing directories recursively and interpreting file extensions
- Generating unique filenames and reserving planned destinations
- Previewing filesystem operations before making changes
- Handling filesystem exceptions and reporting individual outcomes
