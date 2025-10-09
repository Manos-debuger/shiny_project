import pandas as pd
import plotly.express as px
from shiny import App, ui, reactive, render
from shinywidgets import output_widget, render_widget
from statsmodels.tsa.arima.model import ARIMA

# Load Main Data 
df = pd.read_csv(r"C:\Users\LENOVO\final_year_project\data\Combined_data.csv")
df["Year"] = pd.to_numeric(df["Year"], errors="coerce")

# Load ARIMA Model Results 
arima_results = pd.read_csv(r"C:\Users\LENOVO\final_year_project\data\All_Model_Performance.csv")

# Normalize column names for consistency
arima_results.columns = [c.strip().lower().replace(" ", "_") for c in arima_results.columns]

# UI 
app_ui = ui.page_navbar(
    # 🔮 Forecast (ARIMA)
    ui.nav_panel(
        "🔮 Forecast (ARIMA)",
        ui.page_sidebar(
            ui.sidebar(
                ui.input_selectize("country_forecast", "Select Country", sorted(df["Country"].unique())),
                ui.input_selectize("type_forecast", "Select Type", sorted(df["Type"].unique()))
            ),
            ui.card(
                ui.card_header("🔮 ARIMA TB Forecast"),
                output_widget("arima_plot"),
                ui.hr(),
                ui.h5("📊 Model Performance Table"),
                ui.output_data_frame("arima_table"),
                ui.div(
                    ui.output_data_frame("full_arima_csv"),
                    style="max-height:400px; overflow-y:auto; margin-top:10px;"
                )
            )
        )
    ),

    # 🌍 Global Map
    ui.nav_panel(
        "🌍 Global Map",
        ui.page_sidebar(
            ui.sidebar(
                ui.input_slider(
                    "map_year", "Select Year",
                    int(df["Year"].min()), int(df["Year"].max()),
                    value=int(df["Year"].max())
                ),
                ui.input_selectize("map_type", "Select Type", sorted(df["Type"].unique())),
                ui.input_selectize(
                    "map_top_n", "Select Top N Countries",
                    choices=[10, 20, 30], selected=10
                ),
            ),
            ui.card(
                ui.card_header("🌍 Countries with Highest TB Cases"),
                output_widget("geo_plot"),
                ui.card_footer(
                    ui.h5("📋 Top Countries by TB Cases"),
                    ui.output_data_frame("geo_table")
                )
            )
        )
    ),

    title="TB Forecast Dashboard"
)

#  SERVER 
def server(input, output, session):

    # ARIMA Forecast Plot
    @output
    @render_widget
    def arima_plot():
        d = df[(df["Country"] == input.country_forecast()) & (df["Type"] == input.type_forecast())]

        if d.empty:
            return px.scatter(title="No data available for selected filters")

        series = d.set_index("Year")["Value"].sort_index()
        model = ARIMA(series, order=(1, 1, 1))
        model_fit = model.fit()

        forecast = model_fit.forecast(steps=5)
        forecast_years = range(series.index.max() + 1, series.index.max() + 6)

        fig = px.line(title=f"ARIMA Forecast for {input.country_forecast()} ({input.type_forecast()})")
        fig.add_scatter(x=series.index, y=series.values, mode="lines+markers", name="Actual")
        fig.add_scatter(x=list(forecast_years), y=forecast.values, mode="lines+markers", name="Forecast")
        fig.update_layout(legend=dict(orientation="h", y=-0.2))
        return fig

    #  Filtered ARIMA Table 
    @output
    @render.data_frame
    def arima_table():
        d_model = arima_results.copy()
        country_col = next((c for c in d_model.columns if "country" in c), None)
        type_col = next((c for c in d_model.columns if "type" in c), None)

        if country_col and type_col:
            d_model = d_model[
                (d_model[country_col] == input.country_forecast()) &
                (d_model[type_col] == input.type_forecast())
            ]

        if d_model.empty:
            preview = arima_results.head(10)
            preview.insert(0, "Message", "⚠️ No matching performance data found. Showing preview instead.")
            return preview

        key_metrics = [c for c in ["aic", "bic", "rmse", "mae", "mse", "r2", "adj_r2"] if c in d_model.columns]
        cols_to_show = [country_col, type_col] + key_metrics if country_col and type_col else key_metrics
        d_show = d_model[cols_to_show].drop_duplicates().head(15)
        return d_show

    #  Full CSV Table (Unfiltered) 
    @output
    @render.data_frame
    def full_arima_csv():
        # Simply return the entire CSV contents
        return arima_results.head(100)  # show first 100 rows for performance

    # Filtered Data for Geo Plot 
    @reactive.Calc
    def geo_filtered_data():
        d = df[(df["Year"] == input.map_year()) & (df["Type"] == input.map_type())]
        if d.empty:
            return pd.DataFrame(columns=["Country", "Value", "Percent"])

        top_n = int(input.map_top_n())
        d = d.nlargest(top_n, "Value").copy()
        total = d["Value"].sum()
        d["Percent"] = (d["Value"] / total * 100).round(2)
        return d

    #  Geo Plot 
    @output
    @render_widget
    def geo_plot():
        d_top = geo_filtered_data()
        if d_top.empty:
            return px.scatter_geo(title="No data available for selected filters")

        fig = px.choropleth(
            d_top,
            locations="Country",
            locationmode="country names",
            color="Value",
            hover_name="Country",
            hover_data={"Percent": True},
            title=f"Top {input.map_top_n()} Countries with Highest TB Cases ({input.map_year()}, {input.map_type()})",
            color_continuous_scale="Reds"
        )
        fig.update_geos(showframe=False, showcoastlines=True)
        fig.update_layout(margin=dict(l=0, r=0, t=50, b=0))
        return fig

    # Table Under Geo Plot 
    @output
    @render.data_frame
    def geo_table():
        d_top = geo_filtered_data()
        if d_top.empty:
            return pd.DataFrame({"Message": ["No data available for selected filters."]})

        d_top = d_top.copy()
        d_top["Rank"] = range(1, len(d_top) + 1)
        return d_top[["Rank", "Country", "Value", "Percent"]]


#  Run App 
app = App(app_ui, server)
