import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Saúde do Sono e Estilo de Vida",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
:root {
    --bg-main:      #0a0e1a;
    --bg-card:      #111827;
    --bg-sidebar:   #0d1117;
    --blue-primary: #2563eb;
    --blue-light:   #3b82f6;
    --blue-glow:    #60a5fa;
    --text-primary: #f1f5f9;
    --text-muted:   #94a3b8;
    --border:       #1e293b;
}
.stApp { background-color: var(--bg-main); color: var(--text-primary); }
[data-testid="stSidebar"] { background-color: var(--bg-sidebar); border-right: 1px solid var(--border); }
[data-testid="stSidebar"] * { color: var(--text-primary) !important; }
.stButton > button { background-color: var(--blue-primary); color: white; border: none; border-radius: 6px; padding: 0.5rem 1.5rem; font-weight: 600; transition: background 0.2s; }
.stButton > button:hover { background-color: var(--blue-light); color: white; }
[data-testid="stMetric"] { background-color: var(--bg-card); border: 1px solid var(--border); border-radius: 10px; padding: 1rem 1.2rem; }
[data-testid="stMetricValue"] { color: var(--blue-glow) !important; font-size: 2rem !important; font-weight: 700 !important; }
hr { border-color: var(--border); }
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg-main); }
::-webkit-scrollbar-thumb { background: var(--blue-primary); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# PALETA PLOTLY
# ─────────────────────────────────────────────
PLOTLY_THEME = dict(
    paper_bgcolor="#111827",
    plot_bgcolor="#111827",
    font_color="#f1f5f9",
    colorway=["#2563eb", "#3b82f6", "#60a5fa", "#93c5fd", "#1d4ed8"],
)

# ─────────────────────────────────────────────
# CARREGAMENTO DOS DADOS
# ─────────────────────────────────────────────
@st.cache_data
def carregar_dados(arquivo):
    df = pd.read_csv(arquivo)
    df["BMI Category"] = df["BMI Category"].replace("Normal Weight", "Normal")
    return df

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## Sleep Analytics")
    st.markdown("---")

    pagina = st.radio(
        "Navegar",
        ["Home", "Dashboard", "Import"],
        label_visibility="collapsed",
    )

    st.markdown("---")

    arquivo = st.file_uploader(
        "Carregar CSV",
        type=["csv"],
        help="Sleep Health and Lifestyle Dataset",
    )

    st.markdown("---")
    st.markdown(
        "<span style='color:#94a3b8; font-size:0.75rem'>v1.0.0 · Health Analytics</span>",
        unsafe_allow_html=True,
    )

# ─────────────────────────────────────────────
# CARREGA O DF
# ─────────────────────────────────────────────
df = carregar_dados(arquivo) if arquivo else None

# ═══════════════════════════════════════════════
# HOME
# ═══════════════════════════════════════════════
if pagina == "Home":
    st.title("Saúde do Sono e Estilo de Vida")
    st.markdown("<p style='color:#94a3b8'>Análise exploratória sobre qualidade do sono, estresse e hábitos diários.</p>",
                unsafe_allow_html=True)
    st.markdown("---")

    if df is None:
        st.info("Carregue o CSV na barra lateral para ver os dados.")
    else:
        total         = len(df)
        media_sono    = df["Sleep Duration"].mean()
        media_stress  = df["Stress Level"].mean()
        pct_disturbio = (df["Sleep Disorder"] != "None").sum() / total * 100

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Pessoas analisadas",    total)
        col2.metric("Media de sono (h)",     f"{media_sono:.1f}")
        col3.metric("Estresse medio",        f"{media_stress:.1f} / 10")
        col4.metric("Com disturbio de sono", f"{pct_disturbio:.1f}%")

        st.markdown("---")

        st.subheader("Prévia dos dados")
        st.dataframe(df.head(10), use_container_width=True, hide_index=True)

        st.markdown("---")
        st.caption(f"Dataset com **{total} linhas** e **{len(df.columns)} colunas**. "
                   "Acesse o **Dashboard** para os gráficos completos.")

# ═══════════════════════════════════════════════
# DASHBOARD
# ═══════════════════════════════════════════════
elif pagina == "Dashboard":
    st.title("Dashboard")
    st.markdown("<p style='color:#94a3b8'>Visualizações e indicadores principais.</p>",
                unsafe_allow_html=True)
    st.markdown("---")

    if df is None:
        st.warning("Carregue o CSV na barra lateral para ver os gráficos.")
    else:
        # ── Linha 1: Distúrbios + IMC ──────────────
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Distúrbios de Sono")
            contagem = df["Sleep Disorder"].value_counts().reset_index()
            contagem.columns = ["Distúrbio", "Quantidade"]
            fig = px.bar(
                contagem,
                x="Distúrbio",
                y="Quantidade",
                color="Distúrbio",
                color_discrete_map={
                    "None":        "#64748b",
                    "Sleep Apnea": "#60a5fa",
                    "Insomnia":    "#2563eb",
                },
                text="Quantidade",
            )
            fig.update_traces(textposition="outside")
            fig.update_layout(**PLOTLY_THEME, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("IMC por Qualidade do Sono")
            ordem_imc = ["Normal", "Overweight", "Obese"]
            media_imc = (
                df.groupby("BMI Category")["Quality of Sleep"]
                .mean()
                .reindex(ordem_imc)
                .reset_index()
            )
            media_imc.columns = ["IMC", "Qualidade Media"]
            fig = px.bar(
                media_imc,
                x="IMC",
                y="Qualidade Media",
                color="IMC",
                color_discrete_map={
                    "Normal":     "#2563eb",
                    "Overweight": "#60a5fa",
                    "Obese":      "#93c5fd",
                },
                text="Qualidade Media",
            )
            fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
            fig.update_layout(**PLOTLY_THEME, showlegend=False,
                              yaxis=dict(range=[0, 10]))
            st.plotly_chart(fig, use_container_width=True)

        # ── Linha 2: Gênero + Ocupação ─────────────
        col3, col4 = st.columns(2)

        with col3:
            st.subheader("Qualidade do Sono por Genero")
            genero_qualidade = (
                df.groupby(["Quality of Sleep", "Gender"])
                .size()
                .unstack(fill_value=0)
                .reset_index()
            )
            st.bar_chart(
                data=genero_qualidade,
                x="Quality of Sleep",
                y=["Female", "Male"],
                x_label="Qualidade do Sono",
                y_label="Quantidade de Pessoas",
                color=["#60a5fa", "#2563eb"],
                stack=False,
                height=400,
            )

        with col4:
            st.subheader("Media de Sono por Ocupacao")
            media_ocup = (
                df.groupby("Occupation")["Sleep Duration"]
                .mean()
                .sort_values()
                .reset_index()
            )
            fig = px.bar(
                media_ocup,
                x="Sleep Duration",
                y="Occupation",
                orientation="h",
                color="Sleep Duration",
                color_continuous_scale=["#1d4ed8", "#60a5fa"],
            )
            fig.update_layout(**PLOTLY_THEME, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)

        


# ═══════════════════════════════════════════════
# IMPORT
# ═══════════════════════════════════════════════
elif pagina == "Import":
    st.title("Importar Dados")
    st.markdown("<p style='color:#94a3b8'>Use o uploader na barra lateral para carregar seu CSV.</p>",
                unsafe_allow_html=True)
    st.markdown("---")

    if df is None:
        st.info("Faca upload do CSV na barra lateral para comecar.")
    else:
        st.success(f"Dataset carregado — **{len(df)} linhas**, **{len(df.columns)} colunas**.")
        st.markdown("### Colunas disponíveis")
        col_info = pd.DataFrame({
            "Coluna": df.columns,
            "Tipo":   df.dtypes.values,
            "Nulos":  df.isnull().sum().values,
            "Únicos": df.nunique().values,
        })
        st.dataframe(col_info, use_container_width=True, hide_index=True)