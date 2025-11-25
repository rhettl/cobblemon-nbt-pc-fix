#!/usr/bin/env python3
"""
JAR Scanner Tool - Find and fix NBT files with duplicate PC entities in JAR files.
"""
import sys
import argparse
from pathlib import Path

from jar_scanner import (
    scan_jar_file,
    scan_directory,
    get_problematic_files,
    format_scan_summary,
    NBTScanResult
)
from jar_fixer import fix_nbt_in_jar, extract_nbt_from_jar


def print_header():
    """Print the tool header."""
    print("=" * 60)
    print("JAR Scanner Tool - Cobblemon PC Duplicate Entity Finder")
    print("=" * 60)
    print()


def display_scan_results(results: list[NBTScanResult], verbose: bool = False):
    """
    Display scan results for NBT files in a JAR.

    Args:
        results: List of NBTScanResult objects
        verbose: If True, show all files; if False, only show problematic ones
    """
    if not results:
        print("No NBT structure files found in JAR.")
        return

    problematic = get_problematic_files(results)

    if verbose:
        print(f"\nFound {len(results)} NBT structure file(s):")
        for result in results:
            status = "⚠ ISSUES" if result.has_issues else "✓ OK"
            print(f"  {status:10} {result.nbt_path}")

            if result.has_issues and result.scan_data:
                duplicates = result.scan_data.get('duplicates', [])
                for dup in duplicates:
                    column = dup['column']
                    print(f"             └─ {dup['count']} entities at column (x={column[0]}, z={column[1]})")
    else:
        if problematic:
            print(f"\n⚠ Found {len(problematic)} file(s) with issues:")
            for result in problematic:
                print(f"  {result.nbt_path}")

                if result.scan_data:
                    duplicates = result.scan_data.get('duplicates', [])
                    for dup in duplicates:
                        column = dup['column']
                        print(f"    └─ {dup['count']} PC entities at (x={column[0]}, z={column[1]})")
        else:
            print("\n✓ No issues found! All NBT files are OK.")

    print()
    print(format_scan_summary(results))


def ask_user_to_fix() -> bool:
    """
    Ask the user if they want to fix the issues.

    Returns:
        True if user wants to fix, False otherwise
    """
    while True:
        response = input("Fix these files in the JAR? (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            return True
        elif response in ['n', 'no']:
            return False
        else:
            print("Please enter 'y' or 'n'")


def main():
    """Main program entry point."""
    parser = argparse.ArgumentParser(
        description='Scan JAR files for NBT files with duplicate Cobblemon PC entities',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Scan a single JAR file
  python3 jar_tool.py mod.jar

  # Scan and fix issues
  python3 jar_tool.py mod.jar --fix

  # Scan a directory of JARs
  python3 jar_tool.py mods/ --recursive

  # Extract a specific NBT from a JAR
  python3 jar_tool.py mod.jar --extract data/bca/structure/pokecenter.nbt --output pokecenter.nbt
        """
    )

    parser.add_argument(
        'path',
        help='Path to JAR file or directory to scan'
    )
    parser.add_argument(
        '--fix',
        action='store_true',
        help='Fix issues found in JAR files'
    )
    parser.add_argument(
        '--yes', '-y',
        action='store_true',
        help='Auto-confirm fixes without prompting (requires --fix)'
    )
    parser.add_argument(
        '--recursive', '-r',
        action='store_true',
        help='Recursively scan directories for JAR files'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Show all files, not just problematic ones'
    )
    parser.add_argument(
        '--extract',
        metavar='NBT_PATH',
        help='Extract a specific NBT file from the JAR'
    )
    parser.add_argument(
        '--output', '-o',
        metavar='OUTPUT_PATH',
        help='Output path for extracted NBT file (requires --extract)'
    )

    args = parser.parse_args()

    # Validate arguments
    if args.yes and not args.fix:
        print("ERROR: --yes requires --fix")
        sys.exit(1)

    if args.extract and not args.output:
        print("ERROR: --extract requires --output")
        sys.exit(1)

    if args.output and not args.extract:
        print("ERROR: --output requires --extract")
        sys.exit(1)

    path = Path(args.path)

    if not path.exists():
        print(f"ERROR: Path not found: {args.path}")
        sys.exit(1)

    print_header()

    # Handle extraction mode
    if args.extract:
        if not path.is_file():
            print("ERROR: --extract requires a JAR file, not a directory")
            sys.exit(1)

        try:
            print(f"Extracting {args.extract} from {args.path}...")
            extract_nbt_from_jar(str(path), args.extract, args.output)
            print(f"✓ Extracted to: {args.output}")
            sys.exit(0)
        except Exception as e:
            print(f"ERROR: {e}")
            sys.exit(1)

    # Scan mode
    try:
        if path.is_file():
            # Scan single JAR
            print(f"Scanning JAR: {args.path}")
            print()
            results = scan_jar_file(str(path))
            display_scan_results(results, args.verbose)

            problematic = get_problematic_files(results)

            if problematic and args.fix:
                should_fix = args.yes or ask_user_to_fix()

                if should_fix:
                    print("\n[FIX] Starting repair process...")

                    # Get paths of problematic NBT files
                    nbt_paths = [r.nbt_path for r in problematic]

                    try:
                        fix_results = fix_nbt_in_jar(str(path), nbt_paths, backup=True)

                        if fix_results['backup_path']:
                            print(f"  ✓ Backed up original JAR to: {fix_results['backup_path']}")

                        print(f"  ✓ Fixed {fix_results['fixed_count']} file(s)")

                        # Show details
                        for detail in fix_results['details']:
                            if detail['success']:
                                if detail.get('already_fixed'):
                                    print(f"    • {detail['path']}: Already fixed")
                                else:
                                    print(f"    • {detail['path']}: Removed {detail['removed_count']} duplicate(s)")
                            else:
                                print(f"    ✗ {detail['path']}: {detail.get('error', 'Unknown error')}")

                        print()
                        print("SUCCESS! JAR has been repaired.")

                    except Exception as e:
                        print(f"  ✗ Error fixing JAR: {e}")
                        sys.exit(1)
                else:
                    print("Fix cancelled by user.")

            elif problematic:
                print("Use --fix to repair these files.")
                sys.exit(1)

        elif path.is_dir():
            # Scan directory
            if not args.recursive:
                print("ERROR: Directory scanning requires --recursive flag")
                sys.exit(1)

            print(f"Scanning directory: {args.path}")
            print()

            all_results = scan_directory(str(path), recursive=True)

            if not all_results:
                print("No JAR files with NBT structures found.")
                sys.exit(0)

            total_jars = len(all_results)
            jars_with_issues = 0
            total_issues = 0

            for jar_path, results in all_results.items():
                problematic = get_problematic_files(results)

                if problematic or args.verbose:
                    print(f"\n{'=' * 60}")
                    print(f"JAR: {jar_path}")
                    print('=' * 60)
                    display_scan_results(results, args.verbose)

                if problematic:
                    jars_with_issues += 1
                    total_issues += len(problematic)

            print("\n" + "=" * 60)
            print("SUMMARY")
            print("=" * 60)
            print(f"Scanned {total_jars} JAR file(s)")
            print(f"  ✓ {total_jars - jars_with_issues} JAR(s) OK")

            if jars_with_issues > 0:
                print(f"  ⚠ {jars_with_issues} JAR(s) with issues ({total_issues} total problematic NBT files)")
                print("\nTo fix a specific JAR, run:")
                print("  python3 jar_tool.py <jar-file> --fix")
                sys.exit(1)

        else:
            print(f"ERROR: Invalid path type: {args.path}")
            sys.exit(1)

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
