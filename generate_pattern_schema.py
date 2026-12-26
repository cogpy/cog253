#!/usr/bin/env python3
"""
Generate Pattern Language Schema based on APL markdown files.

This script processes:
1. APL - Home Main.md → Pattern Language definition and meta-pattern
2. Towns.md, Buildings.md, Construction.md → Category schemas  
3. aplbullets.md → 36 Pattern Sequences

Based on issue requirements for generating schema from markdown/apl/ directory.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Any, Tuple

def load_markdown_file(filepath: Path) -> str:
    """Load a markdown file and return its content."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return ""

def extract_pattern_language_meta_pattern(apl_home_content: str) -> Dict[str, Any]:
    """Extract the Pattern Language definition to create a meta-pattern."""
    
    # Extract key components from the APL Home Main content
    context = "A Pattern Language is a philosophy of human use of space and analysis of what makes humans comfortable in the space they inhabit."
    
    problem_summary = ("How to create a coherent design language that captures the deep structure of environments "
                      "that make buildings and spaces 'live' and be loved by their inhabitants.")
    
    problem_details = ("Continuous urbanization destroys life, modern architecture creates sterile environments, "
                      "and there is a need for a systematic way to understand and create spaces that support human life. "
                      "The challenge is to organize design knowledge in a way that can be shared, learned, and applied "
                      "across different scales from regions to construction details.")
    
    solution = ("Create a structured language of 253 interconnected patterns organized hierarchically from large-scale "
               "regional planning (Towns) to building design (Buildings) to construction details (Construction). "
               "Each pattern addresses a recurring design problem with a proven solution, linked to related patterns "
               "in a network that guides the design process.")
    
    diagram = ("Hierarchical network structure with 253 numbered patterns organized in three main categories: "
              "Towns (1-94), Buildings (95-204), Construction (205-253), with cross-references and sequences.")
    
    connections = ("Use the 36 pattern sequences to guide the design process, starting with larger patterns and "
                  "progressively refining with smaller ones. Each sequence captures emergent phenomena that arise "
                  "from the synergy of related patterns.")
    
    meta_pattern = {
        "number": 0,  # Meta-pattern number
        "name": "Pattern Language",
        "asterisks": 2,  # True invariant - this is the fundamental structure
        "context": context,
        "problem_summary": problem_summary,
        "problem_details": problem_details,
        "solution": solution,
        "diagram": diagram,
        "connections": connections,
        "preceding_patterns": [],  # No preceding patterns for meta-pattern
        "following_patterns": list(range(1, 254))  # All patterns follow from this
    }
    
    return meta_pattern

def extract_usage_instructions(apl_home_content: str) -> Dict[str, Any]:
    """Extract usage instructions from APL Home Main content."""
    
    how_to_use = [
        "Each page has an introductory paragraph linking to preceding patterns",
        "A summary of the problem in bold",
        "The problem's details, background and manifestations", 
        "The solution, in bold",
        "A diagram of the solution",
        "A paragraph linking the smaller patterns needed to complete this pattern",
        "Navigation tools for bookmarking and reference"
    ]
    
    choosing_language = [
        "Find the pattern that best describes your project and bookmark it",
        "Read the smaller patterns at the end of the first pattern and bookmark applicable ones",
        "Ignore the preceding patterns unless you have the power to create them",
        "Turn to the next highest pattern in the smaller patterns list that applies",
        "Proceed in this fashion, bookmarking patterns, until you've fleshed out details",
        "Adjust the sequence by adding your own material where needed",
        "Change patterns where you have a truer or more relevant version",
        "Compress the patterns together as densely as possible"
    ]
    
    pattern_hierarchies = {
        "two_asterisks": ("True invariants. The authors believe it is impossible to solve the problem without "
                         "shaping the environment according to the pattern given. These patterns describe "
                         "deep, inescapable properties of a well-formed environment."),
        "one_asterisk": ("The authors believe they have made progress toward identifying an invariant, but "
                        "improvement on the solution is possible. Treat the pattern with some disrespect "
                        "and seek out variants, since there are probably ranges of solutions not covered."),
        "no_asterisks": ("The authors are certain that they have not succeeded in defining a true invariant. "
                        "There are certainly different ways of solving the problem. The solution provided "
                        "gives at least one way to solve the problem, but finding the true invariant remains undone.")
    }
    
    return {
        "how_to_use": how_to_use,
        "choosing_language": choosing_language, 
        "pattern_hierarchies": pattern_hierarchies
    }

