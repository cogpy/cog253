#!/usr/bin/env python3
"""
Validate the generated Pattern Language schema and data files.
"""

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

# The site lists the patterns on one page per rating
RATING_PAGES = {
    2: Path("markdown/apl/Hierarchies - Two Asterisks.md"),
    1: Path("markdown/apl/Hierarchies - One Asterisk.md"),
    0: Path("markdown/apl/Hierarchies - No asterisks.md"),
}
UNLISTED_ON_RATING_PAGES = {11, 123}  # These pages leave out two patterns

def validate_pattern_structure(pattern, name="Pattern"):
    """Validate a pattern object structure."""
    required_fields = ["number", "name", "problem_summary", "solution"]
    optional_fields = ["asterisks", "context", "problem_details", "diagram", "connections", "preceding_patterns", "following_patterns"]
    
    errors = []
    
    # Check required fields
    for field in required_fields:
        if field not in pattern:
            errors.append(f"{name}: Missing required field '{field}'")
    
    # Check field types
    if "number" in pattern and not isinstance(pattern["number"], int):
        errors.append(f"{name}: 'number' must be integer")
    
    if "name" in pattern and not isinstance(pattern["name"], str):
        errors.append(f"{name}: 'name' must be string")
        
    if "asterisks" in pattern and not isinstance(pattern["asterisks"], int):
        errors.append(f"{name}: 'asterisks' must be integer")
    
    if "asterisks" in pattern and not (0 <= pattern["asterisks"] <= 2):
        errors.append(f"{name}: 'asterisks' must be 0, 1, or 2")
    
    return errors

def validate_category_structure(category, name="Category"):
    """Validate a category object structure."""
    required_fields = ["name", "description", "pattern_range"]
    
    errors = []
    
    # Check required fields
    for field in required_fields:
        if field not in category:
            errors.append(f"{name}: Missing required field '{field}'")
    
    # Check category name
    if "name" in category and category["name"] not in ["Towns", "Buildings", "Construction"]:
        errors.append(f"{name}: Invalid category name '{category['name']}'")
    
    # Check pattern range
    if "pattern_range" in category:
        if not isinstance(category["pattern_range"], dict):
            errors.append(f"{name}: 'pattern_range' must be object")
        elif "start" not in category["pattern_range"] or "end" not in category["pattern_range"]:
            errors.append(f"{name}: 'pattern_range' must have 'start' and 'end'")
    
    return errors

def validate_sequence_structure(sequence, name="Sequence"):
    """Validate a sequence object structure.""" 
    required_fields = ["id", "heading", "category", "patterns"]
    
    errors = []
    
    # Check required fields
    for field in required_fields:
        if field not in sequence:
            errors.append(f"{name}: Missing required field '{field}'")
    
    # Check sequence ID
    if "id" in sequence and not (1 <= sequence["id"] <= 36):
        errors.append(f"{name}: 'id' must be between 1 and 36")
    
    # Check category
    if "category" in sequence and sequence["category"] not in ["Towns", "Buildings", "Construction"]:
        errors.append(f"{name}: Invalid category '{sequence['category']}'")
    
    # Check patterns is array
    if "patterns" in sequence and not isinstance(sequence["patterns"], list):
        errors.append(f"{name}: 'patterns' must be array")
    
    return errors

def read_left_index():
    """Read the pattern numbers of each sequence from the site's other index page.

    The generator reads aplbullets.md, so this page is an independent check on it.
    """
    groups = [[]]
    for line in Path("markdown/apl/APL Left.md").read_text(encoding="utf-8").splitlines():
        numbers = [int(n) for n in dict.fromkeys(re.findall(r"apl(\d{3})\.htm", line))]
        if numbers:
            groups[-1].extend(numbers)
        elif line.strip() and groups[-1]:
            groups.append([])
    return [group for group in groups if group]

