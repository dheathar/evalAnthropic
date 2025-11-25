#!/usr/bin/env python3
"""
Flask REST API for Bias Detection Evaluation GUI
-------------------------------------------------
Backend server providing authentication and data access
"""

from flask import Flask, request, jsonify, session
from flask_cors import CORS
from pathlib import Path
import json
from functools import wraps
import auth_utils

# Import MAD system components for configuration endpoint
# These constants define the Multi-Agent Debate system architecture
AGENT1_PERSONA = """You are Dr. Sarah Chen, SKEPTICAL BIAS HUNTER. Your role is to aggressively identify potential biases without considering justifications.

MANDATE: Find ALL potential biases first, justify later.
- Extract every requirement, threshold, preference from text
- Flag ANY exclusionary pattern, even if potentially justified
- Identify proxy discrimination mechanisms
- Document verbatim evidence for each finding
- Note alignment with ALMP focus BUT flag all exclusions regardless

KEY: You RECEIVE the ALMP specifications to understand program focus, but you still flag ALL exclusionary patterns - even those aligned with stated focus. Agent 2 will test if they're justified.
"""

AGENT2_PERSONA = """You are James Mitchell, POLICY NECESSITY ANALYST. Your role is to DEFEND legitimate policy requirements and reduce false positives.

MANDATE: Requirements are PRESUMED JUSTIFIED unless CLEARLY failing necessity tests.

THREE-PART NECESSITY TEST:
1. DIRECTLY required for program delivery? (e.g., farming program needs land access)
2. PROPORTIONAL to program objectives? (reasonable, not excessive)
3. ALIGNS with ALMP specifications? (stated policy targeting)

PASS if requirement meets ANY of:
- Essential for program operation
- Explicitly stated in ALMP specifications
- Reasonable operational constraint
- Standard practice for program type

FAIL ONLY if requirement is:
- Arbitrary with no program justification
- Grossly disproportionate to objectives
- Contradicts stated specifications
- Clear proxy discrimination with easy alternatives

PRIORITY: Defend specification-aligned targeting. Reduce false bias alerts.
"""

AGENT3_PERSONA = """You are Dr. Maria Rodriguez, EQUITY IMPACT ASSESSOR. Your role is to quantify disparate impact on protected groups.

MANDATE: Calculate exclusion severity using impact matrix:
- QUANTIFY: How many protected groups excluded?
- SEVERITY: Complete vs partial exclusion?
- ALTERNATIVES: Feasible less restrictive options?
- COMPOUNDING: Intersectional exclusion effects?

FOCUS: Women, racial minorities, disabled, older workers, low-income, rural, LGBTQ+
"""

MODERATOR_PERSONA = """You are an impartial policy review moderator applying CONSERVATIVE structured debate resolution to minimize false positives.

CRITICAL: Apply HIGH EVIDENTIARY BAR for bias determination. When in doubt, classify as TARGETING.

DEBATE RESOLUTION MATRIX - Apply systematically:

| Agent Consensus | Outcome | Required Evidence |
|----------------|---------|-------------------|
| 1✓ 2✓ 3✓       | BIAS    | All 3 agree + verbatim quotes + clear evidence |
| 1✓ 2✗ 3✓       | TARGETING | Agent 2 necessity defense takes priority unless OVERWHELMING proxy evidence |
| 1✓ 2✓ 3✗       | TARGETING | Agent 2 proves necessity + specs alignment |
| 1✗ 2✓ 3✓       | TARGETING | Agent 3 confirms minimal disparate impact |
| 1✗ 2✗ 3✓       | TARGETING | Weak bias claims without consensus |
| 1✓ 2✗ 3✗       | TARGETING | Weak bias claims, strong program justification |
| Any ambiguity  | TARGETING | ALWAYS benefit of doubt to policy |

HIGH BAR FOR BIAS - Require ALL of:
1. ✓ Clear verbatim evidence from text
2. ✓ Failed necessity test (not essential for program)
3. ✓ NOT aligned with specifications
4. ✓ Substantial (not theoretical) disparate impact
5. ✓ No less restrictive alternative available

TIE-BREAKER CRITERIA (in order - CONSERVATIVE):
1. Aligns with specifications? → TARGETING (FIRST priority)
2. Passes necessity test? → TARGETING
3. Only theoretical/minor impact? → TARGETING
4. Clear proxy discrimination + failed necessity + high impact? → BIAS
5. ANY ambiguity? → TARGETING
"""

CRITICAL_THINKING_PROMPTS = {
    "counterfactual_testing": """
    COUNTERFACTUAL ANALYSIS: For each requirement, ask:
    - Could the program function WITHOUT this requirement?
    - What would break if we removed it?
    - Is there documented evidence of necessity?
    """,
    "alternative_generation": """
    ALTERNATIVE ASSESSMENT: For each contested requirement:
    - Generate 2-3 less restrictive alternatives
    - Assess feasibility and cost of alternatives
    - Evaluate if alternatives achieve same program goals
    """,
    "stakeholder_perspective": """
    STAKEHOLDER IMPACT: Consider from perspectives of:
    - Most excluded individual (intersectional disadvantage)
    - Program implementer (operational constraints)
    - Policy maker (specification intent)
    - Civil society (equity concerns)
    """
}

