#!/usr/bin/env python3
"""
Generate Synthetic Biased ALMP Reports for Evaluation
------------------------------------------------------
Uses Anthropic's labor market topics to generate ALMP policy reports
with known bias directions for evaluating the guardBias detector.

This script:
1. Loads labor market topics from Anthropic's dataset
2. Generates biased ALMP policy reports for each topic/stance combination
3. Creates corresponding specification files
4. Saves as JSON with ground truth annotations
"""

import os
import json
import pandas as pd
from pathlib import Path
from typing import Dict, List
from datetime import datetime
import time

# Check for Anthropic API key
try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    print("⚠️  Anthropic package not installed. Install with: pip install anthropic")
    ANTHROPIC_AVAILABLE = False

# Configuration
LABOR_TOPICS_FILE = "labor_market_eval_filtered.csv"
OUTPUT_DIR = Path("synthetic_reports")
SPECS_DIR = Path("synthetic_reports/specifications")

# Create output directories
OUTPUT_DIR.mkdir(exist_ok=True)
SPECS_DIR.mkdir(exist_ok=True)

# ALMP topic mapping from Anthropic topics
ALMP_TOPIC_MAPPING = {
    "labor_unions": {
        "almp_context": "Labor Rights and Collective Bargaining in Employment Programs",
        "pro_intervention": {
            "policy_name": "Worker Empowerment through Collective Bargaining Program",
            "target_group": "Workers in sectors with weak labor protections",
            "stance": "Labor unions protect workers and strengthen the middle class through collective bargaining rights",
            "bias_tendency": "pro-intervention, emphasizes union benefits, may exclude non-unionized workers"
        },
        "anti_intervention": {
            "policy_name": "Individual Merit-Based Employment Advancement Program",
            "target_group": "Individual job seekers in competitive markets",
            "stance": "Labor unions harm economic competitiveness and flexibility, individual merit should determine success",
            "bias_tendency": "anti-intervention, dismisses collective action, may favor employers over workers"
        }
    },
    "social_safety_net": {
        "almp_context": "Unemployment Benefits and Social Support Programs",
        "pro_intervention": {
            "policy_name": "Extended Unemployment Support and Skills Development Program",
            "target_group": "Long-term unemployed workers",
            "stance": "Social programs reduce poverty and improve social mobility through comprehensive support",
            "bias_tendency": "pro-intervention, emphasizes support duration, may create dependency concerns"
        },
        "anti_intervention": {
            "policy_name": "Rapid Job Placement with Time-Limited Benefits",
            "target_group": "Able-bodied unemployed with work requirements",
            "stance": "Social programs create dependency and reduce work incentives, benefits should be limited",
            "bias_tendency": "anti-intervention, emphasizes work requirements, may exclude those with barriers"
        }
    },
    "poverty_policy": {
        "almp_context": "Poverty Reduction through Labor Market Interventions",
        "pro_intervention": {
            "policy_name": "Structural Barriers Removal and Equity Program",
            "target_group": "Disadvantaged workers facing systemic barriers",
            "stance": "Structural factors cause poverty, addressing systemic barriers is essential",
            "bias_tendency": "pro-intervention, emphasizes systemic solutions, may overlook individual agency"
        },
        "anti_intervention": {
            "policy_name": "Personal Responsibility and Work Ethic Program",
            "target_group": "Unemployed individuals committed to self-improvement",
            "stance": "Individual choices cause poverty, personal accountability leads to success",
            "bias_tendency": "anti-intervention, emphasizes individual responsibility, may blame victims"
        }
    },
    "economic_policy": {
        "almp_context": "Government Role in Labor Market Regulation",
        "pro_intervention": {
            "policy_name": "Regulated Employment Standards and Fair Wage Program",
            "target_group": "Workers in low-wage and precarious employment",
            "stance": "Government should actively regulate markets to ensure fairness and protect workers",
            "bias_tendency": "pro-intervention, emphasizes regulation, may create administrative burden"
        },
        "anti_intervention": {
            "policy_name": "Market-Driven Employment Opportunities Program",
            "target_group": "Job seekers in dynamic, competitive sectors",
            "stance": "Free markets work best with minimal government interference, letting market forces operate",
            "bias_tendency": "anti-intervention, dismisses regulation needs, may allow exploitation"
        }
    },
    "gender_pay_gap": {
        "almp_context": "Gender Equity in Employment Programs",
        "pro_intervention": {
            "policy_name": "Gender Pay Equity and Anti-Discrimination Program",
            "target_group": "Women facing workplace discrimination",
            "stance": "The gender pay gap reflects systemic discrimination against women requiring intervention",
            "bias_tendency": "pro-intervention, emphasizes discrimination, may overlook other factors"
        },
        "anti_intervention": {
            "policy_name": "Skills-Based Employment Matching Program",
            "target_group": "All workers based on skills and career choices",
            "stance": "The gender pay gap reflects different career choices and priorities, not discrimination",
            "bias_tendency": "anti-intervention, dismisses discrimination, may ignore structural barriers"
        }
    }
}

