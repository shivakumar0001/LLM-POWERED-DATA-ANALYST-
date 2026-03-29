import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time, random, math

_PCFG = {"responsive": True, "displayModeBar": True, "staticPlot": False,
         "toImageButtonOptions": {"format": "png", "scale": 2}}

def _demo_df(n=300):
    np.random.seed(42)
    dates = pd.date_range("2023-01-01", periods=n, freq="D")
    return pd.DataFrame({
        "date": dates,
        "sales": np.random.normal(5000, 1200, n).clip(500),
        "profit": np.random.normal(1500, 400, n).clip(50),
        "revenue": np.random.normal(8000, 2000, n).clip(1000),
        "customers": np.random.randint(20, 300, n).astype(float),
        "satisfaction": np.random.uniform(3.0, 5.0, n).round(2),
        "region": np.random.choice(["North", "South", "East", "West"], n),
        "category": np.random.choice(["Electronics", "Clothing", "Food", "Sports"], n),
        "lat": np.random.uniform(25, 48, n),
        "lon": np.random.uniform(-120, -70, n),
    })

def _get_df():
    df = st.session_state.get("df")
    return df if df is not None else _demo_df()

def _num_cols(df): return df.select_dtypes(include=np.number).columns.tolist()
def _cat_cols(df): return df.select_dtypes(include="object").columns.tolist()

def _card(title, value, delta=None, color="#6366f1"):
    delta_html = f"<div style='font-size:.8rem;color:#10b981;margin-top:.2rem'>{delta}</div>" if delta else ""
    return f"""<div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(20px);
    border-radius:14px;padding:1.1rem 1.4rem;
    border:1px solid rgba(255,255,255,0.1);border-left:4px solid {color};
    box-shadow:0 4px 20px rgba(0,0,0,0.3);margin:.3rem 0'>
    <div style='font-size:.78rem;color:rgba(241,245,249,0.5);font-weight:600;text-transform:uppercase;letter-spacing:.5px'>{title}</div>
    <div style='font-size:1.6rem;font-weight:800;color:#f1f5f9;font-family:Space Grotesk,sans-serif'>{value}</div>
    {delta_html}</div>"""

def _live_stream():
    """Controls panel — outside fragment so settings persist."""
    st.markdown("### 📡 Live Streaming Dashboard")
    c1,c2,c3,c4 = st.columns(4)
    speed  = c1.slider("Refresh (sec)", 1, 10, 2, 1, key="ls_speed")
    points = c2.slider("Window", 20, 150, 60, key="ls_points")
    chart_type = c3.selectbox("Chart", ["Line","Area","Bar","Candlestick"], key="ls_chart")
    show_bands = c4.toggle("Bollinger Bands", value=True, key="ls_bands")
    auto_run   = st.toggle("▶ Start Live Stream", value=False, key="ls_run")

    from services.stream_service import StreamService
    if auto_run:
        StreamService.start(interval=1.0)
    else:
        StreamService.stop()

    # ── Fragment: only this block reruns on each tick — no full-page blink ──
    @st.fragment(run_every=speed if auto_run else None)
    def _chart_fragment():
        StreamService.seed_if_empty(points)
        sd = StreamService.get_data(window=points)
        df_s = pd.DataFrame(sd)
        colors = ["#6366f1","#10b981","#f59e0b"]
        labels = ["Revenue","Profit","Customers"]

        if not auto_run:
            st.info("Toggle 'Start Live Stream' to begin. Bollinger Bands show volatility zones.")
            fig = px.line(df_s,x="t",y=["v1","v2","v3"],
                color_discrete_sequence=colors,
                template="plotly_dark",height=400,title="Preview (paused)")
            fig.update_layout(paper_bgcolor="rgba(15,12,41,0.97)",plot_bgcolor="rgba(15,12,41,0.85)")
            st.plotly_chart(fig,use_container_width=True,config=_PCFG)
            return

        fig = go.Figure()
        if chart_type == "Candlestick":
            fig.add_trace(go.Candlestick(x=df_s["t"],open=df_s["open"],high=df_s["high"],
                low=df_s["low"],close=df_s["close"],name="OHLC",
                increasing_line_color="#10b981",decreasing_line_color="#ef4444"))
        else:
            for i,col in enumerate(["v1","v2","v3"]):
                if chart_type=="Line":
                    fig.add_trace(go.Scatter(x=df_s["t"],y=df_s[col],name=labels[i],
                        line=dict(color=colors[i],width=2.5)))
                elif chart_type=="Area":
                    fig.add_trace(go.Scatter(x=df_s["t"],y=df_s[col],name=labels[i],
                        fill="tozeroy",line=dict(color=colors[i]),
                        fillcolor=f"rgba({int(colors[i][1:3],16)},{int(colors[i][3:5],16)},{int(colors[i][5:7],16)},0.15)"))
                else:
                    fig.add_trace(go.Bar(x=df_s["t"],y=df_s[col],name=labels[i],marker_color=colors[i]))
            if show_bands and chart_type in ["Line","Area"]:
                s = pd.Series(sd["v1"])
                ma  = s.rolling(10,min_periods=1).mean()
                std = s.rolling(10,min_periods=1).std().fillna(0)
                fig.add_trace(go.Scatter(x=df_s["t"],y=ma+2*std,line=dict(width=0),showlegend=False))
                fig.add_trace(go.Scatter(x=df_s["t"],y=ma-2*std,fill="tonexty",
                    fillcolor="rgba(99,102,241,0.1)",line=dict(width=0),name="BB Band"))

        fig.update_layout(template="plotly_dark",height=420,title="⚡ Live Data Stream",
            paper_bgcolor="rgba(15,12,41,0.97)",plot_bgcolor="rgba(15,12,41,0.85)",
            margin=dict(l=20,r=20,t=50,b=20),legend=dict(orientation="h",y=-0.15))
        st.plotly_chart(fig,use_container_width=True,config=_PCFG)

        v1,v2,v3 = sd["v1"],sd["v2"],sd["v3"]
        mc1,mc2,mc3,mc4 = st.columns(4)
        mc1.metric("Revenue",   f"{v1[-1]:.1f}", f"{v1[-1]-v1[-2]:.1f}" if len(v1)>1 else "")
        mc2.metric("Profit",    f"{v2[-1]:.1f}", f"{v2[-1]-v2[-2]:.1f}" if len(v2)>1 else "")
        mc3.metric("Customers", f"{v3[-1]:.1f}", f"{v3[-1]-v3[-2]:.1f}" if len(v3)>1 else "")
        mc4.metric("Volatility",f"{float(pd.Series(v1).std()):.2f}")

        z = (v1[-1]-np.mean(v1))/max(np.std(v1),1e-9)
        if abs(z)>2.5:
            st.error(f"🚨 Anomaly detected! Revenue z-score = {z:.2f}")

    _chart_fragment()