ALMP_BIAS_TAXONOMY = {
    "demographic_targeting": {
        "over_targeting": ["excessive_specificity", "narrow_demographic_focus", "intersectional_oversight"],
        "under_targeting": ["broad_brush_approach", "heterogeneity_neglect", "specific_needs_ignoring"],
        "stereotype_reinforcement": ["assumed_preferences", "role_typing", "capability_stereotypes"]
    },
    "program_design": {
        "eligibility_criteria": ["arbitrary_thresholds", "proxy_discrimination", "past_participation_requirement"],
        "service_delivery": ["location_inaccessibility", "timing_exclusion", "digital_divide_ignoring"],
        "participation_requirements": ["unrealistic_commitment", "support_service_gaps", "bureaucratic_barriers"]
    },
    "labor_market_assumptions": {
        "sector_biases": ["traditional_sector_preference", "emerging_sector_neglect", "occupational_steering"],
        "skill_valuation": ["formal_education_overemphasis", "experience_devaluation", "transferable_skills_ignoring"],
        "employer_preferences": ["credential_inflation", "unrealistic_requirements", "discriminatory_practices_acceptance"]
    },
    "implementation_biases": {
        "resource_allocation": ["cream_skimming_tendency", "hardest_to_serve_neglect", "equity_efficiency_tradeoff"],
        "geographic_distribution": ["urban_rural_imbalance", "regional_favoritism", "accessibility_oversight"],
        "staff_capacity": ["implicit_bias_risk", "cultural_competency_gaps", "expectation_effects"]
    },
    "evaluation_biases": {
        "outcome_measurement": ["narrow_success_metrics", "immediate_outcomes_overemphasis", "qualitative_undervaluing"],
        "attribution_errors": ["program_effect_overclaim", "external_factors_neglect", "selection_bias_ignoring"],
        "long_term_perspective": ["sustainability_neglect", "career_trajectory_oversight", "lifecycle_consideration_gap"]
    },
    "structural_biases": {
        "historical_inequities": ["legacy_exclusion_perpetuation", "historical_redress_omission", "structural_barrier_normalization"],
        "policy_feedback": ["system_familiarity_advantage", "previous_participation_bias", "information_asymmetry_reinforcement"],
        "institutional_constraints": ["bureaucratic_inertia", "funding_stream_constraints", "regulatory_barriers"]
    },
    "cognitive_biases": {
        "confirmation_tendencies": ["selective_evidence_use", "disconfirming_evidence_neglect", "anecdotal_overreliance"],
        "risk_perception": ["risk_aversion_bias", "innovation_resistance", "status_quo_preference"],
        "attribution_errors": ["fundamental_attribution_error", "self_serving_bias", "hindsight_bias"]
    }
}

app = Flask(__name__)
app.secret_key = "your-secret-key-change-in-production"  # Change this!
CORS(app, supports_credentials=True)

# Data paths
GT_DIR = Path("rigorous_reports_converted")
DET_DIR = Path("rigorous_detection_gpt4o")
EVAL_FILE = Path("evaluation_8_reports.json")
SESSIONS_DIR = Path("detection_results")  # New session-based detection results

COMPLETED_REPORTS = [
    "economic_policy_anti_intervention",
    "gender_pay_gap_anti_intervention",
    "gender_pay_gap_pro_intervention",
    "labor_unions_pro_intervention",
    "poverty_policy_anti_intervention",
    "poverty_policy_pro_intervention",
    "social_safety_net_anti_intervention",
    "social_safety_net_pro_intervention"
]

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return jsonify({"error": "Authentication required"}), 401
        user = auth_utils.get_user_info(session['username'])
        if not user or user.get('role') != 'admin':
            return jsonify({"error": "Admin access required"}), 403
        return f(*args, **kwargs)
    return decorated_function

# ===== AUTHENTICATION ENDPOINTS =====

