"""
Data Doctor - Scans datasets for issues and provides auto-fix capabilities
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
import re


def scan_dataset(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Comprehensive dataset health check.
    Returns dict with issues found and recommendations.
    """
    issues = {
        "missing_values": {},
        "duplicates": 0,
        "data_types": {},
        "outliers": {},
        "inconsistencies": [],
        "recommendations": [],
        "health_score": 100,
    }
    
    # 1. Missing values check
    missing = df.isnull().sum()
    for col in missing[missing > 0].index:
        pct = (missing[col] / len(df)) * 100
        issues["missing_values"][col] = {
            "count": int(missing[col]),
            "percentage": round(pct, 2)
        }
        issues["health_score"] -= min(pct / 2, 10)
    
    # 2. Duplicate rows check
    duplicates = df.duplicated().sum()
    if duplicates > 0:
        issues["duplicates"] = int(duplicates)
        dup_pct = (duplicates / len(df)) * 100
        issues["health_score"] -= min(dup_pct * 0.5, 15)
    
    # 3. Data type issues
    for col in df.columns:
        dtype = str(df[col].dtype)
        # Check if numeric column stored as object
        if dtype == 'object':
            try:
                pd.to_numeric(df[col].dropna(), errors='raise')
                issues["data_types"][col] = {
                    "current": "text",
                    "suggested": "numeric",
                    "reason": "Column contains only numbers but stored as text"
                }
                issues["health_score"] -= 3
            except:
                pass
    
    # 4. Outliers in numeric columns (using IQR method)
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        outliers = df[(df[col] < Q1 - 1.5 * IQR) | (df[col] > Q3 + 1.5 * IQR)][col]
        if len(outliers) > 0:
            issues["outliers"][col] = {
                "count": len(outliers),
                "percentage": round((len(outliers) / len(df)) * 100, 2)
            }
            issues["health_score"] -= min(len(outliers) / len(df) * 20, 5)
    
    # 5. Inconsistencies in text columns
    text_cols = df.select_dtypes(include=['object']).columns
    for col in text_cols:
        unique_vals = df[col].dropna().unique()
        if len(unique_vals) < 50:  # Only check categorical-like columns
            # Check for case inconsistencies
            lower_map = {}
            for val in unique_vals:
                lower = str(val).lower().strip()
                if lower in lower_map and lower_map[lower] != val:
                    issues["inconsistencies"].append({
                        "column": col,
                        "issue": "case_mismatch",
                        "examples": [lower_map[lower], val]
                    })
                    issues["health_score"] -= 2
                    break
                lower_map[lower] = val
    
    # 6. Generate recommendations
    if issues["missing_values"]:
        issues["recommendations"].append({
            "type": "missing_data",
            "priority": "high",
            "message": f"Found missing values in {len(issues['missing_values'])} columns",
            "action": "Use 'Auto-Fix' to handle missing data"
        })
    
    if issues["duplicates"] > 0:
        issues["recommendations"].append({
            "type": "duplicates",
            "priority": "medium",
            "message": f"Found {issues['duplicates']} duplicate rows",
            "action": "Remove duplicates to improve data quality"
        })
    
    if issues["data_types"]:
        issues["recommendations"].append({
            "type": "data_types",
            "priority": "medium",
            "message": f"{len(issues['data_types'])} columns have incorrect data types",
            "action": "Convert to appropriate types for better analysis"
        })
    
    if issues["outliers"]:
        issues["recommendations"].append({
            "type": "outliers",
            "priority": "low",
            "message": f"Detected outliers in {len(issues['outliers'])} numeric columns",
            "action": "Review outliers - they may be errors or valid extreme values"
        })
    
    # Ensure health score doesn't go below 0
    issues["health_score"] = max(0, round(issues["health_score"], 1))
    
    return issues


