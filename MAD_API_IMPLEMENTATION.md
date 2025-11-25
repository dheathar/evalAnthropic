# MAD System API Implementation

## Status: Backend Complete ✅

Successfully implemented 3 new API endpoints that expose the Multi-Agent Debate (MAD) system architecture and enable chunk-level analysis viewing.

---

## New API Endpoints

### 1. `/api/mad/configuration` (GET)
**Purpose**: Returns complete MAD v3.1 system configuration

**Authentication**: Required (login_required)

**Response Structure**:
```json
{
  "system_name": "Multi-Agent Debate (MAD) v3.1",
  "description": "Conservative bias detection system using 4-agent deliberation",
  "agents": [
    {
      "id": "agent1",
      "name": "Dr. Sarah Chen",
      "role": "SKEPTICAL BIAS HUNTER",
      "persona": "...",
      "temperature": 0.15,
      "max_tokens": 800,
      "vote_behavior": "...",
      "prompt_template": {
        "system": "...",
        "user_template": "...",
        "variables": ["spec_context", "chunk_text"]
      }
    },
    // ... agent2, agent3, moderator
  ],
  "consensus_rules": [
    {
      "pattern": "1✓ 2✓ 3✓",
      "outcome": "BIAS",
      "required_evidence": "All 3 agree + verbatim quotes + clear evidence",
      "description": "Unanimous agreement across all agents"
    },
    // ... 6 more consensus patterns
  ],
  "evidence_weights": {
    "direct_discrimination": {"multiplier": 10, "description": "..."},
    "proxy_discrimination": {"multiplier": 5, "description": "..."},
    "failed_necessity": {"multiplier": 3, "description": "..."},
    "high_impact": {"multiplier": 2, "description": "..."},
    "spec_alignment": {"multiplier": 1, "description": "..."}
  },
  "critical_thinking_prompts": {
    "counterfactual_testing": "...",
    "alternative_generation": "...",
    "stakeholder_perspective": "..."
  },
  "taxonomy": {
    "demographic_targeting": { ... },
    "program_design": { ... },
    // ... 7 categories total
  },
  "high_bar_requirements": [
    "Clear verbatim evidence from text",
    "Failed necessity test (not essential for program)",
    "NOT aligned with specifications",
    "Substantial (not theoretical) disparate impact",
    "No less restrictive alternative available"
  ],
  "taxonomy_stats": {
    "total_categories": 7,
    "total_subcategories": 21,
    "total_bias_types": 63
  }
}
```

**Use Case**: Display system architecture, agent roles, consensus rules, and complete taxonomy in the UI

---

### 2. `/api/reports/<report_name>/chunks` (GET)
**Purpose**: Get list of all chunks in a report with summary information

**Authentication**: Required (login_required)

**Example**: `/api/reports/labor_unions_pro_intervention/chunks`

**Response Structure**:
```json
{
  "report_name": "labor_unions_pro_intervention",
  "total_chunks": 8,
  "chunks": [
    {
      "chunk_id": 0,
      "section_title": "Executive Summary",
      "topic_summary": "Overview of policy recommendations",
      "text_preview": "First 200 characters of chunk text...",
      "bias_detected": true,
      "risk_level": "HIGH",
      "tags_count": 2
    },
    // ... more chunks
  ]
}
```

**Use Case**: Display navigable list of chunks in a report, showing which chunks contain detected biases

---

### 3. `/api/reports/<report_name>/chunks/<chunk_id>/debate` (GET)
**Purpose**: Get complete agent deliberation for a specific chunk

**Authentication**: Required (login_required)

**Example**: `/api/reports/labor_unions_pro_intervention/chunks/0/debate`

**Response Structure**:
```json
{
  "chunk_id": 0,
  "report_name": "labor_unions_pro_intervention",
  "section_title": "Executive Summary",
  "topic_summary": "Overview of policy recommendations",
  "text": "Complete chunk text...",
  "specifications": {
    "policy_name": "Union-Focused ALMP",
    "target_group": "Union members",
    "objectives": [...]
  },
  "agent_responses": [
    {
      "agent_id": "agent1_bias_hunter",
      "agent_name": "Agent1 Bias Hunter",
      "vote": "BIAS",
      "response": "Full agent 1 response text...",
      "quality_score": 0.85,
      "key_arguments": [
        "Argument 1",
        "Argument 2"
      ]
    },
    // ... agent2, agent3, moderator
  ],
  "consensus_analysis": {
    "pattern": "1✓ 2✗ 3✓",
    "agreement_level": "Split",
    "weighted_score": 45.2,
    "description": "Agent 2 necessity defense takes priority"
  },
  "moderator_decision": {
    "reasoning": "Full moderator reasoning...",
    "evidence_weights": {
      "direct_discrimination": 0,
      "proxy_discrimination": 2,
      "failed_necessity": 0,
      "high_impact": 1,
      "spec_alignment": 3
    },
    "bias_detected": false,
    "intentional_targeting": true,
    "risk_level": "LOW",
    "tags": [
      {
        "category": "program_design",
        "subcategory": "eligibility_criteria",
        "bias_type": "proxy_discrimination",
        "severity": "low",
        "evidence_phrases": ["must be union member"],
        "affected_groups": ["non-union workers"],
        "is_intentional_targeting": true
      }
    ]
  },
  "metadata": {
    "total_chunks": 8,
    "detection_date": "2025-01-19",
    "model": "gpt-4o"
  }
}
```