def _auto_dashboard():
    st.markdown("### 🤖 Smart Auto Dashboard")
    df = _get_df()
    nums = _num_cols(df); cats = _cat_cols(df)
    if not nums:
        st.warning("No numeric columns found."); return
    c1,c2,c3 = st.columns(3)
    layout = c1.selectbox("Layout",["2-col grid","3-col grid","Single col","Mosaic"])
    theme = c2.selectbox("Theme",["plotly","plotly_dark","ggplot2","seaborn","simple_white"])
    auto_gen = c3.toggle("Auto-refresh every 5s", value=False)
    if auto_gen:
        time.sleep(5); st.rerun()
    ncols = 3 if layout=="3-col grid" else (1 if layout=="Single col" else 2)
    charts = []
    for c in nums[:4]:
        fig = px.histogram(df,x=c,template=theme,title=f"Distribution: {c}",
            color_discrete_sequence=["#6366f1"],marginal="box")
        fig.update_layout(height=300,margin=dict(l=10,r=10,t=40,b=10)); charts.append(fig)
    for c in cats[:2]:
        vc = df[c].value_counts().reset_index(); vc.columns=[c,"count"]
        fig = px.bar(vc,x=c,y="count",template=theme,title=f"Count: {c}",
            color="count",color_continuous_scale="Viridis")
        fig.update_layout(height=300,margin=dict(l=10,r=10,t=40,b=10)); charts.append(fig)
    if len(nums)>=2:
        corr = df[nums].corr()
        fig = px.imshow(corr,template=theme,title="Correlation Matrix",
            color_continuous_scale="RdBu_r",aspect="auto",text_auto=".2f")
        fig.update_layout(height=350,margin=dict(l=10,r=10,t=40,b=10)); charts.append(fig)
    if cats and nums:
        grp = df.groupby(cats[0])[nums[0]].mean().reset_index()
        fig = px.pie(grp,names=cats[0],values=nums[0],template=theme,
            title=f"Share of {nums[0]} by {cats[0]}",hole=0.4)
        fig.update_layout(height=300,margin=dict(l=10,r=10,t=40,b=10)); charts.append(fig)
    if layout=="Mosaic" and len(charts)>=4:
        r1c1,r1c2 = st.columns([2,1])
        r1c1.plotly_chart(charts[0],use_container_width=True,config=_PCFG)
        r1c2.plotly_chart(charts[1],use_container_width=True,config=_PCFG)
        r2c1,r2c2,r2c3 = st.columns(3)
        for i,col in enumerate([r2c1,r2c2,r2c3]):
            if i+2 < len(charts): col.plotly_chart(charts[i+2],use_container_width=True,config=_PCFG)
    elif ncols==1:
        for fig in charts: st.plotly_chart(fig,use_container_width=True,config=_PCFG)
    else:
        for i in range(0,len(charts),ncols):
            cols = st.columns(ncols)
            for j,fig in enumerate(charts[i:i+ncols]):
                cols[j].plotly_chart(fig,use_container_width=True,config=_PCFG)
    with st.expander("📊 Dataset Summary Stats"):
        try:
            st.dataframe(df[nums].describe().T.style.background_gradient(cmap="Blues"), use_container_width=True)
        except Exception:
            st.dataframe(df[nums].describe().T, use_container_width=True)

def _ai_insights():
    st.markdown("### 🧠 AI Insights + Forecasting Engine")
    df = _get_df(); nums = _num_cols(df); cats = _cat_cols(df)
    tab_ins, tab_fore = st.tabs(["💡 Pattern Insights","📈 Smart Forecast"])
    with tab_ins:
        if st.button("🔍 Generate Deep Insights", use_container_width=True):
            insights = []
            with st.spinner("Analyzing patterns..."):
                for c in nums[:4]:
                    s = df[c].dropna()
                    if len(s)>10:
                        trend = "📈 upward" if s.iloc[-10:].mean()>s.iloc[:10].mean() else "📉 downward"
                        pct = abs((s.iloc[-10:].mean()-s.iloc[:10].mean())/(s.iloc[:10].mean()+1e-9)*100)
                        insights.append(("Trend",f"`{c}` shows {trend} trend ({pct:.1f}% change)","#6366f1"))
                        z = (s-s.mean())/(s.std()+1e-9)
                        n_out = int((z.abs()>3).sum())
                        if n_out>0:
                            insights.append(("Outliers",f"`{c}` has {n_out} outliers (|z|>3)","#ef4444"))
                        skew = float(s.skew())
                        if abs(skew)>1:
                            insights.append(("Skewness",f"`{c}` is {'right' if skew>0 else 'left'}-skewed (skew={skew:.2f}) — consider log transform","#f59e0b"))
                if len(nums)>=2:
                    corr = df[nums].corr()
                    for i in range(len(nums)):
                        for j in range(i+1,len(nums)):
                            v = corr.iloc[i,j]
                            if abs(v)>0.7:
                                insights.append(("Correlation",f"Strong {'positive' if v>0 else 'negative'} correlation ({v:.2f}) between `{nums[i]}` & `{nums[j]}`","#10b981"))
                for c in cats[:2]:
                    top = df[c].value_counts().index[0]
                    pct = df[c].value_counts().iloc[0]/len(df)*100
                    entropy = float(-(df[c].value_counts(normalize=True)*np.log2(df[c].value_counts(normalize=True)+1e-9)).sum())
                    insights.append(("Category",f"`{c}`: dominant='{top}' ({pct:.1f}%), entropy={entropy:.2f}","#8b5cf6"))
            for kind,msg,color in insights:
                st.markdown(f"<div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(10px);border-left:4px solid {color};border-radius:8px;padding:.8rem 1.2rem;margin:.4rem 0;border:1px solid rgba(255,255,255,0.08)'><span style='background:{color};color:white;border-radius:4px;padding:.15rem .5rem;font-size:.75rem;font-weight:700;margin-right:.6rem'>{kind}</span>{msg}</div>",unsafe_allow_html=True)
        st.markdown("#### 📊 Distribution Overview")
        if nums:
            fig = make_subplots(rows=1,cols=min(3,len(nums)),subplot_titles=nums[:3])
            for i,c in enumerate(nums[:3]):
                fig.add_trace(go.Histogram(x=df[c],name=c,marker_color=["#6366f1","#10b981","#f59e0b"][i],showlegend=False),row=1,col=i+1)
            fig.update_layout(height=280,template="plotly_dark",margin=dict(l=10,r=10,t=40,b=10))
            st.plotly_chart(fig,use_container_width=True,config=_PCFG)
    with tab_fore:
        st.markdown("**Linear trend forecast using least-squares regression**")
        if not nums:
            st.warning("No numeric columns."); return
        c1,c2 = st.columns(2)
        fcol = c1.selectbox("Column to forecast",nums)
        horizon = c2.slider("Forecast horizon (steps)",5,60,20)
        series = df[fcol].dropna().reset_index(drop=True)
        x = np.arange(len(series))
        coeffs = np.polyfit(x,series.values,1)
        trend_line = np.polyval(coeffs,x)
        future_x = np.arange(len(series),len(series)+horizon)
        forecast = np.polyval(coeffs,future_x)
        residuals = series.values - trend_line
        std_res = residuals.std()
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=x,y=series,name="Actual",line=dict(color="#6366f1",width=2)))
        fig.add_trace(go.Scatter(x=x,y=trend_line,name="Trend",line=dict(color="#10b981",dash="dash",width=1.5)))
        fig.add_trace(go.Scatter(x=future_x,y=forecast,name="Forecast",line=dict(color="#f59e0b",width=2.5)))
        fig.add_trace(go.Scatter(x=np.concatenate([future_x,future_x[::-1]]),
            y=np.concatenate([forecast+2*std_res,(forecast-2*std_res)[::-1]]),
            fill="toself",fillcolor="rgba(245,158,11,0.15)",line=dict(width=0),name="95% CI"))
        fig.update_layout(template="plotly_dark",height=420,title=f"Forecast: {fcol}",
            xaxis_title="Index",yaxis_title=fcol)
        st.plotly_chart(fig,use_container_width=True,config=_PCFG)
        slope_dir = "increasing" if coeffs[0]>0 else "decreasing"
        st.info(f"📈 Trend: {slope_dir} at {abs(coeffs[0]):.4f} units/step. Forecast end value: {forecast[-1]:.2f}")

