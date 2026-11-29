import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd


def build_terminal_chart(
    df: pd.DataFrame,
    ticker: str,
    currency: str,
    show_sma: bool = True,
    show_bb: bool = False,
    sub_indicator: str = "RSI",
) -> go.Figure:
    """Create a dark-terminal 3-row interactive Plotly financial chart."""
    fig = make_subplots(
        rows=3,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.60, 0.18, 0.22],
    )

    # 1. Main Candlestick Trace
    fig.add_trace(
        go.Candlestick(
            x=df["Timestamp"],
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name=ticker,
            increasing_line_color="#00E676",
            decreasing_line_color="#FF5252",
            increasing_fillcolor="#00E676",
            decreasing_fillcolor="#FF5252",
        ),
        row=1,
        col=1,
    )

    # Optional SMA Overlays
    if show_sma:
        fig.add_trace(
            go.Scatter(
                x=df["Timestamp"],
                y=df["SMA_20"],
                name="SMA 20",
                line=dict(color="#00B0FF", width=1.4),
            ),
            row=1,
            col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=df["Timestamp"],
                y=df["SMA_50"],
                name="SMA 50",
                line=dict(color="#FFAB40", width=1.4),
            ),
            row=1,
            col=1,
        )

    # Optional Bollinger Bands
    if show_bb:
        fig.add_trace(
            go.Scatter(
                x=df["Timestamp"],
                y=df["BB_Upper"],
                name="BB Upper",
                line=dict(color="rgba(179, 136, 255, 0.55)", width=1, dash="dot"),
            ),
            row=1,
            col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=df["Timestamp"],
                y=df["BB_Lower"],
                name="BB Lower",
                line=dict(color="rgba(179, 136, 255, 0.55)", width=1, dash="dot"),
                fill="tonexty",
                fillcolor="rgba(179, 136, 255, 0.06)",
            ),
            row=1,
            col=1,
        )

    # 2. Volume Bar Chart
    vol_colors = [
        "#00E676" if c >= o else "#FF5252"
        for c, o in zip(df["Close"], df["Open"])
    ]
    fig.add_trace(
        go.Bar(
            x=df["Timestamp"],
            y=df["Volume"],
            name="Volume",
            marker_color=vol_colors,
            opacity=0.75,
        ),
        row=2,
        col=1,
    )

    # 3. Momentum Oscillator (RSI or MACD)
    if sub_indicator == "RSI":
        fig.add_trace(
            go.Scatter(
                x=df["Timestamp"],
                y=df["RSI"],
                name="RSI (14)",
                line=dict(color="#B388FF", width=1.6),
            ),
            row=3,
            col=1,
        )
        fig.add_hline(y=70, line_dash="dash", line_color="#FF5252", line_width=1, row=3, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="#00E676", line_width=1, row=3, col=1)
        fig.update_yaxes(range=[0, 100], title_text="RSI", row=3, col=1)
    else:
        hist_colors = ["#00E676" if v >= 0 else "#FF5252" for v in df["MACD_Hist"].fillna(0)]
        fig.add_trace(
            go.Bar(
                x=df["Timestamp"],
                y=df["MACD_Hist"],
                name="MACD Hist",
                marker_color=hist_colors,
            ),
            row=3,
            col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=df["Timestamp"],
                y=df["MACD"],
                name="MACD",
                line=dict(color="#00B0FF", width=1.4),
            ),
            row=3,
            col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=df["Timestamp"],
                y=df["MACD_Signal"],
                name="Signal",
                line=dict(color="#FFAB40", width=1.4),
            ),
            row=3,
            col=1,
        )
        fig.update_yaxes(title_text="MACD", row=3, col=1)

    # Dark Terminal Layout Styling
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0B0E14",
        plot_bgcolor="#131722",
        height=680,
        margin=dict(l=10, r=10, t=20, b=10),
        xaxis_rangeslider_visible=False,
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="left",
            x=0,
            font=dict(size=11),
        ),
        font=dict(family="JetBrains Mono, Consolas, monospace", color="#E0E6ED"),
    )

    fig.update_xaxes(showgrid=True, gridcolor="#1E222D", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#1E222D", zeroline=False)
    fig.update_yaxes(title_text=f"Price ({currency})", row=1, col=1)
    fig.update_yaxes(title_text="Vol", row=2, col=1)

    return fig