"""
Complete Visualization Application
All visualization features in one place
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, classification_report, mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

# Page config
st.set_page_config(
    page_title="Complete Visualization Suite",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {background-color: #f8f9fa;}
    .stButton>button {
        background: linear-gradient(90deg, #1f77b4 0%, #2a5298 100%);
        color: white; border: none; border-radius: 8px;
        padding: 0.5rem 2rem; font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem; border-radius: 10px;
        color: white; text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'df' not in st.session_state:
    st.session_state.df = None
if 'model' not in st.session_state:
    st.session_state.model = None
if 'predictions' not in st.session_state:
    st.session_state.predictions = None


# Title
st.markdown("""
<div style='text-align: center; padding: 2rem 0;'>
    <h1 style='background: linear-gradient(90deg, #1e3c72 0%, #2a5298 50%, #1f77b4 100%);
               -webkit-background-clip: text; -webkit-text-fill-color: transparent;
               font-size: 3rem; font-weight: 800;'>
        📊 Complete Visualization Suite
    </h1>
    <p style='color: #666; font-size: 1.2rem;'>
        Modeling, Results Visualization & Automated Workflow
    </p>
</div>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.markdown("## 🎯 Navigation")
page = st.sidebar.selectbox(
    "Select Module",
    [
        "📤 Data Upload",
        "📊 Exploratory Data Analysis",
        "🤖 Modeling & Results",
        "📈 Advanced Visualizations",
        "🔄 Automated Workflow",
        "🎨 Visual Analysis Toolkit",
        "📉 Real-Time Monitoring"
    ]
)

# Load sample data function
def load_sample_data():
    """Generate sample data for demonstration"""
    np.random.seed(42)
    n = 500
    data = {
        'age': np.random.randint(18, 70, n),
        'income': np.random.randint(20000, 150000, n),
        'spending': np.random.randint(1000, 50000, n),
        'credit_score': np.random.randint(300, 850, n),
        'category': np.random.choice(['A', 'B', 'C', 'D'], n),
        'region': np.random.choice(['North', 'South', 'East', 'West'], n),
        'satisfaction': np.random.randint(1, 11, n),
        'purchases': np.random.randint(0, 100, n)
    }
    df = pd.DataFrame(data)
    df['target'] = (df['spending'] > df['spending'].median()).astype(int)
    return df


# ============================================================================
# PAGE 1: DATA UPLOAD
# ============================================================================
if page == "📤 Data Upload":
    st.markdown("## 📤 Data Upload & Preview")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Upload your dataset (CSV, Excel)",
            type=['csv', 'xlsx', 'xls']
        )
    
    with col2:
        if st.button("📊 Load Sample Data", use_container_width=True):
            st.session_state.df = load_sample_data()
            st.success("✅ Sample data loaded!")
    
    if uploaded_file:
        try:
            if uploaded_file.name.endswith('.csv'):
                st.session_state.df = pd.read_csv(uploaded_file)
            else:
                st.session_state.df = pd.read_excel(uploaded_file)
            st.success(f"✅ Loaded {uploaded_file.name}")
        except Exception as e:
            st.error(f"Error: {str(e)}")
    
    if st.session_state.df is not None:
        df = st.session_state.df
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"""
            <div class='metric-card'>
                <h3 style='margin: 0; font-size: 2rem;'>{len(df):,}</h3>
                <p style='margin: 0.5rem 0 0 0;'>Rows</p>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class='metric-card' style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);'>
                <h3 style='margin: 0; font-size: 2rem;'>{len(df.columns)}</h3>
                <p style='margin: 0.5rem 0 0 0;'>Columns</p>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown(f"""
            <div class='metric-card' style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);'>
                <h3 style='margin: 0; font-size: 2rem;'>{df.isnull().sum().sum()}</h3>
                <p style='margin: 0.5rem 0 0 0;'>Missing</p>
            </div>
            """, unsafe_allow_html=True)
        with col4:
            st.markdown(f"""
            <div class='metric-card' style='background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);'>
                <h3 style='margin: 0; font-size: 2rem;'>{df.duplicated().sum()}</h3>
                <p style='margin: 0.5rem 0 0 0;'>Duplicates</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Data preview tabs
        tab1, tab2, tab3 = st.tabs(["📋 Data Preview", "📊 Statistics", "🔍 Info"])
        
        with tab1:
            st.dataframe(df.head(20), use_container_width=True, height=400)
        
        with tab2:
            st.dataframe(df.describe(), use_container_width=True)
        
        with tab3:
            col1, col2 = st.columns(2)
            with col1:
                st.write("**Column Types:**")
                st.write(df.dtypes)
            with col2:
                st.write("**Missing Values:**")
                st.write(df.isnull().sum())


