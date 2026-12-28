#!/usr/bin/env python3
"""
crop2bound — batch-crop images to their content bounds (transparency trim).

Crops the transparent padding around the actual content of every
PNG / WebP image in a folder. Cross-platform: Android (Termux), Linux, macOS,
Windows. Single file, single dependency: Pillow.

Usage:
  python crop2bound.py                      # interactive folder picker
  python crop2bound.py INPUT_DIR            # crop in place
  python crop2bound.py INPUT_DIR -o OUT    # crop into another folder
  python crop2bound.py INPUT_DIR -p 8      # keep 8px padding around content
  python crop2bound.py INPUT_DIR -r        # ...also images inside subfolders

Interactive picker: arrow-key browser on POSIX terminals (Termux/Linux/macOS),
tab-completion when `questionary` is installed, typed path otherwise.
"""

import argparse
import os
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("Error: Pillow is required. Install it with: pip install Pillow")
    sys.exit(1)

SUPPORTED_EXT = {".png", ".webp"}


# ─────────────────────────────────────────── input helpers

def ask_directory_text(prompt: str, default: Path | None = None) -> Path:
    """Typed-path folder input with validation (works on every platform)."""
    hint = f" (default: {default})" if default else ""
    while True:
        raw = input(f"{prompt}{hint}: ").strip()
        if not raw and default:
            return default
        path = Path(raw).expanduser().resolve()
        if path.is_dir():
            return path
        print(f"  [X] '{path}' is not a valid folder. Try again.\n")


def ask_directory_questionary(prompt: str, default: Path | None = None) -> Path:
    """Tab-completing path prompt when the `questionary` package is installed."""
    import questionary
    p = questionary.path(prompt, only_directories=True).ask()
    if not p:
        print("Selection cancelled.")
        sys.exit(0)
    return Path(p).expanduser().resolve()


def ask_directory_tui(start: Path) -> Path:
    """Arrow-key terminal folder picker (POSIX only)."""
    import termios
    import tty

    def get_key() -> str:
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch == "\x1b":  # arrow-key escape sequence
                return ch + sys.stdin.read(1) + sys.stdin.read(1)
            return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)

    current = start.resolve()
    while True:
        # clear the screen with an ANSI escape (no shell call needed)
        sys.stdout.write("\033[2J\033[H")
        print("=== TERMINAL FOLDER PICKER ===")
        print(f"Current path: {current}\n")
        print("Controls: [↑/↓] Move | [Enter] Open/Select | [Backspace] Parent dir\n")

        options = [("[ ✔ SELECT THIS FOLDER ]", current)]
        if current.parent != current:
            options.append(("[..] Parent Directory", current.parent))
        try:
            subdirs = sorted(
                d for d in current.iterdir()
                if d.is_dir() and not d.name.startswith(".")
            )
        except PermissionError:
            print(" [X] Permission denied.")
            current = current.parent
            continue
        options += ((f"[DIR] {d.name}/", d) for d in subdirs)

        idx = 0
        redraw = True
        while True:
            if redraw:
                for i, (label, _) in enumerate(options):
                    prefix = " > " if i == idx else "   "
                    print(f"{prefix}{label}")
                redraw = False

            key = get_key()
            if key == "\x1b[A":            # up
                idx = (idx - 1) % len(options)
            elif key == "\x1b[B":          # down
                idx = (idx + 1) % len(options)
            elif key in ("\r", "\n"):      # enter
                label, chosen = options[idx]
                print("\n" * (len(options) + 2))
                if label.startswith("[ ✔"):
                    return chosen
                current = chosen
                break
            elif key in ("\x7f", "\b"):    # backspace → parent
                if current.parent != current:
                    print("\n" * (len(options) + 2))
                    current = current.parent
                    break
            else:
                continue
            # move the cursor back up for the next redraw
            sys.stdout.write(f"\033[{len(options)}A")


