    TB Forecast Dashboard
The TB Forecast Dashboard is a Python Shiny web application for visualizing and forecasting global Tuberculosis (TB) trends.  
It integrates correlation analysis, ARIMA forecasting, and interactive geospatial visualizations using Plotly.

2.Features
- **📊 Correlation Metrics:** Interactive heatmap with selectable variables and color scales.  
- **🔮 Forecast (ARIMA):** Predict TB trends by country and case type using time-series models.  
- **🌍 Global Map:** Display top countries by TB cases for any selected year.  
- **📋 Data Preview:** View model performance datasets directly within the dashboard.

3.Requirements 
- pandas
- plotly
- shiny
- shinywidgets
- statsmodels
- numpy

 4.How to run the application
 -clone the repo/unzip the folder 
 -Open the the project file in IDE(VScode ) depedning on where the folder was save on your local machine .ie if you have a zipped folder other than you cloning a repo.
 -create a virtual environment for your program using the command in your IDE Terminal (powershell) : 
 ** python -m venv venv ** followed by this ** venv\Scripts\activate** when you are on windows and  ** source venv/bin/activate on MacOs. 
 -Enter this command in your terminal to install all dependencies - pip install -r requirements.txt.
 -Enter this command in terminal to start the app on your local machine brower : shiny run --reload app.py
 - Then open the local URL shown in your terminal (usually http://127.0.0.1:8000).
 


 