# ============================================================================
# PAGE 2: EXPLORATORY DATA ANALYSIS
# ============================================================================
elif page == "📊 Exploratory Data Analysis":
    st.markdown("## 📊 Exploratory Data Analysis")
    
    if st.session_state.df is None:
        st.warning("⚠️ Please upload data first!")
        st.stop()
    
    df = st.session_state.df
    
    # Distribution Analysis
    st.markdown("### 📈 Distribution Analysis")
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if numeric_cols:
        col1, col2 = st.columns(2)
        
        with col1:
            selected_col = st.selectbox("Select column", numeric_cols)
        
        with col2:
            chart_type = st.selectbox("Chart type", ["Histogram", "Box Plot", "Violin Plot"])
        
        if chart_type == "Histogram":
            fig = px.histogram(df, x=selected_col, nbins=30,
                             title=f"Distribution of {selected_col}")
        elif chart_type == "Box Plot":
            fig = px.box(df, y=selected_col, title=f"Box Plot of {selected_col}")
        else:
            fig = px.violin(df, y=selected_col, title=f"Violin Plot of {selected_col}")
        
        fig.update_layout(template="plotly_white", height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Correlation Heatmap
    st.markdown("### 🔥 Correlation Heatmap")
    if len(numeric_cols) > 1:
        corr = df[numeric_cols].corr()
        fig = px.imshow(corr, 
                       text_auto=True,
                       aspect="auto",
                       color_continuous_scale="RdBu",
                       title="Correlation Matrix")
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    
    # Scatter Matrix
    st.markdown("### 🔵 Scatter Plot Matrix")
    if len(numeric_cols) >= 2:
        selected_cols = st.multiselect(
            "Select columns (max 4)",
            numeric_cols,
            default=numeric_cols[:min(3, len(numeric_cols))]
        )
        
        if len(selected_cols) >= 2:
            fig = px.scatter_matrix(df[selected_cols],
                                   title="Scatter Plot Matrix")
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)


