# CLAUDE.md

## Project Overview

**p235/cog253** - A repository containing collections of design patterns and organizational metaphors with formal specifications, including Christopher Alexander's "A Pattern Language" (APL) and UIA organizational patterns.

## Quick Reference

### Run Tests
```bash
python3 test_archetypal_schema.py      # Test archetypal pattern schema
python3 test_opencog_atomese.py        # Test OpenCog Atomese base files
python3 test_enhanced_atomese.py       # Test enhanced Atomese features
python3 validate_schema.py             # Validate APL schema
python3 validate_archetypal_patterns.py # Validate archetypal patterns
./verify_implementation.sh             # Full implementation verification
./verify_schemas.sh                    # Verify all schemas
```

### Generate Schemas
```bash
# APL patterns: always run both, in this order
python3 generate_pattern_schema.py      # Generate APL Pattern Language schema (leaves the pattern list empty)
python3 populate_pattern_json.py        # Fill in the 253 patterns

# Archetypal patterns: always run all four, in this order
python3 extract_all_patterns.py         # Read the 253 UIA patterns and their relationships
python3 generate_archetypal_schema.py   # Generate Archetypal Pattern schema (leaves only 102 patterns)
python3 update_archetypal_patterns.py   # Add the other 151 patterns and all relationships
python3 update_archetypal_with_domain_content.py # Add the domain content

# Atomese, from the APL patterns
python3 generate_opencog_atomese.py     # Generate base Atomese files
python3 generate_enhanced_atomese.py    # Generate enhanced Atomese features
```

### Demo Scripts
```bash
python3 demo_pattern_schema.py          # Demo APL schema
python3 demo_archetypal_schema.py       # Demo Archetypal schema
python3 demo_enhanced_atomese.py        # Demo enhanced Atomese features
```

## Architecture

### Pattern Collections
- **APL (A Pattern Language)**: 253 architectural and urban design patterns from Christopher Alexander
- **UIA (Union of International Associations)**: 253 organizational and conceptual patterns
- **Archetypal Patterns**: 102 abstract patterns with domain-specific placeholders

### Archetypal Pattern Format
Patterns use the format: `"generic {{domain-specific-placeholder}} generic"`

Domain transformations:
- **Physical** - Spatial, material, architectural domains
- **Social** - Organizational, community, institutional domains
- **Conceptual** - Knowledge, theoretical, paradigmatic domains
- **Psychic** - Awareness, consciousness, mental domains

### Key Data Files
| File | Purpose |
|------|---------|
| `archetypal_patterns.json` | All 102+ archetypal patterns with domain mappings |
| `archetypal_pattern_schema.json` | JSON schema for archetypal patterns |
| `archetypal_placeholders.json` | Placeholder reference documentation |
| `pattern_language_generated.json` | Complete APL meta-pattern and sequences |
| `pattern_sequences.json` | All 36 pattern sequences |
| `category_*.json` | Towns, Buildings, Construction categories |

## Directory Structure

```
/apl/                    # Original APL HTML files (253 patterns)
/uia/                    # Original UIA pattern files (253 patterns)
/pattern/                # Individual pattern files
/markdown/               # Converted markdown versions
  /apl/                  # APL patterns (apl001.md - apl253.md)
  /uia/                  # UIA patterns
  /arc/                  # 102 Archetypal patterns with placeholders
/opencog_atomese/        # OpenCog Atomese Scheme representations
  /patterns/             # Individual .scm files
/docs/                   # Technical documentation (Z++ specs, diagrams)
```

## Tech Stack
- **Python 3** - Schema generation, validation, testing
- **JSON** - Data storage and schema definitions
- **Scheme** - OpenCog Atomese knowledge representation
- **Markdown** - Documentation and pattern text

## Code Conventions

### Python Scripts
- Use `#!/usr/bin/env python3` shebang
- Use type hints for function parameters and returns
- JSON files use 2-space indentation
- Regex patterns for parsing markdown content

### Pattern IDs
- APL patterns: `apl1` through `apl253`
- UIA patterns: Numeric IDs like `12610010`
- Archetypal patterns: Same IDs as source UIA patterns

### Placeholder Syntax
- Format: `{{placeholder-name}}`
- Example: `{{domains}}`, `{{frameworks}}`, `{{elements}}`
- 10 core placeholders defined in `archetypal_placeholders.json`

## Common Tasks

### Adding New Patterns
1. Add markdown file to appropriate `markdown/` subdirectory
2. Run all the commands under "Generate Schemas" above, in order. Running only some of them loses data
3. Run `python3 test_archetypal_schema.py` to validate
4. Update documentation if needed

### Validating Changes
```bash
python3 validate_archetypal_patterns.py
python3 test_archetypal_schema.py
./verify_schemas.sh
```

### Working with OpenCog Atomese
- Main file: `opencog_atomese/pattern_language.scm`
- Enhanced features: `opencog_atomese/pattern_language_enhanced.scm`
- See `OPENCOG_ATOMESE_README.md` for query examples
