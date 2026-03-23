import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np


PALETTES = {
    "Indigo": ["#6366f1","#8b5cf6","#a855f7","#c084fc","#e879f9"],
    "Emerald": ["#10b981","#059669","#34d399","#6ee7b7","#a7f3d0"],
    "Sunset": ["#f59e0b","#ef4444","#f97316","#ec4899","#8b5cf6"],
    "Ocean": ["#0ea5e9","#06b6d4","#3b82f6","#6366f1","#8b5cf6"],
}


class ChartFactory:
    """Factory for creating styled chart types."""

    def __init__(self, template="plotly", palette="Indigo"):
        self.template = template
        self.colors = PALETTES.get(palette, PALETTES["Indigo"])

    # ── Basic charts ──────────────────────────────────────────────────────────

    def bar(self, df, x, y, title="Bar Chart", color=None, horizontal=False):
        kwargs = dict(x=x, y=y, title=title, template=self.template,
                      color_discrete_sequence=self.colors)
        if color:
            kwargs["color"] = color
        if horizontal:
            kwargs["x"], kwargs["y"] = y, x
            kwargs["orientation"] = "h"
        fig = px.bar(df, **kwargs)
        return self._style(fig)

    def line(self, df, x, y, title="Line Chart", color=None):
        kwargs = dict(x=x, y=y, title=title, template=self.template,
                      color_discrete_sequence=self.colors)
        if color:
            kwargs["color"] = color
        fig = px.line(df, **kwargs)
        return self._style(fig)

    def scatter(self, df, x, y, title="Scatter Plot", color=None, size=None, trendline=False):
        kwargs = dict(x=x, y=y, title=title, template=self.template,
                      color_discrete_sequence=self.colors, opacity=0.75)
        if color:
            kwargs["color"] = color
        if size:
            kwargs["size"] = size
        if trendline and len(df) < 5000:
            kwargs["trendline"] = "ols"
        fig = px.scatter(df, **kwargs)
        return self._style(fig)

    def pie(self, df, names, values, title="Pie Chart", hole=0.4):
        fig = px.pie(df, names=names, values=values, title=title,
                     color_discrete_sequence=self.colors, hole=hole,
                     template=self.template)
        return self._style(fig)

    def histogram(self, df, x, title="Distribution", nbins=30, marginal="box"):
        fig = px.histogram(df, x=x, title=title, nbins=nbins, marginal=marginal,
                           template=self.template, color_discrete_sequence=self.colors)
        return self._style(fig)

    def box(self, df, x=None, y=None, title="Box Plot", color=None):
        kwargs = dict(title=title, template=self.template,
                      color_discrete_sequence=self.colors)
        if x:
            kwargs["x"] = x
        if y:
            kwargs["y"] = y
        if color:
            kwargs["color"] = color
        fig = px.box(df, **kwargs)
        return self._style(fig)

    def heatmap(self, df, cols=None, title="Correlation Matrix"):
        num_cols = cols or df.select_dtypes(include=np.number).columns.tolist()
        corr = df[num_cols[:12]].corr()
        fig = px.imshow(corr, title=title, template=self.template,
                        color_continuous_scale="RdBu_r", aspect="auto",
                        text_auto=".2f")
        return self._style(fig)

    def area(self, df, x, y, title="Area Chart", color=None):
        kwargs = dict(x=x, y=y, title=title, template=self.template,
                      color_discrete_sequence=self.colors)
        if color:
            kwargs["color"] = color
        fig = px.area(df, **kwargs)
        return self._style(fig)

    def treemap(self, df, path, values, title="Treemap"):
        fig = px.treemap(df, path=path, values=values, title=title,
                         template=self.template, color=values,
                         color_continuous_scale="Viridis")
        return self._style(fig)

    def funnel(self, labels, values, title="Funnel"):
        fig = px.funnel(y=labels, x=values, title=title, template=self.template,
                        color_discrete_sequence=self.colors)
        return self._style(fig)

    # ── KPI indicator ─────────────────────────────────────────────────────────

    def kpi(self, value, title, reference=None, prefix="", suffix=""):
        mode = "number+delta" if reference is not None else "number"
        fig = go.Figure(go.Indicator(
            mode=mode,
            value=float(value),
            number={"prefix": prefix, "suffix": suffix,
                    "font": {"size": 48, "color": self.colors[0]}},
            title={"text": title, "font": {"size": 14, "color": "#6b7280"}},
            delta={"reference": float(reference), "relative": True} if reference is not None else None,
        ))
        fig.update_layout(height=160, margin=dict(l=20,r=20,t=30,b=10),
                          template=self.template)
        return fig

    # ── Multi-chart overview ──────────────────────────────────────────────────

    def auto_overview(self, df, max_charts=6):
        """Auto-generate a set of charts based on data shape."""
        nums = df.select_dtypes(include=np.number).columns.tolist()
        cats = df.select_dtypes(include="object").columns.tolist()
        charts = []

        if nums:
            charts.append(("Distribution", self.histogram(df, nums[0], f"Distribution: {nums[0]}")))
        if len(nums) >= 2:
            charts.append(("Correlation", self.scatter(df, nums[0], nums[1],
                                                        f"{nums[0]} vs {nums[1]}", trendline=True)))
        if cats and nums:
            agg = df.groupby(cats[0])[nums[0]].mean().reset_index()
            charts.append(("Category", self.bar(agg, cats[0], nums[0],
                                                 f"Avg {nums[0]} by {cats[0]}")))
        if len(nums) >= 2:
            charts.append(("Heatmap", self.heatmap(df, nums[:8], "Correlation Matrix")))
        if cats:
            vc_df = df[cats[0]].value_counts().reset_index()
            vc_df.columns = [cats[0], "count"]
            charts.append(("Breakdown", self.pie(
                vc_df, cats[0], "count", f"{cats[0]} Breakdown"
            )))
        if nums:
            charts.append(("Trend", self.area(df.reset_index(), "index", nums[0],
                                               f"Trend: {nums[0]}")))

        return charts[:max_charts]

    # ── Internal ──────────────────────────────────────────────────────────────

    def _style(self, fig, height=360):
        fig.update_layout(
            height=height,
            margin=dict(l=10, r=10, t=45, b=10),
            font=dict(family="Inter, sans-serif", size=12),
            title_font=dict(size=14, color="#374151"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02,
                        xanchor="right", x=1, font=dict(size=11)),
        )
        return fig
