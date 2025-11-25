"""
JAR fixer module for repairing NBT files inside JAR files.
"""
import zipfile
import tempfile
import shutil
from pathlib import Path
from typing import List, Dict, Any

import nbtlib
from scanner import scan_structure
from fixer import fix_duplicate_entities


def fix_nbt_in_jar(jar_path: str, nbt_paths: List[str], backup: bool = True) -> Dict[str, Any]:
    """
    Fix NBT files inside a JAR file.

    This function:
    1. Extracts the entire JAR to a temp directory
    2. Fixes the specified NBT files
    3. Repacks the JAR
    4. Optionally creates a backup

    Args:
        jar_path: Path to the JAR file
        nbt_paths: List of NBT file paths within the JAR to fix
        backup: If True, create a backup of the original JAR

    Returns:
        Dictionary with fix results:
        - 'fixed_count': Number of files fixed
        - 'backup_path': Path to backup (if created)
        - 'details': List of dictionaries with details per file
    """
    jar_path_obj = Path(jar_path)

    if not jar_path_obj.exists():
        raise FileNotFoundError(f"JAR file not found: {jar_path}")

    # Create backup if requested
    backup_path = None
    if backup:
        backup_path = jar_path_obj.with_suffix(jar_path_obj.suffix + '.backup')
        counter = 1
        while backup_path.exists():
            backup_path = jar_path_obj.with_suffix(f'{jar_path_obj.suffix}.backup.{counter}')
            counter += 1
        shutil.copy2(jar_path, backup_path)

    fix_details = []
    fixed_count = 0

    # Create temp directory for extraction
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        # Extract entire JAR
        with zipfile.ZipFile(jar_path, 'r') as jar:
            jar.extractall(temp_path)

        # Fix each NBT file
        for nbt_path in nbt_paths:
            nbt_file_path = temp_path / nbt_path

            if not nbt_file_path.exists():
                fix_details.append({
                    'path': nbt_path,
                    'success': False,
                    'error': 'File not found in extracted JAR'
                })
                continue

            try:
                # Load NBT
                structure = nbtlib.load(str(nbt_file_path))

                # Scan for issues
                scan_results = scan_structure(structure)

                if not scan_results['has_duplicates']:
                    fix_details.append({
                        'path': nbt_path,
                        'success': True,
                        'already_fixed': True,
                        'removed_count': 0
                    })
                    continue

                # Fix duplicates
                fixed_nbt, removed_count = fix_duplicate_entities(structure, scan_results['duplicates'])

                # Save fixed NBT
                fixed_nbt.save(str(nbt_file_path))

                fix_details.append({
                    'path': nbt_path,
                    'success': True,
                    'already_fixed': False,
                    'removed_count': removed_count
                })

                fixed_count += 1

            except Exception as e:
                fix_details.append({
                    'path': nbt_path,
                    'success': False,
                    'error': str(e)
                })

        # Repack JAR
        # We need to preserve the original JAR structure
        with zipfile.ZipFile(jar_path, 'w', compression=zipfile.ZIP_DEFLATED) as new_jar:
            # Walk through all files and add them to the new JAR
            for file_path in temp_path.rglob('*'):
                if file_path.is_file():
                    # Get relative path from temp directory
                    arcname = str(file_path.relative_to(temp_path))
                    new_jar.write(file_path, arcname)

    return {
        'fixed_count': fixed_count,
        'backup_path': str(backup_path) if backup_path else None,
        'details': fix_details
    }


def extract_nbt_from_jar(jar_path: str, nbt_path: str, output_path: str) -> None:
    """
    Extract a single NBT file from a JAR.

    Args:
        jar_path: Path to the JAR file
        nbt_path: Path within the JAR to the NBT file
        output_path: Where to save the extracted NBT file
    """
    with zipfile.ZipFile(jar_path, 'r') as jar:
        nbt_data = jar.read(nbt_path)

        output_path_obj = Path(output_path)
        output_path_obj.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'wb') as f:
            f.write(nbt_data)
