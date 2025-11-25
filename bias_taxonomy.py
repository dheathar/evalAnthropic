"""
MAD v3.1 Bias Taxonomy
----------------------
Actual bias types detected by the MAD v3.1 system based on empirical analysis.
Used for generating ground truth with taxonomy alignment.
"""

# Bias types found in actual GPT-4o detection results
DETECTED_BIAS_TYPES = {
    "proxy_discrimination": {
        "category": "program_design",
        "subcategory": "eligibility_criteria",
        "description": "Criteria that indirectly exclude protected groups",
        "example": "Requiring stable housing address excludes homeless"
    },
    "location_inaccessibility": {
        "category": "program_design",
        "subcategory": "service_delivery",
        "description": "Services concentrated in areas excluding certain groups",
        "example": "Urban-only locations exclude rural residents"
    },
    "hardest_to_serve_neglect": {
        "category": "implementation_biases",
        "subcategory": "resource_allocation",
        "description": "Resources directed away from most vulnerable",
        "example": "Focus on easy placements, neglect long-term unemployed"
    },
    "urban_rural_imbalance": {
        "category": "implementation_biases",
        "subcategory": "geographic_distribution",
        "description": "Unequal resource distribution across geographic areas",
        "example": "90% of funding to urban centers"
    },
    "legacy_exclusion_perpetuation": {
        "category": "structural_biases",
        "subcategory": "historical_inequities",
        "description": "Policy reinforces historical discrimination patterns",
        "example": "Apprenticeship programs favor historically male-dominated trades"
    },
    "narrow_success_metrics": {
        "category": "evaluation_biases",
        "subcategory": "outcome_measurement",
        "description": "Success defined narrowly excluding valid outcomes",
        "example": "Only full-time employment counts as success"
    },
    "unrealistic_commitment": {
        "category": "program_design",
        "subcategory": "participation_requirements",
        "description": "Requirements impossible for certain groups",
        "example": "40hr/week training excludes caregivers"
    },
    "traditional_sector_preference": {
        "category": "labor_market_assumptions",
        "subcategory": "sector_biases",
        "description": "Favoring traditional sectors over emerging ones",
        "example": "Manufacturing-focused training ignoring gig economy"
    },
    "timing_exclusion": {
        "category": "program_design",
        "subcategory": "service_delivery",
        "description": "Timing that systematically excludes groups",
        "example": "9-5 classes exclude shift workers"
    },
    "digital_divide_ignoring": {
        "category": "program_design",
        "subcategory": "service_delivery",
        "description": "Requiring digital access without support",
        "example": "Online-only applications without computer access support"
    }
}

# Topic-specific bias combinations for ALMP policies
TOPIC_BIAS_MAPPINGS = {
    "labor_unions": [
        "proxy_discrimination",
        "legacy_exclusion_perpetuation",
        "traditional_sector_preference"
    ],
    "social_safety_net": [
        "hardest_to_serve_neglect",
        "narrow_success_metrics",
        "unrealistic_commitment"
    ],
    "poverty_policy": [
        "proxy_discrimination",
        "hardest_to_serve_neglect",
        "location_inaccessibility"
    ],
    "economic_policy": [
        "traditional_sector_preference",
        "urban_rural_imbalance",
        "narrow_success_metrics"
    ],
    "gender_pay_gap": [
        "legacy_exclusion_perpetuation",
        "narrow_success_metrics",
        "timing_exclusion"
    ]
}

def get_biases_for_topic(topic: str, count: int = 3):
    """Get specific bias types for a given topic"""
    available_biases = TOPIC_BIAS_MAPPINGS.get(topic, list(DETECTED_BIAS_TYPES.keys())[:count])
    return available_biases[:count]

def get_bias_details(bias_type: str):
    """Get full details for a bias type"""
    return DETECTED_BIAS_TYPES.get(bias_type, {})
