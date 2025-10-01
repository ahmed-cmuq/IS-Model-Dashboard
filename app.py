import numpy as np
import plotly.graph_objects as go
import streamlit as st
from models import KCParams, kc_equilibrium

st.set_page_config(page_title="Goods Market Equilibrium", layout="wide")

st.title("Goods Market Equilibrium")
st.markdown("This dashboard explores the **Keynesian Cross**, which shows how equilibrium is determined in the goods market. Adjust the parameters on the left to see how they affect aggregate demand and the equilibrium level of income (Y) on the right.")

# --- Layout Definition ---
left_col, right_col = st.columns([1, 2]) # 1 part for controls, 2 for the chart

# --- Default Parameters ---
DEFAULTS = dict(
    c0=20.0,     # Autonomous consumption
    c1=0.6,      # Marginal propensity to consume
    T=10.0,      # Taxes
    G=50.0,      # Government spending
    I=50.0,      # Exogenous investment
    Xmax=600.0   # Maximum value for the x-axis (Income Y)
)

# Initialize session state
if "inputs" not in st.session_state:
    st.session_state.inputs = DEFAULTS.copy()
if "baseline" not in st.session_state:
    st.session_state.baseline = None


# --- Left Column: Controls ---
with left_col:
    st.header("Model Parameters")

    c0 = st.number_input("c₀ (autonomous consumption)", value=float(st.session_state.inputs["c0"]), min_value=0.0, step=1.0, format="%.2f", key="c0")
    c1 = st.slider("c₁ (MPC)", 0.01, 0.99, float(st.session_state.inputs["c1"]), 0.01, key="c1")
    T = st.number_input("T (taxes)", value=float(st.session_state.inputs["T"]), min_value=0.0, step=1.0, format="%.2f", key="T")
    I = st.number_input("I (investment)", value=float(st.session_state.inputs["I"]), min_value=0.0, step=1.0, format="%.2f", key="I")
    G = st.number_input("G (gov spending)", value=float(st.session_state.inputs["G"]), min_value=0.0, step=1.0, format="%.2f", key="G")
    
    st.header("Chart Settings")
    Xmax = st.slider("X-axis max (Y)", min_value=100.0, max_value=2000.0, value=float(st.session_state.inputs["Xmax"]), step=50.0, key="Xmax")

    # Update session state with current inputs from widgets
    st.session_state.inputs.update(dict(c0=c0, c1=c1, T=T, I=I, G=G, Xmax=Xmax))

    # Baseline buttons
    if st.button("Capture Baseline", use_container_width=True):
        st.session_state.baseline = st.session_state.inputs.copy()
        st.toast("Baseline captured!")

    if st.session_state.baseline:
        if st.button("Clear Baseline", use_container_width=True):
            st.session_state.baseline = None
            st.toast("Baseline cleared!")


# --- MODEL CALCULATIONS ---
# Current parameters
params_current = KCParams(c0=c0, c1=c1, T=T, G=G, I=I)
kc_current = kc_equilibrium(params_current)
Ygrid = np.linspace(0, Xmax, int(Xmax) + 1)

# Baseline parameters (if they exist)
kc_baseline = None
if st.session_state.baseline:
    baseline_inputs = st.session_state.baseline
    params_baseline = KCParams(
        c0=baseline_inputs["c0"], c1=baseline_inputs["c1"], T=baseline_inputs["T"],
        I=baseline_inputs["I"], G=baseline_inputs["G"]
    )
    kc_baseline = kc_equilibrium(params_baseline)


# --- Right Column: Chart ---
with right_col:
    st.header("Keynesian Cross Diagram")
    fig_kc = go.Figure()

    # Plot baseline if it exists
    if kc_baseline:
        AD_baseline = kc_baseline["AD_intercept"] + kc_baseline["AD_slope"] * Ygrid
        fig_kc.add_trace(go.Scatter(
            x=Ygrid, y=AD_baseline, mode="lines", name="Baseline Demand (Z₀)",
            line=dict(width=2, dash='dot', color='rgba(0,100,80,0.5)')
        ))
        fig_kc.add_trace(go.Scatter(
            x=[kc_baseline["Y_star"]], y=[kc_baseline["Y_star"]], mode="markers+text",
            text=[" Y*₀"], textposition="bottom left", name="Baseline Equilibrium",
            marker=dict(size=10, color="rgba(255,0,0,0.5)", symbol='x')
        ))
        
    # Plot current Aggregate Demand
    AD_current = kc_current["AD_intercept"] + kc_current["AD_slope"] * Ygrid
    fig_kc.add_trace(go.Scatter(x=Ygrid, y=AD_current, mode="lines", name="Current Demand (Z₁)", line=dict(width=3, color='teal')))
    
    # Plot 45-degree line
    fig_kc.add_trace(go.Scatter(x=Ygrid, y=Ygrid, mode="lines", name="45° line (Y=Z)", line=dict(color='grey', dash='dash')))

    # Plot current equilibrium point
    fig_kc.add_trace(go.Scatter(
        x=[kc_current["Y_star"]], y=[kc_current["Y_star"]], mode="markers+text",
        text=[" Y*₁"], textposition="top right", name="Current Equilibrium",
        marker=dict(size=10, color="red")
    ))

    # Style the chart
    ytick = max(50, round(Xmax / 8 / 50) * 50)
    fig_kc.update_xaxes(range=[0, Xmax], tick0=0, dtick=ytick)
    fig_kc.update_yaxes(range=[0, Xmax], tick0=0, dtick=ytick)
    fig_kc.update_layout(
        height=600,
        xaxis_title="Income, Output (Y)",
        yaxis_title="Aggregate Demand (Z)",
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
        margin=dict(l=40, r=40, b=40, t=40)
    )
    st.plotly_chart(fig_kc, use_container_width=True)


# --- Full Width Section: Explanations ---
st.markdown("---")
concepts_md = r"""
### The Goods Market and Aggregate Demand (Z)
The model is built on the core relationship that in equilibrium, the total income/production **(Y)** must equal the total demand for goods **(Z)**.

Aggregate demand is the sum of consumption, investment, and government spending:
$$Z(Y) = C(Y_d) + I + G$$

- **Consumption (C):** Depends on disposable income ($Y_d$), which is income after taxes ($Y_d = Y - T$). The relationship is linear:
  $$ C(Y_d) = c_0 + c_1 \cdot Y_d $$
  - *$c_0$*: **Autonomous consumption**. This is what people spend regardless of their income.
  - *$c_1$*: **Marginal Propensity to Consume (MPC)**. This is the fraction of each extra dollar of income that is spent.

- **Investment (I), Government Spending (G) & Taxes (T):** All are assumed to be fixed, exogenous values in this simple model.

### Finding the Equilibrium
Equilibrium occurs where the aggregate demand line intersects the 45° line (where **Y = Z**). We can solve for this level of income ($Y^*$):
$$Y^* = \frac{c_0 - c_1 T + I + G}{1 - c_1}$$
The term $\frac{1}{1 - c_1}$ is the **Keynesian multiplier**. It shows how much equilibrium income changes for a one-dollar change in autonomous spending (like G, I, or c₀). For a stable equilibrium, we require the condition **$c_1 < 1$**.
"""
with st.expander("Key Concepts & Formulas", expanded=True):
    st.markdown(concepts_md)