# ============================================================================
# PAGE 3: MODELING & RESULTS VISUALIZATION
# ============================================================================
elif page == "🤖 Modeling & Results":
    st.markdown("## 🤖 Modeling & Results Visualization")
    
    if st.session_state.df is None:
        st.warning("⚠️ Please upload data first!")
        st.stop()
    
    df = st.session_state.df
    
    # Model Selection
    st.markdown("### 🎯 Model Configuration")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        task_type = st.selectbox(
            "Task Type",
            ["Classification", "Regression", "Clustering"]
        )
    
    with col2:
        if task_type == "Classification":
            model_type = st.selectbox(
                "Model",
                ["Logistic Regression", "Random Forest", "Decision Tree", "SVM"]
            )
        elif task_type == "Regression":
            model_type = st.selectbox(
                "Model",
                ["Linear Regression", "Random Forest", "Gradient Boosting"]
            )
        else:
            model_type = st.selectbox(
                "Model",
                ["K-Means", "DBSCAN", "Hierarchical"]
            )
    
    with col3:
        test_size = st.slider("Test Size", 0.1, 0.5, 0.2, 0.05)
    
    # Feature Selection
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    col1, col2 = st.columns(2)
    with col1:
        features = st.multiselect(
            "Select Features",
            numeric_cols,
            default=numeric_cols[:min(3, len(numeric_cols))]
        )
    
    with col2:
        if task_type != "Clustering":
            target = st.selectbox("Target Variable", numeric_cols)
    
    # Train Model
    if st.button("🚀 Train Model", use_container_width=True):
        if len(features) < 1:
            st.error("Please select at least one feature!")
        else:
            with st.spinner("Training model..."):
                X = df[features].fillna(df[features].mean())
                
                if task_type == "Clustering":
                    # Clustering
                    if model_type == "K-Means":
                        n_clusters = st.sidebar.slider("Number of Clusters", 2, 10, 3)
                        model = KMeans(n_clusters=n_clusters, random_state=42)
                        predictions = model.fit_predict(X)
                    
                    st.session_state.predictions = predictions
                    df['Cluster'] = predictions
                    
                    # Visualize clusters
                    if len(features) >= 2:
                        fig = px.scatter(df, x=features[0], y=features[1],
                                       color='Cluster',
                                       title="Cluster Visualization")
                        st.plotly_chart(fig, use_container_width=True)
                    
                    st.success(f"✅ Clustering complete! Found {len(np.unique(predictions))} clusters")
                
                else:
                    # Supervised Learning
                    y = df[target].fillna(df[target].mean())
                    X_train, X_test, y_train, y_test = train_test_split(
                        X, y, test_size=test_size, random_state=42
                    )
                    
                    # Train model
                    if task_type == "Classification":
                        if model_type == "Logistic Regression":
                            model = LogisticRegression(max_iter=1000)
                        elif model_type == "Random Forest":
                            model = RandomForestClassifier(n_estimators=100, random_state=42)
                        elif model_type == "Decision Tree":
                            model = DecisionTreeClassifier(random_state=42)
                        else:
                            model = SVC(kernel='rbf', random_state=42)
                    else:
                        if model_type == "Linear Regression":
                            model = LinearRegression()
                        else:
                            model = RandomForestRegressor(n_estimators=100, random_state=42)
                    
                    model.fit(X_train, y_train)
                    predictions = model.predict(X_test)
                    
                    st.session_state.model = model
                    st.session_state.predictions = predictions
                    
                    # Results
                    st.markdown("### 📊 Model Results")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    if task_type == "Classification":
                        from sklearn.metrics import accuracy_score, precision_score, recall_score
                        
                        acc = accuracy_score(y_test, predictions)
                        prec = precision_score(y_test, predictions, average='weighted', zero_division=0)
                        rec = recall_score(y_test, predictions, average='weighted', zero_division=0)
                        
                        with col1:
                            st.metric("Accuracy", f"{acc:.3f}")
                        with col2:
                            st.metric("Precision", f"{prec:.3f}")
                        with col3:
                            st.metric("Recall", f"{rec:.3f}")
                        
                        # Confusion Matrix
                        st.markdown("### 🎯 Confusion Matrix")
                        cm = confusion_matrix(y_test, predictions)
                        fig = px.imshow(cm, text_auto=True,
                                       labels=dict(x="Predicted", y="Actual"),
                                       title="Confusion Matrix",
                                       color_continuous_scale="Blues")
                        st.plotly_chart(fig, use_container_width=True)
                    
                    else:
                        # Regression metrics
                        mse = mean_squared_error(y_test, predictions)
                        r2 = r2_score(y_test, predictions)
                        rmse = np.sqrt(mse)
                        
                        with col1:
                            st.metric("R² Score", f"{r2:.3f}")
                        with col2:
                            st.metric("RMSE", f"{rmse:.2f}")
                        with col3:
                            st.metric("MSE", f"{mse:.2f}")
                        
                        # Actual vs Predicted
                        st.markdown("### 📈 Actual vs Predicted")
                        fig = go.Figure()
                        fig.add_trace(go.Scatter(x=y_test, y=predictions,
                                               mode='markers',
                                               name='Predictions'))
                        fig.add_trace(go.Scatter(x=[y_test.min(), y_test.max()],
                                               y=[y_test.min(), y_test.max()],
                                               mode='lines',
                                               name='Perfect Prediction',
                                               line=dict(dash='dash')))
                        fig.update_layout(title="Actual vs Predicted",
                                        xaxis_title="Actual",
                                        yaxis_title="Predicted",
                                        template="plotly_white")
                        st.plotly_chart(fig, use_container_width=True)


