# Quick Start Guide

## What This Tool Does

Fixes duplicate Cobblemon PC block entities in Minecraft structure NBT files that cause `MissingPaletteEntryException` crashes.

## The Problem

When loading certain structures with Cobblemon PCs, Minecraft crashes with:
```
MissingPaletteEntryException: Missing Palette entry for index 13
```

**Root Cause:** The Cobblemon PC is 2 blocks tall (like a bed). Only the bottom block should have entity data, but sometimes both blocks have it, causing palette corruption.

## Installation

```bash
# Step 1: Clone the repository
git clone https://github.com/rhettl/cobblemon-nbt-pc-fix.git
cd cobblemon-nbt-pc-fix

# Step 2: Install dependencies
pip install -r requirements.txt
```

Or install manually:
```bash
pip install nbtlib
```

That's it! No complex setup needed.

## Quick Decision Guide

**Use `main.py` if you have:**
- A single extracted NBT file to check/fix
- Already extracted NBT files from a JAR

**Use `jar_tool.py` if you have:**
- A mod JAR file that needs scanning
- Multiple mod JARs in a directory
- Need to extract NBT files from a JAR

## Common Use Cases

### 1. Scan a Mod JAR for Issues

**Most common use case** - Check if your mod has the problem:

```bash
cd cobblemon-nbt-pc-fix
python3 jar_tool.py ~/minecraft/mods/cobblemon-additions-4.0.1.jar
```

**Output if clean:**
```
✓ No issues found! All NBT files are OK.
Scanned 213 NBT file(s)
  ✓ 213 file(s) OK
```

**Output if issues found:**
```
⚠ Found 1 file(s) with issues:
  data/bca/structure/default/one_off/pokecenter.nbt
    └─ 2 PC entities at (x=17, z=14)
```

### 2. Fix a Mod JAR

If issues were found, fix them:

```bash
python3 jar_tool.py ~/minecraft/mods/cobblemon-additions-4.0.1.jar --fix --yes
```

**What happens:**
- ✅ Original JAR backed up as `.jar.backup`
- ✅ Problematic NBT files fixed
- ✅ JAR repacked with fixed files
- ✅ Verification confirms fix worked

### 3. Scan All Mods in a Directory

Check all mod JARs at once:

```bash
python3 jar_tool.py ~/minecraft/mods/ --recursive
```

This scans every `.jar` file in the directory and reports which ones have issues.

### 4. Extract an NBT from a JAR

Need to inspect or manually edit an NBT?

```bash
python3 jar_tool.py ~/minecraft/mods/cobblemon-additions-4.0.1.jar \
  --extract data/bca/structure/default/one_off/pokecenter.nbt \
  --output pokecenter.nbt
```

### 5. Check a Single NBT File

If you already extracted an NBT file:

```bash
python3 main.py pokecenter.nbt --scan-only
```

### 6. Fix a Single NBT File

```bash
python3 main.py pokecenter.nbt --fix --yes
```

## Real-World Example: Fixing BCA Mod

**Scenario:** You're getting palette crashes when structures spawn in your world.

```bash
# Step 1: Clone and setup the tool
git clone https://github.com/rhettl/cobblemon-nbt-pc-fix.git
cd cobblemon-nbt-pc-fix
pip install -r requirements.txt

# Step 2: Scan the suspect mod JAR
python3 jar_tool.py ~/minecraft/mods/cobblemon-additions-4.0.1.jar

# Step 3: If issues found, fix them
python3 jar_tool.py ~/minecraft/mods/cobblemon-additions-4.0.1.jar --fix --yes

# Step 4: Restart your Minecraft server/client
# The fixed JAR will be in place, original backed up as .jar.backup
```

## What Gets Fixed

The tool removes duplicate PC block entities that occur when:
- A 2-block tall Cobblemon PC has entities on BOTH blocks
- Only the BOTTOM block should have an entity
- The TOP block entity causes palette corruption

## Safety Features

- ✅ Always creates backups before modifying files
- ✅ Verifies fixes after applying them
- ✅ Only modifies problematic NBT files
- ✅ Preserves all other JAR contents unchanged

## Important Notes

### Working Directory

**All commands must be run from the repository root directory:**

```bash
# CORRECT
cd cobblemon-nbt-pc-fix
python3 jar_tool.py path/to/mod.jar

# INCORRECT - will fail with import errors
python3 cobblemon-nbt-pc-fix/jar_tool.py path/to/mod.jar
```

### File Paths

Use relative or absolute paths to your NBT/JAR files:

```bash
# Absolute path (recommended)
python3 jar_tool.py ~/minecraft/mods/cobblemon-additions-4.0.1.jar

# Relative path from repository root
python3 jar_tool.py ../mods/cobblemon-additions-4.0.1.jar

# Current directory
python3 main.py ./pokecenter.nbt
```

### Backups

Before fixing, the tool creates backups:
- **NBT files:** `filename.nbt.backup` (or `.backup.1`, `.backup.2`, etc.)
- **JAR files:** `filename.jar.backup` (or `.backup.1`, `.backup.2`, etc.)

**Keep these backups** until you verify the fix works in-game!

## Troubleshooting

### "ModuleNotFoundError: No module named 'nbtlib'"

**Solution:** Install nbtlib
```bash
pip install nbtlib
```

### "ModuleNotFoundError: No module named 'scanner'"

**Solution:** You're not in the correct directory
```bash
cd cobblemon-nbt-pc-fix
python3 jar_tool.py path/to/your-mod.jar
```

### "FileNotFoundError: JAR file not found"

**Solution:** Check your file path. Use `ls` to verify:
```bash
ls ~/minecraft/mods/  # List mods directory
python3 jar_tool.py ~/minecraft/mods/correct-filename.jar
```

### Tool says "No issues found" but crashes still happen

**Possible causes:**
1. The crash is from a different mod (check the crash log)
2. The NBT issue is not PC-related (different block entity)
3. Structure was cached - try regenerating the structure

### Need to restore a backup?

```bash
# Restore NBT backup
mv pokecenter.nbt.backup pokecenter.nbt

# Restore JAR backup
mv cobblemon-additions.jar.backup cobblemon-additions.jar
```

## Exit Codes

- **0** = Success (no issues or successfully fixed)
- **1** = Issues found (in scan-only mode) or error occurred

## Next Steps After Fixing

1. **Server:** Restart the server with the fixed JAR
2. **Client:** Restart Minecraft
3. **Test:** Try spawning the structure in a new chunk
4. **Verify:** Check that the crash no longer occurs
5. **Backup:** Keep the `.backup` file for a few days, then delete if all is well

## Need Help?

- **Full documentation:** See [README.md](README.md)
- **Technical details:** See the spec in `NBT_PC_FIX_SPEC.md`
- **Report issues:** Check the crash log and file a detailed bug report
