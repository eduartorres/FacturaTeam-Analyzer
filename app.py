import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Configuración de la página
st.set_page_config(
    page_title="FacturaTeam Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Estilos CSS personalizados para un diseño sobrio y moderno
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2c3e50;
    }
    h1 {
        color: #2c3e50;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    h2, h3 {
        color: #34495e;
        font-weight: 500;
    }
    .subtitle {
        color: #7f8c8d;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Título y descripción
st.title("FacturaTeam Analyzer")
st.markdown('<p class="subtitle">Análisis de consumo y distribución equitativa de pagos</p>', 
            unsafe_allow_html=True)

# Cargar el archivo
uploaded_file = st.file_uploader(
    "Cargar archivo de factura",
    type=["xlsx", "xls"],
    help="Sube el archivo Excel con las columnas: Persona, Item, Categoria, Valor, Es_Cumpleañera"
)

if uploaded_file:
    # Leer datos
    df = pd.read_excel(uploaded_file)
    
    # Validación de columnas requeridas
    required_columns = ["Persona", "Item", "Categoria", "Valor", "Es_Cumpleañera"]
    if not all(col in df.columns for col in required_columns):
        st.error("El archivo debe contener las columnas: Persona, Item, Categoria, Valor, Es_Cumpleañera")
        st.stop()
    
    # Separar datos: consumos individuales vs valores globales
    df_consumos = df[df['Persona'] != 'VALORES_GLOBAL'].copy()
    df_globales = df[df['Persona'] == 'VALORES_GLOBAL'].copy()
    
    # Identificar cumpleañera
    cumpleanera = df_consumos[df_consumos['Es_Cumpleañera'] == 'Sí']['Persona'].unique()
    
    if len(cumpleanera) == 0:
        st.warning("No se identificó ninguna persona como cumpleañera en los datos.")
        cumpleanera_nombre = None
    else:
        cumpleanera_nombre = cumpleanera[0]
    
    # Calcular totales
    total_general = df_consumos['Valor'].sum()
    
    # Obtener propina total
    propina_total = df_globales[df_globales['Categoria'] == 'Propina']['Valor'].sum()
    
    # Calcular consumo individual por persona
    consumo_por_persona = df_consumos.groupby('Persona')['Valor'].sum().reset_index()
    consumo_por_persona.columns = ['Persona', 'Consumo_Individual']
    
    # Identificar quién es cumpleañera en el dataframe
    consumo_por_persona['Es_Cumpleañera'] = consumo_por_persona['Persona'].apply(
        lambda x: 'Sí' if x == cumpleanera_nombre else 'No'
    )
    
    # Calcular consumo de la cumpleañera
    if cumpleanera_nombre:
        consumo_cumpleanera = consumo_por_persona[
            consumo_por_persona['Persona'] == cumpleanera_nombre
        ]['Consumo_Individual'].sum()
    else:
        consumo_cumpleanera = 0
    
    # Número de personas que pagan (excluye cumpleañera)
    personas_que_pagan = len(consumo_por_persona[consumo_por_persona['Es_Cumpleañera'] == 'No'])
    
    if personas_que_pagan == 0:
        st.error("No hay personas que paguen. Verifica los datos.")
        st.stop()
    
    # Calcular monto a redistribuir por persona
    redistribucion_cumpleanera = consumo_cumpleanera / personas_que_pagan
    redistribucion_propina = propina_total / personas_que_pagan
    
    # Calcular pago final por persona
    consumo_por_persona['Redistribucion_Cumpleanera'] = consumo_por_persona['Es_Cumpleañera'].apply(
        lambda x: 0 if x == 'Sí' else redistribucion_cumpleanera
    )
    consumo_por_persona['Redistribucion_Propina'] = consumo_por_persona['Es_Cumpleañera'].apply(
        lambda x: 0 if x == 'Sí' else redistribucion_propina
    )
    consumo_por_persona['Total_a_Pagar'] = (
        consumo_por_persona['Consumo_Individual'] +
        consumo_por_persona['Redistribucion_Cumpleanera'] +
        consumo_por_persona['Redistribucion_Propina']
    )
    
    # Ordenar por total a pagar
    consumo_por_persona = consumo_por_persona.sort_values('Total_a_Pagar', ascending=False)
    
    # Métricas principales
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Consumo", f"${total_general:,.0f}")
    
    with col2:
        st.metric("Propina", f"${propina_total:,.0f}")
    
    with col3:
        st.metric("Gran Total", f"${total_general + propina_total:,.0f}")
    
    with col4:
        st.metric("Personas", f"{len(consumo_por_persona)}")
    
    st.markdown("---")
    
    # Información sobre la cumpleañera
    if cumpleanera_nombre:
        st.info(f"**{cumpleanera_nombre}** es la cumpleañera y no paga. Su consumo de **${consumo_cumpleanera:,.0f}** se distribuye equitativamente entre los demás.")
    
    st.markdown("---")
    
    # Visualizaciones
    st.subheader("Distribución de pagos")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Gráfico de barras: Total a pagar por persona
        fig_total = px.bar(
            consumo_por_persona,
            x='Persona',
            y='Total_a_Pagar',
            color='Es_Cumpleañera',
            color_discrete_map={'Sí': '#e74c3c', 'No': '#2c3e50'},
            title="Total a pagar por persona",
            labels={'Total_a_Pagar': 'Total a Pagar (COP)', 'Persona': ''},
            text='Total_a_Pagar'
        )
        fig_total.update_traces(
            texttemplate='$%{text:,.0f}',
            textposition='outside'
        )
        fig_total.update_layout(
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12),
            title_font=dict(size=16, color='#2c3e50'),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='#ecf0f1')
        )
        st.plotly_chart(fig_total, use_container_width=True)
    
    with col2:
        # Gráfico de consumo individual vs redistribuciones
        fig_stack = go.Figure()
        
        personas_sin_cumpleanera = consumo_por_persona[consumo_por_persona['Es_Cumpleañera'] == 'No']
        
        fig_stack.add_trace(go.Bar(
            name='Consumo propio',
            x=personas_sin_cumpleanera['Persona'],
            y=personas_sin_cumpleanera['Consumo_Individual'],
            marker_color='#3498db'
        ))
        fig_stack.add_trace(go.Bar(
            name='Consumo cumpleañera',
            x=personas_sin_cumpleanera['Persona'],
            y=personas_sin_cumpleanera['Redistribucion_Cumpleanera'],
            marker_color='#95a5a6'
        ))
        fig_stack.add_trace(go.Bar(
            name='Propina',
            x=personas_sin_cumpleanera['Persona'],
            y=personas_sin_cumpleanera['Redistribucion_Propina'],
            marker_color='#27ae60'
        ))
        
        fig_stack.update_layout(
            barmode='stack',
            title='Composición del pago',
            xaxis_title='',
            yaxis_title='Monto (COP)',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12),
            title_font=dict(size=16, color='#2c3e50'),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='#ecf0f1'),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        st.plotly_chart(fig_stack, use_container_width=True)
    
    st.markdown("---")
    
    # Distribución por categoría
    st.subheader("Análisis por categoría")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Consumo por categoría
        por_categoria = df_consumos.groupby('Categoria')['Valor'].sum().reset_index()
        
        fig_cat = px.pie(
            por_categoria,
            values='Valor',
            names='Categoria',
            title='Distribución por categoría',
            color_discrete_sequence=['#2c3e50', '#3498db', '#95a5a6']
        )
        fig_cat.update_traces(
            textposition='inside',
            textinfo='percent+label',
            hovertemplate='<b>%{label}</b><br>$%{value:,.0f}<br>%{percent}'
        )
        fig_cat.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12),
            title_font=dict(size=16, color='#2c3e50')
        )
        st.plotly_chart(fig_cat, use_container_width=True)
    
    with col2:
        # Tabla resumen por categoría
        st.markdown("#### Resumen por categoría")
        por_categoria['Porcentaje'] = (por_categoria['Valor'] / por_categoria['Valor'].sum() * 100).round(1)
        por_categoria_display = por_categoria.copy()
        por_categoria_display['Valor'] = por_categoria_display['Valor'].apply(lambda x: f"${x:,.0f}")
        por_categoria_display['Porcentaje'] = por_categoria_display['Porcentaje'].apply(lambda x: f"{x}%")
        st.dataframe(
            por_categoria_display,
            hide_index=True,
            use_container_width=True
        )
    
    st.markdown("---")
    
    # Tabla detallada de pagos
    st.subheader("Detalle de pagos por persona")
    
    tabla_pagos = consumo_por_persona[['Persona', 'Consumo_Individual', 
                                        'Redistribucion_Cumpleanera', 
                                        'Redistribucion_Propina', 
                                        'Total_a_Pagar']].copy()
    
    tabla_pagos.columns = ['Persona', 'Consumo Propio', 'Consumo Cumpleañera', 
                           'Propina', 'Total a Pagar']
    
    # Formatear valores
    for col in tabla_pagos.columns[1:]:
        tabla_pagos[col] = tabla_pagos[col].apply(lambda x: f"${x:,.0f}")
    
    st.dataframe(
        tabla_pagos,
        hide_index=True,
        use_container_width=True
    )
    
    st.markdown("---")
    
    # Tabla de consumo detallado
    with st.expander("Ver consumo detallado por item"):
        df_display = df_consumos[['Persona', 'Item', 'Categoria', 'Valor']].copy()
        df_display['Valor'] = df_display['Valor'].apply(lambda x: f"${x:,.0f}")
        st.dataframe(
            df_display,
            hide_index=True,
            use_container_width=True
        )

else:
    st.info("Por favor, carga el archivo Excel para comenzar el análisis.")
    
    # Mostrar ejemplo de estructura esperada
    with st.expander("Ver estructura esperada del archivo"):
        st.markdown("""
        El archivo Excel debe contener las siguientes columnas:
        
        | Persona | Item | Categoria | Valor | Es_Cumpleañera |
        |---------|------|-----------|-------|----------------|
        | Juan | Pizza | Comida | 30000 | No |
        | María | Ensalada | Comida | 20000 | No |
        | Ana | Hamburguesa | Comida | 25000 | Sí |
        | ... | ... | ... | ... | ... |
        | VALORES_GLOBAL | Propina | Propina | 18000 | - |
        
        **Notas:**
        - La columna `Es_Cumpleañera` debe tener "Sí" para la persona cumpleañera y "No" para el resto
        - Los valores globales (propina, impuestos) deben tener "VALORES_GLOBAL" en la columna Persona
        - La categoría "Propina" identifica los valores que se distribuyen equitativamente
        """)
