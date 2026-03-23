def decide_task(question):
    """Controller agent decides which specialized agent to use"""
    question_lower = question.lower()
    
    # ML/Prediction tasks
    if any(word in question_lower for word in ['forecast', 'predict', 'future', 'trend', 'model']):
        return "ml"
    
    # Visualization tasks
    if any(word in question_lower for word in ['dashboard', 'chart', 'plot', 'visualize', 'graph']):
        return "visualization"
    
    # Insight generation tasks
    if any(word in question_lower for word in ['insight', 'summary', 'explain', 'why', 'trend']):
        return "insight"
    
    # Anomaly detection
    if any(word in question_lower for word in ['anomaly', 'outlier', 'unusual', 'abnormal']):
        return "anomaly"
    
    # Default to data analysis
    return "data"

def route_request(question, df):
    """Route request to appropriate agent"""
    task_type = decide_task(question)
    
    return {
        "task_type": task_type,
        "question": question,
        "dataframe": df
    }