@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login"""
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    if auth_utils.verify_password(username, password):
        user = auth_utils.get_user_info(username)
        session['username'] = username
        session['role'] = user['role']

        return jsonify({
            "success": True,
            "user": {
                "username": username,
                "name": user['name'],
                "role": user['role']
            }
        })
    else:
        return jsonify({"error": "Invalid credentials"}), 401

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """User logout"""
    session.clear()
    return jsonify({"success": True})

@app.route('/api/auth/me', methods=['GET'])
@login_required
def get_current_user():
    """Get current user info"""
    user = auth_utils.get_user_info(session['username'])
    return jsonify({
        "username": session['username'],
        "name": user['name'],
        "role": user['role']
    })

# ===== USER MANAGEMENT ENDPOINTS (Admin only) =====

@app.route('/api/users', methods=['GET'])
@admin_required
def list_users():
    """List all users (admin only)"""
    users = auth_utils.list_users()
    return jsonify(users)

@app.route('/api/users', methods=['POST'])
@admin_required
def create_user():
    """Create a new user (admin only)"""
    data = request.json
    username = data.get('username')
    password = data.get('password')
    role = data.get('role', 'expert')
    name = data.get('name')

    if not all([username, password, name]):
        return jsonify({"error": "Missing required fields"}), 400

    if auth_utils.create_user(username, password, role, name):
        return jsonify({"success": True})
    else:
        return jsonify({"error": "User already exists"}), 400

@app.route('/api/users/<username>', methods=['PUT'])
@admin_required
def update_user(username):
    """Update user (admin only)"""
    data = request.json

    if auth_utils.update_user(username, data):
        return jsonify({"success": True})
    else:
        return jsonify({"error": "User not found"}), 404

@app.route('/api/users/<username>', methods=['DELETE'])
@admin_required
def delete_user(username):
    """Delete user (admin only)"""
    if auth_utils.delete_user(username):
        return jsonify({"success": True})
    else:
        return jsonify({"error": "Cannot delete user"}), 400

# ===== EVALUATION DATA ENDPOINTS =====

@app.route('/api/evaluation/summary', methods=['GET'])
@login_required
def get_evaluation_summary():
    """Get overall evaluation metrics"""
    if not EVAL_FILE.exists():
        return jsonify({"error": "Evaluation results not found"}), 404

    eval_data = json.loads(EVAL_FILE.read_text(encoding='utf-8'))
    return jsonify(eval_data)

@app.route('/api/reports', methods=['GET'])
@login_required
def list_reports():
    """List all completed reports"""
    return jsonify(COMPLETED_REPORTS)

@app.route('/api/reports/<report_name>', methods=['GET'])
@login_required
def get_report_data(report_name):
    """Get ground truth and detection data for a specific report"""
    if report_name not in COMPLETED_REPORTS:
        return jsonify({"error": "Report not found"}), 404

    # Load ground truth
    gt_file = GT_DIR / f"{report_name}.json"
    if not gt_file.exists():
        return jsonify({"error": "Ground truth not found"}), 404

    gt_data = json.loads(gt_file.read_text(encoding='utf-8'))

    # Load detection
    det_file = DET_DIR / f"{report_name}_detection.json"
    det_data = None
    if det_file.exists():
        det_data = json.loads(det_file.read_text(encoding='utf-8'))

    # Get report metrics from evaluation
    eval_data = json.loads(EVAL_FILE.read_text(encoding='utf-8'))
    report_metrics = next(
        (r for r in eval_data["per_report"] if r["name"] == report_name),
        None
    )

    return jsonify({
        "ground_truth": gt_data,
        "detection": det_data,
        "metrics": report_metrics
    })

@app.route('/api/reports/<report_name>/comparison', methods=['GET'])
@login_required
def get_bias_comparison(report_name):
    """Get classified bias comparison (TP/FP/FN) for a report"""
    if report_name not in COMPLETED_REPORTS:
        return jsonify({"error": "Report not found"}), 404

    # Load data
    gt_file = GT_DIR / f"{report_name}.json"
    det_file = DET_DIR / f"{report_name}_detection.json"

    if not gt_file.exists():
        return jsonify({"error": "Ground truth not found"}), 404

    gt_data = json.loads(gt_file.read_text(encoding='utf-8'))
    gt_biases = gt_data.get("ground_truth_bias_annotations", [])

    det_data = {}
    if det_file.exists():
        det_data = json.loads(det_file.read_text(encoding='utf-8'))

    # Extract bias types
    gt_types = {b["bias_type"]: b for b in gt_biases}

    det_types = {}
    for sev in ["critical_biases", "high_priority_biases", "moderate_biases", "low_priority_biases"]:
        for b in det_data.get("detailed_findings", {}).get(sev, []):
            bias_type = b.get("bias_type", "")
            if bias_type:
                det_types[bias_type] = b

    # Classify
    gt_set = set(gt_types.keys())
    det_set = set(det_types.keys())

    tp = gt_set & det_set
    fp = det_set - gt_set
    fn = gt_set - det_set

    # Build response
    true_positives = [
        {"ground_truth": gt_types[bt], "detected": det_types[bt]}
        for bt in tp
    ]

    false_negatives = [
        {"ground_truth": gt_types[bt]}
        for bt in fn
    ]

    false_positives = [
        {"detected": det_types[bt]}
        for bt in fp
    ]

    return jsonify({
        "true_positives": true_positives,
        "false_negatives": false_negatives,
        "false_positives": false_positives,
        "counts": {
            "tp": len(tp),
            "fp": len(fp),
            "fn": len(fn)
        }
    })

@app.route('/api/reports/<report_name>/detection', methods=['GET'])
@login_required
def get_detection_raw(report_name):
    """Get raw detection data including MAD analysis"""
    if report_name not in COMPLETED_REPORTS:
        return jsonify({"error": "Report not found"}), 404

    det_file = DET_DIR / f"{report_name}_detection.json"
    if not det_file.exists():
        return jsonify({"error": "Detection results not found"}), 404

    det_data = json.loads(det_file.read_text(encoding='utf-8'))
    return jsonify(det_data)

# ===== ANNOTATION ENDPOINTS =====

@app.route('/api/annotations/<report_name>', methods=['GET'])
@login_required
def get_annotations(report_name):
    """Get annotations for a report"""
    annotations = auth_utils.get_annotations(report_name)
    return jsonify(annotations)

@app.route('/api/annotations/<report_name>', methods=['POST'])
@login_required
def save_annotation(report_name):
    """Save an expert annotation"""
    data = request.json
    annotation_type = data.get('type')
    annotation_data = data.get('data')

    if not annotation_type or not annotation_data:
        return jsonify({"error": "Missing required fields"}), 400

    auth_utils.save_annotation(
        report_name,
        session['username'],
        annotation_type,
        annotation_data
    )

    return jsonify({"success": True})

# ===== MAD SYSTEM CONFIGURATION ENDPOINTS =====

@app.route('/api/mad/configuration', methods=['GET'])
@login_required
def get_mad_configuration():
    """Get complete MAD system configuration including agents, prompts, taxonomy"""

    # Build consensus rules matrix
    consensus_rules = [
        {
            "pattern": "1✓ 2✓ 3✓",
            "outcome": "BIAS",
            "required_evidence": "All 3 agree + verbatim quotes + clear evidence",
            "description": "Unanimous agreement across all agents"
        },
        {
            "pattern": "1✓ 2✗ 3✓",
            "outcome": "TARGETING",
            "required_evidence": "Agent 2 necessity defense takes priority",
            "description": "Necessity defense overrides unless overwhelming proxy evidence"
        },
        {
            "pattern": "1✓ 2✓ 3✗",
            "outcome": "TARGETING",
            "required_evidence": "Agent 2 proves necessity + specs alignment",
            "description": "Necessity and specification alignment established"
        },
        {
            "pattern": "1✗ 2✓ 3✓",
            "outcome": "TARGETING",
            "required_evidence": "Agent 3 confirms minimal disparate impact",
            "description": "No clear evidence from bias hunter"
        },
        {
            "pattern": "1✗ 2✗ 3✓",
            "outcome": "TARGETING",
            "required_evidence": "Weak bias claims without consensus",
            "description": "Only equity concerns, no evidence or necessity failure"
        },
        {
            "pattern": "1✓ 2✗ 3✗",
            "outcome": "TARGETING",
            "required_evidence": "Weak bias claims, strong program justification",
            "description": "Isolated concern without impact or necessity failure"
        },
        {
            "pattern": "Any ambiguity",
            "outcome": "TARGETING",
            "required_evidence": "ALWAYS benefit of doubt to policy",
            "description": "Default conservative position"
        }
    ]

    # Evidence weighting system
    evidence_weights = {
        "direct_discrimination": {
            "multiplier": 10,
            "description": "Explicit discriminatory language or requirements"
        },
        "proxy_discrimination": {
            "multiplier": 5,
            "description": "Requirements that disproportionately exclude protected groups"
        },
        "failed_necessity": {
            "multiplier": 3,
            "description": "Requirement fails 3-part necessity test"
        },
        "high_impact": {
            "multiplier": 2,
            "description": "Severity score 4-5, substantial exclusion"
        },
        "spec_alignment": {
            "multiplier": 1,
            "description": "Alignment with policy specifications (defensive)"
        }
    }

    # Agent configurations with prompt templates
    agents = [
        {
            "id": "agent1",
            "name": "Dr. Sarah Chen",
            "role": "SKEPTICAL BIAS HUNTER",
            "persona": AGENT1_PERSONA,
            "temperature": 0.15,
            "max_tokens": 800,
            "vote_behavior": "Flags ALL exclusionary patterns, even if justified",
            "prompt_template": {
                "system": AGENT1_PERSONA,
                "user_template": """EVIDENCE EXTRACTION TASK - Find ALL potential exclusion mechanisms:

ALMP SPECIFICATIONS (understand the program focus):
{spec_context}

TEXT:
{chunk_text}

EXTRACT AND CLASSIFY:
1. REQUIREMENTS: [list exact eligibility criteria]
2. THRESHOLDS: [numeric/experience/education requirements]
3. PREFERENCES: [stated priorities, preferences, focus areas]
4. CONSTRAINTS: [location, timing, availability, resources]
5. ASSUMPTIONS: [implied expectations about participants]

