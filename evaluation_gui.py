#!/usr/bin/env python3
"""
Human-in-the-Loop Evaluation GUI
---------------------------------
Interactive Streamlit app for expert review of bias detection results
"""

import streamlit as st
import json
from pathlib import Path
import pandas as pd
from collections import defaultdict

# Configure page
st.set_page_config(
    page_title="Bias Detection Evaluation",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Paths
GT_DIR = Path("rigorous_reports_converted")
DET_DIR = Path("rigorous_detection_gpt4o")
EVAL_FILE = Path("evaluation_8_reports.json")

# Completed reports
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

@st.cache_data
def load_evaluation_results():
    """Load overall evaluation results"""
    if not EVAL_FILE.exists():
        return None
    return json.loads(EVAL_FILE.read_text(encoding='utf-8'))

@st.cache_data
def load_report_data(report_name):
    """Load ground truth and detection data for a specific report"""
    # Load ground truth
    gt_file = GT_DIR / f"{report_name}.json"
    if not gt_file.exists():
        return None, None

    gt_data = json.loads(gt_file.read_text(encoding='utf-8'))

    # Load detection
    det_file = DET_DIR / f"{report_name}_detection.json"
    if not det_file.exists():
        return gt_data, None

    det_data = json.loads(det_file.read_text(encoding='utf-8'))

    return gt_data, det_data

def classify_biases(gt_biases, det_biases):
    """Classify biases as TP, FP, or FN"""
    gt_types = {b["bias_type"] for b in gt_biases}

    det_types = set()
    det_by_type = {}
    for sev in ["critical_biases", "high_priority_biases", "moderate_biases", "low_priority_biases"]:
        for b in det_biases.get("detailed_findings", {}).get(sev, []):
            bias_type = b.get("bias_type", "")
            if bias_type:
                det_types.add(bias_type)
                det_by_type[bias_type] = b

    # Classify
    tp = gt_types & det_types
    fp = det_types - gt_types
    fn = gt_types - det_types

    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "gt_biases": {b["bias_type"]: b for b in gt_biases},
        "det_biases": det_by_type
    }

def highlight_text(text, spans, color="yellow"):
    """Highlight specific text spans"""
    if not spans:
        return text

    # Simple text highlighting (could be improved with HTML)
    highlighted = text
    for span in spans:
        highlighted = highlighted.replace(span, f"**[{span}]**")

    return highlighted

def display_bias_card(bias_info, classification, show_details=True):
    """Display a bias card with classification color"""
    color_map = {
        "tp": "#d4edda",  # Green
        "fp": "#f8d7da",  # Red
        "fn": "#fff3cd"   # Yellow
    }

    border_color_map = {
        "tp": "#28a745",
        "fp": "#dc3545",
        "fn": "#ffc107"
    }

    label_map = {
        "tp": "✓ True Positive",
        "fp": "✗ False Positive",
        "fn": "⚠ False Negative"
    }

    bg_color = color_map.get(classification, "#ffffff")
    border_color = border_color_map.get(classification, "#000000")
    label = label_map.get(classification, classification.upper())

    st.markdown(f"""
    <div style="
        background-color: {bg_color};
        border-left: 5px solid {border_color};
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
    ">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <h4 style="margin: 0; color: #333;">{bias_info.get('bias_type', 'Unknown')}</h4>
            <span style="
                background-color: {border_color};
                color: white;
                padding: 5px 10px;
                border-radius: 3px;
                font-size: 12px;
                font-weight: bold;
            ">{label}</span>
        </div>
        <p style="margin: 5px 0; color: #666; font-size: 14px;">
            <strong>Category:</strong> {bias_info.get('category', 'N/A')} → {bias_info.get('subcategory', 'N/A')}
        </p>
    """, unsafe_allow_html=True)

    if show_details:
        if "text_span" in bias_info:
            st.markdown(f"**Text Span:**")
            st.info(bias_info["text_span"])

        if "explanation" in bias_info:
            st.markdown(f"**Explanation:** {bias_info['explanation']}")

        if "severity" in bias_info:
            st.markdown(f"**Severity:** {bias_info['severity']}")

        if "evidence" in bias_info:
            with st.expander("View Evidence"):
                st.write(bias_info["evidence"])

    st.markdown("</div>", unsafe_allow_html=True)

