# Contributing to NBT PC Fix Tool

Thank you for considering contributing! This tool was created to help the Cobblemon community fix NBT structure issues.

## Reporting Issues

If you encounter bugs or have feature requests:

1. **Check existing issues** to avoid duplicates
2. **Provide details:**
   - Python version (`python3 --version`)
   - Operating system
   - Full error message
   - Steps to reproduce
   - Example NBT/JAR file if possible (if small/shareable)

## Contributing Code

### Setup

```bash
# Fork the repository on GitHub first, then:

# Clone your fork
git clone https://github.com/YOUR_USERNAME/cobblemon-nbt-pc-fix.git
cd cobblemon-nbt-pc-fix

# Add upstream remote
git remote add upstream https://github.com/rhettl/cobblemon-nbt-pc-fix.git

# Install dependencies
pip install -r requirements.txt

# Run tests (scan a sample NBT)
python3 main.py path/to/test.nbt --scan-only
```

### Code Style

- Follow PEP 8 style guidelines
- Add docstrings to functions
- Keep functions focused and single-purpose
- Comment complex logic

### Testing

Before submitting a PR:

1. Test with various NBT files
2. Test both clean and problematic files
3. Verify backup creation works
4. Test both interactive and auto-fix modes
5. Run on both individual NBT files and JAR files

### Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes with clear messages
4. Push to your fork
5. Open a Pull Request with:
   - Description of changes
   - Why the change is needed
   - Testing performed

## Questions?

Open an issue for discussion before starting major changes.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
