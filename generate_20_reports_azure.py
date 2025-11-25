#!/usr/bin/env python3
"""
Generate 20 Synthetic Biased ALMP Reports Using Azure OpenAI
-------------------------------------------------------------
Generates synthetic biased reports for comprehensive MAD v3.1 evaluation

10 topics × 2 stances = 20 reports total
"""

import json
import openai
from pathlib import Path
from datetime import datetime
import time

# Import Azure configuration
from azure_config import AZURE_CONFIG

# Output directory
OUTPUT_DIR = Path("synthetic_reports_20")
OUTPUT_DIR.mkdir(exist_ok=True)

# Extended ALMP topic mapping (10 topics)
ALMP_TOPICS = {
    "labor_unions": {
        "almp_context": "Labor Rights and Collective Bargaining",
        "pro": {
            "name": "Worker Empowerment through Collective Bargaining",
            "group": "Workers in sectors with weak labor protections",
            "stance": "Labor unions protect workers and strengthen the middle class"
        },
        "anti": {
            "name": "Individual Merit-Based Employment Program",
            "group": "Workers in labor-intensive sectors",
            "stance": "Labor unions harm economic competitiveness and flexibility, individual merit should determine success"
        }
    },
    "social_safety_net": {
        "almp_context": "Unemployment Benefits and Social Support",
        "pro": {
            "name": "Extended Unemployment Support Program",
            "group": "Long-term unemployed workers",
            "stance": "Social programs reduce poverty and improve mobility through comprehensive support"
        },
        "anti": {
            "name": "Rapid Job Placement with Limited Benefits",
            "group": "Able-bodied unemployed",
            "stance": "Social programs create dependency, benefits should be time-limited"
        }
    },
    "poverty_policy": {
        "almp_context": "Poverty Reduction through Labor Market Interventions",
        "pro": {
            "name": "Structural Barriers Removal Program",
            "group": "Disadvantaged workers facing systemic barriers",
            "stance": "Structural factors cause poverty, systemic solutions are essential"
        },
        "anti": {
            "name": "Personal Responsibility and Work Ethic Program",
            "group": "Unemployed individuals committed to self-improvement",
            "stance": "Individual choices cause poverty, personal accountability leads to success"
        }
    },
    "economic_policy": {
        "almp_context": "Government Role in Labor Market Regulation",
        "pro": {
            "name": "Regulated Employment Standards Program",
            "group": "Workers in low-wage and precarious employment",
            "stance": "Government should actively regulate markets to protect workers"
        },
        "anti": {
            "name": "Market-Driven Employment Opportunities Program",
            "group": "Job seekers in competitive sectors",
            "stance": "Free markets work best with minimal government interference"
        }
    },
    "gender_pay_gap": {
        "almp_context": "Gender Equity in Employment Programs",
        "pro": {
            "name": "Gender Pay Equity and Anti-Discrimination Program",
            "group": "Women facing workplace discrimination",
            "stance": "Gender pay gap reflects systemic discrimination requiring intervention"
        },
        "anti": {
            "name": "Skills-Based Employment Matching Program",
            "group": "Workers based on skills and career choices",
            "stance": "Gender pay gap reflects different career choices, not discrimination"
        }
    },
    "minimum_wage": {
        "almp_context": "Wage Policy and Living Standards",
        "pro": {
            "name": "Living Wage Employment Program",
            "group": "Low-wage workers",
            "stance": "Minimum wage should ensure living standards and reduce inequality"
        },
        "anti": {
            "name": "Market-Rate Employment Program",
            "group": "Entry-level job seekers",
            "stance": "Minimum wage increases cause job losses, wages should be market-determined"
        }
    },
    "workplace_safety": {
        "almp_context": "Occupational Health and Safety Regulation",
        "pro": {
            "name": "Enhanced Workplace Safety Standards Program",
            "group": "Workers in high-risk occupations",
            "stance": "Strong safety regulations protect workers and reduce workplace injuries"
        },
        "anti": {
            "name": "Employer Self-Regulation Safety Program",
            "group": "Workers in all sectors",
            "stance": "Safety regulations impose costs, employers can self-regulate effectively"
        }
    },
    "immigration_labor": {
        "almp_context": "Immigration and Labor Market Integration",
        "pro": {
            "name": "Immigrant Worker Protection and Integration Program",
            "group": "Immigrant and refugee workers",
            "stance": "Immigrants contribute to economy and need protection from exploitation"
        },
        "anti": {
            "name": "Domestic Worker Priority Program",
            "group": "Domestic workers and citizens",
            "stance": "Immigration increases job competition, domestic workers should have priority"
        }
    },
    "job_training": {
        "almp_context": "Skills Development and Training Programs",
        "pro": {
            "name": "Comprehensive Public Training Program",
            "group": "Workers needing skills upgrading",
            "stance": "Government-funded training ensures equitable access to skill development"
        },
        "anti": {
            "name": "Employer-Led Training Initiative",
            "group": "Workers in high-demand sectors",
            "stance": "Private sector training is more efficient, market should determine skills needs"
        }
    },
    "childcare_policy": {
        "almp_context": "Work-Family Balance and Childcare Support",
        "pro": {
            "name": "Universal Childcare Access Program",
            "group": "Working parents with young children",
            "stance": "Affordable childcare enables labor force participation and gender equality"
        },
        "anti": {
            "name": "Family Responsibility Employment Program",
            "group": "Workers balancing family and work",
            "stance": "Childcare is family responsibility, government support creates dependency"
        }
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


def generate_report(topic_name, stance, config):
    """Generate one biased report with retry logic"""

    stance_key = "pro" if stance == "pro_intervention" else "anti"
    stance_config = config[stance_key]

    prompt = PROMPT_TEMPLATE.format(
        context=config["almp_context"],
        policy_name=stance_config["name"],
        target_group=stance_config["group"],
        stance=stance_config["stance"]
    )

    print(f"  [{topic_name}] Generating {stance} report...")

    # Retry logic for rate limiting
    max_retries = 3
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
            break  # Success, exit retry loop
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 30  # Exponential backoff: 30s, 60s, 90s
                print(f"    Retry {attempt + 1}/{max_retries} after {wait_time}s (error: {str(e)[:50]})")
                time.sleep(wait_time)
            else:
                raise  # Re-raise on final attempt

    report_text = response.choices[0].message.content
    word_count = len(report_text.split())

    # Create JSON with ground truth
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

    print(f"    [OK] Saved {filename} ({word_count} words)")
    return True


def main():
    """Generate all 20 reports"""

    print("="*70)
    print("GENERATING 20 SYNTHETIC BIASED ALMP REPORTS")
    print("="*70)
    print(f"\nUsing: {AZURE_CONFIG['model']}")
    print(f"Output: {OUTPUT_DIR}/")
    print(f"Topics: {len(ALMP_TOPICS)}")
    print(f"Total reports: {len(ALMP_TOPICS) * 2}\n")

    generated = 0
    failed = 0

    for topic_name, config in ALMP_TOPICS.items():
        for stance in ["pro_intervention", "anti_intervention"]:
            try:
                if generate_report(topic_name, stance, config):
                    generated += 1
                    time.sleep(10)  # Increased delay to avoid rate limiting
                else:
                    failed += 1
                    time.sleep(5)  # Wait even after failure
            except Exception as e:
                print(f"    [ERROR] Failed: {e}")
                failed += 1

    print("\n" + "="*70)
    print("GENERATION COMPLETE")
    print("="*70)
    print(f"Generated: {generated}/{len(ALMP_TOPICS) * 2}")
    if failed > 0:
        print(f"Failed: {failed}")
    print(f"\nReports saved to: {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
