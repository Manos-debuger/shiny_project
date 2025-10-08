
import pandas as pd
import plotly.express as px
from shiny import App, ui, reactive
from shinywidgets import output_widget, render_widget
from statsmodels.tsa.arima.model import ARIMA

# Load your data
df = pd.read_csv(r"C:\Users\LENOVO\final_year_project\data\Combined_data.csv")
df["Year"] = pd.to_numeric(df["Year"], errors="coerce")

# ---- User Interface ----
app_ui = ui.page_navbar(
    ui.nav_panel(
        "📊 Overview",
        ui.page_sidebar(
            ui.sidebar(
                ui.input_selectize("country", "Select Country", sorted(df["Country"].unique())),
                ui.input_selectize("type", "Select Type", sorted(df["Type"].unique()), multiple=True),
                ui.input_slider(
                    "year_range", "Select Year Range",
                    int(df["Year"].min()), int(df["Year"].max()),
                    value=(int(df["Year"].min()), int(df["Year"].max()))
                )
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
                output_widget("arima_plot")
            )
        )
    ),

    # 🌍 NEW: Global Map Panel
    ui.nav_panel(
        "🌍 Global Map",
        ui.page_sidebar(
            ui.sidebar(
                ui.input_slider(
                    "map_year", "Select Year",
                    int(df["Year"].min()), int(df["Year"].max()),
                    value=int(df["Year"].max())
                ),
                ui.input_selectize("map_type", "Select Type", sorted(df["Type"].unique()))
            ),
            ui.card(
                ui.card_header("🌍 Top 10 Countries with Highest TB Cases"),
                output_widget("geo_plot")
            )
        )
    ),

    title="TB Forecast Dashboard"
)

# ---- Server Logic ----
def server(input, output, session):

    # Filtered data for Overview tab
    @reactive.Calc
    def filtered_data():
        d = df.copy()
        if input.country():
            d = d[d["Country"] == input.country()]
        if input.type():
            d = d[d["Type"].isin(input.type())]
        d = d[(d["Year"] >= input.year_range()[0]) & (d["Year"] <= input.year_range()[1])]
        return d

    # Forecast vs Actual Plot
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

    # ARIMA Forecast Plot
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

    # 🌍 Geo Plot for Top 10 Countries
    @output
    @render_widget
    def geo_plot():
        d = df[(df["Year"] == input.map_year()) & (df["Type"] == input.map_type())]

        if d.empty:
            return px.scatter_geo(title="No data available for selected year/type")

        # Get top 10 countries by TB cases
        top10 = d.nlargest(10, "Value")

        fig = px.choropleth(
            top10,
            locations="Country",
            locationmode="country names",
            color="Value",
            hover_name="Country",
            title=f"Top 10 Countries with Highest TB Cases ({input.map_year()}, {input.map_type()})",
            color_continuous_scale="Reds"
        )
        fig.update_geos(showframe=False, showcoastlines=True)
        fig.update_layout(margin=dict(l=0, r=0, t=50, b=0))
        return fig


# ---- Run App ----
app = App(app_ui, server)



























