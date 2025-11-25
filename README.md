# NBT PC Fix Tool

**Cobblemon PC Palette Corruption Fix**

A command-line tool to detect and fix duplicate Cobblemon PC block entities in Minecraft structure NBT files that cause `MissingPaletteEntryException` crashes.

[![Python Version](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Note:** This tool was created to help the [BCA (Better Cobblemon Additions)](https://modrinth.com/mod/cobblemon-additions) mod development team and the wider Cobblemon community fix structure NBT corruption issues. It can be used by mod developers, modpack creators, server administrators, and players.

## Problem Description

The Cobblemon PC is a multiblock structure (2 blocks tall). The issue occurs when **both blocks** have entity data, when only the **bottom block** should have entity data. This causes chunk palette corruption and crashes.

This tool:
- ✅ Detects duplicate PC entities at the same (x,z) column
- ✅ Removes the incorrect entity (top block)
- ✅ Keeps the master entity (bottom block)
- ✅ Backs up original files before fixing

## Tools Included

This package includes two tools:

1. **main.py** - Scan and fix individual NBT files
2. **jar_tool.py** - Scan and fix NBT files inside JAR files (mod archives)

## Quick Start

**New users:** See [QUICK_START.md](QUICK_START.md) for a beginner-friendly guide with examples.

## Prerequisites

- **Python 3.7 or higher** (check with `python3 --version`)
- **pip** package manager
- **nbtlib** library (installation instructions below)

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/rhettl/cobblemon-nbt-pc-fix.git
cd cobblemon-nbt-pc-fix
```

### Step 2: Install Dependencies

**Option 1: Using requirements.txt (Recommended)**

```bash
pip install -r requirements.txt
```

**Option 2: Manual installation**

```bash
pip install nbtlib
```

If you're using a virtual environment:
```bash
# Create and activate venv first
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Then install
pip install -r requirements.txt
```

## Important: Working Directory

**All commands must be run from the repository root directory** (where you cloned it).

```bash
# Navigate to the cloned repository
cd cobblemon-nbt-pc-fix

# Then run commands with paths relative to this location
python3 jar_tool.py ../path/to/mod.jar
python3 main.py ../path/to/structure.nbt
```

If you see `ModuleNotFoundError: No module named 'scanner'`, you're in the wrong directory.

## Quick Examples

```bash
# Clone and setup
git clone https://github.com/rhettl/cobblemon-nbt-pc-fix.git
cd cobblemon-nbt-pc-fix
pip install -r requirements.txt

# Most common: Scan a mod JAR
python3 jar_tool.py path/to/cobblemon-additions-4.0.1.jar

# Fix issues in a JAR
python3 jar_tool.py path/to/cobblemon-additions-4.0.1.jar --fix --yes

# Scan all JARs in a directory
python3 jar_tool.py ~/minecraft/mods/ --recursive

# Check a single NBT file
python3 main.py path/to/pokecenter.nbt --scan-only

# Fix a single NBT file
python3 main.py path/to/pokecenter.nbt --fix --yes
```

## Usage

### Tool 1: Individual NBT Files (main.py)

#### Scan Mode (Check for Issues)

```bash
python3 main.py <path-to-nbt-file> --scan-only
```

**Example:**
```bash
python3 main.py pokecenter.nbt --scan-only
```

This will scan the file and report any issues found without making changes.

### Fix Mode (Scan and Fix)

```bash
python3 main.py <path-to-nbt-file> --fix
```

**Example:**
```bash
python3 main.py pokecenter.nbt --fix
```

This will scan the file and prompt you to fix if issues are found.

### Auto-Fix Mode (No Prompts)

```bash
python3 main.py <path-to-nbt-file> --fix --yes
```

**Example:**
```bash
python3 main.py pokecenter.nbt --fix --yes
```

This will automatically fix issues without asking for confirmation.

#### Command-Line Options (main.py)

| Option | Description |
|--------|-------------|
| `<file>` | Path to the NBT structure file to scan/fix |
| `--scan-only` | Only scan for issues, do not offer to fix |
| `--fix` | Attempt to fix detected issues |
| `--yes`, `-y` | Auto-confirm fix without prompting (requires `--fix`) |

---

### Tool 2: JAR File Scanner (jar_tool.py)

Scan entire JAR files (mod archives) for NBT files with duplicate PC entities.

#### Scan a Single JAR

```bash
python3 jar_tool.py <path-to-jar-file>
```

**Example:**
```bash
python3 jar_tool.py cobblemon-additions-4.0.1.jar
```

This will scan all NBT files in the JAR and report any with issues.

#### Scan and Fix a JAR

```bash
python3 jar_tool.py <path-to-jar-file> --fix
```

**Example:**
```bash
python3 jar_tool.py cobblemon-additions-4.0.1.jar --fix --yes
```

This will fix all problematic NBT files inside the JAR and repack it.

#### Scan a Directory of JARs

```bash
python3 jar_tool.py <directory> --recursive
```

**Example:**
```bash
python3 jar_tool.py mods/ --recursive
```

This will scan all JAR files in the directory and subdirectories.

#### Extract an NBT from a JAR

```bash
python3 jar_tool.py <jar-file> --extract <nbt-path> --output <output-file>
```

**Example:**
```bash
python3 jar_tool.py cobblemon-additions.jar --extract data/bca/structure/default/one_off/pokecenter.nbt --output pokecenter.nbt
```

#### Command-Line Options (jar_tool.py)

| Option | Description |
|--------|-------------|
| `<path>` | Path to JAR file or directory to scan |
| `--fix` | Fix issues found in JAR files |
| `--yes`, `-y` | Auto-confirm fixes without prompting (requires `--fix`) |
| `--recursive`, `-r` | Recursively scan directories for JAR files |
| `--verbose`, `-v` | Show all files, not just problematic ones |
| `--extract <path>` | Extract a specific NBT file from the JAR |
| `--output <path>` | Output path for extracted NBT (requires `--extract`) |

## Example Output

### When No Issues Found
```
============================================================
NBT PC Fix Tool - Cobblemon PC Palette Corruption Fix
============================================================

Loading pokecenter.nbt...
✓ File loaded successfully

Analyzing: pokecenter.nbt

[SCAN] Checking for Cobblemon PC blocks...
  ✓ Found 2 PC block(s) at positions:
    - [17, 5, 14] (bottom)
    - [17, 6, 14] (top)

[SCAN] Checking for PC block entities...
  ✓ Found 1 PC entity/entities:
    - Entity #0 at blockPos [17, 5, 14]

[SUCCESS] All PC entities are correctly configured!
  ✓ No duplicates detected

No issues detected. File is OK!
```

### When Duplicates Found
```
============================================================
NBT PC Fix Tool - Cobblemon PC Palette Corruption Fix
============================================================

Loading pokecenter.nbt...
✓ File loaded successfully

Analyzing: pokecenter.nbt

[SCAN] Checking for Cobblemon PC blocks...
  ✓ Found 2 PC block(s) at positions:
    - [17, 5, 14] (bottom)
    - [17, 6, 14] (top)

[SCAN] Checking for PC block entities...
  ⚠ Found 2 PC entity/entities:
    - Entity #0 at blockPos [17, 5, 14]
    - Entity #1 at blockPos [17, 6, 14]

[ERROR] DUPLICATE ENTITY DETECTED!
  Problem: PC at column (x=17, z=14) has 2 entities
  Expected: Only bottom block [17, 5, 14] should have entity
  Found: Entity also at [17, 6, 14] (INCORRECT)

This causes the "Missing Palette Entry" crash in Minecraft!

Fix this file? (y/n): y

[FIX] Starting repair process...
  ✓ Backed up original to: pokecenter.nbt.backup
  ✓ Removed 1 duplicate entity/entities
  ✓ Saved fixed NBT to: pokecenter.nbt

[VERIFY] Re-scanning fixed file...
  ✓ 2 PC block(s) found
  ✓ 1 PC entity/entities found
  ✓ No duplicates detected

SUCCESS! File is now safe to use in structures.
```

## How It Works

1. **Scan Phase**: Analyzes NBT file structure
   - Finds all Cobblemon PC blocks in the structure
   - Finds all Cobblemon PC block entities
   - Detects duplicates by checking for multiple entities at same (x,z) column

2. **Fix Phase** (if issues found):
   - Identifies the master (bottom) entity (lowest Y coordinate)
   - Removes all duplicate entities at the same (x,z) column
   - Keeps only the bottom entity
   - Creates backup before modifying

3. **Verify Phase**: Re-scans fixed file to confirm no duplicates remain

## Project Structure

```
nbt_pc_fix/
├── main.py          # CLI tool for individual NBT files
├── jar_tool.py      # CLI tool for scanning JAR files
├── scanner.py       # Detection functions
├── fixer.py         # Fix functions
├── jar_scanner.py   # JAR scanning functions
├── jar_fixer.py     # JAR fixing functions
├── nbt_utils.py     # NBT file I/O utilities
└── README.md        # This file
```

## Technical Details

### NBT Structure Format

Structure NBT files contain:
- `palette`: Array of block types used
- `blocks`: Array of block positions and types
- `entities`: Array of block entity data

The Cobblemon PC is a 2-block tall multiblock:
- **Bottom block** (master): Should have 1 block entity
- **Top block**: Should NOT have a block entity (just references bottom)

### Detection Algorithm

1. Find all blocks with palette entry containing `cobblemon:pc`
2. Find all entities with `id` field containing `cobblemon:pc`
3. Group entities by (x,z) coordinates
4. Flag columns with 2+ entities as duplicates

### Fix Algorithm

1. For each duplicate group:
   - Identify master entity (lowest Y coordinate)
   - Mark all other entities for removal
2. Remove marked entities from NBT structure
3. Save and verify

## Backup Safety

The tool automatically creates backups before modifying files:
- First backup: `filename.nbt.backup`
- Additional backups: `filename.nbt.backup.1`, `filename.nbt.backup.2`, etc.

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success (no issues or fix completed) |
| 1 | Error occurred or issues found (in scan-only mode) |

## Troubleshooting

### Common Errors

#### "ModuleNotFoundError: No module named 'nbtlib'"
**Problem:** The nbtlib package is not installed.

**Solution:**
```bash
pip install -r requirements.txt
```

If using a virtual environment, make sure it's activated first.

#### "ModuleNotFoundError: No module named 'scanner'"
**Problem:** You're not running the script from the correct directory.

**Solution:**
```bash
cd cobblemon-nbt-pc-fix
python3 jar_tool.py path/to/your-file.jar
```

#### "FileNotFoundError: JAR file not found"
**Problem:** The file path is incorrect.

**Solution:**
- Use `ls` to check the file exists: `ls ~/minecraft/mods/`
- Use absolute paths: `python3 jar_tool.py ~/minecraft/mods/cobblemon-additions.jar`
- Check for typos in the filename

#### "BadZipFile: File is not a zip file"
**Problem:** The file is corrupted or not a valid JAR file.

**Solution:**
- Verify the file is a valid JAR by opening it with an archive tool
- Re-download the mod if it's corrupted
- Check that the file isn't a renamed non-JAR file

#### Tool reports no issues but crashes still happen
**Possible causes:**
1. The crash is from a **different mod** - check the crash log for the actual mod name
2. The issue is with a **different block entity** (not Cobblemon PC)
3. The structure is **cached** - try generating it in a new world/chunk
4. Multiple mods are involved - scan all mods in your `mods/` directory

### Restoring Backups

If something goes wrong, restore the backup:

```bash
# For JAR files
mv cobblemon-additions.jar.backup cobblemon-additions.jar

# For NBT files
mv pokecenter.nbt.backup pokecenter.nbt
```

### Getting Help

If you encounter issues:
1. Check the error message carefully
2. Verify you're in the repository root: `pwd` should show `.../cobblemon-nbt-pc-fix`
3. Confirm nbtlib is installed: `pip list | grep nbtlib`
4. Use absolute file paths: `~/minecraft/mods/file.jar`
5. Check Python version: `python3 --version` (needs 3.7+)
6. Open an issue on GitHub: https://github.com/rhettl/cobblemon-nbt-pc-fix/issues

## For BCA Mod Developers

After fixing your `pokecenter.nbt`:
1. ✅ Replace the NBT in your mod JAR
2. ✅ Release a new version
3. ✅ Test in-game to verify no crashes
4. ✅ Consider re-saving the structure from scratch for long-term reliability

### Prevent Future Issues
- When saving structures with multiblock entities, verify only master block has entity data
- Test structure placement in creative world before release
- Use NBT editors to inspect entity count before release

## Dependencies

- Python 3.7+
- [nbtlib](https://github.com/vberlier/nbtlib) - NBT file parsing library

## References

- [Minecraft NBT Format](https://minecraft.wiki/w/NBT_format)
- [Structure Block File Format](https://minecraft.wiki/w/Structure_Block_file_format)
- [Issue Report](https://mclo.gs/IPUaUJO)

## License

This tool is provided as-is for fixing Cobblemon PC structure files.
