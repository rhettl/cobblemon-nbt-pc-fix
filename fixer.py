"""
Fixer module for removing duplicate Cobblemon PC entities.
"""
from typing import List, Tuple, Dict, Any
import nbtlib


def identify_master_entity(duplicate_group: Dict) -> int:
    """
    Identify the master (bottom) entity from a group of duplicates.

    The master entity is the one with the LOWEST Y coordinate.

    Args:
        duplicate_group: Dict containing 'entities' list of (index, pos) tuples

    Returns:
        Entity index of the master entity
    """
    entities = duplicate_group['entities']

    # Find entity with minimum Y coordinate (already sorted by scanner)
    master = min(entities, key=lambda e: e[1][1])  # e[1] is pos, e[1][1] is Y

    return master[0]  # Return entity index


def fix_duplicate_entities(structure_nbt: Any, duplicates: List[Dict]) -> Tuple[Any, int]:
    """
    Remove all duplicate PC entities except the master (bottom) one.

    Args:
        structure_nbt: The loaded NBT structure data
        duplicates: List of duplicate groups from detect_duplicate_entities

    Returns:
        Tuple of (fixed_nbt, removed_count)
    """
    if not duplicates:
        return structure_nbt, 0

    entities_to_remove = set()

    for dup_group in duplicates:
        if dup_group['count'] > 2:
            print(f"WARNING: Found {dup_group['count']} PC entities at same column!")
            print("Expected: 1 (master) or 2 (duplicate)")
            print("Keeping only the BOTTOM entity, removing all others")

        master_idx = identify_master_entity(dup_group)

        # Mark all others for removal
        for entity_idx, pos in dup_group['entities']:
            if entity_idx != master_idx:
                entities_to_remove.add(entity_idx)

    # Remove entities in reverse order to avoid index shifting
    # Sort indices in descending order
    indices_sorted = sorted(entities_to_remove, reverse=True)

    for idx in indices_sorted:
        del structure_nbt['entities'][idx]

    return structure_nbt, len(entities_to_remove)


def verify_fix(structure_nbt: Any) -> Dict[str, Any]:
    """
    Verify that the fix was successful by re-scanning.

    Args:
        structure_nbt: The fixed NBT structure data

    Returns:
        Verification results dictionary
    """
    from scanner import scan_structure

    results = scan_structure(structure_nbt)

    verification = {
        'pc_blocks_count': len(results['pc_blocks']),
        'pc_entities_count': len(results['pc_entities']),
        'has_duplicates': results['has_duplicates'],
        'success': not results['has_duplicates']
    }

    return verification
