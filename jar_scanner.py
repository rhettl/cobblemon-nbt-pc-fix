"""
JAR scanner module for finding NBT files with duplicate Cobblemon PC entities.
"""
import zipfile
import tempfile
import io
from pathlib import Path
from typing import List, Dict, Any, Optional

import nbtlib
from scanner import scan_structure


class NBTScanResult:
    """Container for NBT scan results."""

    def __init__(self, jar_path: str, nbt_path: str, has_issues: bool, scan_data: Optional[Dict] = None):
        self.jar_path = jar_path
        self.nbt_path = nbt_path
        self.has_issues = has_issues
        self.scan_data = scan_data or {}

    def __repr__(self):
        status = "ISSUES FOUND" if self.has_issues else "OK"
        return f"<NBTScanResult {self.nbt_path} in {self.jar_path}: {status}>"


def is_nbt_file(filename: str) -> bool:
    """
    Check if a file is an NBT file based on extension.

    Args:
        filename: Filename to check

    Returns:
        True if filename ends with .nbt
    """
    return filename.lower().endswith('.nbt')


def scan_nbt_in_memory(nbt_data: bytes, jar_path: str, nbt_path: str) -> NBTScanResult:
    """
    Scan NBT data loaded in memory for issues.

    Args:
        nbt_data: Raw NBT file bytes
        jar_path: Path to the JAR file containing this NBT
        nbt_path: Path within the JAR where this NBT is located

    Returns:
        NBTScanResult object
    """
    try:
        # Parse NBT from bytes
        nbt_file = nbtlib.File.parse(nbt_data)

        # Check if it's a structure file
        if 'blocks' not in nbt_file:
            # Not a structure file, skip
            return NBTScanResult(jar_path, nbt_path, False)

        # Scan for PC entity issues
        scan_results = scan_structure(nbt_file)

        has_issues = scan_results['has_duplicates']

        return NBTScanResult(jar_path, nbt_path, has_issues, scan_results)

    except Exception as e:
        # Error parsing NBT - might be corrupted or different format
        return NBTScanResult(jar_path, nbt_path, False)


def scan_jar_file(jar_path: str, recursive: bool = True) -> List[NBTScanResult]:
    """
    Scan a JAR file for NBT files with duplicate PC entities.

    Args:
        jar_path: Path to the JAR file to scan
        recursive: If True, scan all directories in the JAR

    Returns:
        List of NBTScanResult objects for all NBT files found
    """
    results = []
    jar_path_obj = Path(jar_path)

    if not jar_path_obj.exists():
        raise FileNotFoundError(f"JAR file not found: {jar_path}")

    try:
        with zipfile.ZipFile(jar_path, 'r') as jar:
            # Get all file entries
            file_list = jar.namelist()

            # Filter for NBT files
            nbt_files = [f for f in file_list if is_nbt_file(f)]

            for nbt_path in nbt_files:
                # Read NBT data
                nbt_data = jar.read(nbt_path)

                # Scan the NBT
                result = scan_nbt_in_memory(nbt_data, str(jar_path_obj), nbt_path)
                results.append(result)

    except zipfile.BadZipFile:
        raise Exception(f"Invalid JAR file: {jar_path}")

    return results


def scan_directory(directory: str, recursive: bool = True) -> Dict[str, List[NBTScanResult]]:
    """
    Scan a directory for JAR files and check their NBT files.

    Args:
        directory: Path to directory to scan
        recursive: If True, recursively scan subdirectories

    Returns:
        Dictionary mapping JAR file paths to lists of NBTScanResult objects
    """
    dir_path = Path(directory)

    if not dir_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    if not dir_path.is_dir():
        raise ValueError(f"Not a directory: {directory}")

    results = {}

    # Find all JAR files
    pattern = '**/*.jar' if recursive else '*.jar'
    jar_files = list(dir_path.glob(pattern))

    for jar_file in jar_files:
        jar_results = scan_jar_file(str(jar_file), recursive=True)
        if jar_results:  # Only include JARs that have NBT files
            results[str(jar_file)] = jar_results

    return results


def get_problematic_files(scan_results: List[NBTScanResult]) -> List[NBTScanResult]:
    """
    Filter scan results to only include files with issues.

    Args:
        scan_results: List of NBTScanResult objects

    Returns:
        List of NBTScanResult objects where has_issues is True
    """
    return [r for r in scan_results if r.has_issues]


def format_scan_summary(scan_results: List[NBTScanResult]) -> str:
    """
    Format a summary of scan results.

    Args:
        scan_results: List of NBTScanResult objects

    Returns:
        Formatted string summary
    """
    total = len(scan_results)
    problematic = len(get_problematic_files(scan_results))
    clean = total - problematic

    summary = f"Scanned {total} NBT file(s)\n"
    summary += f"  ✓ {clean} file(s) OK\n"

    if problematic > 0:
        summary += f"  ⚠ {problematic} file(s) with issues\n"

    return summary
