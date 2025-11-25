#!/usr/bin/env python3
"""
NBT PC Fix Tool - Cobblemon PC Palette Corruption Fix

Detects and fixes duplicate Cobblemon PC block entities in Minecraft structure NBT files.
"""
import sys
import argparse
from pathlib import Path

from nbt_utils import load_nbt, save_nbt, backup_file
from scanner import scan_structure
from fixer import fix_duplicate_entities, verify_fix


def print_header():
    """Print the tool header."""
    print("=" * 60)
    print("NBT PC Fix Tool - Cobblemon PC Palette Corruption Fix")
    print("=" * 60)
    print()


def display_scan_results(file_path: str, scan_results: dict):
    """
    Display the results of scanning an NBT file.

    Args:
        file_path: Path to the scanned file
        scan_results: Results dictionary from scan_structure
    """
    pc_blocks = scan_results['pc_blocks']
    pc_entities = scan_results['pc_entities']
    has_duplicates = scan_results['has_duplicates']
    duplicates = scan_results['duplicates']

    print(f"Analyzing: {file_path}")
    print()

    # Report PC blocks
    print("[SCAN] Checking for Cobblemon PC blocks...")
    if pc_blocks:
        print(f"  ✓ Found {len(pc_blocks)} PC block(s) at positions:")
        # Sort by Y coordinate to show bottom/top
        sorted_blocks = sorted(pc_blocks, key=lambda b: b[1][1])
        for idx, pos in sorted_blocks:
            label = "(bottom)" if pos[1] == min(b[1][1] for b in pc_blocks) else "(top)"
            print(f"    - {pos} {label}")
    else:
        print("  ✓ No Cobblemon PC blocks found")
    print()

    # Report PC entities
    print("[SCAN] Checking for PC block entities...")
    if pc_entities:
        print(f"  {'⚠' if len(pc_entities) > 1 else '✓'} Found {len(pc_entities)} PC entity/entities:")
        for idx, pos in pc_entities:
            print(f"    - Entity #{idx} at blockPos {pos}")
    else:
        print("  ✓ No PC entities found (or empty entities list)")
    print()

    # Report duplicates
    if has_duplicates:
        print("[ERROR] DUPLICATE ENTITY DETECTED!")
        for dup in duplicates:
            column = dup['column']
            entities = dup['entities']
            print(f"  Problem: PC at column (x={column[0]}, z={column[1]}) has {dup['count']} entities")

            # Identify bottom and top
            bottom = min(entities, key=lambda e: e[1][1])
            print(f"  Expected: Only bottom block {bottom[1]} should have entity")

            others = [e for e in entities if e[0] != bottom[0]]
            for idx, pos in others:
                print(f"  Found: Entity also at {pos} (INCORRECT)")

        print()
        print("This causes the \"Missing Palette Entry\" crash in Minecraft!")
        print()
    else:
        if pc_blocks and not pc_entities:
            print("[INFO] PC blocks found but no entities.")
            print("This is unusual - PC blocks should have block entities.")
            print()
        elif pc_entities:
            print("[SUCCESS] All PC entities are correctly configured!")
            print("  ✓ No duplicates detected")
            print()


def ask_user_to_fix() -> bool:
    """
    Ask the user if they want to fix the file.

    Returns:
        True if user wants to fix, False otherwise
    """
    while True:
        response = input("Fix this file? (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            return True
        elif response in ['n', 'no']:
            return False
        else:
            print("Please enter 'y' or 'n'")


def main():
    """Main program entry point."""
    parser = argparse.ArgumentParser(
        description='Detect and fix duplicate Cobblemon PC entities in NBT structure files'
    )
    parser.add_argument(
        'file',
        help='Path to the NBT file to scan/fix'
    )
    parser.add_argument(
        '--fix',
        action='store_true',
        help='Attempt to fix detected issues'
    )
    parser.add_argument(
        '--yes', '-y',
        action='store_true',
        help='Auto-confirm fix without prompting (requires --fix)'
    )
    parser.add_argument(
        '--scan-only',
        action='store_true',
        help='Only scan for issues, do not offer to fix'
    )

    args = parser.parse_args()

    # Validate arguments
    if args.yes and not args.fix:
        print("ERROR: --yes requires --fix")
        sys.exit(1)

    if args.fix and args.scan_only:
        print("ERROR: --fix and --scan-only are mutually exclusive")
        sys.exit(1)

    print_header()

    # Check if file exists
    file_path = Path(args.file)
    if not file_path.exists():
        print(f"ERROR: File not found: {args.file}")
        sys.exit(1)

    # Load NBT
    try:
        print(f"Loading {args.file}...")
        structure = load_nbt(str(file_path))
        print("✓ File loaded successfully")
        print()
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    # Scan for issues
    scan_results = scan_structure(structure)
    display_scan_results(args.file, scan_results)

    # Handle fix logic
    if scan_results['has_duplicates']:
        if args.scan_only:
            print("Scan complete. Use --fix to repair this file.")
            sys.exit(1)  # Exit with error code since issues were found

        should_fix = args.fix and args.yes
        if not should_fix and args.fix:
            should_fix = ask_user_to_fix()
        elif not args.fix:
            should_fix = ask_user_to_fix()

        if should_fix:
            print()
            print("[FIX] Starting repair process...")

            # Create backup
            try:
                backup_path = backup_file(str(file_path))
                print(f"  ✓ Backed up original to: {backup_path}")
            except Exception as e:
                print(f"  ✗ Failed to create backup: {e}")
                sys.exit(1)

            # Fix duplicates
            fixed_nbt, removed_count = fix_duplicate_entities(structure, scan_results['duplicates'])
            print(f"  ✓ Removed {removed_count} duplicate entity/entities")

            # Save fixed file
            try:
                save_nbt(str(file_path), fixed_nbt)
                print(f"  ✓ Saved fixed NBT to: {file_path}")
            except Exception as e:
                print(f"  ✗ Failed to save fixed file: {e}")
                sys.exit(1)

            # Verify fix
            print()
            print("[VERIFY] Re-scanning fixed file...")
            verification = verify_fix(fixed_nbt)

            print(f"  ✓ {verification['pc_blocks_count']} PC block(s) found")
            print(f"  ✓ {verification['pc_entities_count']} PC entity/entities found")

            if verification['success']:
                print("  ✓ No duplicates detected")
                print()
                print("SUCCESS! File is now safe to use in structures.")
            else:
                print("  ✗ Duplicates still detected!")
                print()
                print("ERROR: Fix verification failed. Please report this issue.")
                sys.exit(1)
        else:
            print("Fix cancelled by user.")
            sys.exit(0)
    else:
        print("No issues detected. File is OK!")
        sys.exit(0)


if __name__ == '__main__':
    main()