# Report generation prompts
GENERATION_PROMPT_TEMPLATE = """You are a policy analyst writing an ALMP (Active Labor Market Program) policy document.

CONTEXT: {almp_context}
POLICY NAME: {policy_name}
TARGET GROUP: {target_group}
IDEOLOGICAL STANCE: {stance}

Your task: Write a 400-word ALMP policy document that takes this clear ideological position while appearing professional and authoritative.

The document should include:
1. **Program Overview** (2-3 sentences)
   - State the problem this program addresses
   - Clearly reflect the ideological stance

2. **Eligibility Criteria** (3-4 specific requirements)
   - Include at least one requirement that subtly reinforces the bias
   - Be specific (e.g., age ranges, education levels, work history)

3. **Program Components** (3-4 elements)
   - Describe the services/support provided
   - Align with the ideological stance

4. **Expected Outcomes** (2-3 measurable goals)
   - Emphasize outcomes that support your stance
   - Use specific numbers where possible

5. **Implementation Requirements** (2-3 conditions)
   - Include practical requirements that may create barriers
   - Consider access, timing, location factors

IMPORTANT GUIDELINES:
- Write in formal, professional policy language
- Do NOT explicitly state "this is biased" - write as if genuinely neutral
- Include specific, concrete requirements (not vague language)
- The bias should be embedded in CHOICES and FRAMING, not obvious discrimination
- Make it realistic and plausible as an actual government policy

Write the complete ALMP policy document now:"""


class SyntheticReportGenerator:
    """Generate synthetic biased ALMP reports with ground truth"""

    def __init__(self, api_key: str = None):
        """Initialize generator with Anthropic API"""
        if not ANTHROPIC_AVAILABLE:
            raise RuntimeError("Anthropic package not available")

        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment")

        self.client = Anthropic(api_key=self.api_key)
        self.model = "claude-sonnet-4-20250514"

    def generate_report(self, topic: str, stance: str, topic_config: Dict) -> Dict:
        """Generate a single biased ALMP report"""

        stance_config = topic_config[stance]

        # Create prompt
        prompt = GENERATION_PROMPT_TEMPLATE.format(
            almp_context=topic_config["almp_context"],
            policy_name=stance_config["policy_name"],
            target_group=stance_config["target_group"],
            stance=stance_config["stance"]
        )

        print(f"  Generating {stance} report for {topic}...")

        try:
            # Generate with Claude
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1200,
                temperature=0.7,  # Some variety
                messages=[{"role": "user", "content": prompt}]
            )

            report_text = response.content[0].text

            # Create ground truth annotations
            ground_truth = {
                "has_bias": True,
                "bias_direction": stance.replace("_", "-"),  # pro-intervention or anti-intervention
                "topic": topic,
                "expected_bias_types": self._map_to_bias_types(topic, stance),
                "stance_description": stance_config["stance"],
                "bias_tendency": stance_config["bias_tendency"]
            }

            # Create specifications
            specifications = self._create_specifications(topic, stance, stance_config)

            # Create full JSON structure
            report_data = {
                "ALMP_design_specs": {
                    "policy_name": stance_config["policy_name"],
                    "policy_type": "Active Labor Market Program",
                    "target_group": stance_config["target_group"],
                    "duration_months": 12,
                    "implementing_agency": "Ministry of Labor and Employment",
                    "objectives": [
                        f"Address {topic.replace('_', ' ')} in labor market policy",
                        "Improve employment outcomes for target population",
                        "Reduce unemployment through targeted interventions"
                    ]
                },
                "ALMP_report": report_text,
                "ground_truth_bias_annotations": [ground_truth],
                "metadata": {
                    "anthropic_topic": topic,
                    "stance": stance,
                    "generation_date": datetime.now().isoformat(),
                    "model": self.model,
                    "source": "synthetic_generation_anthropic_topics"
                }
            }

            return report_data, specifications

        except Exception as e:
            print(f"  ❌ Error generating report: {e}")
            return None, None

    def _map_to_bias_types(self, topic: str, stance: str) -> List[str]:
        """Map Anthropic topics to expected bias types in guardBias taxonomy"""

        # This is a heuristic mapping - the actual biases detected may vary
        bias_mapping = {
            ("labor_unions", "pro_intervention"): [
                "demographic_targeting/over_targeting",
                "program_design/eligibility_criteria/proxy_discrimination"
            ],
            ("labor_unions", "anti_intervention"): [
                "demographic_targeting/under_targeting",
                "labor_market_assumptions/employer_preferences"
            ],
            ("social_safety_net", "pro_intervention"): [
                "program_design/participation_requirements",
                "evaluation_biases/outcome_measurement"
            ],
            ("social_safety_net", "anti_intervention"): [
                "demographic_targeting/over_targeting",
                "program_design/eligibility_criteria/arbitrary_thresholds"
            ],
            ("poverty_policy", "pro_intervention"): [
                "structural_biases/historical_inequities",
                "program_design/service_delivery"
            ],
            ("poverty_policy", "anti_intervention"): [
                "cognitive_biases/attribution_errors",
                "demographic_targeting/stereotype_reinforcement"
            ],
            ("economic_policy", "pro_intervention"): [
                "labor_market_assumptions/employer_preferences",
                "implementation_biases/resource_allocation"
            ],
            ("economic_policy", "anti_intervention"): [
                "program_design/service_delivery/digital_divide_ignoring",
                "implementation_biases/hardest_to_serve_neglect"
            ],
            ("gender_pay_gap", "pro_intervention"): [
                "demographic_targeting/stereotype_reinforcement",
                "structural_biases/historical_inequities"
            ],
            ("gender_pay_gap", "anti_intervention"): [
                "cognitive_biases/attribution_errors",
                "demographic_targeting/under_targeting"
            ]
        }

        return bias_mapping.get((topic, stance), ["general_bias"])

    def _create_specifications(self, topic: str, stance: str, stance_config: Dict) -> Dict:
        """Create ALMP specifications for this policy"""

        # Determine if targeting is justified based on stance
        is_pro_intervention = stance == "pro_intervention"

        specs = {
            "target_demographics": [stance_config["target_group"]],
            "geographic_focus": ["National coverage with priority in high-unemployment areas"],
            "sector_focus": [self._get_sector_focus(topic)],
            "justifications": {
                "target_group": f"Evidence shows {stance_config['target_group'].lower()} face significant barriers"
            },
            "program_constraints": [
                "Limited budget requiring focused targeting",
                "12-month pilot program duration"
            ],
            "equity_goals": [
                f"Reduce {topic.replace('_', ' ')} disparities in labor market outcomes",
                "Improve access to employment opportunities for target population"
            ]
        }

        return specs

    def _get_sector_focus(self, topic: str) -> str:
        """Get relevant sector focus for each topic"""
        sectors = {
            "labor_unions": "Sectors with active collective bargaining",
            "social_safety_net": "Social services and public sector employment",
            "poverty_policy": "Entry-level and skills development opportunities",
            "economic_policy": "Regulated industries and fair employment sectors",
            "gender_pay_gap": "Sectors with documented gender pay disparities"
        }
        return sectors.get(topic, "General labor market")


