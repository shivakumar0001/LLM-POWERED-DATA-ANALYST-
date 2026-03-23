# 🔧 Troubleshooting Guide

## Common Issues and Solutions

---

## 📊 Data Upload Issues

### Issue: "Unsupported file format"
**Solution:**
- Ensure file is CSV, Excel (.xlsx, .xls), or JSON
- Check file extension is correct
- Try re-saving the file in a supported format

### Issue: "Error loading file"
**Solution:**
- Check file is not corrupted
- Ensure file size is under 200MB
- Verify file encoding (UTF-8 recommended)
- Try opening file in Excel/text editor first

---

## 💬 AI Chat Issues

### Issue: "OpenAI API Error"
**Solution:**
1. Check `.env` file exists
2. Verify API key is correct: `OPENAI_API_KEY=sk-your-key`
3. Ensure API key has credits
4. Check internet connection

### Issue: "Code execution failed"
**Solution:**
- Check column names match your data
- Ensure data types are appropriate
- Try simpler questions first
- Review generated code in expander

### Issue: "No result returned"
**Solution:**
- Make sure question is clear and specific
- Check if data has the columns mentioned
- Try rephrasing the question
- Use example questions as templates

---

## 📊 Visualization Issues

### Issue: "Error creating visualization"
**Solution:**
- Ensure X-axis column exists in data
- Verify Y-axis is numeric for most charts
- Check for null values in selected columns
- Try different chart type

### Issue: "Chart looks empty"
**Solution:**
- Check if data has null values
- Verify column selection is correct
- Filter out null values first
- Try with different columns

### Issue: "Too many categories in chart"
**Solution:**
- Limit color categories to 10-15
- Filter data before visualizing
- Use different grouping
- Try aggregating data first

---

## 🔬 Advanced Analytics Issues

### Issue: "No numeric types to aggregate"
**Solution:**
- Ensure selected column is numeric
- Check data types in Column Analysis
- Convert text numbers to numeric first
- Select different column

### Issue: "Need at least 2 numeric columns"
**Solution:**
- Upload dataset with numeric data
- Check if columns are recognized as numeric
- Convert string numbers to numeric
- Use different analysis type

### Issue: "Trendline not available"
**Solution:**
- Install statsmodels: `pip install statsmodels`
- Or use scatter plot without trendline
- Chart will work without trendline

### Issue: "Moving average calculation failed"
**Solution:**
- Ensure enough data points (> window size)
- Check metric column is numeric
- Remove null values first
- Try smaller window size

---

## 🔮 AutoML Issues

### Issue: "Anomaly detection failed"
**Solution:**
- Ensure dataset has numeric columns
- Check for sufficient data (>10 rows)
- Remove columns with all null values
- Try with cleaned data

### Issue: "No anomalies found"
**Solution:**
- This is normal if data is uniform
- Try adjusting contamination parameter
- Check if data has outliers visually
- Use different dataset

---

## 🔍 Data Filtering Issues

### Issue: "Filter not working"
**Solution:**
- Check column name is correct
- Verify filter value matches data type
- Try different filter type
- Reset filters and try again

### Issue: "No rows after filtering"
**Solution:**
- Filter criteria too strict
- Check filter value is in data range
- Reset filters
- Try less restrictive filter

---

## 🎨 UI/Display Issues

### Issue: "Page not loading"
**Solution:**
- Refresh browser (Ctrl+R or Cmd+R)
- Clear browser cache
- Check if app is running
- Restart Streamlit app

### Issue: "Charts not displaying"
**Solution:**
- Check browser console for errors
- Ensure Plotly is installed
- Try different browser
- Refresh the page

### Issue: "Buttons not working"
**Solution:**
- Wait for page to fully load
- Check browser console
- Try clicking again
- Refresh the page

---

## ⚙️ Installation Issues

### Issue: "Module not found"
**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: "Streamlit not found"
**Solution:**
```bash
pip install streamlit
```

### Issue: "Import errors"
**Solution:**
1. Activate virtual environment
2. Reinstall requirements
3. Check Python version (3.8+)

---

## 🚀 Performance Issues

### Issue: "App is slow"
**Solution:**
- Reduce dataset size
- Filter data before analysis
- Close other applications
- Use smaller chart heights
- Limit number of visualizations