def validate_sequence_membership(sequences, categories):
    """Check that the sequences divide the 253 patterns as Alexander's index does."""
    errors = []
    
    counts = Counter(n for sequence in sequences for n in sequence["patterns"])
    wrong = sorted(n for n in set(counts) | set(range(1, 254)) if counts[n] != 1 or not 1 <= n <= 253)
    if wrong:
        errors.append(f"Each of the 253 patterns must be in exactly one sequence; check {wrong}")
    
    ranges = {category["name"]: category["pattern_range"] for category in categories}
    for sequence in sequences:
        limits = ranges[sequence["category"]]
        if not all(limits["start"] <= n <= limits["end"] for n in sequence["patterns"]):
            errors.append(f"Sequence {sequence['id']}: patterns outside {sequence['category']}")
    
    index = read_left_index()
    if len(index) != len(sequences):
        errors.append(f"The index page has {len(index)} groups for {len(sequences)} sequences")
    for sequence, expected in zip(sequences, index):
        if sequence["patterns"] != expected:
            errors.append(f"Sequence {sequence['id']}: has {sequence['patterns']}, the index has {expected}")
    
    return errors

def read_rating_pages() -> Dict[int, int]:
    """Read each pattern's asterisks from the site's three Hierarchies pages.

    populate_pattern_json.py reads APL Left.md, so these pages are an independent check on it.
    """
    return {
        int(number): asterisks
        for asterisks, page in RATING_PAGES.items()
        for number in re.findall(r"apl(\d{3})\.htm", page.read_text(encoding="utf-8"))
    }

def validate_ratings(patterns: List[Dict[str, Any]], source: str) -> List[str]:
    """Check that all 253 patterns are rated, and rated as on the Hierarchies pages."""
    errors = []
    
    expected = read_rating_pages()
    unlisted = set(range(1, 254)) - set(expected)
    if unlisted != UNLISTED_ON_RATING_PAGES:
        errors.append(f"The Hierarchies pages should leave out only {sorted(UNLISTED_ON_RATING_PAGES)}, "
                      f"but leave out {sorted(unlisted)}")
    
    ratings = {pattern["number"]: pattern.get("asterisks") for pattern in patterns}
    unrated = [n for n in range(1, 254) if ratings.get(n) is None]
    if unrated:
        errors.append(f"{source}: no asterisks for {len(unrated)} patterns "
                      f"(was populate_pattern_json.py run?): {unrated}")
    for asterisks in RATING_PAGES:
        wrong = [n for n in sorted(expected) if expected[n] == asterisks
                 and n not in unrated and ratings[n] != asterisks]
        if wrong:
            errors.append(f"{source}: {len(wrong)} patterns should have asterisks={asterisks}: {wrong}")
    
    return errors

def validate_names(patterns: List[Dict[str, Any]], source: str) -> List[str]:
    """Check that each name is the title alone, without the pattern's number or stray punctuation."""
    wrong = [pattern["name"] for pattern in patterns if not pattern["name"][:1].isalpha()]
    if wrong:
        return [f"{source}: {len(wrong)} names do not start with a letter: {wrong}"]
    return []

