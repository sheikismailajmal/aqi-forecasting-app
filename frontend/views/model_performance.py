"""Model Performance and Evaluation Dashboard (Phase 8)."""

from __future__ import annotations

import html
import pandas as pd
import streamlit as st

from frontend.charts import (
    PLOTLY_CHART_CONFIG,
    build_model_comparison_figure,
    build_station_performance_figure,
)
from frontend.components import (
    _load_base64,
    _strip_html_indent,
    render_page_header,
    render_stat_card,
    render_themed_table,
)
from frontend.config import PROJECT_ROOT, format_station_name
from frontend.data_loader import (
    get_cached_dataset,
    get_cached_evaluation_tables,
    get_model_bundle,
)

ASSETS_DIR = PROJECT_ROOT / "assets"

_METRIC_OPTIONS: dict[str, tuple[str, bool, str]] = {
    "MAE (AQI pts)": ("MAE", True, "Mean Absolute Error — lower is better"),
    "RMSE (AQI pts)": ("RMSE", True, "Root Mean Squared Error — lower is better"),
    "R² score": ("R2", False, "Coefficient of determination — higher is better (not % accuracy)"),
    "Category Accuracy (%)": ("Cat_Acc_%", False, "Exact 6-band CPCB agreement — higher is better"),
}

_STATION_METRICS: dict[str, tuple[str, bool, str]] = {
    "MAE (AQI pts)": ("MAE", True, "Mean Absolute Error"),
    "RMSE (AQI pts)": ("RMSE", True, "Root Mean Squared Error"),
    "R² score": ("R2", False, "R² score"),
    "Category Accuracy (%)": ("Category_Acc_%", False, "Category Accuracy (%)"),
}

_DIAGNOSTIC_IMAGES: list[tuple[str, str, str]] = [
    (
        "Actual_vs_Predicted.png",
        "Actual vs. predicted AQI trajectory (saved 2026 evaluation)",
        "Pre-rendered evaluation output from the team's training pipeline.",
    ),
    (
        "Prediction_Scatter.png",
        "Actual vs. predicted AQI scatter plot",
        "Points along the diagonal represent exact agreement between observed and predicted AQI.",
    ),
    (
        "Error_Distribution.png",
        "Residual error distribution",
        "Shows the spread of prediction errors (outliers reflect sudden pollution spikes).",
    ),
    (
        "Confusion_Matrix.png",
        "Six-category CPCB confusion matrix",
        "Pre-rendered evaluation matrix across Good, Satisfactory, Moderately Polluted, Poor, Very Poor, and Severe.",
    ),
    (
        "Station_Wise_MAE.png",
        "Station-wise MAE summary",
        "Highlights error variation across the 10 evaluated monitoring stations.",
    ),
]