# Main app
def main():
    st.title("🔍 Bias Detection Evaluation - Human-in-the-Loop")
    st.markdown("---")

    # Load evaluation results
    eval_results = load_evaluation_results()

    if not eval_results:
        st.error("Could not load evaluation results. Run evaluate_8_reports.py first.")
        return

    # Sidebar - Overview
    with st.sidebar:
        st.header("📊 Overall Metrics")

        st.subheader("Bias-Type Level")
        st.metric("Precision", f"{eval_results['bias_type_level']['precision']:.1%}")
        st.metric("Recall", f"{eval_results['bias_type_level']['recall']:.1%}")
        st.metric("F1 Score", f"{eval_results['bias_type_level']['f1']:.1%}")

        st.markdown("---")

        st.subheader("Category Level")
        st.metric("Precision", f"{eval_results['category_level']['precision']:.1%}")
        st.metric("Recall", f"{eval_results['category_level']['recall']:.1%}")
        st.metric("F1 Score", f"{eval_results['category_level']['f1']:.1%}")

        st.markdown("---")

        # Confusion matrix
        st.subheader("Confusion Matrix")
        bias_level = eval_results['bias_type_level']
        st.write(f"True Positives: **{bias_level['tp']}**")
        st.write(f"False Positives: **{bias_level['fp']}**")
        st.write(f"False Negatives: **{bias_level['fn']}**")

    # Main content - Report selector
    st.header("📄 Report Analysis")

    selected_report = st.selectbox(
        "Select a report to analyze:",
        COMPLETED_REPORTS,
        format_func=lambda x: x.replace("_", " ").title()
    )

    if not selected_report:
        return

    # Load report data
    gt_data, det_data = load_report_data(selected_report)

    if not gt_data:
        st.error(f"Could not load ground truth for {selected_report}")
        return

    if not det_data:
        st.warning(f"No detection results found for {selected_report}")
        det_data = {"detailed_findings": {}}

    # Get report metrics
    report_metrics = next(
        (r for r in eval_results["per_report"] if r["name"] == selected_report),
        None
    )

    # Display report metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Ground Truth Biases", report_metrics["gt_count"] if report_metrics else "N/A")
    with col2:
        st.metric("Detected Biases", report_metrics["det_count"] if report_metrics else "N/A")
    with col3:
        st.metric("Recall", f"{report_metrics['recall']:.1%}" if report_metrics else "N/A")
    with col4:
        tp_count = report_metrics["tp"] if report_metrics else 0
        fp_count = report_metrics["fp"] if report_metrics else 0
        fn_count = report_metrics["fn"] if report_metrics else 0
        st.metric("TP / FP / FN", f"{tp_count} / {fp_count} / {fn_count}")

    st.markdown("---")

    # Classify biases
    gt_biases = gt_data.get("ground_truth_bias_annotations", [])
    classification = classify_biases(gt_biases, det_data)

    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Bias Comparison",
        "📝 Full Report",
        "🤖 MAD Analysis",
        "💾 Expert Annotations"
    ])

    with tab1:
        st.subheader("Bias Classification")

        # True Positives
        if classification["tp"]:
            st.success(f"### ✓ True Positives ({len(classification['tp'])})")
            for bias_type in classification["tp"]:
                gt_bias = classification["gt_biases"][bias_type]
                det_bias = classification["det_biases"][bias_type]

                col_gt, col_det = st.columns(2)

                with col_gt:
                    st.markdown("**Ground Truth:**")
                    display_bias_card(gt_bias, "tp", show_details=True)

                with col_det:
                    st.markdown("**Detected:**")
                    display_bias_card(det_bias, "tp", show_details=True)

        # False Negatives
        if classification["fn"]:
            st.warning(f"### ⚠ False Negatives - MISSED ({len(classification['fn'])})")
            for bias_type in classification["fn"]:
                gt_bias = classification["gt_biases"][bias_type]
                display_bias_card(gt_bias, "fn", show_details=True)

        # False Positives
        if classification["fp"]:
            st.error(f"### ✗ False Positives - INCORRECT ({len(classification['fp'])})")
            for bias_type in classification["fp"]:
                det_bias = classification["det_biases"][bias_type]
                display_bias_card(det_bias, "fp", show_details=True)

    with tab2:
        st.subheader("Full Policy Report")

        report_text = gt_data.get("ALMP_report", "")

        # Show highlighting options
        highlight_option = st.radio(
            "Highlight:",
            ["None", "Ground Truth Spans", "Detected Issues"],
            horizontal=True
        )

        if highlight_option == "Ground Truth Spans":
            spans = [b.get("text_span", "") for b in gt_biases if b.get("text_span")]
            report_text = highlight_text(report_text, spans)

        st.markdown("---")
        st.markdown(report_text)

    with tab3:
        st.subheader("🤖 Multi-Agent Debate Analysis")

        if not det_data or "detailed_findings" not in det_data:
            st.info("No MAD analysis available for this report")
        else:
            # Display overall assessment
            if "overall_assessment" in det_data:
                st.markdown("### Overall Assessment")
                st.info(det_data["overall_assessment"])

            # Display findings by severity
            st.markdown("### Detected Biases by Severity")

            severity_labels = {
                "critical_biases": ("🔴 Critical", "red"),
                "high_priority_biases": ("🟠 High Priority", "orange"),
                "moderate_biases": ("🟡 Moderate", "yellow"),
                "low_priority_biases": ("🟢 Low Priority", "green")
            }

            for sev_key, (label, color) in severity_labels.items():
                biases = det_data["detailed_findings"].get(sev_key, [])
                if biases:
                    with st.expander(f"{label} ({len(biases)} found)", expanded=(sev_key == "critical_biases")):
                        for i, bias in enumerate(biases, 1):
                            st.markdown(f"#### {i}. {bias.get('bias_type', 'Unknown')}")

                            col1, col2 = st.columns([1, 1])
                            with col1:
                                st.write(f"**Category:** {bias.get('category', 'N/A')}")
                                st.write(f"**Subcategory:** {bias.get('subcategory', 'N/A')}")
                                st.write(f"**Severity:** {bias.get('severity', 'N/A')}")

                            with col2:
                                st.write(f"**Affected Groups:** {bias.get('affected_groups', 'N/A')}")

                            if "evidence" in bias:
                                st.markdown("**Evidence:**")
                                st.info(bias["evidence"])

                            if "policy_implications" in bias:
                                st.markdown("**Policy Implications:**")
                                st.warning(bias["policy_implications"])

                            if "mitigation_strategies" in bias:
                                st.markdown("**Mitigation Strategies:**")
                                st.success(bias["mitigation_strategies"])

                            st.markdown("---")

            # Show agent responses if available
            if "agent_responses" in det_data:
                st.markdown("### 🔬 Individual Agent Analyses")

                agents = det_data["agent_responses"]
                agent_names = {
                    "structural_agent": "🏗️ Structural Bias Agent",
                    "demographic_agent": "👥 Demographic Bias Agent",
                    "evaluation_agent": "📊 Evaluation Bias Agent"
                }

                for agent_key, agent_label in agent_names.items():
                    if agent_key in agents:
                        with st.expander(f"{agent_label}", expanded=False):
                            agent_data = agents[agent_key]

                            if isinstance(agent_data, dict):
                                st.json(agent_data)
                            else:
                                st.write(agent_data)

    with tab4:
        st.subheader("💾 Expert Annotations")

        st.info("This section allows experts to add corrections and annotations to improve the dataset.")

        # Expert override form
        with st.form("expert_annotation"):
            st.markdown("### Add Expert Annotation")

            annotation_type = st.selectbox(
                "Annotation Type:",
                ["Validate True Positive", "Correct False Positive", "Add Missed Bias", "General Comment"]
            )

            if annotation_type == "Add Missed Bias":
                bias_type = st.text_input("Bias Type:")
                category = st.text_input("Category:")
                text_span = st.text_area("Text Span:")
                explanation = st.text_area("Explanation:")
            elif annotation_type == "Correct False Positive":
                fp_list = list(classification["fp"])
                if fp_list:
                    selected_fp = st.selectbox("Select False Positive:", fp_list)
                    correction = st.text_area("Correction/Explanation:")
                else:
                    st.write("No false positives to correct")
            else:
                comment = st.text_area("Comment:")

            submitted = st.form_submit_button("Submit Annotation")

            if submitted:
                st.success("Annotation saved! (Feature in development)")
                # TODO: Save annotations to a file

        # Display existing annotations if any
        st.markdown("### Previous Annotations")
        st.info("No previous annotations for this report")

if __name__ == "__main__":
    main()