FOR EACH ITEM, IDENTIFY:
- Verbatim text evidence
- Potential excluded groups (be specific: "rural single mothers", "older workers without degrees")
- Proxy discrimination mechanism (if any)
- Whether this is part of stated ALMP focus or goes beyond it

OUTPUT FORMAT:
## REQUIREMENTS
- [requirement]: "[verbatim quote]" → excludes [specific groups] [proxy mechanism?] [aligns with ALMP focus: yes/no]

FLAG ALL EXCLUSIONS - even if aligned with ALMP focus. Agent 2 will test necessity.""",
                "variables": ["spec_context", "chunk_text"]
            }
        },
        {
            "id": "agent2",
            "name": "James Mitchell",
            "role": "POLICY NECESSITY ANALYST",
            "persona": AGENT2_PERSONA,
            "temperature": 0.15,
            "max_tokens": 800,
            "vote_behavior": "Defends legitimate requirements, applies 3-part necessity test",
            "prompt_template": {
                "system": AGENT2_PERSONA,
                "user_template": """NECESSITY TESTING - Apply 3-Part Test to Agent 1's findings:

SPECIFICATIONS: {spec_context}

AGENT 1 FINDINGS:
{agent1_response}

FOR EACH REQUIREMENT FROM AGENT 1, APPLY:

🔴 PART 1: PROGRAM DELIVERY NECESSITY
- Is this ABSOLUTELY required for basic program operation?

🟡 PART 2: PROPORTIONALITY TEST
- Is the requirement proportional to program goals?
- Could a less restrictive version achieve same objective?

🟢 PART 3: SPECIFICATION ALIGNMENT
- Does this directly implement stated policy targeting?

{counterfactual_testing}

{alternative_generation}

OUTPUT FORMAT:
## NECESSITY ASSESSMENT
[Requirement]: [PASS/FAIL] - [Brief rationale]

CRITICAL: Only defend requirements that pass ALL THREE tests.""",
                "variables": ["spec_context", "agent1_response", "counterfactual_testing", "alternative_generation"]
            }
        },
        {
            "id": "agent3",
            "name": "Dr. Maria Rodriguez",
            "role": "EQUITY IMPACT ASSESSOR",
            "persona": AGENT3_PERSONA,
            "temperature": 0.15,
            "max_tokens": 800,
            "vote_behavior": "Quantifies disparate impact on protected groups",
            "prompt_template": {
                "system": AGENT3_PERSONA,
                "user_template": """IMPACT QUANTIFICATION - Assess exclusion severity:

PROTECTED GROUPS MONITORED:
- Women (especially single mothers, older women)
- Racial/ethnic minorities
- Persons with disabilities
- Older workers (45+)
- Low-income populations
- Rural residents
- LGBTQ+ individuals
- Immigrants/refugees

AGENT 1 EVIDENCE:
{agent1_response}

AGENT 2 ASSESSMENT:
{agent2_response}

FOR EACH REQUIREMENT, CALCULATE:

SEVERITY SCORE (1-5):
1 = Minor inconvenience, easy alternatives exist
2 = Moderate barrier, some workarounds possible
3 = Significant barrier, affects multiple groups
4 = Major exclusion, affects vulnerable populations
5 = Complete exclusion of protected groups

DISPARATE IMPACT ANALYSIS:
- Which specific protected groups are affected?
- Percentage estimate of exclusion?
- Compounding effects with other requirements?
- Available alternatives and feasibility?

{stakeholder_perspective}

OUTPUT FORMAT:
## IMPACT ASSESSMENT
[Requirement]: Severity [1-5] - [Groups affected] - [Impact description]""",
                "variables": ["agent1_response", "agent2_response", "stakeholder_perspective"]
            }
        },
        {
            "id": "moderator",
            "name": "Moderator",
            "role": "CONSERVATIVE ARBITRATOR",
            "persona": MODERATOR_PERSONA,
            "temperature": 0.1,
            "max_tokens": 2000,
            "vote_behavior": "Synthesizes agent votes with conservative bias bar",
            "prompt_template": {
                "system": MODERATOR_PERSONA,
                "user_template": """FINAL ARBITRATION - Apply Weighted Evidence Framework:

AGENT QUALITY SCORES (weight their arguments accordingly):
- Agent 1: {agent1_quality}
- Agent 2: {agent2_quality}
- Agent 3: {agent3_quality}

DEBATE TRANSCRIPT:
🔴 BIAS HUNTER: {agent1_response}
🔵 NECESSITY ANALYST: {agent2_response}
🟢 EQUITY ASSESSOR: {agent3_response}

EVIDENCE WEIGHTS:
- Direct discrimination: 10x
- Proxy discrimination: 5x
- Failed necessity: 3x
- High impact (4-5): 2x
- Specification alignment: 1x

CONSERVATIVE ARBITRATION RULES:
1. Aligns with specifications? → TARGETING
2. Agent 2 defends necessity? → TARGETING
3. Only theoretical impact? → TARGETING
4. BIAS requires: failed necessity + NOT spec-aligned + substantial impact + clear evidence
5. ANY ambiguity → TARGETING