# ============================================================================
# PAGE 4: ADVANCED VISUALIZATIONS
# ============================================================================
elif page == "📈 Advanced Visualizations":
    st.markdown("## 📈 Advanced Visualizations")
    
    if st.session_state.df is None:
        st.warning("⚠️ Please upload data first!")
        st.stop()
    
    df = st.session_state.df
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    # Visualization Type
    viz_type = st.selectbox(
        "Select Visualization",
        [
            "3D Scatter Plot",
            "Sunburst Chart",
            "Treemap",
            "Parallel Coordinates",
            "Radar Chart",
            "Waterfall Chart",
            "Funnel Chart",
            "Sankey Diagram"
        ]
    )
    
    if viz_type == "3D Scatter Plot" and len(numeric_cols) >= 3:
        col1, col2, col3 = st.columns(3)
        with col1:
            x_col = st.selectbox("X-axis", numeric_cols, key='3d_x')
        with col2:
            y_col = st.selectbox("Y-axis", numeric_cols, key='3d_y')
        with col3:
            z_col = st.selectbox("Z-axis", numeric_cols, key='3d_z')
        
        color_col = st.selectbox("Color by", ["None"] + df.columns.tolist())
        
        fig = px.scatter_3d(df, x=x_col, y=y_col, z=z_col,
                           color=None if color_col == "None" else color_col,
                           title="3D Scatter Plot")
        fig.update_layout(height=600)
        st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "Sunburst Chart":
        cat_cols = df.select_dtypes(include=['object']).columns.tolist()
        if len(cat_cols) >= 2:
            path_cols = st.multiselect("Select hierarchy", cat_cols, default=cat_cols[:2])
            value_col = st.selectbox("Value column", numeric_cols)
            
            if len(path_cols) >= 1:
                fig = px.sunburst(df, path=path_cols, values=value_col,
                                title="Sunburst Chart")
                fig.update_layout(height=600)
                st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "Treemap":
        cat_cols = df.select_dtypes(include=['object']).columns.tolist()
        if len(cat_cols) >= 1:
            path_cols = st.multiselect("Select hierarchy", cat_cols, default=cat_cols[:min(2, len(cat_cols))])
            value_col = st.selectbox("Value column", numeric_cols)
            
            if len(path_cols) >= 1:
                fig = px.treemap(df, path=path_cols, values=value_col,
                               title="Treemap")
                fig.update_layout(height=600)
                st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "Parallel Coordinates":
        selected_cols = st.multiselect("Select columns", numeric_cols,
                                      default=numeric_cols[:min(4, len(numeric_cols))])
        
        if len(selected_cols) >= 2:
            fig = px.parallel_coordinates(df, dimensions=selected_cols,
                                        title="Parallel Coordinates Plot")
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "Radar Chart":
        if len(numeric_cols) >= 3:
            selected_cols = st.multiselect("Select metrics", numeric_cols,
                                          default=numeric_cols[:min(5, len(numeric_cols))])
            
            if len(selected_cols) >= 3:
                # Normalize data
                df_norm = (df[selected_cols] - df[selected_cols].min()) / (df[selected_cols].max() - df[selected_cols].min())
                
                fig = go.Figure()
                fig.add_trace(go.Scatterpolar(
                    r=df_norm.mean().values,
                    theta=selected_cols,
                    fill='toself',
                    name='Average'
                ))
                fig.update_layout(
                    polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
                    title="Radar Chart",
                    height=500
                )
                st.plotly_chart(fig, use_container_width=True)