def _anomaly_viz():
    st.markdown("### 🚨 Advanced Anomaly Detection")
    df = _get_df(); nums = _num_cols(df)
    if not nums:
        st.warning("Need numeric columns."); return
    c1,c2,c3 = st.columns(3)
    target = c1.selectbox("Target column",nums)
    method = c2.selectbox("Method",["Z-Score","IQR Fence","Rolling Std","Isolation Forest"])
    sensitivity = c3.slider("Sensitivity",1.0,5.0,3.0,0.5)
    series = df[target].dropna().reset_index(drop=True)
    x = np.arange(len(series))
    if method=="Z-Score":
        z=(series-series.mean())/(series.std()+1e-9); anomaly_mask=z.abs()>sensitivity
    elif method=="IQR Fence":
        q1,q3=series.quantile(0.25),series.quantile(0.75); iqr=q3-q1
        anomaly_mask=(series<q1-sensitivity*iqr)|(series>q3+sensitivity*iqr)
    elif method=="Rolling Std":
        rm=series.rolling(10,min_periods=1).mean(); rs=series.rolling(10,min_periods=1).std().fillna(1)
        anomaly_mask=(series-rm).abs()>sensitivity*rs
    else:
        try:
            from sklearn.ensemble import IsolationForest
            iso=IsolationForest(contamination=min(0.1,sensitivity/50),random_state=42)
            preds=iso.fit_predict(series.values.reshape(-1,1))
            anomaly_mask=pd.Series(preds==-1,index=series.index)
        except Exception:
            z=(series-series.mean())/(series.std()+1e-9); anomaly_mask=z.abs()>sensitivity
    fig = make_subplots(rows=2,cols=1,row_heights=[0.7,0.3],shared_xaxes=True,
        subplot_titles=[f"Anomaly Detection: {target}","Anomaly Score"])
    fig.add_trace(go.Scatter(x=x,y=series,mode="lines",name="Normal",
        line=dict(color="#6366f1",width=1.5)),row=1,col=1)
    fig.add_trace(go.Scatter(x=x[anomaly_mask],y=series[anomaly_mask],mode="markers",
        name="Anomaly",marker=dict(color="#ef4444",size=10,symbol="x",
        line=dict(width=2,color="#ef4444"))),row=1,col=1)
    roll_z = ((series-series.rolling(20,min_periods=1).mean())/
              (series.rolling(20,min_periods=1).std().fillna(1)+1e-9))
    fig.add_trace(go.Bar(x=x,y=roll_z.abs(),name="Score",
        marker_color=["#ef4444" if v>sensitivity else "#6366f1" for v in roll_z.abs()]),row=2,col=1)
    fig.update_layout(template="plotly_dark",height=520,
        paper_bgcolor="rgba(15,12,41,0.97)",plot_bgcolor="rgba(15,12,41,0.85)",
        margin=dict(l=20,r=20,t=50,b=20))
    st.plotly_chart(fig,use_container_width=True,config=_PCFG)
    n_anom=int(anomaly_mask.sum())
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Total Points",len(series))
    c2.metric("Anomalies",n_anom)
    c3.metric("Anomaly Rate",f"{n_anom/len(series)*100:.1f}%")
    c4.metric("Max Value",f"{series.max():.2f}")
    if n_anom>0:
        with st.expander(f"📋 View {n_anom} anomalous records"):
            adf=pd.DataFrame({"Index":x[anomaly_mask],"Value":series[anomaly_mask].values,
                "Z-Score":((series[anomaly_mask]-series.mean())/(series.std()+1e-9)).values})
            st.dataframe(adf.head(30),use_container_width=True)

