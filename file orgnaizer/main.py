
from pathlib import Path
import shutil
import sys


def select_mode():
    print("Select Mode:")
    print("1. Dry Run")
    print("2. Organize Files")

    user_selection = input("Enter your choice: ").strip()

    if user_selection == "1":
        return True

    elif user_selection == "2":
        return False

    else:
        print("Invalid input.")
        sys.exit(1)


def validate_path(path_input):

    if not path_input.strip():
        raise ValueError("Path cannot be empty.")

    folder = Path(path_input).expanduser()

    if not folder.exists():
        raise FileNotFoundError("Path does not exist.")

    if not folder.is_dir():
        raise NotADirectoryError("Provided path is not a directory.")

    return folder.resolve()


def scan_directory(folder):

    return list(folder.rglob("*"))


def generate_unique_filename(file, folder, reserved_paths):

    stem = file.stem
    suffix = file.suffix

    destination = folder / file.name
    counter = 1

    while (
        destination.exists()
        or destination.is_symlink()
        or destination in reserved_paths
    ):
        new_name = f"{stem}_{counter}{suffix}"
        destination = folder / new_name
        counter += 1

    return destination


def initialize_report():

    return {
        "total_files": 0,
        "total_folders": 0,
        "eligible_count": 0,
        "moved_count": 0,
        "skipped_count": 0,
        "planned_count": 0,
        "no_extension": [],
        "groups": {},
        "duplicates": [],
        "failed_files": {},
        "successful_files": [],
        "skipped_files": []
    }


def organize_files(root_folder, entries, dry_run):

    report = initialize_report()
    reserved_paths = set()

    for file in entries:

        try:

            # Skip symbolic links
            if file.is_symlink():
                continue

            # Count directories
            if file.is_dir():
                report["total_folders"] += 1
                continue

            if not file.is_file():
                continue

            report["total_files"] += 1

            # Extensionless files
            if not file.suffix:
                report["no_extension"].append(str(file))
                continue

            extension = file.suffix.lower()

            # Extension grouping
            if extension not in report["groups"]:
                report["groups"][extension] = []

            report["groups"][extension].append(str(file))

            # Destination folder
            folder = root_folder / extension

            # Skip already organized files
            if file.parent == folder:

                report["skipped_count"] += 1
                report["skipped_files"].append(str(file))

                print(f"[SKIPPED] {file.name} - Already organized")
                continue

            report["eligible_count"] += 1

            # Destination safety checks
            if folder.is_symlink():
                raise OSError(
                    "Destination folder is a symbolic link."
                )

            if folder.exists() and not folder.is_dir():
                raise OSError(
                    "Destination path is not a directory."
                )

            # Create folder only in normal mode
            if not dry_run:
                folder.mkdir(parents=True, exist_ok=True)

            # Generate unique destination
            destination = generate_unique_filename(
                file,
                folder,
                reserved_paths
            )

            # Dry Run Mode
            if dry_run:

                print(f"[DRY RUN] {file} -> {destination}")
                report["planned_count"] += 1

            # Normal Mode
            else:

                shutil.move(str(file), str(destination))

                report["moved_count"] += 1

                report["successful_files"].append({
                    "source": str(file),
                    "destination": str(destination)
                })

                print(
                    f"[SUCCESS] {file.name} -> {destination.name}"
                )

            # Reserve destination path
            reserved_paths.add(destination)

            # Record duplicate filenames
            if file.name != destination.name:

                report["duplicates"].append({
                    "source": str(file),
                    "original": file.name,
                    "renamed": destination.name
                })

        # Exception Handling
        except PermissionError:

            report["failed_files"][str(file)] = (
                "Permission denied"
            )

            print(f"[FAILED] {file.name}: Permission denied")

        except FileNotFoundError:

            report["failed_files"][str(file)] = (
                "File not found"
            )

            print(f"[FAILED] {file.name}: File not found")

        except OSError as e:

            report["failed_files"][str(file)] = str(e)

            print(f"[FAILED] {file.name}: {e}")

    return report


def print_extension_report(groups):

    print("\n========== EXTENSION REPORT ==========")

    if not groups:
        print("No extension files found.")
        return

    for extension, files in groups.items():
        print(f"{extension}: {len(files)} files")


def print_extensionless_report(no_extension):

    print("\n========== EXTENSIONLESS FILES ==========")

    if not no_extension:
        print("No extensionless files found.")
        return

    for filename in no_extension:
        print(filename)


def print_duplicate_report(duplicates):

    print("\n========== DUPLICATE REPORT ==========")

    if not duplicates:
        print("No duplicate filenames detected.")
        return

    for record in duplicates:

        print(f"Source: {record['source']}")
        print(f"Original: {record['original']}")
        print(f"Renamed: {record['renamed']}")
        print()


def print_skipped_report(skipped_files):

    print("\n========== SKIPPED FILES ==========")

    if not skipped_files:
        print("No files skipped.")
        return

    for filename in skipped_files:
        print(f"{filename} - Already organized")


def print_successful_report(successful_files):

    print("\n========== SUCCESSFUL OPERATIONS ==========")

    if not successful_files:
        print("No files moved.")
        return

    for record in successful_files:

        print(f"Source: {record['source']}")
        print(f"Destination: {record['destination']}")
        print()


def print_failed_report(failed_files):

    print("\n========== FAILED OPERATIONS ==========")

    if not failed_files:
        print("No failed operations.")
        return

    for filename, reason in failed_files.items():

        print(f"File: {filename}")
        print(f"Reason: {reason}")
        print()


def print_summary(report, dry_run):

    if dry_run:
        print("\n========== DRY RUN SUMMARY ==========")
    else:
        print("\n========== ORGANIZATION SUMMARY ==========")

    print(f"Total files scanned      : {report['total_files']}")
    print(f"Total folders scanned    : {report['total_folders']}")
    print(f"Files eligible           : {report['eligible_count']}")
    print(f"Extensionless files      : {len(report['no_extension'])}")
    print(f"Already organized files  : {report['skipped_count']}")
    print(f"Duplicate filenames      : {len(report['duplicates'])}")
    print(f"Files successfully moved : {report['moved_count']}")
    print(f"Failed entries           : {len(report['failed_files'])}")

    if dry_run:

        print(f"Planned file movements   : {report['planned_count']}")
        print("\nDry Run completed. No changes were made.")

    elif report["failed_files"]:

        print("\nFile organization completed with errors.")

    else:

        print("\nFile organization completed.")

    print("==========================================")


def generate_report(report, dry_run):

    print_extension_report(report["groups"])

    print_extensionless_report(report["no_extension"])

    print_duplicate_report(report["duplicates"])

    print_skipped_report(report["skipped_files"])

    print_successful_report(report["successful_files"])

    print_failed_report(report["failed_files"])

    print_summary(report, dry_run)


def main():

    print("\n===== SMART FILE ORGANIZER =====\n")

    # Select execution mode
    dry_run = select_mode()

    # Get directory path
    path_input = input("Enter your directory path: ").strip()

    try:

        # Validate directory
        root_folder = validate_path(path_input)

        # Scan directory
        entries = scan_directory(root_folder)

    except PermissionError:

        print("Error: Directory access permission denied.")
        sys.exit(1)

    except (OSError, ValueError) as e:

        print(f"Error: {e}")
        sys.exit(1)

    # Organize files
    report = organize_files(
        root_folder,
        entries,
        dry_run
    )

    # Generate reports
    generate_report(report, dry_run)


if __name__ == "__main__":
    main()
