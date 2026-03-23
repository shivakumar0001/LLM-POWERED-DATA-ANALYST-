"""
LLM prompt templates — mirrors the Streamline Analyst approach:
every decision (target variable, cleaning, encoding, model selection) is made by the LLM.
"""


def pandas_prompt(question, columns, sample_data=None):
    sample_str = f"\nSample rows:\n{sample_data}" if sample_data else ""
    return f"""You are a senior Python data analyst.
A dataset is loaded as a pandas DataFrame named 'df'.
Columns: {columns}{sample_str}

User question: {question}

Write ONLY executable Python pandas code.
Rules:
- Use 'df' as the dataframe variable
- Store the final answer in a variable named 'result'
- No explanations, no markdown fences, no print statements
- Return a DataFrame or Series when possible

Example:
result = df.groupby('category')['sales'].sum().reset_index()
"""


def insight_prompt(data_summary):
    return f"""You are a senior business analyst. Analyze this dataset and provide insights.

{data_summary}

Provide exactly 5 actionable business insights as bullet points.
For each insight: state the finding, explain why it matters, and give a recommendation.
Be specific with numbers from the data.
"""


def target_variable_prompt(columns, dtypes, sample_rows):
    return f"""You are a data scientist. Identify the most likely TARGET variable for ML modeling.

Dataset columns and types:
{dtypes}

Sample data (first 3 rows):
{sample_rows}

Rules:
- The target is usually what we want to predict
- Prefer columns named: target, label, class, outcome, result, price, sales, churn, survived, etc.
- Return ONLY the exact column name, nothing else.
"""


def null_handling_prompt(column_name, dtype, null_pct, sample_values):
    return f"""You are a data cleaning expert. Recommend the best strategy to handle null values.

Column: '{column_name}'
Data type: {dtype}
Null percentage: {null_pct:.1f}%
Sample non-null values: {sample_values}

Choose ONE strategy and return ONLY the strategy name:
- mean (numeric columns with normal distribution)
- median (numeric columns with outliers/skew)
- mode (categorical or low-cardinality numeric)
- interpolate (time-series or ordered numeric)
- new_category (categorical, nulls are meaningful)
- drop (>70% null or not useful)

Return ONLY one word from the list above.
"""


def encoding_prompt(column_name, unique_count, sample_values):
    return f"""You are a data preprocessing expert. Recommend the best encoding for this column.

Column: '{column_name}'
Unique values: {unique_count}
Sample values: {sample_values}

Choose ONE encoding and return ONLY the encoding name:
- onehot (categorical, <15 unique values)
- label (ordinal or high-cardinality categorical)
- integer_mapping (binary or ordered categories)

Return ONLY one word from the list above.
"""


def model_selection_prompt(task_type, n_rows, n_features, target_info, feature_info):
    return f"""You are an ML expert. Recommend the best model for this dataset.

Task: {task_type}
Rows: {n_rows}
Features: {n_features}
Target info: {target_info}
Feature types: {feature_info}

For classification, choose from: LogisticRegression, RandomForest, GradientBoosting, SVM, GaussianNB, AdaBoost, XGBoost
For regression, choose from: LinearRegression, Ridge, Lasso, RandomForest, GradientBoosting, SVR
For clustering, choose from: KMeans, DBSCAN, GaussianMixture, AgglomerativeClustering

Return ONLY the exact model class name, nothing else.
"""


def cluster_count_prompt(silhouette_scores, inertia_values):
    return f"""You are a clustering expert. Recommend the optimal number of clusters.

Silhouette scores by k: {silhouette_scores}
Inertia (elbow) values by k: {inertia_values}

Analyze both the elbow curve and silhouette scores.
Return ONLY a single integer (the recommended k), nothing else.
"""


def chart_selection_prompt(columns, data_types, question=""):
    return f"""Select the best Plotly chart type for this result data.

Columns: {columns}
Data types: {data_types}
Context: {question}

Return ONLY one of: bar, line, scatter, pie, heatmap, histogram, box
"""


def data_summary_prompt(df_info):
    return f"""You are a data analyst. Given this dataset overview, write a concise summary.

{df_info}

In 3-4 sentences: describe what the data is about, key patterns, data quality issues, and what analyses would be most valuable.
"""