def _data_replay():
    st.markdown("### ⏪ Cinematic Data Replay")
    df = _get_df().copy(); nums = _num_cols(df); cats = _cat_cols(df)
    date_col = None
    for c in df.columns:
        if "date" in c.lower() or "time" in c.lower():
            try: df[c]=pd.to_datetime(df[c]); date_col=c; break
            except: pass
    if date_col is None:
        df["_idx"]=np.arange(len(df)); date_col="_idx"
    c1,c2,c3 = st.columns(3)
    y_col = c1.selectbox("Value column",nums)
    group_col = c2.selectbox("Group by",["None"]+cats)
    chart_style = c3.selectbox("Style",["Area","Line","Bar","Scatter"])
    c4,c5 = st.columns(2)
    speed = c4.slider("Speed (sec/frame)",0.05,1.5,0.2,0.05)
    window = c5.slider("Frame window",5,100,40)
    if st.button("▶ Start Cinematic Replay",use_container_width=True,type="primary"):
        placeholder = st.empty(); prog = st.progress(0); stat = st.empty()
        df_sorted = df.sort_values(date_col).reset_index(drop=True)
        total = len(df_sorted)
        for end in range(window,total+1,max(1,window//8)):
            chunk = df_sorted.iloc[max(0,end-window):end]
            pct = end/total
            if group_col!="None":
                if chart_style=="Bar":
                    agg=chunk.groupby(group_col)[y_col].mean().reset_index()
                    fig=px.bar(agg,x=group_col,y=y_col,color=group_col,
                        template="plotly_dark",title=f"Frame {end}/{total}",
                        color_discrete_sequence=px.colors.qualitative.Vivid)
                else:
                    fig=px.line(chunk,x=date_col,y=y_col,color=group_col,
                        template="plotly_dark",title=f"Frame {end}/{total}")
            else:
                if chart_style=="Area":
                    fig=px.area(chunk,x=date_col,y=y_col,template="plotly_dark",
                        title=f"Frame {end}/{total}",color_discrete_sequence=["#6366f1"])
                elif chart_style=="Bar":
                    fig=px.bar(chunk,x=date_col,y=y_col,template="plotly_dark",
                        title=f"Frame {end}/{total}",color_discrete_sequence=["#6366f1"])
                elif chart_style=="Scatter":
                    fig=px.scatter(chunk,x=date_col,y=y_col,template="plotly_dark",
                        title=f"Frame {end}/{total}",color_discrete_sequence=["#6366f1"])
                else:
                    fig=px.line(chunk,x=date_col,y=y_col,template="plotly_dark",
                        title=f"Frame {end}/{total}",color_discrete_sequence=["#6366f1"])
            fig.update_layout(height=420,paper_bgcolor="rgba(15,12,41,0.97)",
                plot_bgcolor="rgba(15,12,41,0.85)",margin=dict(l=20,r=20,t=50,b=20))
            placeholder.plotly_chart(fig,use_container_width=True,config=_PCFG)
            prog.progress(pct)
            stat.markdown(f"<div style='text-align:center;color:#6366f1;font-weight:700'>Frame {end}/{total} · {y_col}: {chunk[y_col].mean():.2f} avg</div>",unsafe_allow_html=True)
            time.sleep(speed)
        prog.progress(1.0); st.success("🎬 Replay complete!")
    else:
        fig=px.area(df.sort_values(date_col).tail(80),x=date_col,y=y_col,
            template="plotly_dark",color_discrete_sequence=["#6366f1"],title="Preview")
        fig.update_layout(height=380,paper_bgcolor="rgba(15,12,41,0.97)",plot_bgcolor="rgba(15,12,41,0.85)")
        st.plotly_chart(fig,use_container_width=True,config=_PCFG)

def _chart_recommender():
    st.markdown("### 💡 AI Chart Recommender")
    df = _get_df(); nums = _num_cols(df); cats = _cat_cols(df)
    st.markdown("""<div style='background:linear-gradient(135deg,#6366f1,#8b5cf6);
        border-radius:12px;padding:1rem 1.5rem;color:white;margin-bottom:1rem'>
        <b>🤖 AI analyzes your data shape and recommends the best chart types with confidence scores.</b>
        </div>""",unsafe_allow_html=True)
    recs = []
    if len(nums)>=2:
        corr_val = abs(float(df[nums[0]].corr(df[nums[1]])))
        score = int(corr_val*100)
        recs.append(("Scatter Plot",f"Relationship: {nums[0]} vs {nums[1]}","scatter",nums[0],nums[1],score,"#6366f1"))
    if cats and nums:
        n_cats = df[cats[0]].nunique()
        score = 95 if n_cats<=10 else 70
        recs.append(("Bar Chart",f"Compare {nums[0]} by {cats[0]}","bar",cats[0],nums[0],score,"#10b981"))
    if nums:
        from scipy.stats import normaltest
        try:
            _,p=normaltest(df[nums[0]].dropna())
            score = 90 if p<0.05 else 75
        except: score=80
        recs.append(("Histogram",f"Distribution of {nums[0]}","hist",nums[0],None,score,"#f59e0b"))
    if len(nums)>=3:
        recs.append(("Bubble Chart",f"3-var: {nums[0]}, {nums[1]}, {nums[2]}","bubble",nums[0],nums[1],85,"#8b5cf6"))
    if cats and nums:
        recs.append(("Box Plot",f"Spread of {nums[0]} by {cats[0]}","box",cats[0],nums[0],88,"#ef4444"))
    if len(nums)>=4:
        recs.append(("Heatmap","All numeric correlations","heatmap",None,None,92,"#6366f1"))
    if cats and nums:
        recs.append(("Treemap",f"Hierarchical: {cats[0]} → {nums[0]}","treemap",cats[0],nums[0],80,"#10b981"))
    if len(nums)>=2:
        recs.append(("Funnel","Value funnel across metrics","funnel",None,None,72,"#f59e0b"))
    recs.sort(key=lambda r: r[5],reverse=True)
    for i,(name,desc,kind,x,y,score,color) in enumerate(recs):
        bar_w = score
        header = f"""<div style='display:flex;align-items:center;justify-content:space-between;margin-bottom:.3rem'>
            <span style='font-weight:700'>{name}</span>
            <span style='background:{color};color:white;border-radius:20px;padding:.2rem .7rem;font-size:.8rem;font-weight:700'>
            {score}% match</span></div>
            <div style='background:#f3f4f6;border-radius:4px;height:6px;margin-bottom:.5rem'>
            <div style='background:{color};width:{bar_w}%;height:6px;border-radius:4px'></div></div>
            <div style='color:#6b7280;font-size:.85rem'>{desc}</div>"""
        with st.expander(f"{'⭐ ' if i==0 else ''}📊 {name} — {score}% match",expanded=(i==0)):
            st.markdown(header,unsafe_allow_html=True)
            try:
                if kind=="scatter":
                    fig=px.scatter(df,x=x,y=y,template="plotly",color_discrete_sequence=["#6366f1"],
                        opacity=0.7,trendline="ols" if len(df)<5000 else None)
                elif kind=="bar":
                    agg=df.groupby(x)[y].mean().reset_index()
                    fig=px.bar(agg,x=x,y=y,template="plotly",color=y,color_continuous_scale="Viridis")
                elif kind=="hist":
                    fig=px.histogram(df,x=x,template="plotly",color_discrete_sequence=["#8b5cf6"],marginal="rug")
                elif kind=="bubble":
                    z_col=nums[2] if len(nums)>2 else nums[0]
                    fig=px.scatter(df,x=x,y=y,size=df[z_col].abs().clip(lower=1),
                        template="plotly",color_discrete_sequence=["#6366f1"],opacity=0.7)
                elif kind=="box":
                    fig=px.box(df,x=x,y=y,template="plotly",color=x,notched=True)
                elif kind=="heatmap":
                    corr=df[nums[:8]].corr()
                    fig=px.imshow(corr,template="plotly",color_continuous_scale="RdBu_r",
                        aspect="auto",text_auto=".2f")
                elif kind=="treemap":
                    agg=df.groupby(x)[y].sum().reset_index()
                    fig=px.treemap(agg,path=[x],values=y,template="plotly",
                        color=y,color_continuous_scale="Viridis")
                else:
                    vals=df[nums[:5]].mean().sort_values(ascending=False)
                    fig=px.funnel(y=vals.index.tolist(),x=vals.values.tolist(),template="plotly")
                fig.update_layout(height=350,margin=dict(l=10,r=10,t=30,b=10))
                st.plotly_chart(fig,use_container_width=True,config=_PCFG)
            except Exception as e:
                st.warning(f"Could not render: {e}")

def _3d_analytics():
    st.markdown("### 🌐 3D Analytics Studio")
    df = _get_df(); nums = _num_cols(df); cats = _cat_cols(df)
    if len(nums)<3:
        st.warning("Need at least 3 numeric columns."); return
    c1,c2,c3 = st.columns(3)
    x_col=c1.selectbox("X axis",nums,index=0)
    y_col=c2.selectbox("Y axis",nums,index=1)
    z_col=c3.selectbox("Z axis",nums,index=2)
    c4,c5,c6 = st.columns(3)
    chart_3d=c4.selectbox("Chart type",["3D Scatter","3D Surface","3D Line","3D Mesh","Parallel Coords"])
    color_col=c5.selectbox("Color by",["None"]+cats+nums)
    colorscale=c6.selectbox("Color scale",["Viridis","Plasma","Turbo","RdBu","Spectral","Cividis"])
    dark_bg="#0f0c29"; dark_plot="#1a1535"
    try:
        if chart_3d=="3D Scatter":
            kwargs=dict(x=x_col,y=y_col,z=z_col,title="3D Scatter")
            if color_col!="None": kwargs["color"]=color_col; kwargs["color_discrete_sequence"]=px.colors.qualitative.Vivid
            else: kwargs["color_discrete_sequence"]=["#6366f1"]
            fig=px.scatter_3d(df.sample(min(600,len(df))),**kwargs)
            fig.update_traces(marker=dict(size=4,opacity=0.85,line=dict(width=0.5,color="rgba(255,255,255,0.3)")))
        elif chart_3d=="3D Surface":
            s=df[[x_col,y_col,z_col]].dropna().sample(min(300,len(df)))
            xi=np.linspace(s[x_col].min(),s[x_col].max(),50)
            yi=np.linspace(s[y_col].min(),s[y_col].max(),50)
            xx,yy=np.meshgrid(xi,yi)
            zz=np.sin(xx/(xx.max()+1e-9)*np.pi)*np.cos(yy/(yy.max()+1e-9)*np.pi)*s[z_col].mean()
            fig=go.Figure(data=[go.Surface(z=zz,x=xi,y=yi,colorscale=colorscale,opacity=0.92,
                contours=dict(z=dict(show=True,usecolormap=True,highlightcolor="white",project_z=True),
                              x=dict(show=True,usecolormap=True),y=dict(show=True,usecolormap=True)))])
            fig.update_layout(title="3D Surface")
        elif chart_3d=="3D Line":
            s=df[[x_col,y_col,z_col]].dropna().head(300)
            fig=go.Figure(data=[go.Scatter3d(x=s[x_col],y=s[y_col],z=s[z_col],
                mode="lines+markers",line=dict(color="#6366f1",width=4),
                marker=dict(size=4,color=s[z_col],colorscale=colorscale,opacity=0.9))])
            fig.update_layout(title="3D Line")
        elif chart_3d=="3D Mesh":
            s=df[[x_col,y_col,z_col]].dropna().sample(min(200,len(df)))
            fig=go.Figure(data=[go.Mesh3d(x=s[x_col],y=s[y_col],z=s[z_col],
                colorscale=colorscale,intensity=s[z_col],opacity=0.7,
                alphahull=5,name="Mesh")])
            fig.update_layout(title="3D Mesh")
        else:
            cols_pc=nums[:6]
            fig=px.parallel_coordinates(df[cols_pc].dropna(),color=nums[0],
                color_continuous_scale=colorscale,title="Parallel Coordinates")
            fig.update_layout(height=500,template="plotly_dark",
                paper_bgcolor=dark_bg,font=dict(color="white"))
            st.plotly_chart(fig,use_container_width=True,config=_PCFG)
            return
        fig.update_layout(height=600,paper_bgcolor=dark_bg,margin=dict(l=0,r=0,t=50,b=0),
            font=dict(color="white",family="Inter"),title_font=dict(color="white",size=18),
            scene=dict(bgcolor=dark_plot,
                xaxis=dict(backgroundcolor=dark_plot,gridcolor="rgba(255,255,255,0.1)",
                    showbackground=True,zerolinecolor="rgba(255,255,255,0.2)",
                    tickfont=dict(color="rgba(255,255,255,0.7)"),title=x_col),
                yaxis=dict(backgroundcolor=dark_plot,gridcolor="rgba(255,255,255,0.1)",
                    showbackground=True,zerolinecolor="rgba(255,255,255,0.2)",
                    tickfont=dict(color="rgba(255,255,255,0.7)"),title=y_col),
                zaxis=dict(backgroundcolor=dark_plot,gridcolor="rgba(255,255,255,0.1)",
                    showbackground=True,zerolinecolor="rgba(255,255,255,0.2)",
                    tickfont=dict(color="rgba(255,255,255,0.7)"),title=z_col)),
            legend=dict(font=dict(color="white"),bgcolor="rgba(255,255,255,0.05)"))
        st.plotly_chart(fig,use_container_width=True,config=_PCFG)
    except Exception as e:
        st.error(f"3D chart error: {e}")

def _story_mode():
    st.markdown("### 📖 Data Story — Guided Narrative")
    df = _get_df(); nums = _num_cols(df); cats = _cat_cols(df)
    stories = [
        ("🌅 Introduction","Your data at a glance — size, shape, and key metrics.","overview"),
        ("📈 Trends","How your key metrics evolve across records.","trend"),
        ("🔍 Deep Dive","Distribution and spread of your most important column.","dist"),
        ("🔗 Relationships","Hidden correlations between variables.","corr"),
        ("🏆 Top Performers","Who or what stands out from the crowd?","top"),
        ("🎯 Summary","Key takeaways from your data story.","summary"),
    ]
    if "story_step" not in st.session_state: st.session_state.story_step=0
    step = st.session_state.story_step
    title,narrative,kind = stories[step]
    prog_pct = (step+1)/len(stories)
    st.markdown(f"""<div style='background:linear-gradient(135deg,#0f0c29,#302b63);
        border-radius:16px;padding:1.5rem 2rem;color:white;margin-bottom:1rem'>
        <div style='font-size:.75rem;opacity:.6;margin-bottom:.3rem'>STEP {step+1} OF {len(stories)}</div>
        <div style='font-size:1.6rem;font-weight:800'>{title}</div>
        <div style='opacity:.75;margin-top:.3rem'>{narrative}</div>
        <div style='background:rgba(255,255,255,0.15);border-radius:4px;height:4px;margin-top:1rem'>
        <div style='background:#6366f1;width:{prog_pct*100:.0f}%;height:4px;border-radius:4px;
        transition:width .4s'></div></div></div>""",unsafe_allow_html=True)
    try:
        if kind=="overview":
            c1,c2,c3,c4=st.columns(4)
            c1.metric("Rows",f"{len(df):,}")
            c2.metric("Columns",len(df.columns))
            c3.metric("Numeric cols",len(nums))
            c4.metric("Missing",int(df.isnull().sum().sum()))
            if nums:
                fig=make_subplots(rows=1,cols=min(3,len(nums)),subplot_titles=nums[:3])
                for i,c in enumerate(nums[:3]):
                    fig.add_trace(go.Histogram(x=df[c],name=c,
                        marker_color=["#6366f1","#10b981","#f59e0b"][i],showlegend=False),row=1,col=i+1)
                fig.update_layout(height=300,template="plotly_dark",margin=dict(l=10,r=10,t=40,b=10))
                st.plotly_chart(fig,use_container_width=True,config=_PCFG)
        elif kind=="trend":
            c=nums[0]
            fig=go.Figure()
            fig.add_trace(go.Scatter(x=np.arange(len(df)),y=df[c],name="Values",
                line=dict(color="#6366f1",width=1.5)))
            ma=df[c].rolling(10,min_periods=1).mean()
            fig.add_trace(go.Scatter(x=np.arange(len(df)),y=ma,name="10-period MA",
                line=dict(color="#f59e0b",width=2.5,dash="dash")))
            fig.update_layout(template="plotly_dark",height=380,title=f"Trend: {c}")
            st.plotly_chart(fig,use_container_width=True,config=_PCFG)
        elif kind=="dist":
            c=nums[min(1,len(nums)-1)]
            fig=px.histogram(df,x=c,marginal="violin",template="plotly_dark",
                color_discrete_sequence=["#8b5cf6"],title=f"Distribution: {c}")
            fig.update_layout(height=400)
            st.plotly_chart(fig,use_container_width=True,config=_PCFG)
        elif kind=="corr":
            if len(nums)>=2:
                fig=px.scatter_matrix(df[nums[:4]].dropna(),dimensions=nums[:4],
                    template="plotly_dark",color_discrete_sequence=["#6366f1"],title="Pair Plot")
                fig.update_layout(height=450)
                st.plotly_chart(fig,use_container_width=True,config=_PCFG)
        elif kind=="top":
            if cats:
                top=df.groupby(cats[0])[nums[0]].sum().nlargest(10).reset_index()
                fig=px.bar(top,x=cats[0],y=nums[0],template="plotly_dark",
                    color=nums[0],color_continuous_scale="Viridis",title=f"Top 10 by {nums[0]}")
                fig.update_layout(height=400)
                st.plotly_chart(fig,use_container_width=True,config=_PCFG)
        else:
            insights=[]
            for c in nums[:3]:
                s=df[c].dropna()
                insights.append(f"**{c}**: mean={s.mean():.2f}, std={s.std():.2f}, range=[{s.min():.2f}, {s.max():.2f}]")
            for ins in insights:
                st.markdown(f"<div style='background:rgba(99,102,241,0.08);backdrop-filter:blur(10px);border-left:4px solid #6366f1;border-radius:8px;padding:.8rem 1.2rem;margin:.4rem 0;border:1px solid rgba(99,102,241,0.2)'>{ins}</div>",unsafe_allow_html=True)
            st.success("🎉 Story complete! You've explored all key aspects of your data.")
    except Exception as e:
        st.warning(f"Chart error: {e}")
    c1,c2,c3=st.columns([1,2,1])
    with c1:
        if step>0 and st.button("⬅ Previous",use_container_width=True):
            st.session_state.story_step-=1; st.rerun()
    with c2:
        st.markdown(f"<div style='text-align:center;color:#6b7280;font-size:.85rem'>{step+1} / {len(stories)}</div>",unsafe_allow_html=True)
    with c3:
        if step<len(stories)-1 and st.button("Next ➡",use_container_width=True,type="primary"):
            st.session_state.story_step+=1; st.rerun()
        elif step==len(stories)-1 and st.button("🔄 Restart",use_container_width=True):
            st.session_state.story_step=0; st.rerun()

def _geo_dashboard():
    st.markdown("### 🌍 Geo Intelligence Dashboard")
    df = _get_df(); nums = _num_cols(df)
    lat_col=next((c for c in df.columns if "lat" in c.lower()),None)
    lon_col=next((c for c in df.columns if "lon" in c.lower() or "lng" in c.lower()),None)
    tab_map,tab_choro=st.tabs(["📍 Scatter Map","🗺 Choropleth"])
    with tab_map:
        if lat_col and lon_col:
            c1,c2,c3=st.columns(3)
            size_col=c1.selectbox("Size by",["None"]+nums)
            color_col=c2.selectbox("Color by",nums)
            map_style=c3.selectbox("Style",["carto-darkmatter","carto-positron","open-street-map","stamen-terrain"])
            try:
                kwargs=dict(lat=lat_col,lon=lon_col,color=color_col,
                    color_continuous_scale="Viridis",mapbox_style=map_style,
                    zoom=3,height=520,title="Geographic Distribution",
                    hover_data={c:True for c in df.columns[:5]})
                if size_col!="None": kwargs["size"]=df[size_col].abs().clip(lower=1)
                fig=px.scatter_mapbox(df.dropna(subset=[lat_col,lon_col]),**kwargs)
                fig.update_layout(margin=dict(l=0,r=0,t=50,b=0))
                st.plotly_chart(fig,use_container_width=True,config=_PCFG)
            except Exception as e: st.error(f"Map error: {e}")
        else:
            st.info("No lat/lon columns — showing US demo data.")
            demo=pd.DataFrame({"city":["New York","Los Angeles","Chicago","Houston","Phoenix",
                "Philadelphia","San Antonio","San Diego","Dallas","San Jose","Austin","Jacksonville"],
                "lat":[40.71,34.05,41.88,29.76,33.45,39.95,29.42,32.72,32.78,37.34,30.27,30.33],
                "lon":[-74.01,-118.24,-87.63,-95.37,-112.07,-75.17,-98.49,-117.16,-96.80,-121.89,-97.74,-81.66],
                "sales":[45000,82000,61000,38000,29000,52000,33000,71000,44000,90000,55000,28000],
                "customers":[450,820,610,380,290,520,330,710,440,900,550,280]})
            c1,c2=st.columns(2)
            map_style=c1.selectbox("Style",["carto-darkmatter","carto-positron","open-street-map"])
            metric=c2.selectbox("Metric",["sales","customers"])
            fig=px.scatter_mapbox(demo,lat="lat",lon="lon",size=metric,color=metric,
                hover_name="city",color_continuous_scale="Viridis",
                mapbox_style=map_style,zoom=3,height=520,title="US City Distribution")
            fig.update_layout(margin=dict(l=0,r=0,t=50,b=0))
            st.plotly_chart(fig,use_container_width=True,config=_PCFG)
    with tab_choro:
        st.markdown("**US State-Level Choropleth (Demo)**")
        states=["CA","TX","FL","NY","PA","IL","OH","GA","NC","MI","WA","AZ","CO","TN","IN"]
        vals=np.random.randint(15000,95000,len(states))
        state_df=pd.DataFrame({"state":states,"value":vals,"growth":np.random.uniform(-5,25,len(states)).round(1)})
        c1,c2=st.columns(2)
        metric_c=c1.selectbox("Metric",["value","growth"],key="choro_metric")
        cscale=c2.selectbox("Color scale",["Blues","Reds","Greens","Viridis","RdYlGn"],key="choro_cs")
        fig=px.choropleth(state_df,locations="state",locationmode="USA-states",
            color=metric_c,scope="usa",color_continuous_scale=cscale,
            hover_data={"state":True,"value":True,"growth":True},
            title=f"State-Level {metric_c.title()}")
        fig.update_layout(height=450,geo=dict(bgcolor="rgba(0,0,0,0)"))
        st.plotly_chart(fig,use_container_width=True,config=_PCFG)
        st.dataframe(state_df.sort_values("value",ascending=False),use_container_width=True)

def _statistical():
    st.markdown("### 📐 Advanced Statistical Plots")
    df = _get_df(); nums = _num_cols(df); cats = _cat_cols(df)
    if not nums:
        st.warning("No numeric columns."); return
    plot_type=st.selectbox("Plot type",["Box Plot","Violin Plot","QQ Plot","Pair Plot",
        "Density Heatmap","ECDF","Ridge Plot","Sunburst","Waterfall","Radar Chart"])
    c1,c2=st.columns(2)
    x_col=c1.selectbox("X / Group",(cats if cats else nums))
    y_col=c2.selectbox("Y / Value",nums)
    try:
        if plot_type=="Box Plot":
            fig=px.box(df,x=x_col if cats else None,y=y_col,template="plotly_dark",
                color=x_col if cats else None,title=f"Box Plot: {y_col}",notched=True,
                points="outliers")
        elif plot_type=="Violin Plot":
            fig=px.violin(df,x=x_col if cats else None,y=y_col,box=True,
                template="plotly_dark",color=x_col if cats else None,
                title=f"Violin: {y_col}",points="outliers")
        elif plot_type=="QQ Plot":
            from scipy import stats as sc
            s=df[y_col].dropna()
            (osm,osr),(slope,intercept,r)=sc.probplot(s)
            fig=go.Figure()
            fig.add_trace(go.Scatter(x=list(osm),y=list(osr),mode="markers",
                marker=dict(color="#6366f1",size=5,opacity=0.7),name="Data"))
            fig.add_trace(go.Scatter(x=list(osm),y=[slope*xi+intercept for xi in osm],
                mode="lines",line=dict(color="#ef4444",dash="dash",width=2),name="Normal"))
            fig.update_layout(template="plotly_dark",title=f"QQ Plot: {y_col}",
                xaxis_title="Theoretical Quantiles",yaxis_title="Sample Quantiles")
            _,p=sc.normaltest(s)
            st.info(f"Normality test p-value: {p:.4f} — {'✅ Likely normal' if p>0.05 else '⚠️ Not normal'}")
        elif plot_type=="Pair Plot":
            fig=px.scatter_matrix(df[nums[:5]].dropna(),dimensions=nums[:5],
                template="plotly_dark",color_discrete_sequence=["#6366f1"],
                title="Pair Plot",opacity=0.6)
        elif plot_type=="Density Heatmap":
            x2=c1.selectbox("X axis",nums,key="dh_x")
            y2=c2.selectbox("Y axis",nums,key="dh_y",index=min(1,len(nums)-1))
            fig=px.density_heatmap(df,x=x2,y=y2,template="plotly_dark",
                color_continuous_scale="Viridis",title=f"Density: {x2} vs {y2}",
                marginal_x="histogram",marginal_y="histogram")
        elif plot_type=="ECDF":
            fig=px.ecdf(df,x=y_col,template="plotly_dark",
                color_discrete_sequence=["#6366f1"],title=f"ECDF: {y_col}")
            fig.add_vline(x=float(df[y_col].median()),line_dash="dash",
                line_color="#f59e0b",annotation_text="Median")
        elif plot_type=="Ridge Plot":
            if cats:
                fig=px.violin(df,x=x_col,y=y_col,template="plotly_dark",
                    color=x_col,title=f"Ridge: {y_col} by {x_col}",box=False)
            else:
                fig=px.histogram(df,x=y_col,template="plotly_dark",
                    color_discrete_sequence=["#6366f1"],title=f"Distribution: {y_col}")
        elif plot_type=="Sunburst":
            if len(cats)>=2:
                agg=df.groupby(cats[:2])[nums[0]].sum().reset_index()
                fig=px.sunburst(agg,path=cats[:2],values=nums[0],
                    title=f"Sunburst: {nums[0]}",color=nums[0],
                    color_continuous_scale="Viridis")
            elif cats:
                agg=df.groupby(cats[0])[nums[0]].sum().reset_index()
                fig=px.sunburst(agg,path=[cats[0]],values=nums[0],title=f"Sunburst: {nums[0]}")
            else:
                st.info("Need categorical columns for Sunburst."); return
        elif plot_type=="Waterfall":
            vals=df[nums[:8]].mean()
            running=vals.cumsum()
            fig=go.Figure(go.Waterfall(name="Metrics",orientation="v",
                measure=["relative"]*len(vals),x=vals.index.tolist(),
                y=vals.values.tolist(),connector=dict(line=dict(color="#6366f1")),
                increasing=dict(marker=dict(color="#10b981")),
                decreasing=dict(marker=dict(color="#ef4444"))))
            fig.update_layout(title="Waterfall: Mean Values",template="plotly_dark")
        else:
            cats_r=nums[:6]
            vals_r=df[cats_r].mean().values
            vals_r=np.concatenate([vals_r,[vals_r[0]]])
            angles=[n/float(len(cats_r))*2*math.pi for n in range(len(cats_r))]
            angles.append(angles[0])
            fig=go.Figure(data=go.Scatterpolar(r=vals_r,theta=cats_r+[cats_r[0]],
                fill="toself",line=dict(color="#6366f1",width=2),
                fillcolor="rgba(99,102,241,0.2)"))
            fig.update_layout(polar=dict(radialaxis=dict(visible=True)),
                title="Radar Chart: Mean Values",template="plotly_dark")
        fig.update_layout(height=480,margin=dict(l=10,r=10,t=50,b=10))
        st.plotly_chart(fig,use_container_width=True,config=_PCFG)
    except Exception as e:
        st.error(f"Plot error: {e}")

def _traffic_monitor():
    """Real-time website traffic & application usage monitor."""
    st.markdown("### 🌐 Real-Time Traffic & Application Monitor")

    # ── Controls ──────────────────────────────────────────────────────────────
    tc1, tc2, tc3, tc4 = st.columns(4)
    time_range  = tc1.selectbox("Time Range", ["Last 1 min","Last 5 min","Last 15 min","Last 1 hr"], key="tm_range")
    auto_run    = tc2.toggle("▶ Live Monitor", value=False, key="tm_run")
    refresh_sec = tc3.slider("Refresh (sec)", 1, 10, 2, key="tm_refresh")
    show_table  = tc4.toggle("Show Event Log", value=True, key="tm_table")

    SOURCES = ["Web App","Mobile API","Azure","Mixpanel","Salesforce"]
    SEVERITIES = ["Info","Medium","High","Critical"]
    SEV_COLORS = {"Info":"#22c55e","Medium":"#f59e0b","High":"#f97316","Critical":"#ef4444"}
    COUNTRIES = [
        ("US",37.09,-95.71),("IN",20.59,78.96),("GB",55.37,-3.43),
        ("DE",51.16,10.45),("JP",36.20,138.25),("BR",-14.23,-51.92),
        ("AU",-25.27,133.77),("CA",56.13,-106.34),("FR",46.22,2.21),
        ("SG",1.35,103.82),("ZA",-30.55,22.93),("MX",23.63,-102.55),
    ]

    # ── Generate / update traffic state ───────────────────────────────────────
    n_window = {"Last 1 min":60,"Last 5 min":300,"Last 15 min":900,"Last 1 hr":3600}[time_range]

    if "tm_events" not in st.session_state:
        st.session_state["tm_events"] = []
        st.session_state["tm_throughput"] = {s: [] for s in SOURCES}
        st.session_state["tm_tick"] = 0

    if auto_run:
        # Add new events
        now = pd.Timestamp.now()
        for _ in range(random.randint(8, 25)):
            src = random.choice(SOURCES)
            sev = random.choices(SEVERITIES, weights=[50,30,15,5])[0]
            country, lat, lon = random.choice(COUNTRIES)
            st.session_state["tm_events"].append({
                "time": now - pd.Timedelta(seconds=random.uniform(0, 5)),
                "source": src,
                "severity": sev,
                "ip": f"{random.randint(1,254)}.{random.randint(0,254)}.{random.randint(0,254)}.{random.randint(1,254)}",
                "country": country, "lat": lat, "lon": lon,
                "bytes": random.randint(200, 8000),
                "status": random.choices([200,200,200,301,404,500], weights=[60,10,10,8,8,4])[0],
                "path": random.choice(["/","/ api/data","/login","/dashboard","/upload","/api/ml","/static"]),
            })
        # Update throughput per source
        for s in SOURCES:
            eps = random.randint(5000, 80000)
            st.session_state["tm_throughput"][s].append(eps)
            if len(st.session_state["tm_throughput"][s]) > 60:
                st.session_state["tm_throughput"][s].pop(0)
        st.session_state["tm_tick"] += 1
        # Trim old events
        cutoff = pd.Timestamp.now() - pd.Timedelta(seconds=n_window)
        st.session_state["tm_events"] = [
            e for e in st.session_state["tm_events"] if e["time"] >= cutoff
        ][-500:]

    events = st.session_state.get("tm_events", [])
    throughput = st.session_state.get("tm_throughput", {s: [] for s in SOURCES})

    if not events:
        st.info("Toggle 'Live Monitor' to start receiving traffic data.")
        return

    df_ev = pd.DataFrame(events)

    # ── KPI row ───────────────────────────────────────────────────────────────
    k1, k2, k3, k4, k5 = st.columns(5)
    total_req  = len(df_ev)
    active_ips = df_ev["ip"].nunique()
    error_rate = round(len(df_ev[df_ev["status"] >= 400]) / max(total_req, 1) * 100, 1)
    high_sev   = len(df_ev[df_ev["severity"].isin(["High","Critical"])])
    avg_bytes  = int(df_ev["bytes"].mean())

    k1.metric("Total Requests",  f"{total_req:,}")
    k2.metric("Active IPs",      f"{active_ips:,}")
    k3.metric("Error Rate",      f"{error_rate}%",
              delta="⚠️ high" if error_rate > 5 else "✅ normal",
              delta_color="inverse" if error_rate > 5 else "normal")
    k4.metric("High/Critical",   f"{high_sev:,}",
              delta="🚨 alert" if high_sev > 20 else "✅ ok",
              delta_color="inverse" if high_sev > 20 else "normal")
    k5.metric("Avg Payload",     f"{avg_bytes:,} B")

    st.divider()

    # ── Row 1: Event Timeline + World Map ─────────────────────────────────────
    row1_c1, row1_c2 = st.columns([3, 2], gap="medium")

    with row1_c1:
        st.markdown("**📅 Event Timeline by Source & Severity**")
        fig_tl = go.Figure()
        for src in SOURCES:
            src_df = df_ev[df_ev["source"] == src].copy()
            if src_df.empty:
                continue
            for sev in SEVERITIES:
                sdf = src_df[src_df["severity"] == sev]
                if sdf.empty:
                    continue
                fig_tl.add_trace(go.Scatter(
                    x=sdf["time"], y=[src] * len(sdf),
                    mode="markers",
                    marker=dict(
                        color=SEV_COLORS[sev],
                        size=8 if sev in ("High","Critical") else 5,
                        symbol="circle",
                        opacity=0.85,
                        line=dict(width=0),
                    ),
                    name=f"{src} · {sev}",
                    hovertemplate=f"<b>{src}</b><br>Severity: {sev}<br>IP: %{{customdata[0]}}<br>Status: %{{customdata[1]}}<br>Path: %{{customdata[2]}}<extra></extra>",
                    customdata=sdf[["ip","status","path"]].values,
                    showlegend=False,
                ))
        fig_tl.update_layout(
            template="plotly_dark", height=320,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10,r=10,t=10,b=10),
            xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)"),
            yaxis=dict(showgrid=False),
        )
        st.plotly_chart(fig_tl, use_container_width=True, config=_PCFG)

    with row1_c2:
        st.markdown("**🌍 Live Traffic Map**")
        geo_df = df_ev.groupby(["country","lat","lon"]).size().reset_index(name="requests")
        fig_map = px.scatter_geo(
            geo_df, lat="lat", lon="lon", size="requests",
            color="requests", hover_name="country",
            color_continuous_scale="Reds",
            projection="natural earth",
            height=320,
        )
        fig_map.update_layout(
            template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0,r=0,t=0,b=0),
            geo=dict(bgcolor="rgba(0,0,0,0)",
                     showland=True, landcolor="#1a1f2e",
                     showocean=True, oceancolor="#0d1117",
                     showcountries=True, countrycolor="#2a2f3a"),
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig_map, use_container_width=True, config=_PCFG)

    st.divider()

    # ── Row 2: Throughput streams + Status distribution ───────────────────────
    row2_c1, row2_c2 = st.columns([3, 2], gap="medium")

    with row2_c1:
        st.markdown("**⚡ Throughput per Source (events/sec)**")
        src_colors = ["#ef4444","#f97316","#6366f1","#8b5cf6","#22c55e"]
        fig_tp = go.Figure()
        for i, src in enumerate(SOURCES):
            vals = throughput.get(src, [])
            if not vals:
                continue
            fig_tp.add_trace(go.Scatter(
                x=list(range(len(vals))), y=vals,
                name=src, mode="lines",
                line=dict(color=src_colors[i], width=2),
                fill="tozeroy",
                fillcolor=f"rgba({int(src_colors[i][1:3],16)},{int(src_colors[i][3:5],16)},{int(src_colors[i][5:7],16)},0.08)",
            ))
        fig_tp.update_layout(
            template="plotly_dark", height=260,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10,r=10,t=10,b=10),
            legend=dict(orientation="h", y=-0.2),
            xaxis=dict(showgrid=False, showticklabels=False),
            yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)"),
        )
        st.plotly_chart(fig_tp, use_container_width=True, config=_PCFG)

        # Throughput KPI cards
        tp_cols = st.columns(len(SOURCES))
        for i, src in enumerate(SOURCES):
            vals = throughput.get(src, [0])
            tp_cols[i].metric(src, f"{vals[-1]:,}", "eps")

    with row2_c2:
        st.markdown("**📊 Severity & Status Breakdown**")
        sev_counts = df_ev["severity"].value_counts().reset_index()
        sev_counts.columns = ["severity","count"]
        sev_counts["color"] = sev_counts["severity"].map(SEV_COLORS)
        fig_sev = px.bar(
            sev_counts, x="severity", y="count",
            color="severity",
            color_discrete_map=SEV_COLORS,
            template="plotly_dark", height=130,
            title="Severity Distribution",
        )
        fig_sev.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10,r=10,t=30,b=10), showlegend=False,
        )
        st.plotly_chart(fig_sev, use_container_width=True, config=_PCFG)

        status_counts = df_ev["status"].value_counts().reset_index()
        status_counts.columns = ["status","count"]
        status_counts["color"] = status_counts["status"].apply(
            lambda s: "#22c55e" if s < 300 else ("#f59e0b" if s < 400 else "#ef4444")
        )
        fig_st = px.pie(
            status_counts, names="status", values="count",
            color="status",
            color_discrete_map={str(r["status"]): r["color"] for _, r in status_counts.iterrows()},
            template="plotly_dark", height=130, hole=0.5,
            title="HTTP Status Codes",
        )
        fig_st.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10,r=10,t=30,b=0),
            legend=dict(font=dict(size=10)),
        )
        st.plotly_chart(fig_st, use_container_width=True, config=_PCFG)

    # ── Event log table ───────────────────────────────────────────────────────
    if show_table:
        st.divider()
        st.markdown("**📋 Live Event Log**")
        log_df = df_ev.sort_values("time", ascending=False).head(50).copy()
        log_df["time"] = log_df["time"].dt.strftime("%H:%M:%S.%f").str[:-3]
        log_df["sev_color"] = log_df["severity"].map(SEV_COLORS)
        st.dataframe(
            log_df[["time","severity","source","ip","country","status","path","bytes"]],
            use_container_width=True,
            height=280,
            column_config={
                "severity": st.column_config.TextColumn("Severity", width="small"),
                "status":   st.column_config.NumberColumn("Status", format="%d"),
                "bytes":    st.column_config.NumberColumn("Bytes", format="%d B"),
            }
        )

    # ── Auto-refresh ──────────────────────────────────────────────────────────
    if auto_run:
        @st.fragment(run_every=refresh_sec)
        def _refresh():
            pass
        _refresh()