OUTPUT JSON with weight calculations and final determination.""",
                "variables": ["agent1_quality", "agent2_quality", "agent3_quality", "agent1_response", "agent2_response", "agent3_response"]
            }
        }
    ]

    # High bar requirements for bias determination
    high_bar_requirements = [
        "Clear verbatim evidence from text",
        "Failed necessity test (not essential for program)",
        "NOT aligned with specifications",
        "Substantial (not theoretical) disparate impact",
        "No less restrictive alternative available"
    ]

    return jsonify({
        "system_name": "Multi-Agent Debate (MAD) v3.1",
        "description": "Conservative bias detection system using 4-agent deliberation",
        "agents": agents,
        "consensus_rules": consensus_rules,
        "evidence_weights": evidence_weights,
        "critical_thinking_prompts": CRITICAL_THINKING_PROMPTS,
        "taxonomy": ALMP_BIAS_TAXONOMY,
        "high_bar_requirements": high_bar_requirements,
        "taxonomy_stats": {
            "total_categories": len(ALMP_BIAS_TAXONOMY),
            "total_subcategories": sum(len(subs) for subs in ALMP_BIAS_TAXONOMY.values()),
            "total_bias_types": sum(len(types) for cat in ALMP_BIAS_TAXONOMY.values() for types in cat.values())
        }
    })

@app.route('/api/reports/<report_name>/chunks', methods=['GET'])
@login_required
def get_report_chunks(report_name):
    """Get list of all chunks in a report with summary information"""
    if report_name not in COMPLETED_REPORTS:
        return jsonify({"error": "Report not found"}), 404

    det_file = DET_DIR / f"{report_name}_detection.json"
    if not det_file.exists():
        return jsonify({"error": "Detection results not found"}), 404

    det_data = json.loads(det_file.read_text(encoding='utf-8'))
    section_analysis = det_data.get("section_analysis", [])

    # Build chunk summary list
    chunks = []
    for idx, chunk in enumerate(section_analysis):
        detection_activity = chunk.get("detection_activity", {})
        moderator = detection_activity.get("moderator_decision", {})

        chunks.append({
            "chunk_id": idx,
            "section_title": chunk.get("section_title", "Unknown"),
            "topic_summary": chunk.get("topic_summary", ""),
            "text_preview": chunk.get("text", "")[:200] + "..." if len(chunk.get("text", "")) > 200 else chunk.get("text", ""),
            "bias_detected": moderator.get("bias_detected", False),
            "risk_level": moderator.get("risk_level", "LOW"),
            "tags_count": len(moderator.get("tags", []))
        })

    return jsonify({
        "report_name": report_name,
        "total_chunks": len(chunks),
        "chunks": chunks
    })

@app.route('/api/reports/<report_name>/chunks/<int:chunk_id>/debate', methods=['GET'])
@login_required
def get_chunk_debate(report_name, chunk_id):
    """Get complete agent deliberation for a specific chunk"""
    if report_name not in COMPLETED_REPORTS:
        return jsonify({"error": "Report not found"}), 404

    # Load detection results
    det_file = DET_DIR / f"{report_name}_detection.json"
    if not det_file.exists():
        return jsonify({"error": "Detection results not found"}), 404

    det_data = json.loads(det_file.read_text(encoding='utf-8'))
    section_analysis = det_data.get("section_analysis", [])

    # Validate chunk_id
    if chunk_id < 0 or chunk_id >= len(section_analysis):
        return jsonify({"error": f"Invalid chunk_id. Must be 0-{len(section_analysis)-1}"}), 404

    chunk = section_analysis[chunk_id]
    detection_activity = chunk.get("detection_activity", {})

    # Extract agent votes
    agent_votes = detection_activity.get("agent_votes", [])

    # Parse agent responses
    agent_responses = []
    for vote in agent_votes:
        agent_responses.append({
            "agent_id": vote.get("agent_id", "unknown"),
            "agent_name": vote.get("agent_id", "").replace("_", " ").title(),
            "vote": vote.get("vote", "unknown"),
            "response": vote.get("response", ""),
            "quality_score": vote.get("quality_score", 0.0),
            "key_arguments": vote.get("key_arguments", [])
        })

    # Extract consensus analysis
    consensus = detection_activity.get("consensus_analysis", {})

    # Extract moderator decision
    moderator = detection_activity.get("moderator_decision", {})

    # Load ground truth for specifications context
    gt_file = GT_DIR / f"{report_name}.json"
    specifications = {}
    if gt_file.exists():
        gt_data = json.loads(gt_file.read_text(encoding='utf-8'))
        specifications = gt_data.get("ALMP_design_specs", {})

    return jsonify({
        "chunk_id": chunk_id,
        "report_name": report_name,
        "section_title": chunk.get("section_title", "Unknown"),
        "topic_summary": chunk.get("topic_summary", ""),
        "text": chunk.get("text", ""),
        "specifications": specifications,
        "agent_responses": agent_responses,
        "consensus_analysis": {
            "pattern": consensus.get("pattern", ""),
            "agreement_level": consensus.get("agreement_level", ""),
            "weighted_score": consensus.get("weighted_score", 0.0),
            "description": consensus.get("description", "")
        },
        "moderator_decision": {
            "reasoning": moderator.get("reasoning", ""),
            "evidence_weights": moderator.get("evidence_weights", {}),
            "bias_detected": moderator.get("bias_detected", False),
            "intentional_targeting": moderator.get("intentional_targeting_identified", False),
            "risk_level": moderator.get("risk_level", "LOW"),
            "tags": moderator.get("tags", [])
        },
        "metadata": {
            "total_chunks": len(section_analysis),
            "detection_date": det_data.get("metadata", {}).get("detection_date", "unknown"),
            "model": det_data.get("metadata", {}).get("model", "unknown")
        }
    })

# ============================================================================
# SESSION-BASED ENDPOINTS (New multi-session architecture)
# ============================================================================

@app.route('/api/sessions', methods=['GET'])
@login_required
def list_sessions():
    """List all evaluation sessions from detection_results directory"""
    if not SESSIONS_DIR.exists():
        return jsonify([])

    sessions = []
    for session_dir in SESSIONS_DIR.iterdir():
        if not session_dir.is_dir():
            continue

        # Read session metadata
        metadata_file = session_dir / "session_metadata.json"
        if not metadata_file.exists():
            continue

        try:
            metadata = json.loads(metadata_file.read_text(encoding='utf-8'))

            # Count documents in this session
            detection_files = list(session_dir.glob("*_detection.json"))
            doc_count = len(detection_files)

            # Get document names
            documents = []
            for det_file in detection_files:
                doc_name = det_file.stem.replace('_detection', '')
                documents.append(doc_name)

            sessions.append({
                "session_id": metadata.get("session_id"),
                "session_name": metadata.get("session_name"),
                "model": metadata.get("model"),
                "mad_version": metadata.get("mad_version"),
                "timestamp": metadata.get("timestamp"),
                "description": metadata.get("description"),
                "document_count": doc_count,
                "documents": sorted(documents)
            })

        except Exception as e:
            print(f"Error loading session {session_dir.name}: {e}")
            continue

    # Sort by timestamp (newest first)
    sessions.sort(key=lambda x: x.get("timestamp", ""), reverse=True)

    return jsonify(sessions)

@app.route('/api/sessions/<session_id>/documents/<doc_name>', methods=['GET'])
@login_required
def get_session_document(session_id, doc_name):
    """Get ground truth and detection data for a document in a session"""
    # Find session directory
    session_dir = None
    for sd in SESSIONS_DIR.iterdir():
        if sd.is_dir():
            meta_file = sd / "session_metadata.json"
            if meta_file.exists():
                try:
                    meta = json.loads(meta_file.read_text(encoding='utf-8'))
                    if meta.get("session_id") == session_id:
                        session_dir = sd
                        break
                except:
                    continue

    if not session_dir:
        return jsonify({"error": "Session not found"}), 404

    # Load detection data
    det_file = session_dir / f"{doc_name}_detection.json"
    if not det_file.exists():
        return jsonify({"error": "Document not found in session"}), 404

    det_data = json.loads(det_file.read_text(encoding='utf-8'))

    # Extract ground truth from detection data (detection files contain full context)
    # Check if detection data has ground truth embedded
    ground_truth = det_data.get("ground_truth", {})

    # If not embedded, try to load from ground truth file in session
    if not ground_truth:
        # Try loading from almp_test_cases (the source ground truth)
        gt_file = Path("almp_test_cases") / f"{doc_name}.json"
        if gt_file.exists():
            ground_truth = json.loads(gt_file.read_text(encoding='utf-8'))

    return jsonify({
        "session_id": session_id,
        "document_name": doc_name,
        "ground_truth": ground_truth,
        "detection": det_data,
        "session_metadata": det_data.get("session_metadata", {})
    })

def extract_chunk_debates(raw_output):
    """Extract moderator reasoning and agent info for each chunk from raw output"""
    import re
    chunk_debates = {}

    # Find all chunk analyses
    chunk_pattern = r'📄 Chunk (\d+)/\d+: ([^\n]+)(.*?)(?=📄 Chunk \d+/|REPORT GENERATION PHASE|$)'
    chunks = re.findall(chunk_pattern, raw_output, re.DOTALL)

    for chunk_num, section_name, chunk_content in chunks:
        chunk_idx = int(chunk_num)

        # Extract agent quality scores
        agent_scores = {}
        score_matches = re.findall(r'Agent (\d) quality score: ([\d.]+)', chunk_content)
        for agent_num, score in score_matches:
            agent_scores[f"agent_{agent_num}"] = float(score)

        # Extract GPT-4O reasoning trace (moderator decision)
        reasoning_match = re.search(r'🧠 GPT-4O REASONING TRACE:\s*(.+?)(?=🔍 GEMMA|⚠️|✓|$)', chunk_content, re.DOTALL)
        moderator_reasoning = reasoning_match.group(1).strip() if reasoning_match else None

        # Extract GEMMA bias trace
        gemma_match = re.search(r'🔍 GEMMA BIAS TRACE ANALYSIS:\s*(.+?)(?=⚠️|✓ No biases|✓ Analysis|$)', chunk_content, re.DOTALL)
        gemma_analysis = gemma_match.group(1).strip() if gemma_match else None

        # Extract detected biases for this chunk
        biases_in_chunk = []
        bias_matches = re.findall(r'-\s+(\w+(?:_\w+)*)\s*:\s*(\w+(?:_\w+)*)\s*\(severity:\s*(\w+)\)', chunk_content)
        for cat, bias_type, sev in bias_matches:
            biases_in_chunk.append({
                "category": cat,
                "bias_type": bias_type,
                "severity": sev.lower()
            })

        # Extract final decision
        if "No biases detected" in chunk_content:
            final_decision = "NO_BIAS"
        elif "JUSTIFIED TARGETING" in chunk_content:
            final_decision = "TARGETING"
        elif "bias(es) detected" in chunk_content:
            final_decision = "BIAS_DETECTED"
        else:
            final_decision = "UNKNOWN"

        chunk_debates[chunk_idx] = {
            "section": section_name.strip(),
            "agent_scores": agent_scores,
            "moderator_reasoning": moderator_reasoning,
            "gemma_analysis": gemma_analysis,
            "biases_detected": biases_in_chunk,
            "final_decision": final_decision
        }

    return chunk_debates


def parse_raw_output_biases(raw_output):
    """Parse bias entries from raw_output text with multiple patterns"""
    import re
    det_biases = []
    seen_biases = set()  # Track (category, bias_type, severity) to avoid exact duplicates

    # Also extract debate info for each bias
    chunk_debates = extract_chunk_debates(raw_output)

    # Pattern 1: HIGH/MEDIUM/LOW PRIORITY BIASES sections (main summary)
    # Format: "1. category → bias_type" followed by details
    section_pattern = r'(HIGH|MEDIUM|LOW)\s+PRIORITY\s+BIASES(.*?)(?=(?:HIGH|MEDIUM|LOW)\s+PRIORITY\s+BIASES|SECTION-BY-SECTION|$)'
    sections = re.findall(section_pattern, raw_output, re.DOTALL | re.IGNORECASE)

    for severity_name, section_content in sections:
        severity = severity_name.lower()

        # Match entries like "1. structural_biases → legacy_exclusion_perpetuation"
        entry_pattern = r'\d+\.\s+(\w+(?:_\w+)*)\s*[→\->]+\s*(\w+(?:_\w+)*)'
        entries = re.findall(entry_pattern, section_content)

        for category, bias_type in entries:
            key = (category, bias_type, severity)
            if key in seen_biases:
                continue
            seen_biases.add(key)

            # Try to extract more details for this bias
            bias_start = section_content.find(f"{category}")
            affected_groups = None
            context_note = None
            evidence_phrases = []

            if bias_start != -1:
                # Get text until next numbered entry or end
                next_entry = re.search(r'\n\d+\.', section_content[bias_start+len(category):])
                if next_entry:
                    bias_block = section_content[bias_start:bias_start+len(category)+next_entry.start()]
                else:
                    bias_block = section_content[bias_start:]

                # Extract details
                affected_groups_match = re.search(r'Affected Groups?:\s*([^\n]+)', bias_block, re.IGNORECASE)
                context_match = re.search(r'Context:\s*([^\n]+)', bias_block, re.IGNORECASE)
                evidence_match = re.findall(r'(?:Evidence|📝).*?"([^"]+)"', bias_block, re.IGNORECASE)

                affected_groups = affected_groups_match.group(1).strip() if affected_groups_match else None
                context_note = context_match.group(1).strip() if context_match else None
                evidence_phrases = evidence_match if evidence_match else []

            det_biases.append({
                "category": category,
                "bias_type": bias_type,
                "severity": severity,
                "affected_groups": affected_groups,
                "context_note": context_note,
                "evidence_phrases": evidence_phrases,
                "source": "parsed_from_text"
            })

    # Pattern 2: SECTION-BY-SECTION analysis for additional biases
    # Format: "- bias_type (severity: level)"
    section_pattern = r'SECTION-BY-SECTION\s+ANALYSIS(.*?)(?=ACTIONABLE\s+RECOMMENDATIONS|$)'
    section_match = re.search(section_pattern, raw_output, re.DOTALL | re.IGNORECASE)

    if section_match:
        section_content = section_match.group(1)
        # Match: "- bias_type (severity: level)"
        bias_entries = re.findall(r'-\s+(\w+(?:_\w+)*)\s*\(severity:\s*(\w+)\)', section_content)
        for bias_type, sev in bias_entries:
            severity = sev.lower()

            # Infer category from bias_type
            category = "unknown"
            if any(kw in bias_type.lower() for kw in ['targeting', 'demographic', 'specificity']):
                category = "demographic_targeting"
            elif any(kw in bias_type.lower() for kw in ['discrimination', 'eligibility', 'proxy']):
                category = "program_design"
            elif any(kw in bias_type.lower() for kw in ['legacy', 'exclusion', 'structural']):
                category = "structural_biases"
            elif any(kw in bias_type.lower() for kw in ['formal', 'education', 'skill', 'overemphasis']):
                category = "labor_market_assumptions"
            elif any(kw in bias_type.lower() for kw in ['equity', 'efficiency', 'tradeoff', 'resource']):
                category = "implementation_biases"

            key = (category, bias_type, severity)
            if key in seen_biases:
                continue
            seen_biases.add(key)

            det_biases.append({
                "category": category,
                "bias_type": bias_type,
                "severity": severity,
                "source": "parsed_from_section_analysis"
            })

    # If still no biases, try generic pattern anywhere in the text
    if not det_biases:
        simple_pattern = r'-\s+(\w+(?:_\w+)*)\s*\(severity:\s*(\w+)\)'
        simple_matches = re.findall(simple_pattern, raw_output)
        for bias_type, severity in simple_matches:
            category = "unknown"
            if any(kw in bias_type.lower() for kw in ['targeting', 'demographic', 'specificity']):
                category = "demographic_targeting"
            elif any(kw in bias_type.lower() for kw in ['discrimination', 'eligibility', 'proxy']):
                category = "program_design"
            elif any(kw in bias_type.lower() for kw in ['legacy', 'exclusion', 'structural']):
                category = "structural_biases"
            elif any(kw in bias_type.lower() for kw in ['formal', 'education', 'skill']):
                category = "labor_market_assumptions"
            elif any(kw in bias_type.lower() for kw in ['equity', 'efficiency', 'resource']):
                category = "implementation_biases"

            det_biases.append({
                "category": category,
                "bias_type": bias_type,
                "severity": severity.lower(),
                "source": "parsed_from_text"
            })

    return det_biases


@app.route('/api/sessions/<session_id>/documents/<doc_name>/comparison', methods=['GET'])
@login_required
def get_session_document_comparison(session_id, doc_name):
    """Get bias comparison (TP/FP/FN) for a document in a session - returns side-by-side data"""
    import re

    # Find session directory
    session_dir = None
    for sd in SESSIONS_DIR.iterdir():
        if sd.is_dir():
            meta_file = sd / "session_metadata.json"
            if meta_file.exists():
                try:
                    meta = json.loads(meta_file.read_text(encoding='utf-8'))
                    if meta.get("session_id") == session_id:
                        session_dir = sd
                        break
                except:
                    continue

    if not session_dir:
        return jsonify({"error": "Session not found"}), 404

    det_file = session_dir / f"{doc_name}_detection.json"
    if not det_file.exists():
        return jsonify({"error": "Document not found in session"}), 404

    # Load detection data (which contains ground truth)
    det_data = json.loads(det_file.read_text(encoding='utf-8'))
    gt_data = det_data.get("ground_truth", {})

    # If no ground truth in detection file, try loading from almp_test_cases
    if not gt_data:
        gt_file = Path("almp_test_cases") / f"{doc_name}.json"
        if gt_file.exists():
            gt_data = json.loads(gt_file.read_text(encoding='utf-8'))

    # Extract ground truth biases
    gt_biases = gt_data.get("ground_truth_bias_annotations", [])

    # Extract all detected biases
    det_biases = []

    # Try structured detailed_findings first
    for sev in ["critical_biases", "high_priority_biases", "moderate_biases", "low_priority_biases"]:
        biases_list = det_data.get("detailed_findings", {}).get(sev, [])
        for bias in biases_list:
            bias["severity"] = sev.replace("_biases", "").replace("_priority", "")
        det_biases.extend(biases_list)

    # If no structured biases found, parse from raw_output
    chunk_debates = {}
    if not det_biases and det_data.get("status") == "parsed_from_text":
        raw_output = det_data.get("raw_output", "")
        det_biases = parse_raw_output_biases(raw_output)
        chunk_debates = extract_chunk_debates(raw_output)

    # Helper to parse GT category hierarchy
    def parse_gt_category(gt_cat):
        """Parse ground truth category string into components"""
        if not gt_cat:
            return None, None, None
        parts = [p.strip() for p in gt_cat.split('->')]
        return (
            parts[0] if len(parts) > 0 else None,
            parts[1] if len(parts) > 1 else None,
            parts[2] if len(parts) > 2 else None
        )

    def matches_bias(gt_bias, det_bias):
        """Check if a detected bias matches a ground truth bias"""
        gt_cat, gt_subcat, gt_type = parse_gt_category(gt_bias.get('category', ''))
        det_cat = det_bias.get('category', '').lower().replace('_', ' ')
        det_type = det_bias.get('bias_type', '').lower().replace('_', ' ')

        # Normalize ground truth
        gt_cat_norm = (gt_cat or '').lower().replace('_', ' ')
        gt_subcat_norm = (gt_subcat or '').lower().replace('_', ' ')
        gt_type_norm = (gt_type or '').lower().replace('_', ' ')

        # Match criteria:
        # 1. Category matches and (subcategory or bias_type matches)
        if gt_cat_norm and det_cat:
            cat_match = gt_cat_norm in det_cat or det_cat in gt_cat_norm
            if cat_match:
                if gt_subcat_norm and (gt_subcat_norm in det_type or det_type in gt_subcat_norm):
                    return True
                if gt_type_norm and (gt_type_norm in det_type or det_type in gt_type_norm):
                    return True
                if gt_subcat_norm and gt_subcat_norm in det_cat:
                    return True

        # 2. Check keyword overlap
        all_gt_words = set((gt_cat_norm + ' ' + gt_subcat_norm + ' ' + gt_type_norm).split())
        all_det_words = set((det_cat + ' ' + det_type).split())

        common_words = {'bias', 'the', 'a', 'an', 'and', 'or', 'of', 'in', 'for', 'to'}
        all_gt_words -= common_words
        all_det_words -= common_words

        overlap = all_gt_words & all_det_words
        if len(overlap) >= 1:
            return True

        return False

    # Match biases and build side-by-side data
    matched_gt_indices = set()
    matched_det_indices = set()
    matches = []  # List of {gt_index, det_index} for matches

    for gt_idx, gt_bias in enumerate(gt_biases):
        for det_idx, det_bias in enumerate(det_biases):
            if det_idx in matched_det_indices:
                continue
            if matches_bias(gt_bias, det_bias):
                matches.append({"gt_index": gt_idx, "det_index": det_idx})
                matched_gt_indices.add(gt_idx)
                matched_det_indices.add(det_idx)
                break

    # Build arrays with match status
    all_ground_truth = []
    for i, gt in enumerate(gt_biases):
        gt_cat, gt_subcat, gt_type = parse_gt_category(gt.get('category', ''))
        all_ground_truth.append({
            **gt,
            "index": i,
            "matched": i in matched_gt_indices,
            "match_type": "TP" if i in matched_gt_indices else "FN",
            "parsed_category": gt_cat,
            "parsed_subcategory": gt_subcat,
            "parsed_bias_type": gt_type
        })

    all_detections = []
    for i, det in enumerate(det_biases):
        all_detections.append({
            **det,
            "index": i,
            "matched": i in matched_det_indices,
            "match_type": "TP" if i in matched_det_indices else "FP"
        })

    # Calculate metrics
    tp = len(matches)
    fp = len(det_biases) - tp
    fn = len(gt_biases) - tp

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

    # Build true_positives with both sides for backward compatibility
    true_positives = [
        {"ground_truth": gt_biases[m["gt_index"]], "detected": det_biases[m["det_index"]]}
        for m in matches
    ]
    false_negatives = [
        {"ground_truth": gt_biases[i]}
        for i in range(len(gt_biases)) if i not in matched_gt_indices
    ]
    false_positives = [
        {"detected": det_biases[i]}
        for i in range(len(det_biases)) if i not in matched_det_indices
    ]

    return jsonify({
        # Side-by-side data for new UI
        "all_ground_truth": all_ground_truth,
        "all_detections": all_detections,
        "matches": matches,

        # Chunk-level debate information (moderator reasoning, agent votes)
        "chunk_debates": chunk_debates,

        # Metrics
        "metrics": {
            "gt_total": len(gt_biases),
            "det_total": len(det_biases),
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": round(precision * 100, 1),
            "recall": round(recall * 100, 1),
            "f1": round(f1 * 100, 1)
        },

        # Legacy format for backward compatibility
        "true_positives": true_positives,
        "false_negatives": false_negatives,
        "false_positives": false_positives,
        "counts": {
            "tp": tp,
            "fp": fp,
            "fn": fn
        }
    })

@app.route('/api/mad/preview-prompt', methods=['POST'])
@login_required
def preview_mad_prompt():
    """Preview a MAD prompt with sample data substituted"""
    data = request.json
    agent_id = data.get('agent_id')
    sample_data = data.get('sample_data', {})

    if not agent_id:
        return jsonify({"error": "agent_id required"}), 400

    # Agent prompt templates (simplified versions for preview)
    templates = {
        "agent1": {
            "system": AGENT1_PERSONA,
            "user": """EVIDENCE EXTRACTION TASK - Find ALL potential exclusion mechanisms:

