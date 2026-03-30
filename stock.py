import dash
from dash import dcc, html, Input, Output, State
import plotly.graph_objects as go
import yfinance as yf
import pandas as pd
import pandas_ta as ta
from datetime import datetime, timedelta

# 1. Initialize the Dash App
app = dash.Dash(__name__, meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}])
app.title = "Financial Analytics Dashboard"

# 2. System Layout (Frontend)
app.layout = html.Div(style={'backgroundColor': '#f4f7f6', 'fontFamily': 'Arial'}, children=[
    # Header
    html.Div([
        html.H1("Stock Market Analysis Dashboard", style={'textAlign': 'center', 'paddingTop': '20px', 'color': '#2c3e50'}),
        html.P("Real-time Technical Analysis & Visualization", style={'textAlign': 'center', 'color': '#7f8c8d'})
    ]),

    # Control Panel
    html.Div([
        html.Div([
            html.Label("Enter Ticker Symbol:"),
            dcc.Input(id='ticker-input', value='AAPL', type='text', style={'width': '100%', 'padding': '10px'}),
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '20px'}),

        html.Div([
            html.Label("Select Time Period:"),
            dcc.Dropdown(
                id='period-dropdown',
                options=[
                    {'label': '1 Month', 'value': '1mo'},
                    {'label': '6 Months', 'value': '6mo'},
                    {'label': '1 Year', 'value': '1y'},
                    {'label': '5 Years', 'value': '5y'}
                ],
                value='1y',
                clearable=False
            ),
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '20px'}),

        html.Button('Update Dashboard', id='submit-button', n_clicks=0, 
                    style={'backgroundColor': '#2980b9', 'color': 'white', 'border': 'none', 'padding': '10px 20px', 'cursor': 'pointer'})
    ], style={'backgroundColor': 'white', 'margin': '20px', 'borderRadius': '10px', 'boxShadow': '0px 0px 10px #ccc'}),

    # Charts Area
    html.Div([
        dcc.Graph(id='main-price-chart'),
        dcc.Graph(id='rsi-chart'),
    ], style={'padding': '20px'})
])

# 3. Backend Logic (Callbacks & Functions)
@app.callback(
    [Output('main-price-chart', 'figure'),
     Output('rsi-chart', 'figure')],
    [Input('submit-button', n_clicks)],
    [State('ticker-input', 'value'),
     State('period-dropdown', 'value')]
)
def update_dashboard(n_clicks, ticker, period):
    # A. Data Acquisition
    stock = yf.Ticker(ticker)
    df = stock.history(period=period)
    
    if df.empty:
        return go.Figure(), go.Figure()

    # B. Feature Engineering (Technical Indicators)
    # Calculate 20-day Simple Moving Average (SMA)
    df['SMA_20'] = ta.sma(df['Close'], length=20)
    # Calculate Relative Strength Index (RSI)
    df['RSI'] = ta.rsi(df['Close'], length=14)

    # C. Main Price Chart (Candlestick + SMA)
    price_fig = go.Figure()
    price_fig.add_trace(go.Candlestick(
        x=df.index, open=df['Open'], high=df['High'],
        low=df['Low'], close=df['Close'], name='Market Price'
    ))
    price_fig.add_trace(go.Scatter(
        x=df.index, y=df['SMA_20'], name='20-Day SMA', 
        line=dict(color='#e67e22', width=1.5)
    ))
    
    price_fig.update_layout(
        title=f"{ticker.upper()} Price Analysis",
        yaxis_title="Price (USD)",
        template="plotly_white",
        xaxis_rangeslider_visible=False,
        height=500
    )

    # D. RSI Momentum Chart
    rsi_fig = go.Figure()
    rsi_fig.add_trace(go.Scatter(
        x=df.index, y=df['RSI'], name='RSI', line=dict(color='#9b59b6')
    ))
    # Add Overbought/Oversold levels
    rsi_fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought")
    rsi_fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold")
    
    rsi_fig.update_layout(
        title="RSI (Momentum Indicator)",
        yaxis_title="Value",
        template="plotly_white",
        height=300,
        yaxis=dict(range=[0, 100])
    )

    return price_fig, rsi_fig

# 4. Run the Server
if __name__ == '__main__':
    app.run_server(debug=True)