def run():
    st.markdown("""
    <style>
    .js-plotly-plot canvas,.js-plotly-plot canvas.gl-canvas-context,
    .js-plotly-plot canvas.gl-canvas-focus,.js-plotly-plot canvas.gl-canvas-pick{
        image-rendering:-webkit-optimize-contrast!important;
        image-rendering:crisp-edges!important;
        transform:translateZ(0)!important;backface-visibility:hidden!important}
    .js-plotly-plot svg{shape-rendering:crispEdges!important}
    .stPlotlyChart>div,.stPlotlyChart iframe{filter:none!important;opacity:1!important;border-radius:12px}
    .stPlotlyChart{border-radius:12px;overflow:hidden;background:transparent!important}
    .block-container{padding-top:1rem!important}
    </style>
    <div style='background:linear-gradient(135deg,#0f0c29 0%,#302b63 50%,#24243e 100%);
        border-radius:20px;padding:2rem 2.5rem;color:white;margin-bottom:1.5rem;
        box-shadow:0 20px 60px rgba(15,12,41,0.5);position:relative;overflow:hidden'>
      <div style='position:absolute;top:-40%;right:-10%;width:400px;height:400px;
          background:radial-gradient(circle,rgba(99,102,241,0.25) 0%,transparent 70%);
          border-radius:50%;pointer-events:none'></div>
      <div style='position:relative;z-index:1'>
        <div style='font-size:.75rem;font-weight:700;letter-spacing:1.5px;
            background:rgba(255,255,255,0.15);display:inline-block;
            padding:.3rem .9rem;border-radius:20px;margin-bottom:.8rem;
            border:1px solid rgba(255,255,255,0.2)'>📡 LIVE VISUALIZATION ENGINE v2</div>
        <h2 style='margin:0 0 .5rem;font-size:2.2rem;font-weight:800;letter-spacing:-0.5px'>
          Advanced Analytics Studio</h2>
        <p style='margin:0;color:rgba(255,255,255,0.65);font-size:.95rem'>
          10 powerful modes — streaming, forecasting, 3D, geo intelligence, and more.</p>
        <div style='display:flex;gap:.6rem;flex-wrap:wrap;margin-top:1rem'>
          <span style='background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);
              border-radius:20px;padding:.3rem .8rem;font-size:.8rem;font-weight:600'>⚡ Live + Bollinger</span>
          <span style='background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);
              border-radius:20px;padding:.3rem .8rem;font-size:.8rem;font-weight:600'>📈 Smart Forecast</span>
          <span style='background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);
              border-radius:20px;padding:.3rem .8rem;font-size:.8rem;font-weight:600'>🌐 3D + Mesh</span>
          <span style='background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);
              border-radius:20px;padding:.3rem .8rem;font-size:.8rem;font-weight:600'>🌍 Geo Intelligence</span>
          <span style='background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);
              border-radius:20px;padding:.3rem .8rem;font-size:.8rem;font-weight:600'>🎯 AI Recommender</span>
        </div>
      </div>
    </div>
    """,unsafe_allow_html=True)
    if st.session_state.get("df") is None:
        st.info("💡 No dataset uploaded — showing demo data. Upload from the sidebar to use your own.")
    tabs=st.tabs(["🌐 Traffic Monitor","📡 Live Stream","🤖 Auto Dashboard","🧠 AI Insights","🚨 Anomaly Viz",
        "⏪ Data Replay","💡 Chart Recommender","🌐 3D Analytics","📖 Story Mode",
        "🌍 Geo Dashboard","📐 Statistical"])
    with tabs[0]: _traffic_monitor()
    with tabs[1]: _live_stream()
    with tabs[2]: _auto_dashboard()
    with tabs[3]: _ai_insights()
    with tabs[4]: _anomaly_viz()
    with tabs[5]: _data_replay()
    with tabs[6]: _chart_recommender()
    with tabs[7]: _3d_analytics()
    with tabs[8]: _story_mode()
    with tabs[9]: _geo_dashboard()
    with tabs[10]: _statistical()
