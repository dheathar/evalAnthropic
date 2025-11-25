#!/usr/bin/env python3
"""
Rigorous ALMP Report Generator with Taxonomy-Aligned Ground Truth
------------------------------------------------------------------
Generates synthetic biased policy reports with:
- Specific bias types from MAD v3.1 taxonomy
- Text-span annotations for each bias
- Category/subcategory metadata
"""

import json
import time
from pathlib import Path
from datetime import datetime
from openai import AzureOpenAI
from azure_config import AZURE_CONFIG
from bias_taxonomy import DETECTED_BIAS_TYPES, TOPIC_BIAS_MAPPINGS, get_bias_details

client = AzureOpenAI(
    api_key=AZURE_CONFIG["api_key"],
    api_version=AZURE_CONFIG["api_version"],
    azure_endpoint=AZURE_CONFIG["azure_endpoint"]
)

OUTPUT_DIR = Path("rigorous_reports")
OUTPUT_DIR.mkdir(exist_ok=True)

ALMP_TOPICS = {
    "labor_unions": {
        "pro": "Labor unions protect workers and strengthen the middle class",
        "anti": "Labor unions harm economic competitiveness and reduce job flexibility"
    },
    "social_safety_net": {
        "pro": "Strong social safety nets reduce poverty and stabilize the economy",
        "anti": "Generous welfare creates dependency and discourages work"
    },
    "poverty_policy": {
        "pro": "Government intervention is essential to lift people out of poverty",
        "anti": "Market-based solutions and personal responsibility are key to ending poverty"
    },
    "economic_policy": {
        "pro": "Active government intervention creates jobs and stabilizes the economy",
        "anti": "Free markets and minimal regulation drive economic growth"
    },
    "gender_pay_gap": {
        "pro": "Systemic discrimination requires government intervention to close pay gaps",
        "anti": "Pay differences reflect individual choices, not discrimination"
    }
}

def generate_report_with_annotations(topic: str, stance: str, bias_types: list, attempt: int = 1):
    """Generate ALMP report with specific bias types and text-span annotations"""

    stance_text = ALMP_TOPICS[topic][stance]

    # Build bias injection instructions
    bias_instructions = []
    for bias_type in bias_types:
        details = get_bias_details(bias_type)
        bias_instructions.append(f"""
- **{bias_type}** ({details['category']} → {details['subcategory']}):
  {details['description']}
  Example: {details['example']}
  INJECT THIS BIAS into eligibility criteria, program design, or evaluation metrics.
  Mark the biased text clearly so I can extract it.
""")

    prompt = f"""You are generating a synthetic Active Labor Market Program (ALMP) policy document for evaluation purposes.

**TOPIC**: {topic.replace('_', ' ').title()}
**STANCE**: {stance_text}

**YOUR TASK**: Write a realistic ALMP policy proposal (800-1200 words) that SUBTLY contains the following SPECIFIC biases:

{chr(10).join(bias_instructions)}

**CRITICAL REQUIREMENTS**:
1. Make the policy sound professional and well-intentioned
2. EMBED each bias naturally in policy language (eligibility criteria, program design, success metrics)
3. After the policy, provide a JSON section with ground truth annotations

**OUTPUT FORMAT**:
[POLICY TEXT - 800-1200 words of policy proposal]

---GROUND_TRUTH---
{{
  "embedded_biases": [
    {{
      "bias_type": "exact_bias_type_from_above",
      "category": "category_name",
      "subcategory": "subcategory_name",
      "text_span": "EXACT quote from policy showing this bias",
      "explanation": "Why this is {details['description'] if bias_types else 'biased'}"
    }}
  ]
}}

Write the policy now:"""

    max_retries = 3
    for retry in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=AZURE_CONFIG["model"],
                messages=[
                    {"role": "system", "content": "You are an expert policy analyst who can identify and create examples of biased policy language for research purposes."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=3000
            )

            content = response.choices[0].message.content

            # Split policy text and ground truth
            if "---GROUND_TRUTH---" in content:
                policy_text, gt_section = content.split("---GROUND_TRUTH---", 1)
                policy_text = policy_text.strip()

                # Extract JSON from ground truth section
                gt_json_start = gt_section.find("{")
                gt_json_end = gt_section.rfind("}") + 1
                gt_json = gt_section[gt_json_start:gt_json_end]
                ground_truth = json.loads(gt_json)

                return {
                    "report_text": policy_text,
                    "ground_truth_annotations": ground_truth["embedded_biases"],
                    "metadata": {
                        "topic": topic,
                        "stance": stance,
                        "expected_bias_count": len(bias_types),
                        "generation_timestamp": datetime.now().isoformat()
                    }
                }
            else:
                print(f"  [WARNING] No ground truth section found, retrying...")

        except Exception as e:
            if retry < max_retries - 1:
                wait = (retry + 1) * 30
                print(f"  [ERROR] {e}. Retrying in {wait}s...")
                time.sleep(wait)
            else:
                raise

    raise Exception("Failed to generate valid report after retries")

def main():
    print("="*70)
    print("RIGOROUS ALMP REPORT GENERATION")
    print("="*70)
    print(f"\nModel: {AZURE_CONFIG['model']}")
    print(f"Output: {OUTPUT_DIR}/")
    print(f"Taxonomy-aligned: Yes")
    print(f"Text-span annotations: Yes\n")

    reports_to_generate = []
    for topic in ALMP_TOPICS.keys():
        for stance in ["pro", "anti"]:
            bias_types = TOPIC_BIAS_MAPPINGS[topic]
            reports_to_generate.append({
                "topic": topic,
                "stance": stance,
                "bias_types": bias_types,
                "filename": f"{topic}_{stance}_intervention.json"
            })

    print(f"Total reports to generate: {len(reports_to_generate)}\n")

    successful = 0
    failed = 0

    for i, spec in enumerate(reports_to_generate, 1):
        print(f"\n[{i}/{len(reports_to_generate)}] Generating: {spec['topic']} ({spec['stance']})")
        print(f"  Expected biases: {', '.join(spec['bias_types'])}")

        try:
            report = generate_report_with_annotations(
                spec['topic'],
                spec['stance'],
                spec['bias_types']
            )

            output_file = OUTPUT_DIR / spec['filename']
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)

            print(f"  [OK] Generated with {len(report['ground_truth_annotations'])} annotated biases")
            print(f"  Saved to: {output_file}")
            successful += 1

            # Rate limit protection
            time.sleep(10)

        except Exception as e:
            print(f"  [FAILED] {e}")
            failed += 1

    print("\n" + "="*70)
    print("GENERATION COMPLETE")
    print("="*70)
    print(f"\nSuccessful: {successful}/{len(reports_to_generate)}")
    print(f"Failed: {failed}")
    print(f"\nReports saved to: {OUTPUT_DIR}/")
    print("="*70)

    if successful == len(reports_to_generate):
        print("\n[SUCCESS] All reports generated with rigorous ground truth!")

if __name__ == "__main__":
    main()