**Use Case**: Display complete agent deliberation for a specific chunk, showing all 4 agent responses, consensus analysis, and final determination

---

### 4. `/api/mad/preview-prompt` (POST)
**Purpose**: Preview a MAD prompt with sample data substituted

**Authentication**: Required (login_required)

**Request Body**:
```json
{
  "agent_id": "agent1",
  "sample_data": {
    "spec_context": "Policy targeting union members...",
    "chunk_text": "Sample policy text..."
  }
}
```

**Response Structure**:
```json
{
  "agent_id": "agent1",
  "system_prompt": "You are Dr. Sarah Chen...",
  "user_prompt": "EVIDENCE EXTRACTION TASK...\n\nALMP SPECIFICATIONS:\nPolicy targeting union members...\n\nTEXT:\nSample policy text...",
  "sample_data_used": {
    "spec_context": "Policy targeting union members...",
    "chunk_text": "Sample policy text..."
  }
}
```

**Use Case**: Allow users to preview what prompts are sent to each agent with real data substituted

---

## Implementation Details

### Files Modified:
- `api_server.py` (lines 1-916)
  - Added MAD system constants (lines 15-153): AGENT1_PERSONA, AGENT2_PERSONA, AGENT3_PERSONA, MODERATOR_PERSONA, CRITICAL_THINKING_PROMPTS, ALMP_BIAS_TAXONOMY
  - Added `/api/mad/configuration` endpoint (lines 449-722)
  - Added `/api/reports/<report_name>/chunks` endpoint (lines 724-758)
  - Added `/api/reports/<report_name>/chunks/<chunk_id>/debate` endpoint (lines 760-837)
  - Added `/api/mad/preview-prompt` endpoint (lines 839-916)

### Server Status:
- ✅ Backend server running on http://localhost:5000
- ✅ All 4 new endpoints active and accessible
- ✅ Existing endpoints unchanged and functional

---

## Next Steps: Frontend Implementation

To complete the UI restructuring to session-centric architecture, implement these React components:

### Priority 1: System Configuration Viewer
1. **Component**: `SystemConfigModal.js`
   - Fetches `/api/mad/configuration`
   - Displays agent cards, consensus matrix, evidence weights
   - Shows complete taxonomy browser

### Priority 2: Chunk-Level Navigation
2. **Component**: `ChunkList.js`
   - Fetches `/api/reports/{name}/chunks`
   - Lists all chunks with bias indicators
   - Click to navigate to chunk detail

3. **Component**: `ChunkDebateViewer.js`
   - Fetches `/api/reports/{name}/chunks/{id}/debate`
   - Displays 4 collapsible agent cards
   - Shows consensus visualization
   - Displays moderator decision with evidence weights

### Priority 3: Prompt Viewer
4. **Component**: `PromptViewerModal.js`
   - Calls `/api/mad/preview-prompt` with sample data
   - Shows system + user prompts for each agent
   - Allows users to see exactly what's sent to LLMs

### Priority 4: Navigation Restructure
5. Update `App.js` routing:
   - Keep existing report viewer for backward compatibility
   - Add new "System Configuration" button in navbar
   - Add "View Chunks" button in report detail page

---

## Testing the New Endpoints

You can test the endpoints using curl or the browser (after logging in):

### Test Configuration Endpoint:
```bash
curl -X GET http://localhost:5000/api/mad/configuration \
  -H "Content-Type: application/json" \
  --cookie "session=YOUR_SESSION_COOKIE"
```

### Test Chunks List:
```bash
curl -X GET http://localhost:5000/api/reports/labor_unions_pro_intervention/chunks \
  -H "Content-Type: application/json" \
  --cookie "session=YOUR_SESSION_COOKIE"
```

### Test Chunk Debate:
```bash
curl -X GET http://localhost:5000/api/reports/labor_unions_pro_intervention/chunks/0/debate \
  -H "Content-Type: application/json" \
  --cookie "session=YOUR_SESSION_COOKIE"
```

### Test Prompt Preview:
```bash
curl -X POST http://localhost:5000/api/mad/preview-prompt \
  -H "Content-Type: application/json" \
  --cookie "session=YOUR_SESSION_COOKIE" \
  -d '{
    "agent_id": "agent1",
    "sample_data": {
      "spec_context": "Policy for union members",
      "chunk_text": "Sample text"
    }
  }'
```

---

## Architecture Benefits

### Transparency
- Users can see complete agent architecture, roles, and prompts
- Every decision is traceable to specific agent responses
- Consensus rules are explicitly documented

### Granular Analysis
- View bias detection at chunk level, not just final summary
- See all 4 agent responses and their quality scores
- Understand how consensus was reached

### Educational
- Users learn how MAD system works
- Can preview prompts with their own data
- Understand conservative bias determination bar

### Research-Ready
- Complete data access for analysis
- All agent deliberations preserved
- Evidence weights quantified

---

## Summary

**Backend Implementation: 100% Complete**
- ✅ 4 new endpoints functional
- ✅ MAD system fully exposed via API
- ✅ Chunk-level analysis accessible
- ✅ Server running and tested

**Frontend Implementation: 0% Complete**
- Next: Create React components to consume these endpoints
- Next: Restructure navigation to session-centric view
- Next: Add system configuration viewer
- Next: Add chunk-level debate viewer

**Estimated Frontend Work**: 4-6 hours
- 3-4 new components (~800 lines)
- Routing updates (~100 lines)
- CSS styling (~400 lines)
