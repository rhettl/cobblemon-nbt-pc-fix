# Getting Started with NBT PC Fix Tool

## What Problem Does This Solve?

If you're experiencing Minecraft crashes with this error:
```
MissingPaletteEntryException: Missing Palette entry for index 13
```

And the crash happens when structures spawn with Cobblemon PCs, **this tool can fix it.**

## The Cause

The Cobblemon PC is a 2-block tall multiblock structure (like a bed). The problem occurs when:
- **Bottom block** has entity data ✅ (correct)
- **Top block** has entity data ❌ (incorrect - causes palette corruption)

This tool removes the duplicate entity from the top block, fixing the crash.

## Who Needs This Tool?

- **Mod Pack Creators** - Fix mods before distributing
- **Server Admins** - Fix crashes affecting your players
- **Mod Developers** - Verify and fix your structure NBT files
- **Players** - Fix crashes in single-player worlds

## Installation (1 minute)

```bash
# Step 1: Clone the repository
git clone https://github.com/rhettl/cobblemon-nbt-pc-fix.git
cd cobblemon-nbt-pc-fix

# Step 2: Install Python dependencies
pip install -r requirements.txt

# Done! You're ready to use the tool
```

Alternative (manual dependency installation):
```bash
pip install nbtlib
```

## Usage Decision Tree

```
Do you have a mod JAR file?
├─ YES → Use jar_tool.py (scans/fixes NBT files inside JARs)
└─ NO → Do you have extracted NBT files?
    ├─ YES → Use main.py (scans/fixes individual NBT files)
    └─ NO → Extract NBT from JAR first using jar_tool.py --extract
```

## Common Workflows

### Workflow 1: "I have a mod JAR that's causing crashes"

```bash
cd cobblemon-nbt-pc-fix

# Step 1: Scan the mod
python3 jar_tool.py ~/minecraft/mods/cobblemon-additions-4.0.1.jar

# Step 2: If issues found, fix them
python3 jar_tool.py ~/minecraft/mods/cobblemon-additions-4.0.1.jar --fix --yes

# Step 3: Replace the old JAR with the fixed one
# (Original is backed up as .jar.backup in the mods directory)

# Step 4: Restart Minecraft/server and test
```

### Workflow 2: "I want to check ALL my mods at once"

```bash
cd cobblemon-nbt-pc-fix

# Scan entire mods directory
python3 jar_tool.py ~/minecraft/mods/ --recursive

# This will show which mods have issues
# Then fix each one individually with --fix
```

### Workflow 3: "I have an extracted NBT file to fix"

```bash
cd cobblemon-nbt-pc-fix

# Scan it
python3 main.py path/to/pokecenter.nbt --scan-only

# Fix it if needed
python3 main.py path/to/pokecenter.nbt --fix --yes
```

### Workflow 4: "I want to extract and inspect an NBT"

```bash
cd cobblemon-nbt-pc-fix

# Extract from JAR
python3 jar_tool.py ~/minecraft/mods/mod.jar \
  --extract data/bca/structure/default/one_off/pokecenter.nbt \
  --output pokecenter.nbt

# Now you can examine or edit it
# Then scan it
python3 main.py pokecenter.nbt --scan-only
```

## Understanding the Output

### Clean File (No Issues)
```
✓ No issues found! All NBT files are OK.
Scanned 213 NBT file(s)
  ✓ 213 file(s) OK
```
**Action:** Nothing needed! The mod is fine.

### Issues Found
```
⚠ Found 1 file(s) with issues:
  data/bca/structure/default/one_off/pokecenter.nbt
    └─ 2 PC entities at (x=17, z=14)
```
**Action:** Run the tool again with `--fix --yes` to repair.

### After Fixing
```
SUCCESS! File is now safe to use in structures.
```
**Action:** Replace the old mod JAR and test in-game.

## File Locations

### Input Files
- **Mod JARs:** Usually in `~/minecraft/mods/` or server `mods/` folder
- **NBT files:** Inside JARs at paths like `data/modname/structure/...`

### Output/Backup Files
- **Backup JARs:** Created as `filename.jar.backup`
- **Backup NBTs:** Created as `filename.nbt.backup`
- **Fixed files:** Replace originals (with backups saved)

## Safety & Reversibility

✅ **All operations create backups** before modifying files
✅ **Non-destructive** - Original files preserved as `.backup`
✅ **Reversible** - Simply restore the backup if needed
✅ **Verification** - Tool re-scans after fixing to confirm success

## Important Rules

1. **Always run from the repository root directory**
   ```bash
   cd cobblemon-nbt-pc-fix
   python3 jar_tool.py path/to/file.jar
   ```

2. **Keep backups until verified**
   - Test in-game after fixing
   - Delete `.backup` files only after confirming it works

3. **Check your paths**
   - Use `ls ~/minecraft/mods/` to list mods
   - Use absolute paths (`~/` or full paths) for clarity
   - The tool creates backups in the same directory as the original file

## Next Steps

1. **Test on one mod first** - Get comfortable with the tool
2. **Check your entire mod pack** - Scan all JARs with `--recursive`
3. **Fix issues** - Run with `--fix --yes` on problematic mods
4. **Verify in-game** - Load your world and check for crashes
5. **Clean up** - Delete `.backup` files after confirming fixes work

## Documentation

- **[QUICK_START.md](QUICK_START.md)** - Quick reference with examples
- **[README.md](README.md)** - Complete technical documentation
- **[NBT_PC_FIX_SPEC.md](../NBT_PC_FIX_SPEC.md)** - Detailed problem specification

## Help & Troubleshooting

If you get errors:
1. Make sure you're in the `cobblemon-nbt-pc-fix/` directory
2. Verify nbtlib is installed: `pip list | grep nbtlib`
3. Check Python version: `python3 --version` (needs 3.7+)
4. Use absolute paths to avoid file-not-found errors
5. See troubleshooting sections in README.md and QUICK_START.md

## Success Checklist

- [ ] Cloned the repository (`git clone https://github.com/rhettl/cobblemon-nbt-pc-fix.git`)
- [ ] Installed dependencies (`pip install -r requirements.txt`)
- [ ] Navigated to repository directory (`cd cobblemon-nbt-pc-fix`)
- [ ] Scanned a mod JAR (`python3 jar_tool.py path/to/mod.jar`)
- [ ] Fixed issues if found (`--fix --yes`)
- [ ] Backed up original (tool does this automatically)
- [ ] Tested in-game (crashes should be gone)
- [ ] Removed backups after verification (optional)

---

**You're ready!** Start with a simple scan of one mod to see how it works.
