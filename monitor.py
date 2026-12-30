"""Print a quick health report of your computer and log a summary."""

import os
import shutil
from datetime import datetime

LOG_FILE = "health_log.txt"
GB = 1024 ** 3


def disk_usage(path):
    """Return (total, used, free) space in GB for the disk holding path."""
    usage = shutil.disk_usage(path)
    return usage.total / GB, usage.used / GB, usage.free / GB


def walk_files(path):
    """Yield (size, filepath) for every readable file under path."""
    for root, _dirs, files in os.walk(path):
        for name in files:
            filepath = os.path.join(root, name)
            if os.path.islink(filepath):  # don't count shortcuts/symlinks
                continue
            try:
                yield os.path.getsize(filepath), filepath
            except OSError:  # includes PermissionError and vanished files
                continue


def folder_size(path):
    """Return the total size in bytes of all files under path."""
    return sum(size for size, _filepath in walk_files(path))


def largest_files(path, n):
    """Return the n biggest files as (size, filepath) tuples, largest first."""
    return sorted(walk_files(path), reverse=True)[:n]


def count_extensions(path):
    """Return a dictionary such as {'.jpg': 40, '.pdf': 12}."""
    counts = {}
    for _size, filepath in walk_files(path):
        extension = os.path.splitext(filepath)[1].lower() or "(none)"
        counts[extension] = counts.get(extension, 0) + 1
    return counts


def human_size(num_bytes):
    """Turn a number of bytes into readable text, e.g. 5242880 -> '5.0 MB'."""
    size = float(num_bytes)
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def ask_for_folder():
    """Ask until we get a real folder. Pressing Enter means the current one."""
    while True:
        answer = input("Folder to scan (Enter = current folder): ").strip()
        path = os.path.expanduser(answer or ".")  # lets you type ~/Downloads
        if os.path.isdir(path):
            return os.path.abspath(path)
        print(f"Sorry, I can't find a folder called '{answer}'. Please try again.")


def main():
    path = ask_for_folder()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    total, used, free = disk_usage(path)
    free_percent = free / total * 100
    size = folder_size(path)

    print("\n" + "=" * 50)
    print(f"HEALTH REPORT  {now}")
    print("=" * 50)

    print("\nDisk space")
    print(f"  Total: {total:.1f} GB")
    print(f"  Used:  {used:.1f} GB")
    print(f"  Free:  {free:.1f} GB ({free_percent:.1f}%)")

    print(f"\nFolder: {path}")
    print(f"  Size: {human_size(size)}")

    print("\nTop 5 largest files")
    for file_size, filepath in largest_files(path, 5):
        print(f"  {human_size(file_size):>10}  {filepath}")

    print("\nFiles by extension")
    counts = count_extensions(path)
    for extension, count in sorted(counts.items(), key=lambda item: item[1], reverse=True):
        print(f"  {count:>6}  {extension}")

    with open(LOG_FILE, "a", encoding="utf-8") as log:
        log.write(f"{now} | free disk: {free_percent:.1f}% | "
                  f"folder: {path} | size: {human_size(size)}\n")
    print(f"\nSummary added to {LOG_FILE}")


if __name__ == "__main__":
    main()
