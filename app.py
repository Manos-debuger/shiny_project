import pandas as pd
import plotly.express as px
from shiny import App, ui, reactive
from shinywidgets import output_widget, render_widget
from statsmodels.tsa.arima.model import ARIMA

df = pd.read_csv(r"C:\Users\LENOVO\final_year_project\data\Combined_data.csv")

df["Year"] = pd.to_numeric(df["Year"], errors="coerce")

# This is for the user interface 
app_ui = ui.page_navbar(
    ui.nav_panel(
        "📊 Overview",
        ui.page_sidebar(
            ui.sidebar(
                ui.input_selectize("country", "Select Country", sorted(df["Country"].unique())),
                ui.input_selectize("type", "Select Type", sorted(df["Type"].unique()), multiple=True),
                ui.input_slider("year_range", "Select Year Range",
                                int(df["Year"].min()), int(df["Year"].max()),
                                value=(int(df["Year"].min()), int(df["Year"].max())))
            ),
            ui.card(
                ui.card_header("📈 Forecast vs Actual"),
                output_widget("forecast_plot")  
            )
        )
    ),
    ui.nav_panel(
        "🔮 Forecast (ARIMA)",
        ui.page_sidebar(
            ui.sidebar(
                ui.input_selectize("country_forecast", "Select Country", sorted(df["Country"].unique())),
                ui.input_selectize("type_forecast", "Select Type", sorted(df["Type"].unique()))
            ),
            ui.card(
                ui.card_header("🔮 ARIMA TB Forecast"),
                output_widget("arima_plot")  # ✅ use output_widget
            )
        )
    ),
    title="TB Forecast Dashboard"
)

# code for the server side of the TB app
def server(input, output, session):

    @reactive.Calc
    def filtered_data():
        d = df.copy()
        if input.country():
            d = d[d["Country"] == input.country()]
        if input.type():
            d = d[d["Type"].isin(input.type())]
        d = d[(d["Year"] >= input.year_range()[0]) & (d["Year"] <= input.year_range()[1])]
        return d

    @output
    @render_widget 
    def forecast_plot():
        d = filtered_data()
        fig = px.line(
            d, x="Year", y="Value", color="Type",
            markers=True, title="Forecast vs Actual TB Cases"
        )
        fig.update_layout(legend=dict(orientation="h", y=-0.2))
        return fig

    @output
    @render_widget  
    def arima_plot():
        d = df[(df["Country"] == input.country_forecast()) & (df["Type"] == input.type_forecast())]

        if d.empty:
            return px.scatter(title="No data available")

        series = d.set_index("Year")["Value"].sort_index()

        model = ARIMA(series, order=(1, 1, 1))
        model_fit = model.fit()

        forecast = model_fit.forecast(steps=5)
        forecast_years = range(series.index.max() + 1, series.index.max() + 6)

        fig = px.line(title=f"ARIMA Forecast for {input.country_forecast()} ({input.type_forecast()})")
        fig.add_scatter(x=series.index, y=series.values, mode="lines+markers", name="Actual")
        fig.add_scatter(x=list(forecast_years), y=forecast.values, mode="lines+markers", name="Forecast")

        return fig


app = App(app_ui, server)


# in the terminal in vs code you use : shiny run --reload app.py  to  run the app 