# ============================================================================
# PAGE 5: AUTOMATED WORKFLOW
# ============================================================================
elif page == "🔄 Automated Workflow":
    st.markdown("## 🔄 Automated Workflow Interface")
    
    if st.session_state.df is None:
        st.warning("⚠️ Please upload data first!")
        st.stop()
    
    df = st.session_state.df
    
    st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 2rem; border-radius: 10px; color: white; margin-bottom: 2rem;'>
        <h3 style='margin: 0;'>🤖 Automated Analysis Pipeline</h3>
        <p style='margin: 0.5rem 0 0 0;'>One-click comprehensive data analysis</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🚀 Run Automated Analysis", use_container_width=True):
        with st.spinner("Running automated analysis..."):
            progress_bar = st.progress(0)
            
            # Step 1: Data Quality Check
            st.markdown("### 1️⃣ Data Quality Assessment")
            progress_bar.progress(20)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Completeness", f"{(1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100:.1f}%")
            with col2:
                st.metric("Duplicates", f"{df.duplicated().sum()}")
            with col3:
                st.metric("Data Types", f"{len(df.dtypes.unique())}")
            
            # Step 2: Statistical Summary
            st.markdown("### 2️⃣ Statistical Summary")
            progress_bar.progress(40)
            st.dataframe(df.describe(), use_container_width=True)
            
            # Step 3: Correlation Analysis
            st.markdown("### 3️⃣ Correlation Analysis")
            progress_bar.progress(60)
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if len(numeric_cols) > 1:
                corr = df[numeric_cols].corr()
                fig = px.imshow(corr, text_auto=True,
                              color_continuous_scale="RdBu",
                              title="Correlation Heatmap")
                st.plotly_chart(fig, use_container_width=True)
            
            # Step 4: Distribution Analysis
            st.markdown("### 4️⃣ Distribution Analysis")
            progress_bar.progress(80)
            
            if len(numeric_cols) >= 2:
                fig = make_subplots(rows=1, cols=2,
                                  subplot_titles=(f"{numeric_cols[0]} Distribution",
                                                f"{numeric_cols[1]} Distribution"))
                
                fig.add_trace(go.Histogram(x=df[numeric_cols[0]], name=numeric_cols[0]),
                            row=1, col=1)
                fig.add_trace(go.Histogram(x=df[numeric_cols[1]], name=numeric_cols[1]),
                            row=1, col=2)
                
                fig.update_layout(height=400, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            
            # Step 5: Insights
            st.markdown("### 5️⃣ Key Insights")
            progress_bar.progress(100)
            
            insights = []
            insights.append(f"📊 Dataset contains {len(df):,} records and {len(df.columns)} features")
            insights.append(f"📈 {len(numeric_cols)} numeric features available for analysis")
            
            if df.isnull().sum().sum() > 0:
                insights.append(f"⚠️ {df.isnull().sum().sum()} missing values detected")
            else:
                insights.append("✅ No missing values found")
            
            for insight in insights:
                st.info(insight)
            
            st.success("✅ Automated analysis complete!")
            st.balloons()


# ============================================================================
# PAGE 6: VISUAL ANALYSIS TOOLKIT
# ============================================================================
elif page == "🎨 Visual Analysis Toolkit":
    st.markdown("## 🎨 Visual Analysis Toolkit")
    
    if st.session_state.df is None:
        st.warning("⚠️ Please upload data first!")
        st.stop()
    
    df = st.session_state.df
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    # Custom Chart Builder
    st.markdown("### 🎨 Custom Chart Builder")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        chart_type = st.selectbox(
            "Chart Type",
            ["Bar", "Line", "Scatter", "Area", "Box", "Violin", "Histogram", "Pie"]
        )
    
    with col2:
        x_col = st.selectbox("X-Axis", df.columns.tolist())
    
    with col3:
        y_col = st.selectbox("Y-Axis", numeric_cols if numeric_cols else df.columns.tolist())
    
    with col4:
        color_col = st.selectbox("Color By", ["None"] + df.columns.tolist())
    
    # Additional options
    col1, col2 = st.columns(2)
    with col1:
        title = st.text_input("Chart Title", f"{y_col} by {x_col}")
    with col2:
        height = st.slider("Height", 300, 800, 500, 50)
    
    # Generate chart
    if st.button("🎨 Generate Chart", use_container_width=True):
        color = None if color_col == "None" else color_col
        
        try:
            if chart_type == "Bar":
                fig = px.bar(df, x=x_col, y=y_col, color=color, title=title, height=height)
            elif chart_type == "Line":
                fig = px.line(df, x=x_col, y=y_col, color=color, title=title, height=height)
            elif chart_type == "Scatter":
                fig = px.scatter(df, x=x_col, y=y_col, color=color, title=title, height=height)
            elif chart_type == "Area":
                fig = px.area(df, x=x_col, y=y_col, color=color, title=title, height=height)
            elif chart_type == "Box":
                fig = px.box(df, x=x_col, y=y_col, color=color, title=title, height=height)
            elif chart_type == "Violin":
                fig = px.violin(df, x=x_col, y=y_col, color=color, title=title, height=height)
            elif chart_type == "Histogram":
                fig = px.histogram(df, x=x_col, y=y_col, color=color, title=title, height=height)
            elif chart_type == "Pie":
                fig = px.pie(df, names=x_col, values=y_col, title=title, height=height)
            
            fig.update_layout(template="plotly_white")
            st.plotly_chart(fig, use_container_width=True)
            
            # Statistics
            st.markdown("### 📊 Chart Statistics")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Data Points", len(df))
            with col2:
                if y_col in numeric_cols:
                    st.metric("Mean", f"{df[y_col].mean():.2f}")
            with col3:
                if y_col in numeric_cols:
                    st.metric("Std Dev", f"{df[y_col].std():.2f}")
        
        except Exception as e:
            st.error(f"Error: {str(e)}")
    
    # Multi-Chart Dashboard
    st.markdown("### 📊 Multi-Chart Dashboard")
    
    if st.button("📊 Generate Dashboard", use_container_width=True):
        if len(numeric_cols) >= 2:
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=("Distribution", "Box Plot", "Scatter", "Correlation"),
                specs=[[{"type": "histogram"}, {"type": "box"}],
                      [{"type": "scatter"}, {"type": "heatmap"}]]
            )
            
            # Histogram
            fig.add_trace(
                go.Histogram(x=df[numeric_cols[0]], name=numeric_cols[0]),
                row=1, col=1
            )
            
            # Box plot
            fig.add_trace(
                go.Box(y=df[numeric_cols[0]], name=numeric_cols[0]),
                row=1, col=2
            )
            
            # Scatter
            if len(numeric_cols) >= 2:
                fig.add_trace(
                    go.Scatter(x=df[numeric_cols[0]], y=df[numeric_cols[1]],
                             mode='markers', name='Data'),
                    row=2, col=1
                )
            
            # Correlation heatmap
            corr = df[numeric_cols[:min(5, len(numeric_cols))]].corr()
            fig.add_trace(
                go.Heatmap(z=corr.values, x=corr.columns, y=corr.columns,
                          colorscale='RdBu'),
                row=2, col=2
            )
            
            fig.update_layout(height=800, showlegend=False, title_text="Comprehensive Dashboard")
            st.plotly_chart(fig, use_container_width=True)


# ============================================================================
# PAGE 7: REAL-TIME MONITORING
# ============================================================================
elif page == "📉 Real-Time Monitoring":
    st.markdown("## 📉 Real-Time Monitoring Dashboard")
    
    if st.session_state.df is None:
        st.warning("⚠️ Please upload data first!")
        st.stop()
    
    df = st.session_state.df
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    # Auto-refresh
    auto_refresh = st.sidebar.checkbox("🔄 Auto-refresh", value=False)
    if auto_refresh:
        import time
        refresh_rate = st.sidebar.slider("Refresh rate (seconds)", 1, 10, 3)
    
    # KPI Metrics
    st.markdown("### 📊 Key Performance Indicators")
    
    if len(numeric_cols) >= 3:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class='metric-card'>
                <h3 style='margin: 0; font-size: 2rem;'>{df[numeric_cols[0]].mean():.2f}</h3>
                <p style='margin: 0.5rem 0 0 0;'>Avg {numeric_cols[0]}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class='metric-card' style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);'>
                <h3 style='margin: 0; font-size: 2rem;'>{df[numeric_cols[1]].sum():,.0f}</h3>
                <p style='margin: 0.5rem 0 0 0;'>Total {numeric_cols[1]}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class='metric-card' style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);'>
                <h3 style='margin: 0; font-size: 2rem;'>{df[numeric_cols[2]].max():.2f}</h3>
                <p style='margin: 0.5rem 0 0 0;'>Max {numeric_cols[2]}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class='metric-card' style='background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);'>
                <h3 style='margin: 0; font-size: 2rem;'>{len(df):,}</h3>
                <p style='margin: 0.5rem 0 0 0;'>Total Records</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Live Charts
    st.markdown("### 📈 Live Monitoring Charts")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if len(numeric_cols) >= 1:
            # Time series simulation
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                y=df[numeric_cols[0]].head(50),
                mode='lines+markers',
                name=numeric_cols[0],
                line=dict(color='#1f77b4', width=2)
            ))
            fig.update_layout(
                title="Real-Time Trend",
                template="plotly_white",
                height=300
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if len(numeric_cols) >= 1:
            # Gauge chart
            fig = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=df[numeric_cols[0]].mean(),
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': f"{numeric_cols[0]} Average"},
                delta={'reference': df[numeric_cols[0]].median()},
                gauge={
                    'axis': {'range': [None, df[numeric_cols[0]].max()]},
                    'bar': {'color': "#1f77b4"},
                    'steps': [
                        {'range': [0, df[numeric_cols[0]].quantile(0.33)], 'color': "lightgray"},
                        {'range': [df[numeric_cols[0]].quantile(0.33), df[numeric_cols[0]].quantile(0.66)], 'color': "gray"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': df[numeric_cols[0]].quantile(0.9)
                    }
                }
            ))
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
    
    # Data Table
    st.markdown("### 📋 Live Data Feed")
    st.dataframe(df.tail(10), use_container_width=True, height=300)
    
    # Auto-refresh logic
    if auto_refresh:
        import time
        time.sleep(refresh_rate)
        st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; padding: 1rem; color: #666;'>
    <p style='margin: 0;'>📊 Complete Visualization Suite | Built with Streamlit & Plotly</p>
    <p style='margin: 0.5rem 0 0 0; font-size: 0.9rem;'>Version 1.0.0 | © 2024</p>
</div>
""", unsafe_allow_html=True)