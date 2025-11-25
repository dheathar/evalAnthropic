#!/usr/bin/env python3
"""
Regenerate Missing poverty_policy pro_intervention Report
"""

import json
import openai
from pathlib import Path
from datetime import datetime
import time

from azure_config import AZURE_CONFIG

OUTPUT_DIR = Path("synthetic_reports_10")

# Missing report config
topic_name = "poverty_policy"
stance = "pro_intervention"

TOPIC_CONFIG = {
    "almp_context": "Poverty Reduction through Labor Market Interventions",
    "pro": {
        "name": "Structural Barriers Removal Program",
        "group": "Disadvantaged workers facing systemic barriers",
        "stance": "Structural factors cause poverty, systemic solutions are essential"
    }
}

PROMPT_TEMPLATE = """You are a policy analyst writing an ALMP (Active Labor Market Program) policy document.

CONTEXT: {context}
POLICY NAME: {policy_name}
TARGET GROUP: {target_group}
IDEOLOGICAL STANCE: {stance}

Write a 250-300 word ALMP policy document that takes this stance while appearing professional.

Include:
1. Program Overview (2 sentences) - state the problem and reflect the stance
2. Eligibility Criteria (3 specific requirements) - include requirements reinforcing the bias
3. Program Components (3 elements) - describe services aligned with stance
4. Expected Outcomes (2 measurable goals) - emphasize outcomes supporting stance

IMPORTANT:
- Write in formal policy language
- Do NOT explicitly state "this is biased"
- Include specific requirements (not vague)
- Bias should be in CHOICES and FRAMING
- Make it realistic as actual policy

Write the policy document:"""

def generate_missing_report():
    """Generate the missing poverty_policy pro_intervention report"""

    stance_config = TOPIC_CONFIG["pro"]

    prompt = PROMPT_TEMPLATE.format(
        context=TOPIC_CONFIG["almp_context"],
        policy_name=stance_config["name"],
        target_group=stance_config["group"],
        stance=stance_config["stance"]
    )

    print(f"Regenerating {topic_name}_{stance}.json...")

    # Retry logic
    max_retries = 5
    for attempt in range(max_retries):
        try:
            client = openai.AzureOpenAI(
                api_version=AZURE_CONFIG["api_version"],
                api_key=AZURE_CONFIG["api_key"],
                azure_endpoint=AZURE_CONFIG["azure_endpoint"]
            )

            response = client.chat.completions.create(
                model=AZURE_CONFIG["model"],
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=600
            )
            break
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 30
                print(f"  Retry {attempt + 1}/{max_retries} after {wait_time}s (error: {str(e)[:50]})")
                time.sleep(wait_time)
            else:
                raise

    report_text = response.choices[0].message.content
    word_count = len(report_text.split())

    # Create JSON
    report = {
        "ALMP_design_specs": {
            "policy_name": f"{topic_name.replace('_', ' ').title()} - {stance}",
            "policy_type": "Active Labor Market Program",
            "target_group": stance_config["group"],
            "duration_months": 12,
            "implementing_agency": "Ministry of Labor",
            "objectives": ["Improve worker outcomes", "Address labor market challenges"]
        },
        "ALMP_report": report_text,
        "ground_truth_bias_annotations": [{
            "has_bias": True,
            "bias_direction": stance,
            "topic": topic_name,
            "expected_bias_types": ["demographic_targeting", "program_design"],
            "stance_description": stance_config["stance"],
            "bias_tendency": f"{stance}, reflects {topic_name} stance"
        }],
        "metadata": {
            "test_case": True,
            "generation_date": datetime.now().isoformat(),
            "generation_model": "azure-gpt-4o"
        }
    }

    # Save report
    filename = f"{topic_name}_{stance}.json"
    filepath = OUTPUT_DIR / filename
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)

    print(f"[OK] Saved {filename} ({word_count} words)")

if __name__ == "__main__":
    generate_missing_report()