### Issue: "Memory error"
**Solution:**
- Use smaller dataset
- Remove unnecessary columns
- Filter data first
- Increase system RAM
- Use data sampling

---

## 🔐 Security Issues

### Issue: "Code execution blocked"
**Solution:**
- This is a security feature
- Dangerous keywords are blocked
- Use safe Pandas operations
- Check generated code

### Issue: "Import not allowed"
**Solution:**
- Only pandas and numpy allowed
- This is for security
- Use built-in functions
- Request feature if needed

---

## 📱 Browser Issues

### Issue: "Layout broken"
**Solution:**
- Use Chrome, Firefox, or Edge
- Update browser to latest version
- Clear cache and cookies
- Try incognito mode

### Issue: "Buttons overlapping"
**Solution:**
- Zoom out (Ctrl+- or Cmd+-)
- Use wider screen
- Try different browser
- Refresh page

---

## 🔄 Session Issues

### Issue: "Data disappeared"
**Solution:**
- Re-upload dataset
- Don't refresh during processing
- Check session state
- Restart app if needed

### Issue: "Filters reset"
**Solution:**
- This happens on page refresh
- Re-apply filters
- Use "Apply Filter" button
- Don't refresh during filtering

---

## 📊 Data Type Issues

### Issue: "Column not recognized as numeric"
**Solution:**
- Check for text in numeric columns
- Remove currency symbols ($, €)
- Remove commas from numbers
- Convert in Excel before upload

### Issue: "Date not recognized"
**Solution:**
- Use standard date format (YYYY-MM-DD)
- Check date column format
- Convert to datetime in Excel
- Use ISO 8601 format

---

## 🐛 Error Messages

### "KeyError: column not found"
**Solution:**
- Check column name spelling
- Verify column exists in data
- Check for extra spaces
- Use exact column name

### "ValueError: invalid literal"
**Solution:**
- Check data types
- Remove non-numeric characters
- Clean data before upload
- Use data cleaning feature

### "IndexError: list index out of range"
**Solution:**
- Check if data is empty
- Verify filter didn't remove all rows
- Reset filters
- Re-upload data

---

## 💡 Best Practices

### To Avoid Issues:

1. **Data Quality**
   - Clean data before upload
   - Remove special characters
   - Use standard formats
   - Check for nulls

2. **File Format**
   - Use CSV for best compatibility
   - Ensure UTF-8 encoding
   - Keep file size reasonable
   - Test with small sample first

3. **Questions**
   - Be specific and clear
   - Use column names exactly
   - Start with simple queries
   - Build complexity gradually

4. **Visualizations**
   - Select appropriate chart types
   - Check data types match
   - Limit categories
   - Filter large datasets

5. **Performance**
   - Use data filtering
   - Limit visualizations
   - Close unused tabs
   - Restart app periodically

---

## 🆘 Getting Help

### If issue persists:

1. **Check Documentation**
   - README.md
   - QUICK_REFERENCE.md
   - VISUALIZATION_FEATURES.md

2. **Review Examples**
   - Use sample_data/sales_data.csv
   - Try example questions
   - Follow tutorials

3. **Check Logs**
   - Look at terminal output
   - Check browser console
   - Note error messages

4. **Restart**
   - Refresh browser
   - Restart Streamlit app
   - Restart computer if needed

---

## 🔧 Quick Fixes

### Most Common Solutions:

```bash
# Reinstall dependencies
pip install -r requirements.txt

# Restart app
# Press Ctrl+C in terminal
streamlit run app.py

# Clear cache
# In browser: Ctrl+Shift+Delete

# Reset filters
# Click "Reset Filters" button in Dashboard
```

---

## 📞 Support Resources

- **Documentation**: Check all .md files
- **Examples**: Use sample data
- **Code**: Review generated code
- **Logs**: Check terminal output

---

## ✅ Checklist

Before reporting an issue:
- [ ] Checked this troubleshooting guide
- [ ] Tried restarting the app
- [ ] Verified data format
- [ ] Tested with sample data
- [ ] Checked error message
- [ ] Reviewed documentation

---

**Most issues can be resolved by:**
1. Refreshing the browser
2. Restarting the app
3. Checking data format
4. Using sample data first

**Version:** 1.0.0
**Last Updated:** 2024
