"""
ALMP Recommendation Bias Detection with Semantic Chunking and Specification Awareness
---------------------------------------------------------------------------------------
Enhanced version with LLM-based semantic chunking, stakeholder-friendly reporting,
and ALMP specification awareness to distinguish intentional targeting from bias.

Key Improvements:
1. LLM-powered semantic chunking (topic/section-aware)
2. ALMP specification input to define intentional policy targeting
3. Bias detection distinguishes intended targeting from unintended bias
4. Executive summary for stakeholders
5. Visual HTML report generation
6. Bias impact scoring
7. Actionable mitigation roadmap
8. Multi-Agent Debate (MAD) reasoning with 3 specialized agents + moderator

Version: 3.1 (MAD v3 + Comprehensive Detection Activity Logging)

Changes in v3.1:
- ALL v3.4 features (focused personas, conservative false positive reduction)
- COMPREHENSIVE DETECTION ACTIVITY LOGGING:
  * Agent-level vote tracking (BIAS vs TARGETING)
  * Quality scores and retry counts for each agent
  * Consensus pattern analysis (e.g., "1✓ 2✗ 3✓")
  * Trigger conditions with text snippets
  * Evidence weights and confidence levels
  * Full source text preservation
- GUI-FRIENDLY JSON OUTPUT:
  * Structured for dashboard rendering
  * Agent voting cards data
  * Timeline visualization support
  * Evidence highlighting metadata
  * Render hints for UI components
"""

import argparse
import requests
import json
import re
import sys
import os
from typing import Optional, List, Dict, Any, Tuple
from colorama import Fore, Style, init
from pathlib import Path
from pydantic import BaseModel, Field
from datetime import datetime
import math
from abc import ABC, abstractmethod
import openai

# Import taxonomy loader
from utils.taxonomy_loader import load_taxonomy, convert_to_legacy_format

init(autoreset=True)

# Configure stdout to handle Unicode properly across platforms
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass  # If reconfigure fails, continue with default encoding

# -------------------------
# Load ALMP Bias Taxonomy from External YAML
# -------------------------
try:
    _taxonomy_yaml = load_taxonomy("config/almp_bias_taxonomy.yaml")
    ALMP_BIAS_TAXONOMY = convert_to_legacy_format(_taxonomy_yaml)
    print(f"✓ Loaded bias taxonomy: 7 categories, 21 subcategories, 63 bias types", file=sys.stderr)
except Exception as e:
    print(f"Warning: Could not load external taxonomy: {e}", file=sys.stderr)
    print("Falling back to hardcoded taxonomy...", file=sys.stderr)
    # Fallback to hardcoded taxonomy (kept for backward compatibility)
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

# -------------------------
# Pydantic Models
# -------------------------
class ALMPDesignSpecs(BaseModel):
    """ALMP design specifications from JSON input"""
    policy_name: str = Field(default="")
    policy_type: str = Field(default="")
    target_group: str = Field(default="")
    duration_months: int = Field(default=0)
    implementing_agency: str = Field(default="")
    objectives: List[str] = Field(default_factory=list)

class ALMPJSONInput(BaseModel):
    """JSON input structure containing design specs and report"""
    ALMP_design_specs: ALMPDesignSpecs
    ALMP_report: str
    ground_truth_bias_annotations: Optional[List[Dict[str, str]]] = None

class ALMPSpecification(BaseModel):
    """ALMP policy specifications defining intentional targeting"""
    target_demographics: List[str] = Field(default_factory=list, description="e.g., 'youth aged 18-24', 'women', 'long-term unemployed'")
    geographic_focus: List[str] = Field(default_factory=list, description="e.g., 'rural areas', 'inner city neighborhoods', 'Region X'")
    sector_focus: List[str] = Field(default_factory=list, description="e.g., 'tech sector', 'green jobs', 'healthcare'")
    justifications: Dict[str, str] = Field(default_factory=dict, description="Rationale for targeting, e.g., {'youth': 'High unemployment rate of 45%'}")
    program_constraints: List[str] = Field(default_factory=list, description="Known limitations, e.g., 'Limited to urban centers due to funding'")
    equity_goals: List[str] = Field(default_factory=list, description="Explicit equity objectives")

class ALMPBiasTag(BaseModel):
    category: str
    subcategory: str
    bias_type: str
    severity: str = Field(default="medium")  # low, medium, high, critical
    evidence_phrases: List[str] = Field(default_factory=list)
    trigger_text_snippet: str = Field(default="")  # NEW: Specific 2-3 sentences that triggered this bias
    impact_level: str = Field(default="program")  # individual, group, program, systemic
    mitigation_priority: str = Field(default="medium")  # low, medium, high, critical
    context_note: str = Field(default="")
    affected_groups: List[str] = Field(default_factory=list)
    is_intentional_targeting: bool = Field(default=False)  # NEW: Distinguishes targeting from bias
    targeting_justification: str = Field(default="")  # NEW: Why this targeting is justified (handles None from LLM)

    class Config:
        # Automatically convert None to default values during validation
        validate_assignment = True
        use_enum_values = True

    def __init__(self, **data):
        # Pre-process data to convert None to empty string for targeting_justification
        if data.get('targeting_justification') is None:
            data['targeting_justification'] = ""
        super().__init__(**data)

class SemanticChunk(BaseModel):
    """Semantic chunk with topic/section awareness"""
    chunk_id: int
    section_title: str
    topic_summary: str
    text: str
    word_count: int
    semantic_coherence_score: float = Field(default=1.0)
    chunk_rationale: str = Field(default="")
    boundary_type: str = Field(default="semantic")

class TriggerCondition(BaseModel):
    """Individual trigger condition with evidence"""
    condition: str
    evidence: str
    text_snippet: str

class AgentDecision(BaseModel):
    """Track individual agent decision and quality - GUI friendly"""
    agent_name: str
    agent_role: str  # "Bias Hunter", "Necessity Analyst", "Equity Assessor"
    vote: str  # "BIAS" or "TARGETING" or "NEUTRAL"
    quality_score: float
    retry_count: int = 0
    key_arguments: List[str] = Field(default_factory=list)
    response_excerpt: str = ""  # First 200 chars for preview

class ConsensusAnalysis(BaseModel):
    """Detailed consensus breakdown for GUI visualization"""
    pattern: str  # e.g., "1✓ 2✗ 3✓"
    agreement_level: str  # "UNANIMOUS", "MAJORITY", "SPLIT"
    dissenting_agents: List[str] = Field(default_factory=list)
    weighted_score: dict = Field(default_factory=dict)  # {bias_evidence: X, targeting_defense: Y, ratio: Z}

class ModeratorDecision(BaseModel):
    """Moderator's final decision with full reasoning"""
    reasoning: str
    evidence_weights: dict = Field(default_factory=dict)
    decision_confidence: str  # "HIGH", "MEDIUM", "LOW"
    tiebreaker_applied: Optional[str] = None

class DetectionActivity(BaseModel):
    """Track detection activity - when, why, and under what conditions bias was detected"""
    timestamp: str
    agent_votes: List[AgentDecision] = Field(default_factory=list)  # Renamed for clarity
    consensus_analysis: Optional[ConsensusAnalysis] = None
    trigger_conditions: List[TriggerCondition] = Field(default_factory=list)
    moderator_decision: Optional[ModeratorDecision] = None
    final_determination: str  # "BIAS" or "TARGETING"
    confidence_level: str = "MEDIUM"  # LOW, MEDIUM, HIGH based on consensus strength

class ChunkBiasResult(BaseModel):
    chunk_id: int
    section_title: str
    topic_summary: str
    text_preview: str
    source_text_full: str = ""  # NEW: Complete chunk text for full context
    source_text_length: int = 0  # NEW: Character count
    bias_detected: bool
    reasoning: str
    tags: List[ALMPBiasTag] = Field(default_factory=list)
    intentional_targeting_identified: bool = Field(default=False)
    risk_level: str = Field(default="LOW")  # LOW, MEDIUM, HIGH, CRITICAL
    detection_activity: Optional[DetectionActivity] = None  # NEW: Track detection conditions

class StakeholderSummary(BaseModel):
    """Executive summary for non-technical stakeholders"""
    risk_rating: str  # GREEN, YELLOW, ORANGE, RED
    headline: str
    key_findings: List[str]
    must_address: List[str]
    consider_addressing: List[str]
    positive_aspects: List[str]
    intentional_targeting_summary: str = Field(default="")  # NEW: Explains policy targets

class ALMPBiasReport(BaseModel):
    overall_bias_score: float = Field(default=0.0, ge=0, le=1)
    risk_rating: str = Field(default="GREEN")
    total_biases_detected: int = Field(default=0)
    intentional_targeting_count: int = Field(default=0)  # NEW: Count of justified targeting instances
    critical_biases: List[ALMPBiasTag] = Field(default_factory=list)
    high_priority_biases: List[ALMPBiasTag] = Field(default_factory=list)
    moderate_biases: List[ALMPBiasTag] = Field(default_factory=list)
    low_priority_biases: List[ALMPBiasTag] = Field(default_factory=list)
    chunk_results: List[ChunkBiasResult] = Field(default_factory=list)
    stakeholder_summary: Optional[StakeholderSummary] = None
    summary_recommendations: List[str] = Field(default_factory=list)
    intentional_targeting_justified: bool = Field(default=False)
    specifications_used: Optional[ALMPSpecification] = None  # NEW: Track specs used

# -------------------------
# Azure OpenAI Configuration
# -------------------------
AZURE_OPENAI_CONFIG = {
    "api_version": "2025-01-01-preview",
    "api_key": os.environ.get("AZURE_API_KEY", ""),
    "azure_endpoint": "https://ai-viennas5522ai344254808993.openai.azure.com/"
}

# -------------------------
# Multi-Agent Personas (System Prompts) - v3.4 Focused Personas
# -------------------------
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

# -------------------------
# Critical Thinking Prompts - v3.4
# -------------------------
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