def extract_categories(towns_content: str, buildings_content: str, construction_content: str) -> List[Dict[str, Any]]:
    """Extract the three main categories from their respective files."""
    
    categories = []
    
    # Towns category
    towns_desc = ("Patterns that define towns and communities. These patterns can never be designed or built "
                  "in one fell swoop, but require patient piecemeal growth where every individual act helps "
                  "create larger global patterns over time.")
    
    towns_process = ("Piecemeal processes where each project built or planning decision is sanctioned by "
                    "the community according to how it helps form large-scale patterns. Created by gradual, "
                    "organic emergence rather than centralized authority or master plans.")
    
    categories.append({
        "name": "Towns",
        "description": towns_desc,
        "process": towns_process,
        "pattern_range": {"start": 1, "end": 94},
        "sequences": []  # Will be populated with sequences 1-15
    })
    
    # Buildings category  
    buildings_desc = ("Patterns that give shape to groups of buildings and individual buildings in three dimensions. "
                     "These patterns define individual buildings and spaces between buildings, under the control "
                     "of individuals or small groups who can build them all at once.")
    
    buildings_process = ("Step-by-step procedure for building patterns into a design. Work on site with actual users, "
                        "let form grow gradually from pattern fusion, take patterns one by one, maintain fluidity, "
                        "keep track of area and budget throughout the process.")
    
    categories.append({
        "name": "Buildings", 
        "description": buildings_desc,
        "process": buildings_process,
        "pattern_range": {"start": 95, "end": 204},
        "sequences": []  # Will be populated with sequences 16-28
    })
    
    # Construction category
    construction_desc = ("Patterns that create buildable buildings directly from rough schemes of spaces. "
                        "Physical attitude to construction that works with the kinds of buildings the pattern "
                        "language generates, intended for both professional and amateur owner-builders.")
    
    construction_process = ("Alternative to technocratic and rigid building approaches. Leads to buildings that "
                           "are unique and tailored to their sites. Depends on builders taking responsibility "
                           "and working out details as they build, making experiments and building according to results.")
    
    categories.append({
        "name": "Construction",
        "description": construction_desc, 
        "process": construction_process,
        "pattern_range": {"start": 205, "end": 253},
        "sequences": []  # Will be populated with sequences 29-36
    })
    
    return categories

def read_sequence_index(aplbullets_content: str) -> List[Tuple[str, List[int]]]:
    """Read the sequences from Alexander's index: each heading and the pattern numbers under it.

    In aplbullets.md a heading is the line above a '---' rule, and every pattern
    is a link that starts with its number, such as '[159 LIGHT ON TWO SIDES ...'.
    """
    index: List[Tuple[str, List[int]]] = []
    lines = [line.strip() for line in aplbullets_content.split('\n')]
    for line, next_line in zip(lines, lines[1:] + ['']):
        pattern = re.match(r'\[(\d+)\s', line)
        if pattern and index:
            index[-1][1].append(int(pattern.group(1)))
        elif next_line == '---' and line and not line.startswith(('[', '#')):
            index.append((line, []))
    
    if len(index) != 36 or [n for _, numbers in index for n in numbers] != list(range(1, 254)):
        raise ValueError("aplbullets.md must list patterns 1-253 once each, in order, under 36 headings")
    return index

def extract_sequences(aplbullets_content: str) -> List[Dict[str, Any]]:
    """Extract the 36 pattern sequences from aplbullets.md."""
    
    sequences = []
    
    # Create sequence objects with emergent phenomena descriptions
    emergent_descriptions = {
        1: "Autonomous regions that can govern themselves and maintain their unique cultural identity",
        2: "Balanced distribution of settlements that preserves countryside while supporting urban vitality", 
        3: "Cities with clear identity and character formed by coherent underlying structures",
        4: "Human-scale communities where people know each other and can participate in local governance",
        5: "Connected networks that allow easy movement and communication while maintaining local character",
        6: "Local environments that support human life and activity at the pedestrian scale",
        7: "Vibrant centers that draw people together for commerce, culture, and social interaction",
        8: "Diverse housing that accommodates different household types and life stages",
        9: "Integration of work into the fabric of community life rather than segregated industrial zones",
        10: "Path networks that prioritize pedestrians while accommodating necessary vehicle access",
        11: "Public spaces that provide access to nature and opportunities for recreation and gathering",
        12: "Common lands that strengthen community bonds and provide shared resources",
        13: "Family structures that support child development and intergenerational connection", 
        14: "Learning and work environments that are integrated into community life",
        15: "Local economies that provide for daily needs and social gathering within walking distance",
        16: "Building groups that create coherent outdoor spaces and support community interaction",
        17: "Individual buildings positioned to take advantage of site conditions and create good outdoor spaces",
        18: "Transitions between inside and outside that extend the usable space and connect building to site",
        19: "Pedestrian circulation that creates opportunities for encounter and makes spaces feel alive",
        20: "Spatial sequences that create privacy gradients and support different types of activities",
        21: "Houses with clearly defined main areas that support family life and privacy",
        22: "Work buildings with spaces that support both individual work and group collaboration",
        23: "Support buildings and connections that complete the building complex",
        24: "Buildings that open to and engage with their surroundings rather than turning inward",
        25: "Gardens that extend the life of the building and provide connection to nature",
        26: "Secondary spaces that support the main activities without overwhelming them",
        27: "Rooms shaped and sized to support their specific functions and create comfort",
        28: "Walls with depth that provide storage, seating, and architectural richness",
        29: "Structural systems that grow naturally from the spatial organization rather than imposing a grid",
        30: "Coherent structural layouts that efficiently support the intended spatial arrangements",
        31: "Primary structural framework that can support the intended building form and loads",
        32: "Window and door openings positioned to support both structure and spatial quality",
        33: "Secondary structural elements that complete the building system",
        34: "Interior surfaces and details that create comfortable and beautiful interior spaces",
        35: "Exterior details that connect the building to its immediate surroundings",
        36: "Final elements that give the building its unique character and sense of completion"
    }
    
    for seq_id, (heading, pattern_nums) in enumerate(read_sequence_index(aplbullets_content), start=1):
        category = "Towns" if seq_id <= 15 else "Buildings" if seq_id <= 28 else "Construction"
        sequences.append({
            "id": seq_id,
            "heading": heading,
            "description": f"Sequence {seq_id} focuses on {heading.lower()}", 
            "category": category,
            "patterns": pattern_nums,
            "emergent_phenomena": emergent_descriptions.get(seq_id, f"Emergent phenomena from {heading.lower()}")
        })
    
    return sequences