def ask_directory(prompt: str, default: Path | None = None) -> Path:
    """Best folder picker available on this platform."""
    if os.name == "posix" and sys.stdin.isatty():
        print(f"\n{prompt} — arrow-key picker:")
        return ask_directory_tui(default or Path(".").resolve())
    try:  # nicer tab-completion if available (e.g. plain Windows terminal)
        return ask_directory_questionary(prompt, default)
    except ImportError:
        return ask_directory_text(prompt, default)


# ─────────────────────────────────────────── core

def find_images(folder: Path, recursive: bool = False) -> list[Path]:
    """All PNG/WebP images in the folder (and subfolders if recursive)."""
    it = folder.rglob("*") if recursive else folder.glob("*")
    return sorted(
        p for p in it
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXT
    )


def crop_one(path: Path, in_dir: Path, out_dir: Path, padding: int) -> str:
    """Crop one image; returns 'ok', 'skipped', or raises."""
    with Image.open(path) as img:
        alpha = img.convert("RGBA").split()[-1]
        bbox = alpha.getbbox()
        if not bbox:
            return "skipped"
        if padding:
            bbox = (
                max(bbox[0] - padding, 0),
                max(bbox[1] - padding, 0),
                min(bbox[2] + padding, img.width),
                min(bbox[3] + padding, img.height),
            )
        cropped = img.crop(bbox)
        fmt = img.format if img.format in ("PNG", "WEBP") else "PNG"
        out = out_dir / path.relative_to(in_dir)  # mirror subfolder layout
        out.parent.mkdir(parents=True, exist_ok=True)
        cropped.save(out, fmt)
        return "ok"


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="crop2bound",
        description="Batch-crop PNG/WebP images to their transparency bounds.",
    )
    parser.add_argument("input_dir", nargs="?", help="folder with images (interactive picker if omitted)")
    parser.add_argument("-o", "--output-dir", help="save cropped copies here instead of in place")
    parser.add_argument("-p", "--padding", type=int, default=0, help="padding to keep around content, in pixels (default 0)")
    parser.add_argument("-r", "--recursive", action="store_true", help="also process images inside subfolders")
    args = parser.parse_args()

    print("=== crop2bound — batch cropper (PNG & WebP) ===\n")

    if args.input_dir:
        in_dir = Path(args.input_dir).expanduser().resolve()
        if not in_dir.is_dir():
            print(f" [X] '{in_dir}' is not a valid folder.")
            return 1
    else:
        in_dir = ask_directory("Choose the INPUT folder")

    out_dir = in_dir
    if args.output_dir:
        out_dir = Path(args.output_dir).expanduser().resolve()
    elif not args.input_dir:
        if input("\nSave to a separate output folder? (y/n): ").strip().lower() == "y":
            out_dir = ask_directory("Choose the OUTPUT folder", default=in_dir)
            out_dir.mkdir(parents=True, exist_ok=True)

    recursive = args.recursive
    if not args.input_dir and input("Include subfolders too? (y/n): ").strip().lower() == "y":
        recursive = True

    images = find_images(in_dir, recursive)
    if not images:
        print(f"\nNo PNG or WebP files found in '{in_dir}'"
              + (" (recursively)" if recursive else "") + ".")
        return 1

    if out_dir != in_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    print(f"\nFound {len(images)} image file(s). Processing...")
    print("-" * 40)

    ok = skipped = failed = 0
    for f in images:
        rel = f.relative_to(in_dir)
        try:
            result = crop_one(f, in_dir, out_dir, args.padding)
        except Exception as e:  # noqa: BLE001 — report and continue
            print(f" [X] Error on {rel}: {e}")
            failed += 1
            continue
        if result == "ok":
            print(f" [✔] Cropped: {rel}")
            ok += 1
        else:
            print(f" [!] Skipped (fully transparent): {rel}")
            skipped += 1

    print("-" * 40)
    print(f"Done! Cropped {ok} of {len(images)} files"
          + (f" ({skipped} skipped, {failed} failed)" if (skipped or failed) else "")
          + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