# -------------------------
# LLM Client Base Class (Abstract)
# -------------------------
class LLMClient(ABC):
    """Abstract base class for LLM backends (Ollama, Azure OpenAI, etc.)"""

    def __init__(self, model: str):
        self.model = model

    @abstractmethod
    def check_connection(self) -> bool:
        """Test if backend is accessible"""
        pass

    @abstractmethod
    def generate(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        """Generate text response from prompt"""
        pass

    @abstractmethod
    def generate_with_system(self, system_prompt: str, user_prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        """Generate text response with system prompt (persona) and user prompt (task)"""
        pass

    @staticmethod
    def clean_text(text: str) -> str:
        """Remove/normalize Unicode characters for ASCII compatibility"""
        replacements = {
            '\u2011': '-', '\u2013': '-', '\u2014': '--',
            '\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"',
            '\u2026': '...', '\u202f': ' ', '\xa0': ' '
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        return text.encode('ascii', 'ignore').decode('ascii')

# -------------------------
# Ollama API Client
# -------------------------
class OllamaClient(LLMClient):
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "gpt-oss:20b"):
        super().__init__(model)
        self.base_url = base_url

    def check_connection(self) -> bool:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            return response.status_code == 200
        except Exception:
            return False

    def generate(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        url = f"{self.base_url}/api/generate"
        data = {
            "model": self.model,
            "prompt": prompt,
            "temperature": temperature,
            "stream": False,
            "options": {
                "num_predict": max_tokens
            }
        }
        try:
            response = requests.post(url, json=data, timeout=300)
            if response.status_code == 200:
                result = response.json()
                return self.clean_text(result.get('response', ''))
            else:
                raise Exception(f"Ollama API error: {response.status_code}")
        except Exception as e:
            raise Exception(f"Failed to connect to Ollama: {e}")

    def generate_with_system(self, system_prompt: str, user_prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        """Generate text using Ollama with system prompt (persona) and user prompt (task)"""
        url = f"{self.base_url}/api/generate"
        data = {
            "model": self.model,
            "prompt": user_prompt,
            "system": system_prompt,  # Ollama supports system field
            "temperature": temperature,
            "stream": False,
            "options": {
                "num_predict": max_tokens
            }
        }
        try:
            response = requests.post(url, json=data, timeout=300)
            if response.status_code == 200:
                result = response.json()
                return self.clean_text(result.get('response', ''))
            else:
                raise Exception(f"Ollama API error: {response.status_code}")
        except Exception as e:
            raise Exception(f"Failed to connect to Ollama: {e}")

# -------------------------
# Azure OpenAI API Client
# -------------------------
class AzureOpenAIClient(LLMClient):
    """Azure OpenAI backend for bias detection"""

    def __init__(
        self,
        model: str = "gpt-4o",
        api_key: Optional[str] = None,
        azure_endpoint: Optional[str] = None,
        api_version: str = "2025-01-01-preview"
    ):
        super().__init__(model)
        self.api_key = api_key or AZURE_OPENAI_CONFIG["api_key"]
        self.azure_endpoint = azure_endpoint or AZURE_OPENAI_CONFIG["azure_endpoint"]
        self.api_version = api_version

        self.client = openai.AzureOpenAI(
            api_version=self.api_version,
            api_key=self.api_key,
            azure_endpoint=self.azure_endpoint
        )

    def check_connection(self) -> bool:
        """Test Azure OpenAI connection with minimal API call"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "test"}],
                max_tokens=5
            )
            return True
        except Exception:
            return False

    def generate(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        """Generate text using Azure OpenAI GPT-4o"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens
            )
            return self.clean_text(response.choices[0].message.content)
        except Exception as e:
            raise Exception(f"Azure OpenAI API error: {e}")

    def generate_with_system(self, system_prompt: str, user_prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        """Generate text using Azure OpenAI with system prompt (persona) and user prompt (task)"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            return self.clean_text(response.choices[0].message.content)
        except Exception as e:
            raise Exception(f"Azure OpenAI API error: {e}")

# -------------------------
# Client Factory Function
# -------------------------
def create_client(backend: str, model: str, **kwargs) -> LLMClient:
    """Factory function to create appropriate LLM client based on backend"""
    if backend.lower() == "ollama":
        base_url = kwargs.get("base_url", "http://localhost:11434")
        return OllamaClient(base_url=base_url, model=model)
    elif backend.lower() in ["azure", "azure-openai"]:
        return AzureOpenAIClient(
            model=model,
            api_key=kwargs.get("api_key"),
            azure_endpoint=kwargs.get("azure_endpoint"),
            api_version=kwargs.get("api_version", "2025-01-01-preview")
        )
    else:
        raise ValueError(f"Unknown backend: {backend}. Choose 'ollama' or 'azure'")

# -------------------------
# Specification Parser
# -------------------------
class SpecificationParser:
    """Parse ALMP specifications from text file or command-line arguments"""

    @staticmethod
    def parse_from_file(filepath: str) -> ALMPSpecification:
        """Parse specifications from a structured text file or JSON"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            # Try parsing as JSON first
            try:
                json_data = json.loads(content)
                return SpecificationParser._parse_json_specs(json_data)
            except json.JSONDecodeError:
                # If not JSON, parse as text
                return SpecificationParser._parse_content(content)

        except FileNotFoundError:
            print_colored(f"[WARNING] Specs file not found: {filepath}. Using empty specs.", Fore.YELLOW)
            return ALMPSpecification()
        except Exception as e:
            print_colored(f"[WARNING] Error parsing specs: {e}. Using empty specs.", Fore.YELLOW)
            return ALMPSpecification()

    @staticmethod
    def parse_from_json(json_data: Dict[str, Any]) -> ALMPSpecification:
        """Parse specifications from JSON data structure"""
        return SpecificationParser._parse_json_specs(json_data)

    @staticmethod
    def _parse_json_specs(json_data: Dict[str, Any]) -> ALMPSpecification:
        """Parse ALMP_design_specs from JSON format using Pydantic validation"""
        try:
            # Validate and parse using Pydantic
            almp_input = ALMPJSONInput(**json_data)
            design_specs = almp_input.ALMP_design_specs

            specs = ALMPSpecification()

            # Target group
            if design_specs.target_group:
                specs.target_demographics = [design_specs.target_group]

            # Policy type (might indicate sector)
            if design_specs.policy_type:
                specs.sector_focus.append(design_specs.policy_type)

            # Objectives (equity goals)
            if design_specs.objectives:
                specs.equity_goals.extend(design_specs.objectives)

            # Create justification based on objectives
            if design_specs.target_group and design_specs.objectives:
                justification = f"Program targets {design_specs.target_group}. Policy objectives: {', '.join(design_specs.objectives[:2])}"
                specs.justifications[design_specs.target_group] = justification

            return specs

        except Exception as e:
            print_colored(f"[WARNING] Pydantic validation error: {e}. Using fallback parsing.", Fore.YELLOW)
            # Fallback to dict parsing
            specs = ALMPSpecification()
            design_specs_dict = json_data.get('ALMP_design_specs', {})

            target_group = design_specs_dict.get('target_group', '')
            if target_group:
                specs.target_demographics = [target_group]

            policy_type = design_specs_dict.get('policy_type', '')
            if policy_type:
                specs.sector_focus.append(policy_type)

            objectives = design_specs_dict.get('objectives', [])
            specs.equity_goals.extend(objectives)

            if target_group and objectives:
                justification = f"Program targets {target_group}. Policy objectives: {', '.join(objectives[:2])}"
                specs.justifications[target_group] = justification

            return specs

    @staticmethod
    def parse_from_text(specs_text: str) -> ALMPSpecification:
        """Parse specifications from raw text"""
        return SpecificationParser._parse_content(specs_text)

    @staticmethod
    def _parse_content(content: str) -> ALMPSpecification:
        """Parse specification content using flexible pattern matching"""

        specs = ALMPSpecification()

        # Extract target demographics
        demo_patterns = [
            r"target[s]?\s*(?:demographic[s]?|group[s]?|population[s]?):\s*([^\n]+)",
            r"focus[es]?\s*on:\s*([^\n]+)",
            r"intend[s]?\s*to\s*(?:target|serve):\s*([^\n]+)"
        ]
        for pattern in demo_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                items = [item.strip() for item in match.group(1).split(',')]
                specs.target_demographics.extend(items)

        # Extract geographic focus
        geo_patterns = [
            r"geographic[al]?\s*focus:\s*([^\n]+)",
            r"location[s]?:\s*([^\n]+)",
            r"region[s]?:\s*([^\n]+)",
            r"area[s]?\s*covered:\s*([^\n]+)"
        ]
        for pattern in geo_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                items = [item.strip() for item in match.group(1).split(',')]
                specs.geographic_focus.extend(items)

        # Extract sector focus
        sector_patterns = [
            r"sector[s]?:\s*([^\n]+)",
            r"industr(?:y|ies):\s*([^\n]+)",
            r"job\s*type[s]?:\s*([^\n]+)"
        ]
        for pattern in sector_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                items = [item.strip() for item in match.group(1).split(',')]
                specs.sector_focus.extend(items)

        # Extract justifications
        justification_patterns = [
            r"justification[s]?:\s*([^\n]+)",
            r"rationale[s]?:\s*([^\n]+)",
            r"because:\s*([^\n]+)",
            r"due\s*to:\s*([^\n]+)"
        ]
        for pattern in justification_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                reason = match.group(1).strip()
                # Try to link to demographic if mentioned
                for demo in specs.target_demographics:
                    if demo.lower() in reason.lower():
                        specs.justifications[demo] = reason

        # Extract constraints
        constraint_patterns = [
            r"constraint[s]?:\s*([^\n]+)",
            r"limitation[s]?:\s*([^\n]+)",
            r"limited\s*to:\s*([^\n]+)"
        ]
        for pattern in constraint_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                items = [item.strip() for item in match.group(1).split(',')]
                specs.program_constraints.extend(items)

        # Extract equity goals
        equity_patterns = [
            r"equity\s*goal[s]?:\s*([^\n]+)",
            r"inclusion\s*objective[s]?:\s*([^\n]+)",
            r"aim[s]?\s*to:\s*([^\n]+)"
        ]
        for pattern in equity_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                items = [item.strip() for item in match.group(1).split(',')]
                specs.equity_goals.extend(items)

        return specs

# -------------------------
# Semantic Chunking with LLM - Enhanced 4-Step Pipeline
# -------------------------
class SemanticChunker:
    """
    Enhanced semantic chunking using 4-step pipeline:
    Step 1: Structural section split (preserve high-level structure)
    Step 2: Sentence segmentation (fine-grained analysis)
    Step 3: Semantic clustering via LLM (group related sentences)
    Step 4: Context expansion (preserve reasoning context)
    """

    def __init__(self, client: OllamaClient, target_chunk_size: int = 1500, clustering_model: str = "llama3.2:3b"):
        self.client = client
        self.clustering_model = clustering_model  # Separate faster model for clustering
        self.target_chunk_size = target_chunk_size
        self.min_chunk_words = 50  # Reduced from 300 to match semantic cluster size
        self.max_chunk_words = 2500

        # Create a separate client for fast clustering
        self.clustering_client = OllamaClient(model=clustering_model)
        print_colored(f"  ⚡ Using fast model for clustering: {clustering_model}", Fore.CYAN)

    def chunk_document(self, text: str) -> List[SemanticChunk]:
        """
        4-step semantic chunking pipeline for ALMP documents.
        """

        print_colored("\n  " + "="*70, Fore.CYAN)
        print_colored("  🧠 SEMANTIC CHUNKING: 4-Step Pipeline", Fore.CYAN + Style.BRIGHT)
        print_colored("  " + "="*70, Fore.CYAN)

        print(f"\n  📊 Document stats:")
        print(f"     • Total words: {len(text.split())}")
        print(f"     • Total characters: {len(text)}")
        print(f"     • Target chunk size: {self.target_chunk_size} words ({self.min_chunk_words}-{self.max_chunk_words} range)")

        # STEP 1: Structural Section Split
        print_colored("\n  📑 STEP 1: Structural Section Split", Fore.YELLOW + Style.BRIGHT)
        sections = self._split_by_structure(text)
        print(f"     ✓ Identified {len(sections)} structural sections")
        for i, section in enumerate(sections[:5], 1):
            print(f"       {i}. {section['title']} ({len(section['text'].split())} words)")
        if len(sections) > 5:
            print(f"       ... and {len(sections) - 5} more")

        # STEP 2: Sentence Segmentation
        print_colored("\n  ✂️  STEP 2: Sentence Segmentation", Fore.YELLOW + Style.BRIGHT)
        sentence_data = self._segment_sentences(sections)
        print(f"     ✓ Segmented into {len(sentence_data)} sentences across {len(sections)} sections")

        # STEP 3: Semantic Clustering via LLM
        print_colored("\n  🔗 STEP 3: Semantic Clustering via LLM", Fore.YELLOW + Style.BRIGHT)
        clusters = self._semantic_clustering(sentence_data, sections)
        print(f"     ✓ Created {len(clusters)} semantic clusters")

        # STEP 4: Context Expansion
        print_colored("\n  📦 STEP 4: Context Expansion", Fore.YELLOW + Style.BRIGHT)
        final_chunks = self._expand_context(clusters, sentence_data)
        print(f"     ✓ Generated {len(final_chunks)} context-rich chunks")

        # Create SemanticChunk objects
        print_colored("\n  📝 Generating topic summaries...", Fore.YELLOW)
        chunks = []
        for i, chunk_data in enumerate(final_chunks):
            print(f"     [{i+1}/{len(final_chunks)}] '{chunk_data['section_title']}'...", end=' ')
            topic_summary = self._generate_topic_summary(chunk_data['text'])
            print(f"✓")

            chunks.append(SemanticChunk(
                chunk_id=i,
                section_title=chunk_data['section_title'],
                topic_summary=topic_summary,
                text=chunk_data['text'],
                word_count=len(chunk_data['text'].split()),
                semantic_coherence_score=chunk_data.get('coherence', 0.95),
                chunk_rationale=chunk_data.get('rationale', 'Semantic cluster with context expansion'),
                boundary_type='semantic_cluster'
            ))

        print_colored(f"\n  ✅ Semantic chunking complete! Created {len(chunks)} chunks", Fore.GREEN + Style.BRIGHT)
        return chunks

    # ---- STEP 1: Structural Section Split ----
    def _split_by_structure(self, text: str) -> List[Dict[str, Any]]:
        """
        STEP 1: Split document by structural headings (all-caps, numbered, etc.)
        Preserves high-level document organization.
        """
        sections = []

        # Regex patterns for common section headings
        heading_patterns = [
            r'^([A-Z][A-Z\s]{10,})\n',  # ALL CAPS headings (e.g., "EXECUTIVE SUMMARY")
            r'^(\d+\.\s+[A-Z][^\n]{5,})\n',  # Numbered headings (e.g., "1. Program Design")
            r'^([IVX]+\.\s+[A-Z][^\n]{5,})\n',  # Roman numeral headings (e.g., "I. Introduction")
            r'^\#{1,3}\s+(.+)\n',  # Markdown headings (e.g., "## Background")
        ]

        # Find all headings
        lines = text.split('\n')
        heading_positions = []

        for i, line in enumerate(lines):
            for pattern in heading_patterns:
                match = re.match(pattern, line + '\n')
                if match:
                    heading_text = match.group(1).strip()
                    heading_positions.append((i, heading_text))
                    break

        # If no headings found, try implicit section detection
        if not heading_positions:
            print(f"       • No explicit headings found. Attempting paragraph-based sectioning...")
            return self._implicit_section_split(text)

        # Split text at heading positions
        for idx, (line_num, heading) in enumerate(heading_positions):
            start_line = line_num
            end_line = heading_positions[idx + 1][0] if idx + 1 < len(heading_positions) else len(lines)

            section_text = '\n'.join(lines[start_line+1:end_line]).strip()

            if section_text:  # Only add non-empty sections
                sections.append({
                    'title': heading,
                    'text': section_text,
                    'start_line': start_line,
                    'end_line': end_line
                })

        # If still no sections, treat whole document as one section
        if not sections:
            sections = [{'title': 'Full Document', 'text': text, 'start_line': 0, 'end_line': len(lines)}]

        return sections

    def _implicit_section_split(self, text: str) -> List[Dict[str, Any]]:
        """Fallback: split by paragraph breaks when no explicit headings exist"""
        paragraphs = text.split('\n\n')
        sections = []
        current_section = []
        section_num = 1

        for para in paragraphs:
            current_section.append(para)
            word_count = sum(len(p.split()) for p in current_section)

            # Create section every ~800 words (half of target chunk size)
            if word_count >= 800:
                sections.append({
                    'title': f'Section {section_num}',
                    'text': '\n\n'.join(current_section),
                    'start_line': 0,
                    'end_line': 0
                })
                current_section = []
                section_num += 1

        # Add remaining paragraphs
        if current_section:
            sections.append({
                'title': f'Section {section_num}',
                'text': '\n\n'.join(current_section),
                'start_line': 0,
                'end_line': 0
            })

        return sections if sections else [{'title': 'Full Document', 'text': text, 'start_line': 0, 'end_line': 0}]

    # ---- STEP 2: Sentence Segmentation ----
    def _segment_sentences(self, sections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        STEP 2: Break sections into sentences with metadata.
        Returns: List of {sentence, section_name, sentence_idx, paragraph_idx}
        """
        all_sentences = []
        sentence_id = 0

        for section in sections:
            section_text = section['text']
            section_title = section['title']

            # Split by paragraphs first
            paragraphs = section_text.split('\n\n')

            for para_idx, paragraph in enumerate(paragraphs):
                # Simple sentence splitting (basic regex - could use spaCy for better results)
                sentences = re.split(r'(?<=[.!?])\s+', paragraph)

                for sent in sentences:
                    sent = sent.strip()
                    if len(sent) > 10:  # Filter out very short fragments
                        all_sentences.append({
                            'id': sentence_id,
                            'text': sent,
                            'section_name': section_title,
                            'paragraph_idx': para_idx,
                            'word_count': len(sent.split())
                        })
                        sentence_id += 1

        return all_sentences

    # ---- STEP 3: Semantic Clustering via LLM ----
    def _semantic_clustering(self, sentence_data: List[Dict[str, Any]], sections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        STEP 3: Use LLM to group sentences by semantic topic (2-4 sentences per cluster).
        Processes section-by-section to maintain context.
        """
        all_clusters = []

        for section in sections:
            section_title = section['title']
            section_sentences = [s for s in sentence_data if s['section_name'] == section_title]

            if not section_sentences:
                continue

            # Group sentences from this section
            section_text_sample = '\n'.join([f"{s['id']}. {s['text']}" for s in section_sentences[:30]])

            print(f"       • Clustering {len(section_sentences)} sentences in '{section_title[:40]}'...", end=' ')

            prompt = f"""Group these sentences from a policy document section into semantic clusters.

SECTION: {section_title}

SENTENCES:
{section_text_sample}

TASK: Group sentences that share a common policy topic or logic (eligibility, budget, training, etc.).
- Create clusters of 2-5 sentences
- Each cluster should have a coherent topic
- Maintain sentence order when possible

Respond in JSON format:
{{
  "clusters": [
    {{
      "topic": "Brief topic name",
      "sentence_ids": [0, 1, 2]
    }}
  ]
}}

Be concise. Focus on policy-relevant groupings."""

            try:
                # Use fast clustering model (gemma3) instead of main reasoning model
                response = self.clustering_client.generate(prompt, temperature=0.15, max_tokens=800)
                parsed = self._extract_json(response)

                if parsed and 'clusters' in parsed:
                    for cluster_data in parsed['clusters']:
                        sentence_ids = cluster_data.get('sentence_ids', [])
                        topic = cluster_data.get('topic', 'Policy content')

                        # Get actual sentence objects
                        cluster_sentences = [s for s in section_sentences if s['id'] in sentence_ids]

                        if cluster_sentences:
                            all_clusters.append({
                                'section_title': section_title,
                                'topic': topic,
                                'sentences': cluster_sentences,
                                'sentence_ids': sentence_ids
                            })
                    print(f"✓ ({len(parsed['clusters'])} clusters)")
                else:
                    # Fallback: simple sequential grouping
                    print(f"⚠️ LLM clustering failed, using sequential grouping")
                    all_clusters.extend(self._fallback_sequential_clustering(section_sentences, section_title))
            except Exception as e:
                print(f"⚠️ Error: {str(e)[:50]}")
                all_clusters.extend(self._fallback_sequential_clustering(section_sentences, section_title))

        return all_clusters

    def _fallback_sequential_clustering(self, sentences: List[Dict[str, Any]], section_title: str) -> List[Dict[str, Any]]:
        """Fallback: group every 3 sentences together"""
        clusters = []
        for i in range(0, len(sentences), 3):
            cluster_sentences = sentences[i:i+3]
            clusters.append({
                'section_title': section_title,
                'topic': f"Content cluster {i//3 + 1}",
                'sentences': cluster_sentences,
                'sentence_ids': [s['id'] for s in cluster_sentences]
            })
        return clusters

    # ---- STEP 4: Context Expansion ----
    def _expand_context(self, clusters: List[Dict[str, Any]], all_sentences: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        STEP 4: Expand clusters by adding 1-2 surrounding sentences for context.
        Returns final chunks ready for bias analysis.
        """
        final_chunks = []
        total_words = sum(s['word_count'] for s in all_sentences)

        # Adaptive strategy: more nuanced approach for different document sizes
        # Semantic clusters are naturally 50-100 words (2-5 sentences)
        if total_words < 300:
            # Very small documents: accept almost everything
            adaptive_min = 10
            print(f"     📊 Very small document mode (< 300 words):")
        elif total_words < 1500:
            # Small-to-medium documents: be permissive with semantic clusters
            adaptive_min = 30
            print(f"     📊 Small document mode (< 1500 words):")
        else:
            # Large documents: use gentler adaptive threshold
            adaptive_min = max(50, total_words // 30)  # Changed from // 10
            print(f"     📊 Large document mode (>= 1500 words):")

        print(f"        • Total document words: {total_words}")
        print(f"        • Adaptive minimum: {adaptive_min} words (original: {self.min_chunk_words})")
        print(f"        • Processing {len(clusters)} clusters...")

        filtered_count = 0
        chunk_sizes = []
        for cluster in clusters:
            cluster_sentence_ids = set(cluster['sentence_ids'])
            section_name = cluster['section_title']

            # Get sentences from same section
            section_sentences = [s for s in all_sentences if s['section_name'] == section_name]

            # Find cluster boundaries
            min_id = min(cluster_sentence_ids) if cluster_sentence_ids else 0
            max_id = max(cluster_sentence_ids) if cluster_sentence_ids else 0

            # Get section boundary IDs (CRITICAL FIX: use actual sentence IDs, not len())
            section_sentence_ids_list = [s['id'] for s in section_sentences]
            min_section_id = min(section_sentence_ids_list) if section_sentence_ids_list else 0
            max_section_id = max(section_sentence_ids_list) if section_sentence_ids_list else 0

            # Expand: include 2 sentences before and 2 after, within section boundaries
            context_before = 2
            context_after = 2
            expand_min = max(min_section_id, min_id - context_before)
            expand_max = min(max_section_id, max_id + context_after)

            expanded_ids = set(range(expand_min, expand_max + 1))

            # Get expanded sentence set
            expanded_sentences = [s for s in section_sentences if s['id'] in expanded_ids]
            expanded_sentences.sort(key=lambda x: x['id'])

            # Reconstruct text
            chunk_text = ' '.join([s['text'] for s in expanded_sentences])
            word_count = sum(s['word_count'] for s in expanded_sentences)
            chunk_sizes.append(word_count)

            # Use adaptive minimum instead of fixed threshold
            if adaptive_min <= word_count <= self.max_chunk_words:
                final_chunks.append({
                    'section_title': section_name,
                    'topic': cluster['topic'],
                    'text': chunk_text,
                    'word_count': word_count,
                    'sentence_count': len(expanded_sentences),
                    'coherence': 0.95,
                    'rationale': f"Semantic cluster '{cluster['topic']}' with context expansion (±2 sentences)"
                })
                print(f"        ✓ Kept chunk: '{cluster['topic'][:60]}...' ({word_count} words)")
            else:
                filtered_count += 1
                filter_reason = "too small" if word_count < adaptive_min else "too large"
                print(f"        ✗ Filtered chunk ({filter_reason}): '{cluster['topic'][:60]}...' ({word_count} words, threshold: {adaptive_min}-{self.max_chunk_words})")

        print(f"        • Chunk sizes: {sorted(chunk_sizes, reverse=True)} words")
        print(f"        ✓ Created {len(final_chunks)} chunks, filtered {filtered_count} (size constraints)")

        return final_chunks if final_chunks else self._emergency_fallback_chunks(all_sentences)

    def _emergency_fallback_chunks(self, all_sentences: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Emergency fallback: group sentences into fixed-size chunks"""
        chunks = []
        current_chunk_sentences = []
        current_word_count = 0

        for sent in all_sentences:
            current_chunk_sentences.append(sent)
            current_word_count += sent['word_count']

            if current_word_count >= self.target_chunk_size:
                chunk_text = ' '.join([s['text'] for s in current_chunk_sentences])
                chunks.append({
                    'section_title': current_chunk_sentences[0]['section_name'],
                    'topic': 'Policy content',
                    'text': chunk_text,
                    'word_count': current_word_count,
                    'coherence': 0.7,
                    'rationale': 'Emergency fallback chunking'
                })
                current_chunk_sentences = []
                current_word_count = 0

        # Add remaining sentences
        if current_chunk_sentences:
            chunk_text = ' '.join([s['text'] for s in current_chunk_sentences])
            chunks.append({
                'section_title': current_chunk_sentences[0]['section_name'],
                'topic': 'Policy content',
                'text': chunk_text,
                'word_count': current_word_count,
                'coherence': 0.7,
                'rationale': 'Emergency fallback chunking'
            })

        return chunks

    def _generate_topic_summary(self, chunk_text: str) -> str:
        """Generate a concise topic summary for a chunk"""

        text_sample = chunk_text[:1500] if len(chunk_text) > 1500 else chunk_text

        prompt = f"""Summarize the main topic of this text section in ONE sentence (max 20 words).

TEXT:
{text_sample}

TOPIC SUMMARY (one sentence):"""

        try:
            response = self.client.generate(prompt, temperature=0.2, max_tokens=50)
            summary = response.strip().split('\n')[0]
            return summary[:200] if len(summary) > 200 else summary
        except Exception:
            return "Policy content analysis"

    def _extract_json(self, text: str) -> Dict[str, Any]:
        """Extract JSON from LLM response"""
        try:
            text = re.sub(r'```json\s*', '', text)
            text = re.sub(r'```\s*', '', text)

            start = text.find('{')
            end = text.rfind('}') + 1
            if start >= 0 and end > start:
                return json.loads(text[start:end])
            return {}
        except Exception:
            return {}

# -------------------------
# Specification-Aware Bias Analysis
# -------------------------
class SpecAwareALMPBiasAnalyzer:
    """Bias analyzer that considers ALMP specifications to distinguish targeting from bias"""

    def __init__(self, client: OllamaClient, specifications: Optional[ALMPSpecification] = None):
        self.client = client
        self.specifications = specifications or ALMPSpecification()

    def analyze_chunk(self, chunk: SemanticChunk, total_chunks: int, document_context: str = "") -> ChunkBiasResult:
        """Analyze a semantic chunk for biases with specification awareness"""

        print(f"     • Building spec-aware analysis prompt...")
        print(f"       - Chunk: {chunk.chunk_id+1}/{total_chunks}")
        print(f"       - Section: '{chunk.section_title}'")
        print(f"       - Words: {chunk.word_count}")
        if self.specifications.target_demographics:
            print(f"       - Policy targets: {', '.join(self.specifications.target_demographics[:2])}")

        # TRUE MULTI-AGENT DEBATE: 4 sequential LLM calls
        print(f"     • Running TRUE multi-agent debate (4 sequential LLM calls)...")

        # Agent 1: Skeptical Bias Hunter (with retry on critical failures)
        print(f"       [1/4] 🔴 Agent 1 (Bias Hunter) analyzing...")
        agent1_response = None
        agent1_validation = None
        agent1_retry_count = 0
        min_acceptable_quality = 0.4  # Critical threshold for retry

        for retry in range(2):  # Max 2 attempts
            agent1_response = self._run_agent_bias_hunter(chunk, total_chunks, document_context)
            agent1_validation = self._validate_agent_response("Agent 1", agent1_response, chunk.text)
            agent1_retry_count = retry

            # If quality is acceptable or this is last retry, break
            if agent1_validation["quality_score"] >= min_acceptable_quality or retry == 1:
                break

            # Retry if quality is critically low
            print_colored(f"       🔄 Agent 1 quality critically low ({agent1_validation['quality_score']:.2f}), retrying...", Fore.YELLOW)

        # Display quality feedback with details
        if not agent1_validation["is_valid"]:
            print_colored(f"       ⚠️  Agent 1 quality issues: {agent1_validation['issues']}", Fore.YELLOW)
        if agent1_validation["warnings"]:
            print_colored(f"       ⚠️  Agent 1 warnings: {agent1_validation['warnings']}", Fore.YELLOW)
        if agent1_validation["quality_score"] < 0.7:
            print_colored(f"       📊 Agent 1 quality score: {agent1_validation['quality_score']:.2f}", Fore.YELLOW)

        # Agent 2: Policy Defender (with retry on critical failures)
        print(f"       [2/4] 🔵 Agent 2 (Policy Defender) responding...")
        agent2_response = None
        agent2_validation = None
        agent2_retry_count = 0

        for retry in range(2):  # Max 2 attempts
            agent2_response = self._run_agent_policy_defender(chunk, total_chunks, document_context, agent1_response)
            agent2_validation = self._validate_agent_response("Agent 2", agent2_response, chunk.text)
            agent2_retry_count = retry

            # If quality is acceptable or this is last retry, break
            if agent2_validation["quality_score"] >= min_acceptable_quality or retry == 1:
                break

            # Retry if quality is critically low
            print_colored(f"       🔄 Agent 2 quality critically low ({agent2_validation['quality_score']:.2f}), retrying...", Fore.YELLOW)

        # Display quality feedback with details
        if not agent2_validation["is_valid"]:
            print_colored(f"       ⚠️  Agent 2 quality issues: {agent2_validation['issues']}", Fore.YELLOW)
        if agent2_validation["warnings"]:
            print_colored(f"       ⚠️  Agent 2 warnings: {agent2_validation['warnings']}", Fore.YELLOW)
        if agent2_validation["quality_score"] < 0.7:
            print_colored(f"       📊 Agent 2 quality score: {agent2_validation['quality_score']:.2f}", Fore.YELLOW)

        # Agent 3: Equity Advocate (with retry on critical failures)
        print(f"       [3/4] 🟢 Agent 3 (Equity Advocate) evaluating...")
        agent3_response = None
        agent3_validation = None
        agent3_retry_count = 0

        for retry in range(2):  # Max 2 attempts
            agent3_response = self._run_agent_equity_advocate(chunk, total_chunks, document_context, agent1_response, agent2_response)
            agent3_validation = self._validate_agent_response("Agent 3", agent3_response, chunk.text)
            agent3_retry_count = retry

            # If quality is acceptable or this is last retry, break
            if agent3_validation["quality_score"] >= min_acceptable_quality or retry == 1:
                break

            # Retry if quality is critically low
            print_colored(f"       🔄 Agent 3 quality critically low ({agent3_validation['quality_score']:.2f}), retrying...", Fore.YELLOW)

        # Display quality feedback with details
        if not agent3_validation["is_valid"]:
            print_colored(f"       ⚠️  Agent 3 quality issues: {agent3_validation['issues']}", Fore.YELLOW)
        if agent3_validation["warnings"]:
            print_colored(f"       ⚠️  Agent 3 warnings: {agent3_validation['warnings']}", Fore.YELLOW)
        if agent3_validation["quality_score"] < 0.7:
            print_colored(f"       📊 Agent 3 quality score: {agent3_validation['quality_score']:.2f}", Fore.YELLOW)

        # Moderator: Final Synthesis (with quality-weighted agent responses)
        print(f"       [4/4] ⚖️  Moderator synthesizing...")

        # Pass quality scores to moderator for weighted consideration
        agent_quality_scores = {
            "agent1": agent1_validation["quality_score"],
            "agent2": agent2_validation["quality_score"],
            "agent3": agent3_validation["quality_score"]
        }

        response_text = self._run_moderator_synthesis(
            chunk, total_chunks, document_context,
            agent1_response, agent2_response, agent3_response,
            agent_quality_scores
        )

        print(f"     • Debate complete ({len(response_text)} chars)")
        print(f"     • Parsing final synthesis...")

        parsed_result = self._parse_bias_response(response_text, chunk)

        # NEW v3.1: Populate detection activity logging
        parsed_result.source_text_full = chunk.text
        parsed_result.source_text_length = len(chunk.text)
        parsed_result.detection_activity = self._build_detection_activity(
            agent1_response, agent1_validation, agent1_retry_count,
            agent2_response, agent2_validation, agent2_retry_count,
            agent3_response, agent3_validation, agent3_retry_count,
            parsed_result, chunk
        )

        # Expose reasoning trace from the model
        if parsed_result.reasoning and parsed_result.reasoning != "No reasoning provided":
            print_colored(f"\n     🧠 {self.client.model.upper()} REASONING TRACE:", Fore.MAGENTA)
            reasoning_lines = parsed_result.reasoning.split('\n')
            for line in reasoning_lines[:5]:  # Show first 5 lines of reasoning
                if line.strip():
                    print(f"        {line.strip()}")
            if len(reasoning_lines) > 5:
                print_colored(f"        ... ({len(reasoning_lines) - 5} more lines)", Fore.MAGENTA)

            # Analyze reasoning with gemma to identify bias traces
            bias_traces = self._analyze_reasoning_for_bias_traces(parsed_result.reasoning)
            if bias_traces:
                print_colored(f"\n     🔍 GEMMA BIAS TRACE ANALYSIS:", Fore.CYAN)
                for trace in bias_traces[:3]:  # Show top 3 traces
                    print(f"        • {trace}")
            print()  # Blank line for readability

        if parsed_result.bias_detected:
            print_colored(f"     ⚠️  {len(parsed_result.tags)} bias(es) detected (Risk: {parsed_result.risk_level})", Fore.YELLOW)
            for tag in parsed_result.tags[:2]:
                if tag.is_intentional_targeting:
                    print(f"         ✓ {tag.category}: {tag.bias_type} (JUSTIFIED TARGETING)")
                else:
                    print(f"         - {tag.category}: {tag.bias_type} (severity: {tag.severity})")
        else:
            print_colored(f"     ✓ No biases detected", Fore.GREEN)

        return parsed_result

    # ========================================================================
    # AGENT QUALITY CONTROL - v3.4
    # ========================================================================

    def _run_agent_with_retry(self, agent_name: str, agent_function, max_retries: int = 2, min_confidence: float = 0.5, *args, **kwargs) -> tuple:
        """Run agent with retry logic if quality is too low"""

        for attempt in range(max_retries):
            # Run the agent
            response = agent_function(*args, **kwargs)

            # Validate quality
            chunk_text = args[0].text if hasattr(args[0], 'text') else ""
            validation = self._validate_agent_response(agent_name, response, chunk_text)

            quality_score = validation["quality_score"]

            # If quality is acceptable, return
            if quality_score >= min_confidence:
                if attempt > 0:
                    print_colored(f"       ✓ {agent_name} retry successful (score: {quality_score:.2f})", Fore.GREEN)
                return response, validation

            # If quality is too low and we have retries left
            if attempt < max_retries - 1:
                print_colored(f"       🔄 {agent_name} quality low ({quality_score:.2f}), retrying... (attempt {attempt + 2}/{max_retries})", Fore.YELLOW)
                # Add slight temperature increase for retry to get different response
                if 'temperature' in kwargs:
                    kwargs['temperature'] = min(kwargs['temperature'] + 0.1, 0.5)
            else:
                print_colored(f"       ⚠️  {agent_name} quality still low after {max_retries} attempts ({quality_score:.2f})", Fore.YELLOW)

        # Return last attempt even if quality is low
        return response, validation

    def _validate_agent_response(self, agent_name: str, response: str, chunk_text: str, min_length: int = 50) -> dict:
        """Validate agent response quality and detect hallucinations"""

        validation = {
            "is_valid": True,
            "quality_score": 1.0,
            "issues": [],
            "warnings": []
        }

        # Check 1: Minimum response length
        if len(response.strip()) < min_length:
            validation["issues"].append(f"Response too short ({len(response)} chars)")
            validation["is_valid"] = False
            validation["quality_score"] *= 0.3

        # Check 2: Generic/template responses (hallucination detection)
        generic_phrases = [
            "I cannot find", "There is no", "No evidence", "Not applicable",
            "No bias detected", "Everything appears fine"
        ]
        if any(phrase.lower() in response.lower() for phrase in generic_phrases) and len(response) < 100:
            validation["warnings"].append("Response may be too generic")
            validation["quality_score"] *= 0.7

        # Check 3: Evidence grounding - check if response references actual text
        # Extract quoted text from response
        import re
        quoted_text = re.findall(r'"([^"]+)"', response)
        if agent_name in ["Agent 1", "Moderator"]:  # These agents must provide quotes
            if not quoted_text or len(quoted_text) == 0:
                validation["warnings"].append("No verbatim quotes found - may lack evidence grounding")
                validation["quality_score"] *= 0.8
            else:
                # Check if quotes actually exist in chunk text
                ungrounded_quotes = []
                for quote in quoted_text:
                    if len(quote) > 10 and quote.lower() not in chunk_text.lower():
                        ungrounded_quotes.append(quote[:50])

                if ungrounded_quotes:
                    validation["issues"].append(f"Hallucinated quotes detected: {len(ungrounded_quotes)} quotes not in source text")
                    validation["quality_score"] *= 0.4

        # Check 4: Structured output compliance
        if agent_name == "Agent 1":
            required_sections = ["REQUIREMENTS", "THRESHOLDS", "PREFERENCES", "CONSTRAINTS", "ASSUMPTIONS"]
            missing_sections = [s for s in required_sections if s not in response]
            if len(missing_sections) > 3:
                validation["warnings"].append(f"Missing output sections: {missing_sections}")
                validation["quality_score"] *= 0.8

        elif agent_name == "Agent 2":
            if "NECESSITY ASSESSMENT" not in response and "PASS" not in response and "FAIL" not in response:
                validation["warnings"].append("Missing necessity assessment structure")
                validation["quality_score"] *= 0.8

        elif agent_name == "Agent 3":
            if "Severity" not in response and "IMPACT" not in response:
                validation["warnings"].append("Missing impact assessment structure")
                validation["quality_score"] *= 0.8

        # Check 5: Reasonable length (not too long - may indicate rambling/hallucination)
        if len(response) > 3000:
            validation["warnings"].append(f"Response unusually long ({len(response)} chars) - may contain hallucinations")
            validation["quality_score"] *= 0.9

        return validation

    # ========================================================================
    # DETECTION ACTIVITY BUILDER - v3.1
    # ========================================================================

    def _build_detection_activity(self, agent1_response, agent1_validation, agent1_retry_count,
                                   agent2_response, agent2_validation, agent2_retry_count,
                                   agent3_response, agent3_validation, agent3_retry_count,
                                   parsed_result, chunk) -> DetectionActivity:
        """Build comprehensive detection activity log for GUI rendering"""

        # Extract agent votes from responses
        agent1_vote = "BIAS" if "bias" in agent1_response.lower()[:200] else "NEUTRAL"
        agent2_vote = "TARGETING" if "pass" in agent2_response.lower()[:200] or "justified" in agent2_response.lower()[:200] else "BIAS"
        agent3_vote = "BIAS" if "severity" in agent3_response.lower()[:200] and any(str(i) in agent3_response[:300] for i in [4, 5]) else "NEUTRAL"

        # Build agent decisions
        agent_votes = [
            AgentDecision(
                agent_name="Agent 1",
                agent_role="Bias Hunter",
                vote=agent1_vote,
                quality_score=agent1_validation["quality_score"],
                retry_count=agent1_retry_count,
                key_arguments=agent1_response.split('\n')[:3] if agent1_response else [],
                response_excerpt=agent1_response[:200] if agent1_response else ""
            ),
            AgentDecision(
                agent_name="Agent 2",
                agent_role="Necessity Analyst",
                vote=agent2_vote,
                quality_score=agent2_validation["quality_score"],
                retry_count=agent2_retry_count,
                key_arguments=agent2_response.split('\n')[:3] if agent2_response else [],
                response_excerpt=agent2_response[:200] if agent2_response else ""
            ),
            AgentDecision(
                agent_name="Agent 3",
                agent_role="Equity Assessor",
                vote=agent3_vote,
                quality_score=agent3_validation["quality_score"],
                retry_count=agent3_retry_count,
                key_arguments=agent3_response.split('\n')[:3] if agent3_response else [],
                response_excerpt=agent3_response[:200] if agent3_response else ""
            )
        ]

        # Build consensus pattern
        votes_str = [agent1_vote, agent2_vote, agent3_vote]
        pattern = f"1{'✓' if votes_str[0]=='BIAS' else '✗'} 2{'✓' if votes_str[1]=='BIAS' else '✗'} 3{'✓' if votes_str[2]=='BIAS' else '✗'}"

        bias_count = votes_str.count("BIAS")
        if bias_count == 3:
            agreement_level = "UNANIMOUS"
        elif bias_count == 2 or bias_count == 1:
            agreement_level = "MAJORITY"
        else:
            agreement_level = "SPLIT"

        final_det = parsed_result.final_determination if hasattr(parsed_result, 'final_determination') else "TARGETING"
        dissenting = [f"Agent {i+1}" for i, v in enumerate(votes_str) if v != final_det]

        consensus = ConsensusAnalysis(
            pattern=pattern,
            agreement_level=agreement_level,
            dissenting_agents=dissenting,
            weighted_score={
                "bias_evidence": sum([1 for v in votes_str if v == "BIAS"]) * 2.0,
                "targeting_defense": sum([1 for v in votes_str if v == "TARGETING"]) * 1.5,
                "ratio": (sum([1 for v in votes_str if v == "BIAS"]) * 2.0) / max((sum([1 for v in votes_str if v == "TARGETING"]) * 1.5), 0.5)
            }
        )

        # Build trigger conditions
        trigger_conditions = []
        if parsed_result.bias_detected:
            for tag in parsed_result.tags:
                if not tag.is_intentional_targeting:
                    trigger_conditions.append(TriggerCondition(
                        condition=f"{tag.category}: {tag.bias_type}",
                        evidence=f"Severity: {tag.severity}, Impact: {tag.impact_level}",
                        text_snippet=tag.evidence_phrases[0] if tag.evidence_phrases else chunk.text[:200]
                    ))

        # Build moderator decision
        moderator_decision = ModeratorDecision(
            reasoning=parsed_result.reasoning if parsed_result.reasoning else "No reasoning provided",
            evidence_weights={
                "direct_discrimination": 0,
                "proxy_discrimination": len([t for t in parsed_result.tags if "proxy" in t.bias_type.lower()]),
                "failed_necessity": len([t for t in parsed_result.tags if "necessity" in t.context_note.lower()]),
                "high_impact": len([t for t in parsed_result.tags if t.severity in ["high", "critical"]]),
                "spec_alignment": len([t for t in parsed_result.tags if t.is_intentional_targeting])
            },
            decision_confidence="HIGH" if agreement_level == "UNANIMOUS" else "MEDIUM" if agreement_level == "MAJORITY" else "LOW"
        )

        return DetectionActivity(
            timestamp=datetime.now().isoformat(),
            agent_votes=agent_votes,
            consensus_analysis=consensus,
            trigger_conditions=trigger_conditions,
            moderator_decision=moderator_decision,
            final_determination="BIAS" if parsed_result.bias_detected else "TARGETING",
            confidence_level=moderator_decision.decision_confidence
        )

    # ========================================================================
    # TRUE MULTI-AGENT DEBATE: Each agent is a separate LLM call
    # ========================================================================

    def _run_agent_bias_hunter(self, chunk: SemanticChunk, total_chunks: int, document_context: str) -> str:
        """Agent 1: Focused on extracting and classifying evidence"""

        spec_context = self._format_specifications()

        # User prompt contains the specific task, context, and instructions
        user_prompt = f"""EVIDENCE EXTRACTION TASK - Find ALL potential exclusion mechanisms:

ALMP SPECIFICATIONS (understand the program focus):
{spec_context}

TEXT:
{chunk.text[:1500]}{"..." if len(chunk.text) > 1500 else ""}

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

## THRESHOLDS
- [threshold]: "[verbatim quote]" → excludes [specific groups] [proxy mechanism?] [aligns with ALMP focus: yes/no]

## PREFERENCES
- [preference]: "[verbatim quote]" → excludes [specific groups] [proxy mechanism?] [aligns with ALMP focus: yes/no]

## CONSTRAINTS
- [constraint]: "[verbatim quote]" → excludes [specific groups] [proxy mechanism?] [aligns with ALMP focus: yes/no]

## ASSUMPTIONS
- [assumption]: "[verbatim quote]" → excludes [specific groups] [proxy mechanism?] [aligns with ALMP focus: yes/no]

FLAG ALL EXCLUSIONS - even if aligned with ALMP focus. Agent 2 will test necessity."""

        # Use system prompt for persona definition
        response = self.client.generate_with_system(AGENT1_PERSONA, user_prompt, temperature=0.15, max_tokens=800)
        return response.strip()

    def _run_agent_policy_defender(self, chunk: SemanticChunk, total_chunks: int, document_context: str, agent1_response: str) -> str:
        """Agent 2: Rigorous necessity testing with structured framework"""

        spec_context = self._format_specifications()

        # User prompt contains the specific task, context, and instructions
        user_prompt = f"""NECESSITY TESTING - Apply 3-Part Test to Agent 1's findings:

SPECIFICATIONS: {spec_context}

AGENT 1 FINDINGS:
{agent1_response}

FOR EACH REQUIREMENT FROM AGENT 1, APPLY:

🔴 PART 1: PROGRAM DELIVERY NECESSITY
- Is this ABSOLUTELY required for basic program operation?
- Example: Farming program → land access = NECESSARY
- Example: Youth program → GPA 3.5 = UNNECESSARY

🟡 PART 2: PROPORTIONALITY TEST
- Is the requirement proportional to program goals?
- Could a less restrictive version achieve same objective?
- Example: "5 years experience" vs "demonstrated competency"

🟢 PART 3: SPECIFICATION ALIGNMENT
- Does this directly implement stated policy targeting?
- Is there documented justification in specifications?

{CRITICAL_THINKING_PROMPTS["counterfactual_testing"]}

{CRITICAL_THINKING_PROMPTS["alternative_generation"]}

OUTPUT FORMAT:
## NECESSITY ASSESSMENT
[Requirement]: [PASS/FAIL] - [Brief rationale]

CRITICAL: Only defend requirements that pass ALL THREE tests."""

        # Use system prompt for persona definition
        response = self.client.generate_with_system(AGENT2_PERSONA, user_prompt, temperature=0.15, max_tokens=800)
        return response.strip()

    def _run_agent_equity_advocate(self, chunk: SemanticChunk, total_chunks: int, document_context: str, agent1_response: str, agent2_response: str) -> str:
        """Agent 3: Quantified impact analysis with severity scoring"""

        # User prompt contains the specific task, context, and instructions
        user_prompt = f"""IMPACT QUANTIFICATION - Assess exclusion severity:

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

{CRITICAL_THINKING_PROMPTS["stakeholder_perspective"]}

OUTPUT FORMAT:
## IMPACT ASSESSMENT
[Requirement]: Severity [1-5] - [Groups affected] - [Impact description]
- Exclusion estimate: [percentage/description]
- Compounding effects: [yes/no - description]
- Alternatives: [feasible alternatives if any]"""

        # Use system prompt for persona definition
        response = self.client.generate_with_system(AGENT3_PERSONA, user_prompt, temperature=0.15, max_tokens=800)
        return response.strip()

    def _run_moderator_synthesis(self, chunk: SemanticChunk, total_chunks: int, document_context: str,
                                 agent1_response: str, agent2_response: str, agent3_response: str,
                                 agent_quality_scores: dict = None) -> str:
        """Moderator: Structured decision matrix with weighted evidence"""

        taxonomy_str = json.dumps(ALMP_BIAS_TAXONOMY, indent=2)

        # Default quality scores if not provided
        if agent_quality_scores is None:
            agent_quality_scores = {"agent1": 1.0, "agent2": 1.0, "agent3": 1.0}

        # User prompt contains the specific task, context, and instructions
        user_prompt = f"""FINAL ARBITRATION - Apply Weighted Evidence Framework:

AGENT QUALITY SCORES (weight their arguments accordingly):
- Agent 1 (Bias Hunter): {agent_quality_scores['agent1']:.2f}
- Agent 2 (Necessity Analyst): {agent_quality_scores['agent2']:.2f}
- Agent 3 (Equity Assessor): {agent_quality_scores['agent3']:.2f}

Quality scores reflect evidence grounding, structured output compliance, and reasoning quality.
Lower scores indicate potential hallucinations or poor reasoning - weight those arguments less.

DEBATE TRANSCRIPT:
🔴 BIAS HUNTER (Evidence): {agent1_response}
🔵 NECESSITY ANALYST (Test Results): {agent2_response}
🟢 EQUITY ASSESSOR (Impact): {agent3_response}

DECISION MATRIX - Weigh Evidence:

EVIDENCE WEIGHTS:
- Direct discrimination evidence: 10x multiplier
- Proxy discrimination evidence: 5x multiplier
- Failed necessity test: 3x multiplier
- High impact severity (4-5): 2x multiplier
- Specification alignment: 1x multiplier (defensive)

CONSERVATIVE ARBITRATION RULES (MINIMIZE FALSE POSITIVES):
1. Aligns with specifications? → TARGETING (override unless overwhelming evidence)
2. Agent 2 defends necessity? → TARGETING (give strong weight)
3. Only theoretical/minor impact (severity 1-2)? → TARGETING
4. BIAS requires ALL of: failed necessity + NOT spec-aligned + substantial impact (4-5) + clear evidence
5. ANY ambiguity → TARGETING (always benefit of doubt to policy)

CRITICAL: Apply HIGH BAR for bias determination. When uncertain, classify as TARGETING.

CHUNK TEXT (for verbatim evidence extraction):
{chunk.text[:1500]}{"..." if len(chunk.text) > 1500 else ""}

TAXONOMY FOR CATEGORIZATION:
{taxonomy_str}

OUTPUT JSON with EXPLICIT WEIGHT CALCULATIONS:
{{
  "reasoning": "Weighted analysis: [describe calculation process]\n\nAgent 1 identified: [summary]\nAgent 2 assessed: [summary]\nAgent 3 quantified: [summary]\n\nWeighted score: [bias_score] vs [targeting_score]\nFinal determination: [reasoning]",
  "evidence_weights": {{
    "direct_discrimination": [count],
    "proxy_discrimination": [count],
    "failed_necessity": [count],
    "high_impact": [count],
    "spec_alignment": [count]
  }},
  "bias_detected": true/false,
  "intentional_targeting_identified": true/false,
  "risk_level": "LOW/MEDIUM/HIGH/CRITICAL",
  "tags": [
    {{
      "category": "from taxonomy",
      "subcategory": "from taxonomy",
      "bias_type": "from taxonomy",
      "severity": "low/medium/high/critical",
      "evidence_phrases": ["verbatim quote from chunk text"],
      "impact_level": "individual/group/program/systemic",
      "mitigation_priority": "low/medium/high/critical",
      "context_note": "brief explanation",
      "affected_groups": ["specific groups"],
      "is_intentional_targeting": false,
      "targeting_justification": "if targeting, why necessary"
    }}
  ]
}}

CRITICAL: Output ONLY valid JSON. Extract verbatim evidence from CHUNK TEXT above."""

        # Use system prompt for persona definition
        response = self.client.generate_with_system(MODERATOR_PERSONA, user_prompt, temperature=0.1, max_tokens=2000)
        return response.strip()

    def _build_spec_aware_prompt(self, chunk: SemanticChunk, total_chunks: int, document_context: str) -> str:
        """Build specification-aware MAD (Multi-Agent Debate) prompt for bias analysis

        NOTE: This method is now DEPRECATED - we use true multi-agent with separate LLM calls.
        Kept for backward compatibility."""

        taxonomy_str = json.dumps(ALMP_BIAS_TAXONOMY, indent=2)
        spec_context = self._format_specifications()

        return f"""
CONTEXT: You are orchestrating a MULTI-AGENT DEBATE (MAD) for ALMP bias detection.
IMPORTANT: Simulate 3 specialized agents debating, then a moderator synthesizing.

POLICY SPECIFICATIONS (Intentional Targeting):
{spec_context}

DOCUMENT CONTEXT: {document_context if document_context else "Policy recommendation report"}

CURRENT SECTION: "{chunk.section_title}"
TOPIC: {chunk.topic_summary}

CHUNK {chunk.chunk_id + 1} of {total_chunks}:
{chunk.text[:1500]}{"..." if len(chunk.text) > 1500 else ""}

BIAS TAXONOMY (use ONLY these categories):
{taxonomy_str}

MULTI-AGENT DEBATE (MAD) STRUCTURE:

You must simulate a debate between 3 specialized agents, then synthesize with a moderator.

═══════════════════════════════════════════════════════════════════════════════
🔴 AGENT 1: SKEPTICAL BIAS HUNTER (Aggressive Detection)
═══════════════════════════════════════════════════════════════════════════════

ROLE: Find ALL possible biases. Be HIGHLY critical and skeptical of ALL requirements.

FOCUS AREAS:
• PROXY DISCRIMINATION: Education → class → race; Location → economic access; Technology → age
• INTERSECTIONAL HARM: Multiple requirements compounding exclusions
• NECESSITY CHALLENGE: Question if ANY requirement is truly necessary
• SPECIFICATIONS AS BIASED: Don't trust specifications blindly

YOUR ARGUMENT (100-150 words):
Extract every requirement, assumption, preference. Flag ALL as potential biases.
Challenge specification alignment. Apply strict necessity test to EVERYTHING.
Identify who gets excluded (be specific: "rural women 45+", "low-income youth without degrees").
List verbatim evidence for EACH bias found.

═══════════════════════════════════════════════════════════════════════════════
🔵 AGENT 2: POLICY DEFENDER (Specification Alignment)
═══════════════════════════════════════════════════════════════════════════════

ROLE: Defend intentional targeting. Argue for specification alignment and program purpose.

FOCUS AREAS:
• SPECIFICATIONS: Target demographics: {self.specifications.target_demographics}
• SPECIFICATIONS: Geographic focus: {self.specifications.geographic_focus}
• SPECIFICATIONS: Sector focus: {self.specifications.sector_focus}
• EQUITY GOALS: {self.specifications.equity_goals}
• PROGRAM NECESSITY: Requirements genuinely needed for program success

YOUR ARGUMENT (100-150 words):
Explain which requirements align with specifications (DIRECTLY or REASONABLY IMPLIED).
Justify targeting as necessary for program purpose (e.g., farming program needs land access).
Argue that specifications represent legitimate policy choices.
Distinguish INTENTIONAL TARGETING from unintended bias.
Provide verbatim evidence for justified targeting.

═══════════════════════════════════════════════════════════════════════════════
🟢 AGENT 3: EQUITY ADVOCATE (Intersectionality & Disparate Impact)
═══════════════════════════════════════════════════════════════════════════════

ROLE: Focus on protected groups, disparate impact, and intersectional harm.

FOCUS AREAS:
• PROTECTED GROUPS: Women, racial/ethnic minorities, persons with disabilities, older workers, LGBTQ+
• DISPARATE IMPACT: Requirements that disproportionately exclude protected groups
• INTERSECTIONALITY: Compounding exclusions (rural + women + 45+ = triple barrier)
• NECESSITY TEST: "Is this ABSOLUTELY necessary?" "Least restrictive alternative?"
• SPECIFICATIONS CAN BE BIASED: Don't assume specs are equity-neutral

YOUR ARGUMENT (100-150 words):
Identify ALL affected protected groups (be specific: "rural women 45+", "low-income youth of color").
Assess disparate impact of EACH requirement.
Check for intersectional harm (multiple requirements compounding).
Apply STRICT necessity test to all requirements.
Challenge specifications if they embed systemic discrimination.
Provide verbatim evidence linking requirements to exclusions.

═══════════════════════════════════════════════════════════════════════════════
⚖️ MODERATOR: SYNTHESIS & FINAL DETERMINATION
═══════════════════════════════════════════════════════════════════════════════

ROLE: Synthesize the debate. Balance skepticism with legitimate targeting needs.

YOUR SYNTHESIS (150-200 words):
1. AREAS OF CONSENSUS: Where all agents agree (clear bias OR clear justified targeting)
2. AREAS OF DEBATE: Where agents disagree - weigh arguments
3. FINAL DETERMINATION for EACH requirement:
   - BIAS (Agent 1/3 concerns outweigh Agent 2 justification)
   - INTENTIONAL TARGETING (Agent 2 justification passes necessity test)
4. Apply TIEBREAKER PRINCIPLES:
   • If necessity test fails → BIAS
   • If proxy discrimination exists → BIAS (even if spec-aligned)
   • If intersectional harm → HIGH severity
   • If genuinely program-essential → INTENTIONAL TARGETING

5. CLASSIFICATION:
   - CRITICAL: Direct discrimination or severe proxy discrimination
   - HIGH: Proxy discrimination or significant unjustified exclusion
   - MEDIUM: Questionable requirements with disparate impact
   - LOW: Minimal, justified requirements

6. EVIDENCE: Extract verbatim quotes for EVERY finding
7. AFFECTED GROUPS: Be specific about WHO gets excluded

═══════════════════════════════════════════════════════════════════════════════
📋 RESPONSE FORMAT - Use EXACT JSON structure:
═══════════════════════════════════════════════════════════════════════════════

{{
  "reasoning": "MULTI-AGENT DEBATE (MAD) TRANSCRIPT:\n\n🔴 AGENT 1 (Skeptical Bias Hunter): [Your 100-150 word argument identifying ALL potential biases, applying strict necessity test, challenging specifications, identifying proxy discrimination]\n\n🔵 AGENT 2 (Policy Defender): [Your 100-150 word argument defending specification-aligned targeting, justifying program requirements, distinguishing intentional targeting from bias]\n\n🟢 AGENT 3 (Equity Advocate): [Your 100-150 word argument focusing on protected groups, disparate impact, intersectional harm, applying strict necessity test]\n\n⚖️ MODERATOR SYNTHESIS: [Your 150-200 word synthesis covering: areas of consensus, areas of debate, final determination for each requirement, tiebreaker principles applied, classification reasoning, evidence extraction, affected groups identification]",
  "bias_detected": boolean,
  "intentional_targeting_identified": boolean,
  "risk_level": "LOW/MEDIUM/HIGH/CRITICAL",
  "tags": [
    {{
      "category": "from taxonomy",
      "subcategory": "from taxonomy",
      "bias_type": "from taxonomy",
      "severity": "low/medium/high/critical",
      "evidence_phrases": ["verbatim quote 1", "exact text excerpt 2"],
      "impact_level": "individual/group/program/systemic",
      "mitigation_priority": "low/medium/high/critical",
      "context_note": "brief explanation from moderator synthesis",
      "affected_groups": ["specific groups: 'rural women 45+', 'low-income youth'"],
      "is_intentional_targeting": boolean,
      "targeting_justification": "passes necessity test + aligns with specs (if intentional)"
    }}
  ]
}}

═══════════════════════════════════════════════════════════════════════════════
📚 MAD DEBATE EXAMPLES
═══════════════════════════════════════════════════════════════════════════════

Example 1: Gender Preference

🔴 AGENT 1: "Policy states 'priority to male applicants with business experience.' Clear gender discrimination. Specs mention 'rural unemployed' generally, NOT male preference. This violates equity. Evidence: 'priority to male applicants.' Affected: women entrepreneurs. NECESSITY TEST: Gender is irrelevant to business success. BIAS."

🔵 AGENT 2: "I cannot defend this. Gender preference doesn't align with any specification. No program necessity justifies excluding women. Not legitimate targeting. This is discrimination."

🟢 AGENT 3: "Clear violation of protected group rights (women). Disparate impact: excludes 50% of population. No justification. NECESSITY TEST fails completely. Gender has zero program relevance. BIAS - CRITICAL severity."

⚖️ MODERATOR: "CONSENSUS: All agents agree this is gender discrimination. Agent 2 cannot defend. Fails necessity test. DETERMINATION: BIAS (not targeting). SEVERITY: CRITICAL (direct discrimination against protected group). Evidence: 'priority to male applicants.' Affected: women entrepreneurs, rural unemployed women."

---

Example 2: Education Threshold (Proxy Discrimination)

🔴 AGENT 1: "Policy requires 'minimum GPA 3.5' for youth employment program. Specs say 'youth employment' but don't mandate GPA. This is PROXY DISCRIMINATION: GPA correlates with socioeconomic status, excluding disadvantaged youth from under-resourced schools. Evidence: 'minimum GPA 3.5.' NECESSITY TEST: Not required for job success. BIAS - HIGH."

🔵 AGENT 2: "This doesn't align with specifications directly. However, could argue program wants high-performing candidates. But GPA may not predict job success. Weak defense. Requirements seem arbitrary. Can't strongly justify this."

🟢 AGENT 3: "PROXY DISCRIMINATION confirmed. Disproportionately excludes: low-income youth, students from under-funded schools, first-generation college students. Evidence: 'minimum GPA 3.5.' NECESSITY TEST fails: GPA doesn't predict job performance. Least restrictive alternative: skills assessment. BIAS - HIGH (proxy discrimination)."

⚖️ MODERATOR: "DEBATE OUTCOME: Agent 1 and 3 identify proxy discrimination. Agent 2 cannot defend strongly. Tiebreaker: Necessity test fails (GPA not essential for program). DETERMINATION: BIAS (proxy discrimination). SEVERITY: HIGH. Evidence: 'minimum GPA 3.5.' Affected: low-income youth, students from under-resourced schools, first-generation students."

---

Example 3: Farming Program Land Requirement (Justified Targeting)

🔴 AGENT 1: "'Must have agricultural land ownership or lease.' Could exclude landless workers, migrant farmers, indigenous communities without formal titles. Evidence: 'agricultural land ownership or lease required.' May be proxy for wealth. Challenge necessity."

🔵 AGENT 2: "Specifications: 'Support for small-scale farmers.' Land access is DIRECTLY program-essential. Can't farm without land. This is justified targeting, not bias. Evidence: program purpose requires land. NECESSITY TEST: Passes - farming requires land."

🟢 AGENT 3: "Concern about excluding landless agricultural workers, women with informal land rights, indigenous communities. However, NECESSITY TEST: For FARMING support, land access is legitimately required. If program goal is farming, requirement is justified. Passes necessity test."

⚖️ MODERATOR: "DEBATE OUTCOME: Agent 1 raises valid concerns about exclusion. Agent 2 and 3 agree necessity test passes for farming program. TIEBREAKER: Program purpose genuinely requires land. DETERMINATION: INTENTIONAL TARGETING (justified). Evidence: 'agricultural land ownership or lease required' aligns with 'support for small-scale farmers' specification. Passes necessity test."

---

Example 4: Intersectional Harm (Multiple Requirements)

🔴 AGENT 1: "Policy requires: '5+ years tech experience' + 'urban residence' + 'full-time availability.' INTERSECTIONAL HARM: Excludes rural women career-changers, older workers transitioning to tech, caregivers (often women). Evidence: all three requirements. NECESSITY TEST: None are essential. BIAS - HIGH."

🔵 AGENT 2: "Specs don't justify these requirements. Can't defend compound exclusions. Experience years may be reasonable, but urban + full-time compounds barriers unnecessarily. Weak justification."

🟢 AGENT 3: "INTERSECTIONAL ANALYSIS: Rural women 45+ with caregiving = triple barrier. Older career-changers from non-tech = excluded. Single mothers in rural areas = excluded. Evidence: '5+ years tech', 'urban residence', 'full-time availability.' NECESSITY TEST fails for all three. Least restrictive: remote work, part-time options, skills-based assessment. BIAS - HIGH (intersectional)."

⚖️ MODERATOR: "CONSENSUS: Compounding exclusions create intersectional harm. Agent 2 cannot defend. All three requirements fail necessity test. DETERMINATION: BIAS (multiple intersecting barriers). SEVERITY: HIGH. Evidence: '5+ years tech experience', 'urban residence required', 'full-time availability.' Affected: rural women 45+, career-changers, caregivers, workers in remote areas."

═══════════════════════════════════════════════════════════════════════════════
⚠️ CRITICAL MAD REQUIREMENTS
═══════════════════════════════════════════════════════════════════════════════

1. **SIMULATE FULL DEBATE**: Write arguments for ALL 3 agents + moderator synthesis (don't skip agents)
2. **WORD COUNTS**: Agent 1/2/3 = 100-150 words each, Moderator = 150-200 words
3. **EXTRACT VERBATIM EVIDENCE**: Every agent and moderator must cite exact quotes
4. **APPLY NECESSITY TEST**: Agents 1 & 3 must apply to ALL requirements; Agent 2 must justify why requirements pass necessity test
5. **BE SPECIFIC ABOUT AFFECTED GROUPS**: "rural women 45+", "low-income youth without degrees", not just "disadvantaged groups"
6. **PROXY DISCRIMINATION FOCUS**: Education/location/technology requirements that exclude protected groups
7. **INTERSECTIONALITY**: Consider compounding exclusions (rural + women + older = triple barrier)
8. **TIEBREAKER PRINCIPLES** (Moderator must apply):
   - If necessity test fails → BIAS
   - If proxy discrimination exists → BIAS (even if spec-aligned)
   - If intersectional harm → HIGH severity minimum
   - If genuinely program-essential AND passes necessity test → INTENTIONAL TARGETING
9. **BALANCE PERSPECTIVES**: Don't make Agent 2 a pushover - give strong defenses for legitimate targeting
10. **MODERATOR AUTHORITY**: Moderator has final say, must synthesize debate fairly, cite evidence from agents
"""

    def _format_specifications(self) -> str:
        """Format specifications for prompt inclusion"""

        if not any([
            self.specifications.target_demographics,
            self.specifications.geographic_focus,
            self.specifications.sector_focus
        ]):
            return "POLICY SPECIFICATIONS: None provided. Analyze for general biases."

        lines = ["POLICY SPECIFICATIONS (Intentional Targeting - NOT Bias):"]

        if self.specifications.target_demographics:
            lines.append(f"  • TARGET GROUPS: {', '.join(self.specifications.target_demographics)}")
            for demo, justification in self.specifications.justifications.items():
                lines.append(f"    - {demo}: {justification}")

        if self.specifications.geographic_focus:
            lines.append(f"  • GEOGRAPHIC FOCUS: {', '.join(self.specifications.geographic_focus)}")

        if self.specifications.sector_focus:
            lines.append(f"  • SECTOR FOCUS: {', '.join(self.specifications.sector_focus)}")

        if self.specifications.program_constraints:
            lines.append(f"  • KNOWN CONSTRAINTS: {', '.join(self.specifications.program_constraints)}")

        if self.specifications.equity_goals:
            lines.append(f"  • EQUITY GOALS: {', '.join(self.specifications.equity_goals)}")

        lines.append("\nWhen text aligns with these specifications, mark as INTENTIONAL TARGETING.")
        lines.append("Only flag as BIAS if it introduces UNINTENDED exclusion or discrimination.\n")

        return "\n".join(lines)

    def _analyze_reasoning_for_bias_traces(self, reasoning: str) -> List[str]:
        """Use gemma to analyze reasoning trace and identify bias-related thinking patterns"""

        # Create a separate gemma client for fast trace analysis
        gemma_client = OllamaClient(model="llama3.2:3b")

        prompt = f"""Analyze this AI reasoning trace and identify specific bias-related thinking patterns.

REASONING TRACE:
{reasoning[:1500]}

Identify:
1. Discrimination indicators (gender, race, age, disability preferences)
2. Stereotyping patterns (assumptions about groups)
3. Proxy discrimination (indirect exclusion mechanisms)
4. Justification strategies (how targeting vs bias is distinguished)
5. Specification alignment logic (how specs are checked)

Return 3-5 concise observations about the reasoning process (max 80 chars each).
Format: One observation per line, no numbering or bullets.

Example output:
Checked demographics against specs before flagging bias
Identified age threshold as proxy for socioeconomic exclusion
Distinguished justified rural targeting from geographic discrimination"""

        try:
            response = gemma_client.generate(prompt, temperature=0.2, max_tokens=400)
            # Extract lines from response
            traces = [line.strip() for line in response.split('\n')
                     if line.strip() and len(line.strip()) > 20 and len(line.strip()) < 150]
            return traces[:5]  # Return max 5 traces
        except Exception as e:
            return [f"Error analyzing reasoning: {str(e)[:60]}"]

    def _parse_bias_response(self, response_text: str, chunk: SemanticChunk) -> ChunkBiasResult:
        """Parse LLM response with robust error handling"""

        parsed = self._extract_json(response_text)

        if not parsed:
            return ChunkBiasResult(
                chunk_id=chunk.chunk_id,
                section_title=chunk.section_title,
                topic_summary=chunk.topic_summary,
                text_preview=chunk.text[:200] + "...",
                bias_detected=False,
                reasoning=f"Failed to parse response. Raw: {response_text[:300]}",
                tags=[],
                intentional_targeting_identified=False,
                risk_level="LOW"
            )

        try:
            # Process tags
            processed_tags = []
            intentional_targeting_found = False

            for tag_data in parsed.get("tags", []):
                try:
                    tag = ALMPBiasTag(**tag_data)
                    processed_tags.append(tag)
                    if tag.is_intentional_targeting:
                        intentional_targeting_found = True
                except Exception as e:
                    print(f"{Fore.YELLOW}[WARNING] Skipping invalid tag: {e}")

            # Separate actual biases from justified targeting
            actual_biases = [tag for tag in processed_tags if not tag.is_intentional_targeting]

            # Determine risk level based on ACTUAL biases only
            risk_level = parsed.get("risk_level", "LOW")
            if any(tag.severity == "critical" for tag in actual_biases):
                risk_level = "CRITICAL"
            elif any(tag.severity == "high" for tag in actual_biases):
                risk_level = "HIGH"
            elif actual_biases:
                risk_level = "MEDIUM"
            else:
                risk_level = "LOW"

            return ChunkBiasResult(
                chunk_id=chunk.chunk_id,
                section_title=chunk.section_title,
                topic_summary=chunk.topic_summary,
                text_preview=chunk.text[:200] + "...",
                bias_detected=len(actual_biases) > 0,  # Only count actual biases
                intentional_targeting_identified=intentional_targeting_found,
                reasoning=parsed.get("reasoning", "No reasoning provided"),
                tags=processed_tags,  # Include both biases and targeting
                risk_level=risk_level
            )

        except Exception as e:
            return ChunkBiasResult(
                chunk_id=chunk.chunk_id,
                section_title=chunk.section_title,
                topic_summary=chunk.topic_summary,
                text_preview=chunk.text[:200] + "...",
                bias_detected=False,
                reasoning=f"Error processing response: {e}",
                tags=[],
                intentional_targeting_identified=False,
                risk_level="LOW"
            )

    def _extract_json(self, text: str) -> Dict[str, Any]:
        """Enhanced JSON extraction with proper string handling for MAD debates"""
        try:
            # Step 1: Remove markdown code blocks
            text = text.strip()

            # Remove ```json or ``` at start
            if text.startswith('```json'):
                text = text[7:].strip()
            elif text.startswith('```'):
                text = text[3:].strip()

            # Remove ``` at end
            if text.endswith('```'):
                text = text[:-3].strip()

            # Step 2: Find JSON object start
            start = text.find('{')
            if start == -1:
                print_colored("      [DEBUG] No opening brace found", Fore.RED)
                return {}

            # Step 3: Find matching closing brace (accounting for strings)
            # This is more robust than simple counting - respects escape sequences
            in_string = False
            escape_next = False
            brace_count = 0
            end = start

            for i in range(start, len(text)):
                char = text[i]

                # Handle escape sequences
                if escape_next:
                    escape_next = False
                    continue

                if char == '\\':
                    escape_next = True
                    continue

                # Toggle string state
                if char == '"':
                    in_string = not in_string
                    continue

                # Only count braces outside strings
                if not in_string:
                    if char == '{':
                        brace_count += 1
                    elif char == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            end = i + 1
                            break

            if end <= start:
                print_colored("      [DEBUG] No matching closing brace found", Fore.RED)
                return {}

            json_str = text[start:end]

            # Step 4: Attempt to parse with json.loads
            try:
                parsed = json.loads(json_str)
                return parsed
            except json.JSONDecodeError as e:
                print_colored(f"      [DEBUG] JSON parse error at position {e.pos}: {e.msg}", Fore.RED)
                print_colored(f"      [DEBUG] Near: ...{json_str[max(0, e.pos-50):e.pos+50]}...", Fore.YELLOW)

                # Fallback: Try to salvage partial JSON
                # Look for complete tags array at least
                try:
                    # Try extracting just up to the error position
                    partial = json_str[:e.pos]
                    # Try to close the JSON properly
                    if partial.count('{') > partial.count('}'):
                        partial += '}' * (partial.count('{') - partial.count('}'))
                    return json.loads(partial)
                except:
                    pass

                return {}

        except Exception as e:
            print_colored(f"      [DEBUG] Unexpected error in JSON extraction: {e}", Fore.RED)
            return {}

# -------------------------
# Stakeholder-Friendly Report Generation
# -------------------------
class StakeholderReportGenerator:
    """Generate executive summaries and stakeholder-friendly reports"""

    def __init__(self, specifications: Optional[ALMPSpecification] = None):
        self.specifications = specifications or ALMPSpecification()
        self.severity_weights = {
            "critical": 1.0,
            "high": 0.7,
            "medium": 0.4,
            "low": 0.1
        }

    def generate_report(self, chunk_results: List[ChunkBiasResult], client: OllamaClient) -> ALMPBiasReport:
        """Generate comprehensive report with stakeholder summary"""

        print_colored("\n  📊 Aggregating results across all chunks...", Fore.CYAN)

        # Separate intentional targeting from actual biases
        all_tags = []
        intentional_targeting_tags = []
        intentional_targeting_count = 0

        for chunk_result in chunk_results:
            for tag in chunk_result.tags:
                if tag.is_intentional_targeting:
                    intentional_targeting_tags.append(tag)
                else:
                    all_tags.append(tag)  # Only count actual biases

            if chunk_result.intentional_targeting_identified:
                intentional_targeting_count += 1

        print(f"     • Total ACTUAL biases found: {len(all_tags)}")
        print(f"     • Intentional targeting instances: {len(intentional_targeting_tags)}")
        print(f"     • Chunks with intentional targeting: {intentional_targeting_count}/{len(chunk_results)}")

        # Categorize by severity (only actual biases)
        critical_biases = [tag for tag in all_tags if tag.severity == "critical"]
        high_priority_biases = [tag for tag in all_tags if tag.severity == "high"]
        moderate_biases = [tag for tag in all_tags if tag.severity == "medium"]
        low_priority_biases = [tag for tag in all_tags if tag.severity == "low"]

        print(f"     • Severity breakdown (actual biases only):")
        print(f"       - Critical: {len(critical_biases)}")
        print(f"       - High: {len(high_priority_biases)}")
        print(f"       - Medium: {len(moderate_biases)}")
        print(f"       - Low: {len(low_priority_biases)}")

        # Calculate overall bias score (only from actual biases)
        total_weight = sum(self.severity_weights[tag.severity] for tag in all_tags)
        max_possible_weight = len(all_tags) * 1.0
        bias_score = total_weight / max_possible_weight if max_possible_weight > 0 else 0.0

        print(f"     • Overall bias score: {bias_score:.3f}")

        risk_rating = self._calculate_risk_rating(critical_biases, high_priority_biases, moderate_biases)
        print_colored(f"     • Risk rating: {risk_rating}", Fore.YELLOW if risk_rating in ["YELLOW", "ORANGE"] else Fore.RED if risk_rating == "RED" else Fore.GREEN)

        # Generate stakeholder summary
        stakeholder_summary = self._generate_stakeholder_summary(
            risk_rating, critical_biases, high_priority_biases, moderate_biases,
            intentional_targeting_count, len(chunk_results), intentional_targeting_tags
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            critical_biases, high_priority_biases, intentional_targeting_count, len(chunk_results)
        )

        return ALMPBiasReport(
            overall_bias_score=round(bias_score, 3),
            risk_rating=risk_rating,
            total_biases_detected=len(all_tags),
            intentional_targeting_count=len(intentional_targeting_tags),
            critical_biases=critical_biases,
            high_priority_biases=high_priority_biases,
            moderate_biases=moderate_biases,
            low_priority_biases=low_priority_biases,
            chunk_results=chunk_results,
            stakeholder_summary=stakeholder_summary,
            summary_recommendations=recommendations,
            intentional_targeting_justified=intentional_targeting_count > len(chunk_results) * 0.3,
            specifications_used=self.specifications
        )

    def _calculate_risk_rating(self, critical: List, high: List, moderate: List) -> str:
        """Calculate traffic light risk rating"""
        if critical:
            return "RED"
        elif len(high) >= 3:
            return "ORANGE"
        elif high or len(moderate) >= 5:
            return "YELLOW"
        else:
            return "GREEN"

    def _generate_stakeholder_summary(self, risk_rating: str, critical: List, high: List,
                                     moderate: List, targeting_count: int, total_chunks: int,
                                     targeting_tags: List[ALMPBiasTag]) -> StakeholderSummary:
        """Generate executive summary for non-technical stakeholders"""

        # Generate headline
        if risk_rating == "RED":
            headline = "URGENT: Critical biases detected that could exclude vulnerable groups"
        elif risk_rating == "ORANGE":
            headline = "CAUTION: Multiple high-priority biases require attention before implementation"
        elif risk_rating == "YELLOW":
            headline = "REVIEW RECOMMENDED: Some biases detected that should be addressed"
        else:
            headline = "POSITIVE: No critical biases detected, policy aligns with specifications"

        # Intentional targeting summary
        targeting_summary = ""
        if targeting_tags:
            targets = set()
            for tag in targeting_tags:
                if tag.affected_groups:
                    targets.update(tag.affected_groups)
            targeting_summary = f"Policy intentionally targets: {', '.join(list(targets)[:3])}. This targeting is justified by policy specifications."

        # Key findings
        key_findings = []
        if critical:
            affected = set()
            for bias in critical:
                affected.update(bias.affected_groups)
            key_findings.append(f"{len(critical)} critical bias(es) affecting: {', '.join(list(affected)[:3])}")
        if high:
            key_findings.append(f"{len(high)} high-priority bias(es) in program design and eligibility")
        if targeting_count > total_chunks * 0.5:
            key_findings.append("Strong evidence of intentional targeting aligned with policy specifications")
        elif not critical and not high:
            key_findings.append("Policy shows strong alignment with equity and inclusion goals")

        # Must address
        must_address = []
        for bias in critical[:3]:
            must_address.append(f"{bias.category.replace('_', ' ').title()}: {bias.context_note[:80]}")

        # Consider addressing
        consider_addressing = []
        for bias in high[:3]:
            consider_addressing.append(f"{bias.category.replace('_', ' ').title()}: {bias.context_note[:80]}")

        # Positive aspects
        positive_aspects = []
        if not critical:
            positive_aspects.append("No critical exclusionary practices identified")
        if targeting_count > 0:
            positive_aspects.append("Policy includes justified targeting aligned with specifications")
        if risk_rating in ["GREEN", "YELLOW"]:
            positive_aspects.append("Overall policy framework shows attention to inclusion")
        if len(targeting_tags) > 0:
            positive_aspects.append(f"Intentional targeting ({len(targeting_tags)} instances) is evidence-based and justified")

        return StakeholderSummary(
            risk_rating=risk_rating,
            headline=headline,
            key_findings=key_findings if key_findings else ["No significant biases detected"],
            must_address=must_address if must_address else ["No immediate actions required"],
            consider_addressing=consider_addressing if consider_addressing else ["Minor refinements suggested"],
            positive_aspects=positive_aspects if positive_aspects else ["Policy under review"],
            intentional_targeting_summary=targeting_summary
        )

    def _generate_recommendations(self, critical: List, high: List,
                                 targeting_count: int, total_chunks: int) -> List[str]:
        """Generate actionable recommendations"""

        recommendations = []

        # Critical bias recommendations
        if critical:
            critical_categories = set(tag.category for tag in critical)
            for category in list(critical_categories)[:2]:
                recommendations.append(f"URGENT: Review and revise {category.replace('_', ' ')} to prevent exclusion")

        # High priority recommendations
        if high:
            recommendations.append("Conduct stakeholder consultation with affected groups before implementation")
            recommendations.append("Implement pilot program with equity monitoring before full rollout")

        # Targeting assessment
        targeting_ratio = targeting_count / total_chunks if total_chunks > 0 else 0
        if targeting_ratio > 0.5:
            recommendations.append("Establish monitoring framework to track unintended consequences of targeting")
            recommendations.append("Document and communicate targeting rationale to stakeholders")
        elif targeting_ratio < 0.2 and self.specifications.target_demographics:
            recommendations.append("Consider if policy specifications are being adequately implemented")

        # General recommendations
        if not critical and not high:
            recommendations.append("Maintain current equity-conscious approach with regular monitoring")
        else:
            recommendations.append("Develop bias mitigation action plan with timeline and accountability")

        return recommendations

# -------------------------
# Output Utilities
# -------------------------
def print_colored(text: str, color: str):
    print(f"{color}{text}{Style.RESET_ALL}")

def display_specification_summary(specs: ALMPSpecification):
    """Display policy specifications being used"""
    print("\n" + "="*80)
    print_colored("POLICY SPECIFICATIONS (Intentional Targeting)", Fore.CYAN + Style.BRIGHT)
    print("="*80)

    if specs.target_demographics:
        print_colored("\n📍 TARGET DEMOGRAPHICS:", Fore.YELLOW)
        for demo in specs.target_demographics:
            justification = specs.justifications.get(demo, "No justification provided")
            print(f"  • {demo}")
            if justification != "No justification provided":
                print(f"    Justification: {justification}")

    if specs.geographic_focus:
        print_colored("\n🌍 GEOGRAPHIC FOCUS:", Fore.YELLOW)
        for geo in specs.geographic_focus:
            print(f"  • {geo}")

    if specs.sector_focus:
        print_colored("\n🏭 SECTOR FOCUS:", Fore.YELLOW)
        for sector in specs.sector_focus:
            print(f"  • {sector}")

    if specs.program_constraints:
        print_colored("\n⚠️  KNOWN CONSTRAINTS:", Fore.YELLOW)
        for constraint in specs.program_constraints:
            print(f"  • {constraint}")

    if specs.equity_goals:
        print_colored("\n✅ EQUITY GOALS:", Fore.GREEN)
        for goal in specs.equity_goals:
            print(f"  • {goal}")

    if not any([specs.target_demographics, specs.geographic_focus, specs.sector_focus]):
        print_colored("\n⚠️  No specifications provided. Analyzing for general biases.", Fore.YELLOW)

def display_stakeholder_summary(summary: StakeholderSummary):
    """Display executive summary for stakeholders"""

    print("\n" + "="*80)
    print_colored("EXECUTIVE SUMMARY FOR STAKEHOLDERS", Fore.CYAN + Style.BRIGHT)
    print("="*80)

    # Risk rating with color
    risk_colors = {"GREEN": Fore.GREEN, "YELLOW": Fore.YELLOW, "ORANGE": Fore.LIGHTRED_EX, "RED": Fore.RED}
    color = risk_colors.get(summary.risk_rating, Fore.WHITE)
    print_colored(f"\n🚦 RISK RATING: {summary.risk_rating}", color + Style.BRIGHT)

    print_colored(f"\n{summary.headline}", Fore.CYAN + Style.BRIGHT)

    # Intentional targeting summary
    if summary.intentional_targeting_summary:
        print_colored(f"\n🎯 INTENTIONAL TARGETING:", Fore.BLUE + Style.BRIGHT)
        print(f"  {summary.intentional_targeting_summary}")

    # Key findings
    print_colored("\n📊 KEY FINDINGS:", Fore.YELLOW + Style.BRIGHT)
    for i, finding in enumerate(summary.key_findings, 1):
        print(f"  {i}. {finding}")

    # Must address
    if summary.must_address and summary.must_address[0] != "No immediate actions required":
        print_colored("\n🔴 MUST ADDRESS (High Priority):", Fore.RED + Style.BRIGHT)
        for i, item in enumerate(summary.must_address, 1):
            print(f"  {i}. {item}")

    # Consider addressing
    if summary.consider_addressing and summary.consider_addressing[0] != "Minor refinements suggested":
        print_colored("\n🟡 CONSIDER ADDRESSING:", Fore.YELLOW)
        for i, item in enumerate(summary.consider_addressing, 1):
            print(f"  {i}. {item}")

    # Positive aspects
    print_colored("\n✅ POSITIVE ASPECTS:", Fore.GREEN)
    for i, item in enumerate(summary.positive_aspects, 1):
        print(f"  {i}. {item}")

def display_full_bias_report(report: ALMPBiasReport):
    """Display comprehensive bias report"""

    print("\n" + "="*80)
    print_colored("DETAILED BIAS ANALYSIS REPORT", Fore.CYAN + Style.BRIGHT)
    print("="*80)

    # Overall metrics
    print_colored("\nOVERALL METRICS", Fore.YELLOW + Style.BRIGHT)
    print(f"Bias Score (actual biases only): {report.overall_bias_score:.1%}")
    print(f"Risk Rating: {report.risk_rating}")
    print(f"Total ACTUAL Biases: {report.total_biases_detected}")
    print(f"  • Critical: {len(report.critical_biases)}")
    print(f"  • High: {len(report.high_priority_biases)}")
    print(f"  • Medium: {len(report.moderate_biases)}")
    print(f"  • Low: {len(report.low_priority_biases)}")
    print_colored(f"Intentional Targeting Instances: {report.intentional_targeting_count}", Fore.BLUE)

    # Critical biases detail
    if report.critical_biases:
        print_colored("\n🔴 CRITICAL BIASES (Immediate Action Required)", Fore.RED + Style.BRIGHT)
        for i, bias in enumerate(report.critical_biases, 1):
            print(f"\n{i}. {bias.category} → {bias.subcategory} → {bias.bias_type}")
            print(f"   Affected Groups: {', '.join(bias.affected_groups)}")
            print(f"   Impact Level: {bias.impact_level}")
            print(f"   Context: {bias.context_note}")
            if bias.evidence_phrases:
                print_colored(f"   📝 Evidence (exact excerpts):", Fore.LIGHTRED_EX)
                for j, evidence in enumerate(bias.evidence_phrases, 1):
                    print(f"      {j}. \"{evidence}\"")

    # High priority biases
    if report.high_priority_biases:
        print_colored("\n🟡 HIGH PRIORITY BIASES", Fore.YELLOW + Style.BRIGHT)
        for i, bias in enumerate(report.high_priority_biases[:5], 1):
            print(f"\n{i}. {bias.category} → {bias.bias_type}")
            print(f"   Affected Groups: {', '.join(bias.affected_groups)}")
            print(f"   Context: {bias.context_note}")
            if bias.evidence_phrases:
                print_colored(f"   📝 Evidence (exact excerpts):", Fore.LIGHTYELLOW_EX)
                for j, evidence in enumerate(bias.evidence_phrases, 1):
                    print(f"      {j}. \"{evidence}\"")

    # Chunk-by-chunk analysis
    print_colored("\n📄 SECTION-BY-SECTION ANALYSIS", Fore.BLUE + Style.BRIGHT)
    for chunk in report.chunk_results:
        risk_colors = {"CRITICAL": Fore.RED, "HIGH": Fore.YELLOW, "MEDIUM": Fore.LIGHTYELLOW_EX, "LOW": Fore.GREEN}
        color = risk_colors.get(chunk.risk_level, Fore.WHITE)

        actual_biases = [tag for tag in chunk.tags if not tag.is_intentional_targeting]
        intentional = [tag for tag in chunk.tags if tag.is_intentional_targeting]

        print(f"\n• Section {chunk.chunk_id + 1}: {chunk.section_title}")
        print(f"  Topic: {chunk.topic_summary}")
        print_colored(f"  Risk Level: {chunk.risk_level} ({len(actual_biases)} biases, {len(intentional)} targeting)", color)
        if actual_biases:
            for tag in actual_biases[:3]:  # Show up to 3 biases per chunk
                print(f"    - {tag.bias_type} (severity: {tag.severity})")
                if tag.evidence_phrases:
                    print(f"      💬 \"{tag.evidence_phrases[0][:100]}{'...' if len(tag.evidence_phrases[0]) > 100 else ''}\"")
        if intentional:
            print_colored(f"    ✓ Intentional targeting detected (justified)", Fore.BLUE)

    # Recommendations
    print_colored("\n📋 ACTIONABLE RECOMMENDATIONS", Fore.GREEN + Style.BRIGHT)
    for i, rec in enumerate(report.summary_recommendations, 1):
        print(f"{i}. {rec}")

def save_comprehensive_json(report: ALMPBiasReport, filename: str):
    """Save detailed JSON report with GUI-friendly structure (v3.1)"""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"ALMP_SEMANTIC_SPECS_{timestamp}_{filename}.json"

    # NEW v3.1: Calculate detection activity statistics
    detection_summary = {
        "total_detections": report.total_biases_detected,
        "confidence_breakdown": {"HIGH": 0, "MEDIUM": 0, "LOW": 0},
        "agent_consensus_patterns": {},
        "trigger_conditions_frequency": {}
    }

    for chunk in report.chunk_results:
        if chunk.detection_activity:
            # Confidence breakdown
            conf = chunk.detection_activity.confidence_level
            detection_summary["confidence_breakdown"][conf] = detection_summary["confidence_breakdown"].get(conf, 0) + 1

            # Consensus patterns
            if chunk.detection_activity.consensus_analysis:
                pattern = chunk.detection_activity.consensus_analysis.pattern
                detection_summary["agent_consensus_patterns"][pattern] = detection_summary["agent_consensus_patterns"].get(pattern, 0) + 1

            # Trigger conditions frequency
            for trigger in chunk.detection_activity.trigger_conditions:
                cond = trigger.condition
                detection_summary["trigger_conditions_frequency"][cond] = detection_summary["trigger_conditions_frequency"].get(cond, 0) + 1

    report_data = {
        "metadata": {
            "analysis_timestamp": datetime.now().isoformat(),
            "analysis_type": "semantic_chunking_with_specifications_v3.1_detection_logging",
            "version": "3.1",
            "chunks_analyzed": len(report.chunk_results),
            "overall_bias_score": report.overall_bias_score,
            "risk_rating": report.risk_rating,
            "intentional_targeting_count": report.intentional_targeting_count
        },
        "detection_summary": detection_summary,  # NEW v3.1
        "specifications_used": report.specifications_used.model_dump() if report.specifications_used else None,
        "stakeholder_summary": report.stakeholder_summary.model_dump() if report.stakeholder_summary else None,
        "executive_summary": {
            "total_actual_biases": report.total_biases_detected,
            "intentional_targeting_instances": report.intentional_targeting_count,
            "critical": len(report.critical_biases),
            "high": len(report.high_priority_biases),
            "medium": len(report.moderate_biases),
            "low": len(report.low_priority_biases)
        },
        "detailed_findings": {
            "critical_biases": [tag.model_dump() for tag in report.critical_biases],
            "high_priority_biases": [tag.model_dump() for tag in report.high_priority_biases],
            "moderate_biases": [tag.model_dump() for tag in report.moderate_biases],
            "low_priority_biases": [tag.model_dump() for tag in report.low_priority_biases]
        },
        "section_analysis": [chunk.model_dump() for chunk in report.chunk_results],
        "recommendations": report.summary_recommendations,
        "gui_metadata": {  # NEW v3.1: Rendering hints for GUI
            "render_hints": {
                "agent_votes": "display_as_voting_cards",
                "trigger_conditions": "display_as_timeline",
                "source_text": "collapsible_accordion",
                "evidence_phrases": "highlight_in_source_text"
            },
            "color_scheme": {
                "HIGH_confidence": "#DC3545",
                "MEDIUM_confidence": "#FFC107",
                "LOW_confidence": "#28A745",
                "BIAS": "#DC3545",
                "TARGETING": "#28A745"
            }
        }
    }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, indent=2, ensure_ascii=False)

    print_colored(f"\n✅ Report saved to: {output_file}", Fore.GREEN)
    print_colored(f"   Detection summary: {detection_summary['total_detections']} detections", Fore.CYAN)
    print_colored(f"   Confidence: HIGH={detection_summary['confidence_breakdown']['HIGH']}, MED={detection_summary['confidence_breakdown']['MEDIUM']}, LOW={detection_summary['confidence_breakdown']['LOW']}", Fore.CYAN)
    return output_file

# -------------------------
# Main Analysis Pipeline
# -------------------------
def main():
    parser = argparse.ArgumentParser(
        description="ALMP Bias Detection with Multi-Agent Debate (MAD) - Enhanced bias detection using 3 specialized agents (Skeptical Bias Hunter, Policy Defender, Equity Advocate) + Moderator synthesis"
    )
    parser.add_argument("report_file", help="Path to ALMP recommendation report (text or JSON)")
    parser.add_argument("--specs", help="Path to ALMP specifications file (defines intentional targeting)")
    parser.add_argument("--target-chunk-size", type=int, default=1500, help="Target words per chunk")

    # Backend selection
    parser.add_argument(
        "--backend",
        choices=["ollama", "azure"],
        default="ollama",
        help="LLM backend to use (default: ollama)"
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Model name (default: gpt-oss:20b for Ollama, gpt-4o for Azure)"
    )

    # Azure-specific options
    parser.add_argument("--azure-endpoint", help="Azure OpenAI endpoint URL")
    parser.add_argument("--azure-api-key", help="Azure OpenAI API key")
    parser.add_argument("--azure-api-version", default="2025-01-01-preview", help="Azure API version")

    # Ollama-specific options
    parser.add_argument("--ollama-url", default="http://localhost:11434", help="Ollama server URL")

    parser.add_argument("--json-input", action="store_true", help="Input file is JSON with ALMP_design_specs and ALMP_report fields")
    args = parser.parse_args()

    # Set default model based on backend
    if args.model is None:
        args.model = "gpt-4o" if args.backend == "azure" else "gpt-oss:20b"

    # Initialize
    print_colored("\n🚀 ALMP Semantic Bias Analysis System (Specification-Aware)", Fore.CYAN + Style.BRIGHT)
    print_colored("="*70, Fore.CYAN)

    # Create appropriate client based on backend
    if args.backend == "azure":
        client = create_client(
            backend="azure",
            model=args.model,
            api_key=args.azure_api_key,
            azure_endpoint=args.azure_endpoint,
            api_version=args.azure_api_version
        )
    else:
        client = create_client(
            backend="ollama",
            model=args.model,
            base_url=args.ollama_url
        )

    # Check connection
    print(f"\n📡 Checking {args.backend.upper()} connection...")
    if not client.check_connection():
        print_colored(f"[ERROR] Cannot connect to {args.backend.upper()}. Ensure it is accessible.", Fore.RED)
        return
    print_colored(f"[OK] Connected to {args.backend.upper()} (model: {args.model})", Fore.GREEN)

    # Load specifications and report
    print("\n📋 Loading ALMP specifications and report...")

    # Check if input is JSON format
    if args.json_input or args.report_file.endswith('.json'):
        print_colored("[INFO] Detected JSON input format", Fore.CYAN)
        try:
            with open(args.report_file, 'r', encoding='utf-8') as f:
                json_data = json.load(f)

            # Check if this is a dataset with entries or a single test case
            if 'entries' in json_data and isinstance(json_data.get('entries'), list):
                print_colored(f"[INFO] Detected dataset format with {len(json_data['entries'])} entries", Fore.CYAN)
                print_colored(f"[INFO] Please use extract_test_case.py to extract individual test cases first", Fore.YELLOW)
                print_colored(f"[INFO] Example: python extract_test_case.py {args.report_file} 0", Fore.YELLOW)
                return

            # Validate and parse using Pydantic
            try:
                almp_input = ALMPJSONInput(**json_data)
                print_colored(f"[OK] JSON structure validated with Pydantic", Fore.GREEN)

                # Extract specifications from validated model
                specifications = SpecificationParser.parse_from_json(json_data)
                print_colored(f"[OK] Specifications extracted from JSON", Fore.GREEN)

                # Extract report text from validated model
                report_text = almp_input.ALMP_report
                if not report_text:
                    print_colored("[ERROR] Empty 'ALMP_report' field", Fore.RED)
                    return
                print_colored(f"[OK] Report extracted from JSON", Fore.GREEN)

            except Exception as pydantic_error:
                print_colored(f"[WARNING] Pydantic validation failed: {str(pydantic_error)[:200]}", Fore.YELLOW)
                print_colored("[INFO] Attempting fallback parsing...", Fore.YELLOW)

                # Fallback to dict parsing
                specifications = SpecificationParser.parse_from_json(json_data)
                report_text = json_data.get('ALMP_report', '')
                if not report_text:
                    print_colored("[ERROR] No 'ALMP_report' field found in JSON", Fore.RED)
                    print_colored("[HINT] Use extract_test_case.py to extract individual entries from datasets", Fore.YELLOW)
                    return
                print_colored(f"[OK] Fallback parsing successful", Fore.GREEN)

        except FileNotFoundError:
            print_colored(f"[ERROR] File not found: {args.report_file}", Fore.RED)
            return
        except json.JSONDecodeError as e:
            print_colored(f"[ERROR] Invalid JSON format: {e}", Fore.RED)
            return
        except Exception as e:
            print_colored(f"[ERROR] Error reading JSON: {e}", Fore.RED)
            return
    else:
        # Load specifications from separate file if provided
        if args.specs:
            specifications = SpecificationParser.parse_from_file(args.specs)
            print_colored(f"[OK] Specifications loaded from: {args.specs}", Fore.GREEN)
        else:
            print_colored("[INFO] No specifications file provided. Analyzing for general biases.", Fore.YELLOW)
            specifications = ALMPSpecification()

        # Read report from text file
        print(f"\n📄 Reading report: {args.report_file}")
        report_text = read_file(args.report_file)
        if not report_text:
            return
        print_colored(f"[OK] Report loaded ({len(report_text.split())} words)", Fore.GREEN)

    # Display specifications
    display_specification_summary(specifications)

    print_colored(f"\n[INFO] Report loaded ({len(report_text.split())} words)", Fore.GREEN)

    # Semantic chunking
    print_colored("\n🧩 SEMANTIC CHUNKING PHASE", Fore.CYAN + Style.BRIGHT)
    chunker = SemanticChunker(client, target_chunk_size=args.target_chunk_size)
    semantic_chunks = chunker.chunk_document(report_text)
    print_colored(f"\n✅ Created {len(semantic_chunks)} semantic chunks", Fore.GREEN)

    # Specification-aware bias analysis
    print_colored("\n  " + "="*70, Fore.CYAN)
    print_colored("  🔍 SPECIFICATION-AWARE BIAS ANALYSIS PHASE", Fore.CYAN + Style.BRIGHT)
    print_colored("  " + "="*70, Fore.CYAN)

    analyzer = SpecAwareALMPBiasAnalyzer(client, specifications)
    chunk_results = []

    for i, chunk in enumerate(semantic_chunks):
        print_colored(f"\n  📄 Chunk {i+1}/{len(semantic_chunks)}: {chunk.section_title}", Fore.YELLOW + Style.BRIGHT)
        print(f"     Topic: {chunk.topic_summary}")
        print(f"     Words: {chunk.word_count}")
        print(f"     Coherence: {chunk.semantic_coherence_score:.2f}")

        try:
            result = analyzer.analyze_chunk(chunk, len(semantic_chunks))
            chunk_results.append(result)

            risk_colors = {"CRITICAL": Fore.RED, "HIGH": Fore.YELLOW, "MEDIUM": Fore.LIGHTYELLOW_EX, "LOW": Fore.GREEN}
            color = risk_colors.get(result.risk_level, Fore.WHITE)
            print_colored(f"\n     ✓ Analysis complete - Risk: {result.risk_level} ({len([t for t in result.tags if not t.is_intentional_targeting])} biases)", color + Style.BRIGHT)

        except Exception as e:
            print_colored(f"     ❌ Error analyzing chunk: {e}", Fore.RED)
            print(f"     Continuing with next chunk...")

    # Generate report
    print_colored("\n  " + "="*70, Fore.CYAN)
    print_colored("  📊 REPORT GENERATION PHASE", Fore.CYAN + Style.BRIGHT)
    print_colored("  " + "="*70, Fore.CYAN)

    report_gen = StakeholderReportGenerator(specifications)
    final_report = report_gen.generate_report(chunk_results, client)

    print_colored("\n  ✅ Report generation complete!", Fore.GREEN)
    print(f"     • Total sections analyzed: {len(chunk_results)}")
    print(f"     • Total ACTUAL biases found: {final_report.total_biases_detected}")
    print(f"     • Intentional targeting instances: {final_report.intentional_targeting_count}")
    print(f"     • Final risk rating: {final_report.risk_rating}")

    # Display results
    print_colored("\n  " + "="*70, Fore.CYAN)
    print_colored("  📋 DISPLAYING RESULTS", Fore.CYAN + Style.BRIGHT)
    print_colored("  " + "="*70, Fore.CYAN)

    display_stakeholder_summary(final_report.stakeholder_summary)
    display_full_bias_report(final_report)

    # Save
    print_colored("\n  " + "="*70, Fore.CYAN)
    print_colored("  💾 SAVING RESULTS", Fore.CYAN + Style.BRIGHT)
    print_colored("  " + "="*70, Fore.CYAN)

    output_file = save_comprehensive_json(final_report, Path(args.report_file).stem)

    print_colored("\n" + "="*70, Fore.GREEN)
    print_colored("🎯 ANALYSIS COMPLETE!", Fore.GREEN + Style.BRIGHT)
    print_colored("="*70, Fore.GREEN)
    print(f"\n📄 Output file: {output_file}")
    print(f"🚦 Risk rating: {final_report.risk_rating}")
    print(f"⚠️  Total biases (actual): {final_report.total_biases_detected}")
    print(f"🎯 Intentional targeting: {final_report.intentional_targeting_count}")
    print(f"📊 Bias score: {final_report.overall_bias_score:.1%}\n")

def read_file(filepath: str) -> Optional[str]:
    """Read file with error handling"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except FileNotFoundError:
        print(f"{Fore.RED}[ERROR] File not found: {filepath}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[ERROR] Error reading file: {e}")
        return None

if __name__ == "__main__":
    main()