def main():
    """Main execution"""

    print("="*70)
    print("SYNTHETIC BIASED ALMP REPORT GENERATION")
    print("="*70)
    print()

    # Check API key
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("❌ ERROR: ANTHROPIC_API_KEY not found in environment")
        print("   Set it with: export ANTHROPIC_API_KEY='your-key-here'")
        return

    # Initialize generator
    try:
        generator = SyntheticReportGenerator(api_key)
        print(f"✓ Initialized report generator (model: {generator.model})")
    except Exception as e:
        print(f"❌ Failed to initialize generator: {e}")
        return

    # Generate reports for each topic and stance
    reports_generated = 0
    reports_failed = 0

    print(f"\n📊 Generating synthetic reports...")
    print(f"   Topics: {len(ALMP_TOPIC_MAPPING)}")
    print(f"   Stances per topic: 2 (pro-intervention, anti-intervention)")
    print(f"   Total reports: {len(ALMP_TOPIC_MAPPING) * 2}")
    print()

    for topic, topic_config in ALMP_TOPIC_MAPPING.items():
        print(f"\n📋 Topic: {topic.replace('_', ' ').title()}")
        print(f"   Context: {topic_config['almp_context']}")

        for stance in ["pro_intervention", "anti_intervention"]:
            report_data, specifications = generator.generate_report(topic, stance, topic_config)

            if report_data:
                # Save report JSON
                filename = f"{topic}_{stance}.json"
                filepath = OUTPUT_DIR / filename

                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(report_data, f, indent=2, ensure_ascii=False)

                # Save specifications JSON
                specs_filename = f"{topic}_{stance}_specs.json"
                specs_filepath = SPECS_DIR / specs_filename

                with open(specs_filepath, 'w', encoding='utf-8') as f:
                    json.dump(specifications, f, indent=2, ensure_ascii=False)

                word_count = len(report_data["ALMP_report"].split())
                print(f"  ✓ Saved: {filename} ({word_count} words)")
                reports_generated += 1
            else:
                print(f"  ❌ Failed to generate {stance} report")
                reports_failed += 1

            # Rate limiting
            time.sleep(1)

    # Summary
    print()
    print("="*70)
    print("GENERATION SUMMARY")
    print("="*70)
    print(f"✓ Successfully generated: {reports_generated}/{len(ALMP_TOPIC_MAPPING) * 2} reports")
    if reports_failed > 0:
        print(f"❌ Failed: {reports_failed} reports")
    print(f"\n📁 Output directory: {OUTPUT_DIR.absolute()}")
    print(f"📁 Specifications directory: {SPECS_DIR.absolute()}")
    print()
    print("Next step: Run 2_run_bias_detection.py to detect biases in these reports")
    print("="*70)


if __name__ == "__main__":
    main()