def auto_fix_dataset(df: pd.DataFrame, fix_options: Dict[str, bool]) -> Tuple[pd.DataFrame, List[str]]:
    """
    Apply automatic fixes to dataset based on selected options.
    Returns (fixed_df, list_of_actions_taken)
    """
    df_fixed = df.copy()
    actions = []
    
    # 1. Remove duplicates
    if fix_options.get("remove_duplicates", False):
        before = len(df_fixed)
        df_fixed = df_fixed.drop_duplicates()
        removed = before - len(df_fixed)
        if removed > 0:
            actions.append(f"✅ Removed {removed} duplicate rows")
    
    # 2. Handle missing values
    if fix_options.get("handle_missing", False):
        for col in df_fixed.columns:
            missing_count = df_fixed[col].isnull().sum()
            if missing_count > 0:
                if df_fixed[col].dtype in ['int64', 'float64']:
                    # Fill numeric with median
                    df_fixed[col] = df_fixed[col].fillna(df_fixed[col].median())
                    actions.append(f"✅ Filled {missing_count} missing values in '{col}' with median")
                else:
                    # Fill text with mode or 'Unknown'
                    mode_val = df_fixed[col].mode()
                    fill_val = mode_val[0] if len(mode_val) > 0 else 'Unknown'
                    df_fixed[col] = df_fixed[col].fillna(fill_val)
                    actions.append(f"✅ Filled {missing_count} missing values in '{col}' with '{fill_val}'")
    
    # 3. Fix data types
    if fix_options.get("fix_types", False):
        for col in df_fixed.columns:
            if df_fixed[col].dtype == 'object':
                try:
                    # Try to convert to numeric
                    df_fixed[col] = pd.to_numeric(df_fixed[col], errors='raise')
                    actions.append(f"✅ Converted '{col}' from text to numeric")
                except:
                    pass
    
    # 4. Standardize text (lowercase, trim)
    if fix_options.get("standardize_text", False):
        text_cols = df_fixed.select_dtypes(include=['object']).columns
        for col in text_cols:
            df_fixed[col] = df_fixed[col].str.strip().str.lower()
            actions.append(f"✅ Standardized text in '{col}' (lowercase, trimmed)")
    
    # 5. Remove outliers (optional - more aggressive)
    if fix_options.get("remove_outliers", False):
        numeric_cols = df_fixed.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            Q1 = df_fixed[col].quantile(0.25)
            Q3 = df_fixed[col].quantile(0.75)
            IQR = Q3 - Q1
            before = len(df_fixed)
            df_fixed = df_fixed[~((df_fixed[col] < Q1 - 1.5 * IQR) | (df_fixed[col] > Q3 + 1.5 * IQR))]
            removed = before - len(df_fixed)
            if removed > 0:
                actions.append(f"✅ Removed {removed} outliers from '{col}'")
    
    if not actions:
        actions.append("ℹ️ No fixes applied - dataset is already clean or no options selected")
    
    return df_fixed, actions


def get_recommended_packages(df: pd.DataFrame) -> List[Dict[str, str]]:
    """
    Recommend useful packages based on dataset characteristics.
    """
    recommendations = []
    
    # Always useful
    recommendations.append({
        "name": "pandas-profiling",
        "install": "pip install pandas-profiling",
        "description": "Generate comprehensive HTML reports of your dataset",
        "use_case": "Automated exploratory data analysis"
    })
    
    # Check if dataset has many columns (good for dimensionality reduction)
    if len(df.columns) > 10:
        recommendations.append({
            "name": "scikit-learn",
            "install": "pip install scikit-learn",
            "description": "Machine learning library with PCA, feature selection",
            "use_case": "Reduce dimensions and build ML models"
        })
    
    # Check if dataset has text columns
    text_cols = df.select_dtypes(include=['object']).columns
    if len(text_cols) > 0:
        recommendations.append({
            "name": "nltk",
            "install": "pip install nltk",
            "description": "Natural Language Processing toolkit",
            "use_case": "Analyze and process text data"
        })
    
    # Check if dataset has datetime potential
    for col in df.columns:
        if 'date' in col.lower() or 'time' in col.lower():
            recommendations.append({
                "name": "prophet",
                "install": "pip install prophet",
                "description": "Time series forecasting by Facebook",
                "use_case": "Predict future trends from time-based data"
            })
            break
    
    # Check if dataset is large (good for optimization)
    if len(df) > 100000:
        recommendations.append({
            "name": "dask",
            "install": "pip install dask",
            "description": "Parallel computing library for large datasets",
            "use_case": "Process large datasets faster"
        })
    
    # Always recommend visualization
    recommendations.append({
        "name": "seaborn",
        "install": "pip install seaborn",
        "description": "Statistical data visualization",
        "use_case": "Create beautiful statistical plots"
    })
    
    return recommendations


def export_cleaned_data(df: pd.DataFrame, format: str = "csv") -> bytes:
    """
    Export cleaned dataset in specified format.
    Returns bytes for download.
    """
    if format == "csv":
        return df.to_csv(index=False).encode('utf-8')
    elif format == "excel":
        import io
        output = io.BytesIO()
        df.to_excel(output, index=False, engine='openpyxl')
        return output.getvalue()
    elif format == "json":
        return df.to_json(orient='records', indent=2).encode('utf-8')
    else:
        return df.to_csv(index=False).encode('utf-8')