def render(theme_mode: str = "dark") -> None:
    try:
        tables = get_cached_evaluation_tables()
        _, features = get_model_bundle()
        ml_df = get_cached_dataset()
    except Exception as exc:
        render_page_header(title="Model Performance")
        st.error(f"Could not load evaluation artifacts or model metadata: {exc}")
        return

    fm_df = tables.get("final_metrics", pd.DataFrame())
    mc_df = tables.get("model_comparison", pd.DataFrame())
    sp_df = tables.get("station_performance", pd.DataFrame())

    if fm_df.empty:
        render_page_header(title="Model Performance")
        st.warning("Final model evaluation metrics are unavailable.")
        return

    fm = fm_df.iloc[0]
    target_years = pd.to_datetime(ml_df["Target_Date"], format="mixed", errors="coerce").dt.year
    cnt_22_24 = int(((target_years >= 2022) & (target_years <= 2024)).sum())
    cnt_2025 = int((target_years == 2025).sum())
    cnt_22_25 = int(((target_years >= 2022) & (target_years <= 2025)).sum())
    cnt_2026 = int((target_years == 2026).sum())

    render_page_header(
        title="Model Performance",
        description="Saved out-of-sample evaluation metrics, baseline comparisons, and known limitations.",
    )

    # 1. Compact selected model summary
    st.markdown(
        _strip_html_indent(
            f"""
            <div class="aq-card" style="padding:18px 22px;margin-bottom:20px;">
                <p class="aq-card-title" style="margin-bottom:6px;">{html.escape(str(fm["Model"]))}</p>
                <p class="aq-card-body" style="margin:0;">
                    A gradient-boosted tree regression model (LightGBM) trained to predict the
                    <strong>next-day change (delta) in AQI</strong>. The predicted delta is added to the
                    station's latest recorded AQI and clipped to the valid <code>0&ndash;500</code> CPCB range.
                    Inputs span <strong>{len(features)} features</strong> across historical AQI lags/trends,
                    pollutant averages, meteorological readings, calendar features, and station identity.
                    Verified model-ready rows for 2022&ndash;2025 training: <strong>{cnt_22_25:,}</strong>
                    (evaluation period 2026: <strong>{int(fm["Test_Samples"]):,}</strong> saved test samples).
                </p>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    # 2. Four primary metric cards (loaded dynamically from CSVs)
    cat_acc_display = (
        f"{float(mc_df[mc_df['Model'].str.contains('LightGBM', case=False)]['Cat_Acc_%'].iloc[0]):.2f}%"
        if (not mc_df.empty and mc_df["Model"].str.contains("LightGBM", case=False).any())
        else f"{float(fm['Category_Accuracy_%']):.1f}%"
    )
    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        render_stat_card(
            "MAE",
            f"{float(fm['MAE']):.2f}",
            "AQI points · average absolute error (lower is better)",
        )
    with k2:
        render_stat_card(
            "RMSE",
            f"{float(fm['RMSE']):.2f}",
            "AQI points · penalizes larger spikes (lower is better)",
        )
    with k3:
        render_stat_card(
            "R² score",
            f"{float(fm['R2']):.4f}",
            "Variance explained on 2026 evaluation (not % accuracy)",
        )
    with k4:
        render_stat_card(
            "Category accuracy",
            cat_acc_display,
            "Exact CPCB band match (not individual confidence)",
        )
    st.caption(
        f"Note: Final Model Metrics.csv reports rounded category accuracy ({float(fm['Category_Accuracy_%']):.1f}%); "
        "Model_Comparison.csv reports 2 decimals (77.74%)."
    )

    # 3. Model comparison section
    st.markdown(
        '<p class="aq-section-title" style="margin-top:20px;">Model comparison</p>'
        '<p class="aq-section-sub" style="margin-bottom:10px;">'
        "Persistence predicts tomorrow's AQI equal to today's recorded AQI. "
        "LightGBM was selected for its lowest MAE and highest category accuracy — it does not win every metric.</p>",
        unsafe_allow_html=True,
    )
    if mc_df.empty:
        st.info("Model comparison table is unavailable.")
    else:
        cmp_metric_label = st.segmented_control(
            "Comparison metric",
            options=list(_METRIC_OPTIONS.keys()),
            default="MAE (AQI pts)",
            label_visibility="collapsed",
            key="eval_cmp_metric",
        )
        m_col, lower_better, m_hint = _METRIC_OPTIONS[cmp_metric_label or "MAE (AQI pts)"]
        st.plotly_chart(
            build_model_comparison_figure(
                mc_df, metric_col=m_col, metric_label=cmp_metric_label or "MAE (AQI pts)",
                lower_is_better=lower_better, theme_mode=theme_mode, height=250,
            ),
            width="stretch",
            config=PLOTLY_CHART_CONFIG,
        )
        # Dynamic MAE improvement over Persistence Baseline
        lgb_rows = mc_df[mc_df["Model"].str.contains("LightGBM", case=False)]
        per_rows = mc_df[mc_df["Model"].str.contains("Persistence", case=False)]
        if not lgb_rows.empty and not per_rows.empty:
            lgb_mae = float(lgb_rows["MAE"].iloc[0])
            per_mae = float(per_rows["MAE"].iloc[0])
            if per_mae > 0:
                pct_imp = ((per_mae - lgb_mae) / per_mae) * 100.0
                st.caption(
                    f"{m_hint}. LightGBM MAE ({lgb_mae:.2f}) improves over Persistence ({per_mae:.2f}) "
                    f"by **{pct_imp:.2f}%**."
                )
        mc_rows = [
            [
                str(r["Model"]),
                f"{float(r['MAE']):.2f}",
                f"{float(r['RMSE']):.2f}",
                f"{float(r['R2']):.4f}",
                f"{float(r['Cat_Acc_%']):.2f}%",
            ]
            for _, r in mc_df.iterrows()
        ]
        render_themed_table(
            headers=["Model", "MAE", "RMSE", "R²", "Category Acc"],
            rows=mc_rows,
            align=["left", "right", "right", "right", "right"],
        )

    # 4. Station-wise performance section
    st.markdown(
        '<p class="aq-section-title" style="margin-top:24px;">Station-wise performance</p>'
        '<p class="aq-section-sub" style="margin-bottom:10px;">'
        "Accuracy varies substantially across stations — aggregate metrics do not guarantee equal error everywhere. "
        "Your currently selected station is highlighted when present.</p>",
        unsafe_allow_html=True,
    )
    if sp_df.empty:
        st.info("Station-wise evaluation table is unavailable.")
    else:
        st_work = sp_df.copy()
        st_work["display_name"] = st_work["Station"].map(format_station_name)
        st_metric_label = st.segmented_control(
            "Station metric",
            options=list(_STATION_METRICS.keys()),
            default="MAE (AQI pts)",
            label_visibility="collapsed",
            key="eval_station_metric",
        )
        sm_col, sm_lower, sm_title = _STATION_METRICS[st_metric_label or "MAE (AQI pts)"]
        selected_sid = st.session_state.get("selected_station")
        st.plotly_chart(
            build_station_performance_figure(
                st_work,
                metric_col=sm_col,
                metric_label=sm_title,
                lower_is_better=sm_lower,
                selected_station_id=selected_sid,
                theme_mode=theme_mode,
                height=350,
            ),
            width="stretch",
            config=PLOTLY_CHART_CONFIG,
        )
        sorted_tbl = st_work.sort_values(sm_col, ascending=sm_lower).reset_index(drop=True)
        active_st_idx = None
        st_rows = []
        for idx, r in sorted_tbl.iterrows():
            if selected_sid and str(r["Station"]) == str(selected_sid):
                active_st_idx = idx
            st_rows.append(
                [
                    str(r["display_name"]),
                    f"{int(r['Days']):,}",
                    f"{float(r['MAE']):.2f}",
                    f"{float(r['RMSE']):.2f}",
                    f"{float(r['R2']):.4f}",
                    f"{float(r['Category_Acc_%']):.2f}%",
                ]
            )
        render_themed_table(
            headers=["Station", "Test Days", "MAE", "RMSE", "R²", "Category Acc"],
            rows=st_rows,
            align=["left", "right", "right", "right", "right", "right"],
            highlight_row_index=active_st_idx,
        )

    # 5. High-pollution alert detection (> 200)
    tp = int(fm["Caught_Alerts"])
    fn = int(fm["Missed_Alerts"])
    fp = int(fm["False_Alerts"])
    total_n = int(fm["Test_Samples"])
    tn = max(0, total_n - (tp + fn + fp))
    precision = (tp / (tp + fp)) if (tp + fp) > 0 else None
    recall = (tp / (tp + fn)) if (tp + fn) > 0 else None
    f1 = (
        (2 * precision * recall / (precision + recall))
        if (precision is not None and recall is not None and (precision + recall) > 0)
        else None
    )

    st.markdown(
        '<p class="aq-section-title" style="margin-top:24px;">High-pollution alert detection (AQI &gt; 200)</p>'
        '<p class="aq-section-sub" style="margin-bottom:10px;">'
        "Evaluates whether the model flags actual high-pollution days (> 200). "
        "It does not guarantee detection of every high-pollution event.</p>",
        unsafe_allow_html=True,
    )
    a1, a2, a3, a4 = st.columns(4, gap="medium")
    with a1:
        render_stat_card("Detected (TP)", f"{tp:,}", "High-pollution days correctly flagged")
    with a2:
        render_stat_card("Missed (FN)", f"{fn:,}", "High-pollution days not flagged")
    with a3:
        render_stat_card("False alerts (FP)", f"{fp:,}", "Alerts raised when actual AQI ≤ 200")
    with a4:
        render_stat_card("True negatives (TN)*", f"{tn:,}", "Derived: Test samples − (TP + FN + FP)")

    st.markdown(
        f"**Precision:** `{f'{precision*100:.2f}%' if precision is not None else 'N/A'}` "
        "*(share of raised alerts that were truly > 200)* &nbsp;·&nbsp; "
        f"**Recall:** `{f'{recall*100:.2f}%' if recall is not None else 'N/A'}` "
        f"*(share of actual > 200 days detected; CSV: {float(fm['High_Pollution_Recall_%']):.1f}%)* &nbsp;·&nbsp; "
        f"**F1 score:** `{f'{f1*100:.2f}%' if f1 is not None else 'N/A'}` "
        "*(harmonic balance of precision and recall)*"
    )
    st.caption(
        "*True negatives (TN), Precision, and F1 are derived mathematically from the saved counts "
        "(`Test_Samples`, `Caught_Alerts`, `Missed_Alerts`, `False_Alerts`) in `data/Final Model Metrics.csv`."
    )

    # 6. Detailed diagnostics, methodology & limitations in clean tabs
    tab_plots, tab_method, tab_limits = st.tabs(
        ["Diagnostic Plots", "Evaluation Methodology", "Limitations"]
    )

    with tab_plots:
        st.info(
            "Saved row-level evaluation predictions (`Test Predictions.csv`) and numeric confusion-matrix "
            "tables are not stored in this repository, so interactive actual-vs-predicted scatter, residual, "
            "and 6-category confusion-matrix charts are omitted rather than fabricated. The verified "
            "pre-rendered plots saved in `assets/` are shown below."
        )
        adapt_dark = False
        if theme_mode == "dark":
            adapt_dark = st.toggle(
                "Adapt diagnostic plots for dark mode",
                value=True,
                key="eval_diag_adapt_dark",
            )
        frame_cls = "aq-diag-frame aq-diag-frame-dark" if adapt_dark else "aq-diag-frame"
        for fname, title, caption in _DIAGNOSTIC_IMAGES:
            fpath = ASSETS_DIR / fname
            if fpath.exists():
                b64_img = _load_base64(str(fpath))
                st.markdown(f"**{title}**")
                st.markdown(
                    f'<div class="{frame_cls}">'
                    f'<img src="data:image/png;base64,{b64_img}" alt="{title}" style="width:100%;height:auto;display:block;">'
                    f"</div>",
                    unsafe_allow_html=True,
                )
                st.caption(caption)
            else:
                st.caption(f"Image unavailable: `assets/{fname}`")

    with tab_method:
        st.markdown(
            "Chronological splitting prevents future data leakage in time-series forecasting "
            "(the model is trained only on earlier periods to predict later dates):"
        )
        render_themed_table(
            headers=["Period (Target Date)", "Role", "Rows in ML_Ready_Dataset.csv"],
            rows=[
                ["2022–2024", "Initial training", f"{cnt_22_24:,}"],
                ["2025", "Validation & model development", f"{cnt_2025:,}"],
                ["2022–2025", "Final model training", f"{cnt_22_25:,}"],
                ["2026", "Reported evaluation period", f"{cnt_2026:,} (saved eval: {total_n:,})"],
            ],
            align=["left", "left", "right"],
        )
        st.warning(
            "**Transparency disclosure:** Earlier 2026 evaluation results informed subsequent "
            "model-development decisions. Therefore, the reported 2026 evaluation should **not** be "
            "interpreted as a completely untouched independent test set. A future unseen evaluation "
            "period would provide stronger evidence of out-of-sample generalization."
        )

    with tab_limits:
        st.markdown(
            "- **Historical dataset-based forecasting:** Uses archived CPCB observations; not validated for live operational forecasting.\n"
            "- **One-day forecast horizon:** Supports next-day predictions only.\n"
            "- **Station-level variation:** Errors vary widely (e.g., much lower MAE at Thrissur than at Delhi Anand Vihar).\n"
            "- **Missing & uneven coverage:** Some stations have fewer days or seasonal gaps; 4 stations are excluded from modeling.\n"
            "- **Sudden spikes:** Tree-based delta models struggle to anticipate abrupt, unprecedented pollution episodes.\n"
            "- **Alert tradeoffs:** High-pollution detection still incurs missed events (FN) and false alerts (FP).\n"
            "- **No prediction intervals:** Uncertainty bands are omitted because no validated interval method is included.\n"
            "- **Independent evaluation needed:** True generalization requires evaluation on future unseen data."
        )