def main():
    """Main validation function."""
    
    print("=== Pattern Language Schema Validation ===\n")
    
    errors = []
    
    # Validate main pattern language file
    pattern_lang_file = Path("pattern_language_generated.json")
    if pattern_lang_file.exists():
        print("✓ Found pattern_language_generated.json")
        
        with open(pattern_lang_file) as f:
            pattern_language = json.load(f)
        
        # Validate meta-pattern
        if "meta_pattern" in pattern_language:
            meta_errors = validate_pattern_structure(pattern_language["meta_pattern"], "Meta-pattern")
            errors.extend(meta_errors)
            if not meta_errors:
                print("✓ Meta-pattern structure is valid")
            else:
                print("✗ Meta-pattern has structure errors")
        
        # Validate categories
        if "categories" in pattern_language:
            if len(pattern_language["categories"]) == 3:
                print("✓ Found 3 categories")
                for i, category in enumerate(pattern_language["categories"]):
                    cat_errors = validate_category_structure(category, f"Category {i+1}")
                    errors.extend(cat_errors)
                if not any(errors):
                    print("✓ All categories have valid structure")
            else:
                errors.append(f"Expected 3 categories, found {len(pattern_language['categories'])}")
        
        # Validate sequences
        if "sequences" in pattern_language:
            if len(pattern_language["sequences"]) == 36:
                print("✓ Found 36 sequences")
                for sequence in pattern_language["sequences"]:
                    seq_errors = validate_sequence_structure(sequence, f"Sequence {sequence.get('id', '?')}")
                    errors.extend(seq_errors)
                if not any(seq_errors for sequence in pattern_language["sequences"] 
                          for seq_errors in [validate_sequence_structure(sequence)]):
                    print("✓ All sequences have valid structure")
                membership_errors = validate_sequence_membership(pattern_language["sequences"],
                                                                 pattern_language["categories"])
                errors.extend(membership_errors)
                if not membership_errors:
                    print("✓ Sequences hold each of the 253 patterns once, as in Alexander's index")
            else:
                errors.append(f"Expected 36 sequences, found {len(pattern_language['sequences'])}")
        
        # Validate ratings
        rating_errors = validate_ratings(pattern_language.get("patterns", []), pattern_lang_file.name)
        errors.extend(rating_errors)
        if not rating_errors:
            print("✓ Asterisks match the Hierarchies pages (which leave out patterns 11 and 123)")
        
        # Validate names
        name_errors = validate_names(pattern_language.get("patterns", []), pattern_lang_file.name)
        errors.extend(name_errors)
        if not name_errors:
            print("✓ Pattern names hold no number or stray punctuation")
        
        # Check usage instructions
        if "usage_instructions" in pattern_language:
            print("✓ Found usage instructions")
        else:
            errors.append("Missing usage_instructions")
    
    else:
        errors.append("Missing pattern_language_generated.json")
    
    # Validate individual files
    individual_files = [
        "pattern_schema.json",
        "category_towns.json", 
        "category_buildings.json",
        "category_construction.json",
        "pattern_sequences.json"
    ]
    
    print(f"\n=== Individual Files ===")
    
    category_patterns = []
    for file_name in individual_files:
        file_path = Path(file_name)
        if file_path.exists():
            print(f"✓ Found {file_name}")
            try:
                with open(file_path) as f:
                    data = json.load(f)  # Validate JSON format
                if file_name.startswith("category_"):
                    category_patterns.extend(data.get("patterns", []))
                print(f"✓ {file_name} is valid JSON")
            except json.JSONDecodeError as e:
                errors.append(f"{file_name}: Invalid JSON - {e}")
                print(f"✗ {file_name} has JSON errors")
        else:
            errors.append(f"Missing {file_name}")
            print(f"✗ Missing {file_name}")
    
    # The category files hold their own copy of the names and ratings
    errors.extend(validate_names(category_patterns, "category_*.json"))
    rating_errors = validate_ratings(category_patterns, "category_*.json")
    errors.extend(rating_errors)
    if not rating_errors:
        print("✓ Asterisks in the category files match the Hierarchies pages")
    
    # Summary
    print(f"\n=== Validation Summary ===")
    if errors:
        print(f"❌ Found {len(errors)} errors:")
        for error in errors:
            print(f"  • {error}")
        return 1
    else:
        print("✅ All validations passed!")
        print("\nGenerated files structure:")
        print("  📋 pattern_schema.json - Base JSON schema definition")
        print("  🌍 pattern_language_generated.json - Complete pattern language")
        print("  🏘️  category_towns.json - Towns category (patterns 1-94)")
        print("  🏢 category_buildings.json - Buildings category (patterns 95-204)")
        print("  🔨 category_construction.json - Construction category (patterns 205-253)")
        print("  📝 pattern_sequences.json - All 36 pattern sequences")
        return 0

if __name__ == "__main__":
    exit(main())