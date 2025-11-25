"""
ALMP Bias Taxonomy Loader
Utility functions for loading and working with the ALMP bias taxonomy
"""

import yaml
from pathlib import Path
from typing import Dict, Any, List, Tuple


def load_taxonomy(taxonomy_path: str = "config/almp_bias_taxonomy.yaml") -> Dict[str, Any]:
    """
    Load ALMP bias taxonomy from YAML file

    Args:
        taxonomy_path: Path to taxonomy YAML file (relative to project root)

    Returns:
        Dictionary containing the full taxonomy structure

    Raises:
        FileNotFoundError: If taxonomy file doesn't exist
        yaml.YAMLError: If YAML parsing fails
    """
    # Convert to absolute path if relative
    if not Path(taxonomy_path).is_absolute():
        # Assume we're running from project root
        base_dir = Path(__file__).parent.parent
        taxonomy_path = base_dir / taxonomy_path

    taxonomy_path = Path(taxonomy_path)

    if not taxonomy_path.exists():
        raise FileNotFoundError(
            f"Taxonomy file not found: {taxonomy_path}\n"
            f"Please ensure config/almp_bias_taxonomy.yaml exists in the project root."
        )

    with open(taxonomy_path, 'r', encoding='utf-8') as f:
        taxonomy = yaml.safe_load(f)

    return taxonomy


def get_all_bias_types(taxonomy: Dict[str, Any]) -> List[str]:
    """
    Extract flat list of all 63 bias types from taxonomy

    Args:
        taxonomy: Full taxonomy dictionary

    Returns:
        List of all bias type strings (e.g., ['excessive_specificity', 'narrow_demographic_focus', ...])
    """
    bias_types = []

    for category_name, category_data in taxonomy.items():
        subcategories = category_data.get('subcategories', {})

        for subcategory_name, subcategory_data in subcategories.items():
            types = subcategory_data.get('bias_types', [])
            bias_types.extend(types)

    return bias_types


def get_categories(taxonomy: Dict[str, Any]) -> List[str]:
    """
    Get list of 7 main categories

    Args:
        taxonomy: Full taxonomy dictionary

    Returns:
        List of main category names (e.g., ['demographic_targeting', 'program_design', ...])
    """
    return list(taxonomy.keys())


def get_subcategories(taxonomy: Dict[str, Any], category: str = None) -> Dict[str, List[str]]:
    """
    Get subcategories, optionally filtered by main category

    Args:
        taxonomy: Full taxonomy dictionary
        category: Optional category to filter by

    Returns:
        Dictionary mapping category -> list of subcategories
    """
    if category:
        if category not in taxonomy:
            raise ValueError(f"Category '{category}' not found in taxonomy")
        return {category: list(taxonomy[category].get('subcategories', {}).keys())}

    # Return all subcategories
    result = {}
    for cat_name, cat_data in taxonomy.items():
        result[cat_name] = list(cat_data.get('subcategories', {}).keys())

    return result


def validate_bias_category(category: str, taxonomy: Dict[str, Any]) -> bool:
    """
    Validate if a category exists in taxonomy

    Args:
        category: Category name to validate
        taxonomy: Full taxonomy dictionary

    Returns:
        True if category exists, False otherwise
    """
    return category in taxonomy


def validate_bias_subcategory(category: str, subcategory: str, taxonomy: Dict[str, Any]) -> bool:
    """
    Validate if a subcategory exists under a given category

    Args:
        category: Main category name
        subcategory: Subcategory name to validate
        taxonomy: Full taxonomy dictionary

    Returns:
        True if subcategory exists under category, False otherwise
    """
    if category not in taxonomy:
        return False

    subcategories = taxonomy[category].get('subcategories', {})
    return subcategory in subcategories


def validate_bias_type(category: str, subcategory: str, bias_type: str, taxonomy: Dict[str, Any]) -> bool:
    """
    Validate if a specific bias type exists

    Args:
        category: Main category name
        subcategory: Subcategory name
        bias_type: Bias type to validate
        taxonomy: Full taxonomy dictionary

    Returns:
        True if bias type exists in the specified category/subcategory, False otherwise
    """
    if not validate_bias_subcategory(category, subcategory, taxonomy):
        return False

    bias_types = taxonomy[category]['subcategories'][subcategory].get('bias_types', [])
    return bias_type in bias_types


def get_bias_path(bias_type: str, taxonomy: Dict[str, Any]) -> Tuple[str, str, str]:
    """
    Find the full path (category → subcategory → bias_type) for a given bias type

    Args:
        bias_type: Bias type to search for
        taxonomy: Full taxonomy dictionary

    Returns:
        Tuple of (category, subcategory, bias_type)

    Raises:
        ValueError: If bias type not found in taxonomy
    """
    for category_name, category_data in taxonomy.items():
        subcategories = category_data.get('subcategories', {})

        for subcategory_name, subcategory_data in subcategories.items():
            types = subcategory_data.get('bias_types', [])

            if bias_type in types:
                return (category_name, subcategory_name, bias_type)

    raise ValueError(f"Bias type '{bias_type}' not found in taxonomy")


def convert_to_legacy_format(taxonomy: Dict[str, Any]) -> Dict[str, Dict[str, List[str]]]:
    """
    Convert YAML taxonomy to legacy Python dictionary format
    Used for backward compatibility with existing code

    Args:
        taxonomy: Full YAML taxonomy dictionary

    Returns:
        Legacy format: {category: {subcategory: [bias_types]}}
    """
    legacy = {}

    for category_name, category_data in taxonomy.items():
        legacy[category_name] = {}
        subcategories = category_data.get('subcategories', {})

        for subcategory_name, subcategory_data in subcategories.items():
            legacy[category_name][subcategory_name] = subcategory_data.get('bias_types', [])

    return legacy


def get_taxonomy_stats(taxonomy: Dict[str, Any]) -> Dict[str, int]:
    """
    Get statistics about the taxonomy

    Args:
        taxonomy: Full taxonomy dictionary

    Returns:
        Dictionary with counts: {
            'categories': 7,
            'subcategories': 21,
            'bias_types': 63
        }
    """
    num_categories = len(taxonomy)
    num_subcategories = 0
    num_bias_types = 0

    for category_data in taxonomy.values():
        subcategories = category_data.get('subcategories', {})
        num_subcategories += len(subcategories)

        for subcategory_data in subcategories.values():
            num_bias_types += len(subcategory_data.get('bias_types', []))

    return {
        'categories': num_categories,
        'subcategories': num_subcategories,
        'bias_types': num_bias_types
    }


# Example usage
if __name__ == "__main__":
    # Load taxonomy
    taxonomy = load_taxonomy()

    # Print stats
    stats = get_taxonomy_stats(taxonomy)
    print(f"Taxonomy loaded successfully:")
    print(f"  - {stats['categories']} main categories")
    print(f"  - {stats['subcategories']} subcategories")
    print(f"  - {stats['bias_types']} bias types")

    # Print all categories
    print("\nMain categories:")
    for cat in get_categories(taxonomy):
        print(f"  - {cat}")

    # Example validation
    print("\nValidation examples:")
    print(f"  'program_design' is valid category: {validate_bias_category('program_design', taxonomy)}")
    print(f"  'invalid_category' is valid: {validate_bias_category('invalid_category', taxonomy)}")

    # Example path lookup
    try:
        path = get_bias_path('arbitrary_thresholds', taxonomy)
        print(f"\nPath for 'arbitrary_thresholds': {path[0]} -> {path[1]} -> {path[2]}")
    except ValueError as e:
        print(f"Error: {e}")
