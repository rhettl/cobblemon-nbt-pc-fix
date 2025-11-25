"""
Scanner module for detecting Cobblemon PC blocks and duplicate entities.
"""
from typing import List, Tuple, Dict, Any


def find_pc_blocks(structure_nbt: Any) -> List[Tuple[int, List[int]]]:
    """
    Find all Cobblemon PC blocks in the structure.

    Args:
        structure_nbt: The loaded NBT structure data

    Returns:
        List of (block_index, position) tuples where position is [x, y, z]
    """
    pc_blocks = []
    palette = structure_nbt['palette']
    blocks = structure_nbt['blocks']

    for i, block in enumerate(blocks):
        state_idx = int(block['state'])
        block_name = str(palette[state_idx]['Name'])

        if 'cobblemon:pc' in block_name.lower():
            pos = [int(x) for x in block['pos']]
            pc_blocks.append((i, pos))

    return pc_blocks


def find_pc_entities(structure_nbt: Any) -> List[Tuple[int, List[int]]]:
    """
    Find all Cobblemon PC block entities in the structure.

    Args:
        structure_nbt: The loaded NBT structure data

    Returns:
        List of (entity_index, blockPos) tuples where blockPos is [x, y, z]
    """
    pc_entities = []

    if 'entities' not in structure_nbt or len(structure_nbt['entities']) == 0:
        return []

    for i, entity in enumerate(structure_nbt['entities']):
        # Check if entity has nbt data and id field
        if 'nbt' not in entity or 'id' not in entity['nbt']:
            continue

        entity_id = str(entity['nbt']['id'])

        if 'cobblemon:pc' in entity_id.lower():
            block_pos = [int(x) for x in entity['blockPos']]
            pc_entities.append((i, block_pos))

    return pc_entities


def detect_duplicate_entities(pc_entities: List[Tuple[int, List[int]]]) -> Tuple[bool, List[Dict]]:
    """
    Detect duplicate PC entities (multiple entities at same X,Z column).

    Args:
        pc_entities: List of (entity_index, blockPos) tuples

    Returns:
        Tuple of (has_duplicates, duplicates_list)
        duplicates_list contains dicts with 'column', 'entities', 'count' keys
    """
    if len(pc_entities) < 2:
        return False, []

    # Group entities by (x, z) coordinates
    by_column: Dict[Tuple[int, int], List[Tuple[int, List[int]]]] = {}

    for idx, pos in pc_entities:
        key = (pos[0], pos[2])  # x, z
        if key not in by_column:
            by_column[key] = []
        by_column[key].append((idx, pos))

    # Find columns with multiple entities
    duplicates = []
    for column, entities in by_column.items():
        if len(entities) > 1:
            # Sort by Y coordinate for clarity
            entities_sorted = sorted(entities, key=lambda e: e[1][1])
            duplicates.append({
                'column': column,
                'entities': entities_sorted,
                'count': len(entities)
            })

    return len(duplicates) > 0, duplicates


def scan_structure(structure_nbt: Any) -> Dict[str, Any]:
    """
    Perform a complete scan of the structure for PC blocks and entities.

    Args:
        structure_nbt: The loaded NBT structure data

    Returns:
        Dictionary containing scan results with keys:
        - 'pc_blocks': List of PC blocks
        - 'pc_entities': List of PC entities
        - 'has_duplicates': Boolean
        - 'duplicates': List of duplicate groups
    """
    pc_blocks = find_pc_blocks(structure_nbt)
    pc_entities = find_pc_entities(structure_nbt)
    has_duplicates, duplicates = detect_duplicate_entities(pc_entities)

    return {
        'pc_blocks': pc_blocks,
        'pc_entities': pc_entities,
        'has_duplicates': has_duplicates,
        'duplicates': duplicates
    }