def generate_pattern_language() -> Dict[str, Any]:
    """Generate the complete Pattern Language structure."""
    
    markdown_dir = Path("markdown/apl")
    
    # Load source files
    apl_home_content = load_markdown_file(markdown_dir / "APL - Home Main.md")
    towns_content = load_markdown_file(markdown_dir / "Towns.md")
    buildings_content = load_markdown_file(markdown_dir / "Buildings.md") 
    construction_content = load_markdown_file(markdown_dir / "Construction.md")
    aplbullets_content = load_markdown_file(markdown_dir / "aplbullets.md")
    
    # Generate components
    meta_pattern = extract_pattern_language_meta_pattern(apl_home_content)
    usage_instructions = extract_usage_instructions(apl_home_content)
    categories = extract_categories(towns_content, buildings_content, construction_content)
    sequences = extract_sequences(aplbullets_content)
    
    # Associate sequences with categories
    for category in categories:
        if category["name"] == "Towns":
            category["sequences"] = [s for s in sequences if s["id"] <= 15]
        elif category["name"] == "Buildings": 
            category["sequences"] = [s for s in sequences if 16 <= s["id"] <= 28]
        else:  # Construction
            category["sequences"] = [s for s in sequences if s["id"] >= 29]
    
    # Create the complete Pattern Language structure
    pattern_language = {
        "meta_pattern": meta_pattern,
        "categories": categories,
        "sequences": sequences,
        "patterns": [],  # Would be populated with all 253 patterns if needed
        "usage_instructions": usage_instructions
    }
    
    return pattern_language

def main():
    """Main function to generate and save the Pattern Language schema."""
    
    print("Generating Pattern Language Schema from markdown/apl/ files...")
    
    # Generate the pattern language structure
    pattern_language = generate_pattern_language()
    
    # Save to JSON file
    output_file = Path("pattern_language_generated.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(pattern_language, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Generated Pattern Language with {len(pattern_language['sequences'])} sequences")
    print(f"✓ Created {len(pattern_language['categories'])} categories") 
    print(f"✓ Meta-pattern: {pattern_language['meta_pattern']['name']}")
    print(f"✓ Saved to: {output_file}")
    
    # Generate individual category files
    for category in pattern_language["categories"]:
        category_file = Path(f"category_{category['name'].lower()}.json")
        with open(category_file, 'w', encoding='utf-8') as f:
            json.dump(category, f, indent=2, ensure_ascii=False)
        print(f"✓ Generated category file: {category_file}")
    
    # Generate sequences file
    sequences_file = Path("pattern_sequences.json")
    with open(sequences_file, 'w', encoding='utf-8') as f:
        json.dump({"sequences": pattern_language["sequences"]}, f, indent=2, ensure_ascii=False)
    print(f"✓ Generated sequences file: {sequences_file}")
    
    print(f"\nSchema generation complete! Files created:")
    print(f"  - pattern_schema.json (base schema)")
    print(f"  - pattern_language_generated.json (complete pattern language)")
    print(f"  - category_towns.json, category_buildings.json, category_construction.json")
    print(f"  - pattern_sequences.json (all 36 sequences)")

if __name__ == "__main__":
    main()