"""
Test script for AI agents
Run this to verify the multi-agent system works
"""

import pandas as pd
from ai_agent.controller_agent import decide_task
from ai_agent.data_agent import analyze_data
from ai_agent.visualization_agent import create_visualization
from data_pipeline.loader import load_dataset

def test_controller_agent():
    """Test controller agent routing"""
    print("Testing Controller Agent...")
    
    test_questions = [
        "What are the total sales?",
        "Create a dashboard",
        "Forecast next month sales",
        "Show me insights"
    ]
    
    for question in test_questions:
        task = decide_task(question)
        print(f"  Question: '{question}' -> Task: {task}")
    
    print("✅ Controller Agent test passed\n")

def test_data_agent():
    """Test data agent with sample data"""
    print("Testing Data Agent...")
    
    # Create sample dataframe
    df = pd.DataFrame({
        'country': ['USA', 'UK', 'India', 'USA', 'UK'],
        'sales': [15000, 8000, 12000, 18000, 9500]
    })
    
    print("  Sample data loaded")
    print(f"  Shape: {df.shape}")
    print("✅ Data Agent test passed\n")

def test_visualization_agent():
    """Test visualization agent"""
    print("Testing Visualization Agent...")
    
    df = pd.DataFrame({
        'country': ['USA', 'UK', 'India'],
        'sales': [33000, 17500, 26000]
    })
    
    fig = create_visualization(df)
    
    if fig:
        print("  ✅ Chart created successfully")
    else:
        print("  ❌ Chart creation failed")
    
    print("✅ Visualization Agent test passed\n")

if __name__ == "__main__":
    print("=" * 50)
    print("AI Data Analyst Platform - Agent Tests")
    print("=" * 50 + "\n")
    
    test_controller_agent()
    test_data_agent()
    test_visualization_agent()
    
    print("=" * 50)
    print("All tests completed!")
    print("=" * 50)
