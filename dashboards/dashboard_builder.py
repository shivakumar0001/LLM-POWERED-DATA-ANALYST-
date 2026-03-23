import streamlit as st
import json
import numpy as np
import pandas as pd
from dashboards.chart_factory import ChartFactory


_WIDGET_TYPES = [
    "Bar Chart", "Line Chart", "Scatter Plot", "Histogram",
    "Box Plot", "Pie Chart", "Area Chart", "Heatmap",
    "KPI Card", "Data Table",
]

_LAYOUTS = {
    "1 column": 1,
    "2 columns": 2,
    "3 columns": 3,
    "Mixed (2+1)": 2,
}


class DashboardBuilder:
    """Interactive drag-and-drop style dashboard builder."""

    def __init__(self, df: pd.DataFrame = None, palette: str = "Indigo", template: str = "plotly"):
        self.df = df
        self.factory = ChartFactory(template=template, palette=palette)
        if "dashboard_widgets" not in st.session_state:
            st.session_state.dashboard_widgets = []

    # ── Public API ────────────────────────────────────────────────────────────

    def render_builder(self):
        """Render the widget builder panel."""
        nums = self._nums()
        cats = self._cats()

        with st.expander("➕ Add Widget", expanded=len(st.session_state.dashboard_widgets) == 0):
            c1, c2 = st.columns(2)
            widget_type = c1.selectbox("Widget type", _WIDGET_TYPES, key="wb_type")
            widget_title = c2.text_input("Widget title (optional)", key="wb_title",
                                          placeholder=f"My {widget_type}")

            config = {"type": widget_type, "title": widget_title or widget_type}

            if widget_type in ("Bar Chart", "Line Chart", "Area Chart"):
                c3, c4, c5 = st.columns(3)
                config["x"] = c3.selectbox("X axis", (cats + nums) or ["—"], key="wb_x")
                config["y"] = c4.selectbox("Y axis", nums or ["—"], key="wb_y")
                config["color"] = c5.selectbox("Color by", ["None"] + cats, key="wb_color")

            elif widget_type == "Scatter Plot":
                c3, c4, c5 = st.columns(3)
                config["x"] = c3.selectbox("X axis", nums or ["—"], key="wb_x")
                config["y"] = c4.selectbox("Y axis", nums[1:] or nums or ["—"], key="wb_y")
                config["color"] = c5.selectbox("Color by", ["None"] + cats, key="wb_color")
                config["trendline"] = st.checkbox("Show trendline", key="wb_trend")

            elif widget_type in ("Histogram", "Box Plot"):
                c3, c4 = st.columns(2)
                config["col"] = c3.selectbox("Column", nums or ["—"], key="wb_col")
                if cats and widget_type == "Box Plot":
                    config["group"] = c4.selectbox("Group by", ["None"] + cats, key="wb_group")

            elif widget_type == "Pie Chart":
                c3, c4 = st.columns(2)
                config["names"] = c3.selectbox("Categories", cats or nums or ["—"], key="wb_names")
                config["values"] = c4.selectbox("Values", nums or ["—"], key="wb_values")

            elif widget_type == "Heatmap":
                config["cols"] = st.multiselect("Columns (blank = all numeric)", nums, key="wb_hm_cols")

            elif widget_type == "KPI Card":
                c3, c4, c5 = st.columns(3)
                config["col"] = c3.selectbox("Column", nums or ["—"], key="wb_kpi_col")
                config["agg"] = c4.selectbox("Aggregation", ["Sum","Mean","Max","Min","Count"], key="wb_kpi_agg")
                config["prefix"] = c5.text_input("Prefix", key="wb_kpi_prefix", placeholder="$")

            elif widget_type == "Data Table":
                config["max_rows"] = st.slider("Max rows", 5, 100, 10, key="wb_tbl_rows")
                config["cols"] = st.multiselect("Columns (blank = all)", self.df.columns.tolist() if self.df is not None else [], key="wb_tbl_cols")

            if st.button("➕ Add to Dashboard", use_container_width=True, type="primary"):
                st.session_state.dashboard_widgets.append(config)
                st.success(f"✅ Added: {config['title']}")
                st.rerun()

    def render_dashboard(self, layout: str = "2 columns"):
        """Render all widgets in the chosen layout."""
        widgets = st.session_state.dashboard_widgets

        if not widgets:
            st.markdown("""
            <div style='text-align:center;padding:3rem;background:#f9fafb;
                border-radius:14px;border:2px dashed #e5e7eb;color:#9ca3af'>
              <div style='font-size:2.5rem;margin-bottom:.5rem'>📊</div>
              <div style='font-size:1rem;font-weight:600'>Your dashboard is empty</div>
              <div style='font-size:.85rem;margin-top:.3rem'>Use "Add Widget" above to build your custom dashboard</div>
            </div>
            """, unsafe_allow_html=True)
            return

        ncols = _LAYOUTS.get(layout, 2)

        # Render in grid
        for i in range(0, len(widgets), ncols):
            cols = st.columns(ncols)
            for j, widget in enumerate(widgets[i:i+ncols]):
                with cols[j]:
                    self._render_widget(widget, idx=i+j)

    def render_controls(self):
        """Render dashboard management controls."""
        widgets = st.session_state.dashboard_widgets
        if not widgets:
            return

        c1, c2, c3, c4 = st.columns(4)

        if c1.button("🗑️ Clear All", use_container_width=True):
            st.session_state.dashboard_widgets = []
            st.rerun()

        if c2.button("💾 Save Layout", use_container_width=True):
            layout_json = json.dumps(st.session_state.dashboard_widgets, indent=2)
            st.download_button("⬇ Download Layout JSON", layout_json.encode(),
                               "dashboard_layout.json", "application/json",
                               use_container_width=True)

        uploaded = c3.file_uploader("📂 Load Layout", type="json",
                                     key="load_layout", label_visibility="collapsed")
        if uploaded:
            try:
                loaded = json.loads(uploaded.read())
                st.session_state.dashboard_widgets = loaded
                st.success(f"✅ Loaded {len(loaded)} widgets.")
                st.rerun()
            except Exception as e:
                st.error(f"Invalid layout file: {e}")

        c4.markdown(f"<div style='padding:.5rem;font-size:.82rem;color:#6b7280;"
                    f"text-align:center'>{len(widgets)} widget{'s' if len(widgets)!=1 else ''}</div>",
                    unsafe_allow_html=True)

    # ── Widget renderer ───────────────────────────────────────────────────────

    def _render_widget(self, config: dict, idx: int):
        wtype = config.get("type", "")
        title = config.get("title", wtype)
        df = self.df

        # Widget header with delete button
        hc1, hc2 = st.columns([5, 1])
        hc1.markdown(f"<div style='font-size:.85rem;font-weight:700;color:#374151;"
                     f"padding:.2rem 0'>{title}</div>", unsafe_allow_html=True)
        if hc2.button("✕", key=f"del_widget_{idx}", help="Remove widget"):
            st.session_state.dashboard_widgets.pop(idx)
            st.rerun()

        if df is None or df.empty:
            st.info("No data loaded.")
            return

        try:
            if wtype == "Bar Chart":
                x, y = config.get("x"), config.get("y")
                color = config.get("color") if config.get("color") != "None" else None
                if x and y and x in df.columns and y in df.columns:
                    agg = df.groupby(x)[y].mean().reset_index() if x in self._cats() else df
                    fig = self.factory.bar(agg, x, y, title, color=color)
                    st.plotly_chart(fig, use_container_width=True)

            elif wtype == "Line Chart":
                x, y = config.get("x"), config.get("y")
                color = config.get("color") if config.get("color") != "None" else None
                if x and y and x in df.columns and y in df.columns:
                    fig = self.factory.line(df, x, y, title, color=color)
                    st.plotly_chart(fig, use_container_width=True)

            elif wtype == "Area Chart":
                x, y = config.get("x"), config.get("y")
                if x and y and x in df.columns and y in df.columns:
                    fig = self.factory.area(df, x, y, title)
                    st.plotly_chart(fig, use_container_width=True)

            elif wtype == "Scatter Plot":
                x, y = config.get("x"), config.get("y")
                color = config.get("color") if config.get("color") != "None" else None
                if x and y and x in df.columns and y in df.columns:
                    fig = self.factory.scatter(df, x, y, title, color=color,
                                               trendline=config.get("trendline", False))
                    st.plotly_chart(fig, use_container_width=True)

            elif wtype == "Histogram":
                col = config.get("col")
                if col and col in df.columns:
                    fig = self.factory.histogram(df, col, title)
                    st.plotly_chart(fig, use_container_width=True)

            elif wtype == "Box Plot":
                col = config.get("col")
                group = config.get("group") if config.get("group") != "None" else None
                if col and col in df.columns:
                    fig = self.factory.box(df, x=group, y=col, title=title, color=group)
                    st.plotly_chart(fig, use_container_width=True)

            elif wtype == "Pie Chart":
                names, values = config.get("names"), config.get("values")
                if names and values and names in df.columns and values in df.columns:
                    agg = df.groupby(names)[values].sum().reset_index()
                    fig = self.factory.pie(agg, names, values, title)
                    st.plotly_chart(fig, use_container_width=True)

            elif wtype == "Heatmap":
                cols = config.get("cols") or None
                fig = self.factory.heatmap(df, cols, title)
                st.plotly_chart(fig, use_container_width=True)

            elif wtype == "KPI Card":
                col = config.get("col")
                agg_fn = config.get("agg", "Sum")
                prefix = config.get("prefix", "")
                if col and col in df.columns:
                    s = df[col].dropna()
                    agg_map = {"Sum": s.sum, "Mean": s.mean, "Max": s.max,
                               "Min": s.min, "Count": s.count}
                    val = agg_map.get(agg_fn, s.sum)()
                    fig = self.factory.kpi(val, f"{agg_fn} of {col}", prefix=prefix)
                    st.plotly_chart(fig, use_container_width=True)

            elif wtype == "Data Table":
                max_rows = config.get("max_rows", 10)
                cols = config.get("cols") or df.columns.tolist()
                valid_cols = [c for c in cols if c in df.columns]
                st.dataframe(df[valid_cols].head(max_rows), use_container_width=True)

        except Exception as e:
            st.warning(f"Widget error: {e}")

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _nums(self):
        if self.df is None:
            return []
        return self.df.select_dtypes(include=np.number).columns.tolist()

    def _cats(self):
        if self.df is None:
            return []
        return self.df.select_dtypes(include="object").columns.tolist()
