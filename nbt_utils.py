"""
NBT file I/O utilities for reading and writing Minecraft structure files.
"""
import nbtlib
import shutil
from pathlib import Path
from typing import Any


def load_nbt(file_path: str) -> Any:
    """
    Load an NBT structure file.

    Args:
        file_path: Path to the .nbt file

    Returns:
        Parsed NBT data structure

    Raises:
        FileNotFoundError: If file doesn't exist
        Exception: If file is corrupted or invalid
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"NBT file not found: {file_path}")

    try:
        nbt_data = nbtlib.load(str(path))

        # Validate it's a structure file
        if 'blocks' not in nbt_data:
            raise ValueError("Invalid structure file (missing 'blocks' field)")

        # Ensure entities list exists (even if empty)
        if 'entities' not in nbt_data:
            print("INFO: No entities in structure (unusual but valid)")
            nbt_data['entities'] = nbtlib.List()

        return nbt_data

    except Exception as e:
        raise Exception(f"Cannot read NBT file: {e}")


def save_nbt(file_path: str, nbt_data: Any) -> None:
    """
    Save NBT data to file.

    Args:
        file_path: Path to save the .nbt file
        nbt_data: NBT data structure to save
    """
    path = Path(file_path)
    nbt_data.save(str(path))


def backup_file(file_path: str) -> str:
    """
    Create a backup of the original file.

    Args:
        file_path: Path to the file to backup

    Returns:
        Path to the backup file
    """
    path = Path(file_path)
    backup_path = path.with_suffix(path.suffix + '.backup')

    # If backup already exists, add number
    counter = 1
    while backup_path.exists():
        backup_path = path.with_suffix(f'{path.suffix}.backup.{counter}')
        counter += 1

    shutil.copy2(str(path), str(backup_path))
    return str(backup_path)
