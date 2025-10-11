import pandas as pd
import plotly.express as px
from shiny import App, ui, reactive, render
from shinywidgets import output_widget, render_widget
from statsmodels.tsa.arima.model import ARIMA

# Load Data
df = pd.read_csv(r"C:\Users\LENOVO\final_year_project\data\Combined_data.csv")
df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
arima_results = pd.read_csv(r"C:\Users\LENOVO\final_year_project\data\All_Model_Performance.csv")
corr_df = pd.read_csv(r"C:\Users\LENOVO\final_year_project\data\correlation_matrix.csv")


# Extra selectable data files to show table for performance of model
data_files = {
    "All three features perfomance": r"C:\Users\LENOVO\final_year_project\data\Three_Feature_Performance_Model.csv",
    "Sputum Performance": r"C:\Users\LENOVO\final_year_project\data\Sputum_Performance_Model.csv",
    "All feature performance": r"C:\Users\LENOVO\final_year_project\data\All_Feature_Performance_Model.csv",
}

# Clean column names
arima_results.columns = [c.strip().lower().replace(" ", "_") for c in arima_results.columns]
corr_df = corr_df.loc[:, ~corr_df.columns.str.contains("^Unnamed")]

# UI

app_ui = ui.page_navbar(

    #  Correlation Metrics Page
    ui.nav_panel(
        "📊 Correlation Metrics",
        ui.page_sidebar(
            ui.sidebar(
                ui.input_checkbox_group(
                    "corr_columns",
                    "Select Variables for Correlation Matrix",
                    choices=list(corr_df.columns),
                    selected=list(corr_df.columns[:5]),
                ),
                ui.input_selectize(
                    "color_scale",
                    "Select Color Scale",
                    ["Viridis", "Cividis", "Plasma", "Inferno", "RdBu", "Picnic"],
                    selected="RdBu",
                ),
                ui.input_select(
                    "data_file",
                    "Select Data File to Display Below Heatmap",
                    choices=list(data_files.keys()),
                    selected="All Feature Performance",
                ),
            ),
            ui.layout_column_wrap(
                ui.card(
                    ui.card_header("📈 Correlation Heatmap"),
                    output_widget("corr_heatmap"),
                ),
                ui.card(
                    ui.card_header("📋 Selected Data File Preview"),
                    ui.output_data_frame("selected_data_table"),
                ),
                width=1,
            ),
        ),
    ),



    # UI Forecast (ARIMA)
    ui.nav_panel(
        "🔮 Forecast (ARIMA)",
        ui.page_sidebar(
            ui.sidebar(
                ui.input_selectize("country_forecast", "Select Country", sorted(df["Country"].unique())),
                ui.input_selectize("type_forecast", "Select Type", sorted(df["Type"].unique())),
            ),
            ui.card(
                ui.card_header("🔮 ARIMA TB Forecast"),
                output_widget("arima_plot"),
            ),
        ),
    ),


    # UI Global Map
    ui.nav_panel(
        "🌍 Global Map",
        ui.page_sidebar(
            ui.sidebar(
                ui.input_slider(
                    "map_year", "Select Year",
                    int(df["Year"].min()), int(df["Year"].max()),
                    value=int(df["Year"].max()),
                ),
                ui.input_selectize("map_type", "Select Type", sorted(df["Type"].unique())),
                ui.input_selectize("map_top_n", "Select Top N Countries", choices=[10, 20, 30], selected=10),
            ),
            ui.card(
                ui.card_header("🌍 Countries with Highest TB Cases"),
                output_widget("geo_plot"),
                ui.card_footer(
                    ui.h5("📋 Top Countries by TB Cases"),
                    ui.output_data_frame("geo_table"),
                ),
            ),
        ),
    ),

    title="TB Forecast Dashboard",
)


# SERVER
def server(input, output, session):


    # Correlation Heatmap (Improved Visibility)
    @output
    @render_widget
    def corr_heatmap():
        df_corr = corr_df.loc[:, ~corr_df.columns.str.contains("^Unnamed")]

        selected_cols = list(input.corr_columns())
        if selected_cols:
            valid_cols = [c for c in selected_cols if c in df_corr.columns]
            subset = df_corr[valid_cols].select_dtypes(include="number") if valid_cols else df_corr.select_dtypes(include="number")
        else:
            subset = df_corr.select_dtypes(include="number")

        if subset.empty:
            return px.imshow([[0]], text_auto=True, title="No numeric data to display")

        corr_matrix = subset.corr().round(2)
        fig_size = max(600, 60 * len(corr_matrix.columns))

        fig = px.imshow(
            corr_matrix,
            color_continuous_scale=input.color_scale(),
            text_auto=True,
            aspect="auto",
            title=f"Correlation Heatmap ({len(corr_matrix.columns)} variables)",
        )

        fig.update_traces(
            textfont=dict(size=14, color="black"),
            selector=dict(type="heatmap")
        )

        fig.update_layout(
            autosize=True,
            width=fig_size,
            height=fig_size,
            title_font=dict(size=22, family="Arial Black"),
            xaxis=dict(showgrid=False, tickfont=dict(size=14)),
            yaxis=dict(showgrid=False, tickfont=dict(size=14)),
            coloraxis_colorbar=dict(
                title=dict(text="Correlation", font=dict(size=14)),
                tickfont=dict(size=12),
                thickness=20,
                len=0.75,
            ),
            margin=dict(l=50, r=50, t=80, b=50),
        )

        return fig


    # Data Table below Heatmap
    @output
    @render.data_frame
    def selected_data_table():
        selected_file = data_files[input.data_file()]
        try:
            data = pd.read_csv(selected_file)
            data = data.loc[:, ~data.columns.str.contains("^Unnamed")]
        except Exception as e:
            return pd.DataFrame({"Error": [str(e)]})

        return data.head(20)  # Display only first 20 rows for readability

    # ARIMA Forecast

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


    # 🌍 Global Map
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
            color_continuous_scale="Reds",
        )
        fig.update_geos(showframe=False, showcoastlines=True)
        fig.update_layout(margin=dict(l=0, r=0, t=50, b=0))
        return fig

    @output
    @render.data_frame
    def geo_table():
        d_top = geo_filtered_data()
        if d_top.empty:
            return pd.DataFrame({"Message": ["No data available for selected filters."]})

        d_top = d_top.copy()
        d_top["Rank"] = range(1, len(d_top) + 1)
        return d_top[["Rank", "Country", "Value", "Percent"]]


# run app
app = App(app_ui, server)