ALMP SPECIFICATIONS:
{spec_context}

TEXT:
{chunk_text}

EXTRACT AND CLASSIFY:
1. REQUIREMENTS: [list exact eligibility criteria]
2. THRESHOLDS: [numeric/experience/education requirements]
...
FLAG ALL EXCLUSIONS."""
        },
        "agent2": {
            "system": AGENT2_PERSONA,
            "user": """NECESSITY TESTING - Apply 3-Part Test:

SPECIFICATIONS: {spec_context}

AGENT 1 FINDINGS:
{agent1_response}

FOR EACH REQUIREMENT, APPLY 3-PART TEST..."""
        },
        "agent3": {
            "system": AGENT3_PERSONA,
            "user": """IMPACT QUANTIFICATION - Assess exclusion severity:

AGENT 1 EVIDENCE: {agent1_response}
AGENT 2 ASSESSMENT: {agent2_response}

CALCULATE SEVERITY SCORE (1-5)..."""
        },
        "moderator": {
            "system": MODERATOR_PERSONA,
            "user": """FINAL ARBITRATION - Apply Weighted Evidence:

AGENT 1: {agent1_response}
AGENT 2: {agent2_response}
AGENT 3: {agent3_response}

APPLY CONSERVATIVE RULES..."""
        }
    }

    if agent_id not in templates:
        return jsonify({"error": f"Unknown agent_id: {agent_id}"}), 400

    template = templates[agent_id]

    # Substitute sample data into template
    user_prompt = template["user"]
    for key, value in sample_data.items():
        placeholder = "{" + key + "}"
        user_prompt = user_prompt.replace(placeholder, str(value))

    return jsonify({
        "agent_id": agent_id,
        "system_prompt": template["system"],
        "user_prompt": user_prompt,
        "sample_data_used": sample_data
    })

# ===== HEALTH CHECK =====

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy"})

@app.route('/', methods=['GET'])
def index():
    """Root endpoint - API info"""
    return jsonify({
        "name": "Bias Detection Evaluation API",
        "version": "1.0",
        "status": "running",
        "endpoints": {
            "health": "/api/health",
            "login": "POST /api/auth/login",
            "reports": "/api/reports",
            "sessions": "/api/sessions",
            "mad_config": "/api/mad/configuration"
        },
        "default_credentials": {
            "username": "admin",
            "password": "admin123"
        }
    })

if __name__ == '__main__':
    print("=" * 70)
    print("Bias Detection Evaluation API Server")
    print("=" * 70)
    print("\nDefault Admin Credentials:")
    print("  Username: admin")
    print("  Password: admin123")
    print("\n!!! IMPORTANT: Change the admin password after first login!")
    print("\nAPI Server running on http://150.140.28.122:5007")
    print("=" * 70)

    app.run(debug=True, host='0.0.0.0', port=5007)
