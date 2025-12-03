import numpy as np
import streamlit as st
import pandas as pd


def Montecarlo_Satelite(N, n_paneles=5, lower=1000, upper=5000, criterio_sorteo=2):
    """
    Parametros:
    - N: número total de simulaciones
    - n_paneles: número de paneles solares
    - lower: límite inferior de vida útil
    - upper: límite superior de vida útil
    - criterio_sorteo: posición del panel a fallar (desde el final)
    """
    
    # Método 1: MONTECARLO CRUDO
    U = np.random.uniform(0, 1, (N, n_paneles))
    Variables = lower + (upper - lower) * U
    
    VA_ordenada = np.sort(Variables, axis=1)
    falla_crudo = VA_ordenada[:, -criterio_sorteo]
    
    # Método 2: Reducción de Varianza (Variables Antitéticas)
    N_half = int(N / 2)
    U_base = np.random.uniform(0, 1, (N_half, n_paneles))
    
    # Creamos el "espejo" (1 - U). Si U es alto, el espejo es bajo.
    U_mirror = 1 - U_base 
    
    U_total = np.concatenate((U_base, U_mirror))
    
    Variables_anti = lower + (upper - lower) * U_total
    
    VA_ordenada_anti = np.sort(Variables_anti, axis=1)
    falla_anti = VA_ordenada_anti[:, -criterio_sorteo]
    
    return {
        "Media_Crudo": np.mean(falla_crudo),
        "Desv_Std_Crudo": np.std(falla_crudo),
        "Media_Antitetica": np.mean(falla_anti),
        "Desv_Std_Antitetica": np.std(falla_anti),
        "falla_crudo": falla_crudo,
        "falla_anti": falla_anti,
        "Variables": Variables
    }
# INTERFAZ
st.set_page_config(page_title="Monte Carlo - Satelite", layout="wide")
st.title("Simulacion Monte Carlo - Analisis de Satelite")

# Barra lateral para parámetros
st.sidebar.header("Parametros de Entrada")

# Inputs
N = st.sidebar.number_input("Variables Aleatorias Independientes (N):", min_value=100, value=10000, step=100)
n_paneles = st.sidebar.number_input("Numero de Paneles Solares:", min_value=1, value=5, step=1)
criterio_sorteo = st.sidebar.number_input("Criterio de Sorteo (posicion desde el final):", min_value=1, value=2, step=1)

if criterio_sorteo > n_paneles:
    st.sidebar.error("El criterio de sorteo no puede ser mayor que el numero de paneles")
    st.stop()

lower = st.sidebar.number_input("Limite Inferior de Vida Util:", min_value=0, value=1000, step=100)
upper = st.sidebar.number_input("Limite Superior de Vida Util:", min_value=lower, value=5000, step=100)

# Botón de ejecución
ejecutar = st.sidebar.button("Ejecutar Simulacion", type="primary")

if ejecutar:
    try:
        resultados = Montecarlo_Satelite(N=N, n_paneles=n_paneles, lower=lower, upper=upper, criterio_sorteo=criterio_sorteo)
        
        # Parámetros de entrada
        st.subheader("Parametros de Entrada")
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("Simulaciones", f"{N:,}")
        with col2:
            st.metric("Paneles", n_paneles)
        with col3:
            st.metric("Criterio Sorteo", criterio_sorteo)
        with col4:
            st.metric("Limite Inferior", f"{lower}")
        with col5:
            st.metric("Limite Superior", f"{upper}")
        
        st.markdown("---")
        
        # Tabla de datos generados 
        st.subheader("Datos Generados")
        
        muestra_size = min(6, N)
        
        # Dataframe con los paneles y la columna de satelite
        df_datos = pd.DataFrame(resultados['Variables'][:muestra_size])
        
        # Renombrar columnas de paneles
        columnas_paneles = [f"Panel {i+1}" for i in range(n_paneles)]
        df_datos.columns = columnas_paneles
        
        # Agregar columna de experimento 
        df_datos.insert(0, "Exper. nro.", range(1, muestra_size + 1))
        
        # Agregar columna de satelite (falla) dado el criterio
        df_datos['satelite, x(i)'] = resultados['falla_crudo'][:muestra_size]
        
        # Agregar fila de promedios
        promedios = ['Prom.'] + ['-'] * n_paneles + [f"{np.mean(resultados['falla_crudo']):.0f}"]
        df_promedios = pd.DataFrame([promedios], columns=df_datos.columns)
        
        df_final = pd.concat([df_datos, df_promedios], ignore_index=True)
        
        # Mostrar dataframe
        st.dataframe(df_final, use_container_width=True)
        
        st.caption(f"Mostrando primeras {muestra_size} simulaciones de {N}")
        
        st.markdown("---")
        
        # KPI Comparativa de métodos
        st.subheader("KPI - Indicadores Clave de Desempeño")
        
        col_crudo, col_anti = st.columns(2)
        
        with col_crudo:
            st.write("**Metodo Monte Carlo Crudo**")
            st.metric("Media", f"{resultados['Media_Crudo']:.2f}")
            st.metric("Desviacion Estandar", f"{resultados['Desv_Std_Crudo']:.2f}")
        
        with col_anti:
            st.write("**Metodo Variables Antiteticas**")
            st.metric("Media", f"{resultados['Media_Antitetica']:.2f}")
            st.metric("Desviacion Estandar", f"{resultados['Desv_Std_Antitetica']:.2f}")
        
        # Cálculo de mejora
        st.markdown("---")
        st.subheader("Analisis de Reduccion de Varianza")
        
        reduccion_varianza = ((resultados['Desv_Std_Crudo']**2 - resultados['Desv_Std_Antitetica']**2) / resultados['Desv_Std_Crudo']**2) * 100
        diferencia_media = abs(resultados['Media_Crudo'] - resultados['Media_Antitetica'])
        
        col_mejora1, col_mejora2 = st.columns(2)
        with col_mejora1:
            st.metric("Reduccion de Varianza (%)", f"{reduccion_varianza:.2f}%")
        with col_mejora2:
            st.metric("Diferencia de Medias", f"{diferencia_media:.2f}")
        
    except Exception as e:
        st.error(f"Error en la simulacion: {str(e)}")

else:
    st.info("Haz clic en el boton 'Ejecutar Simulacion' para comenzar")

# Información adicional para gusto del usuario
st.sidebar.markdown("---")
st.sidebar.info(
    "Metodos implementados:\n\n"
    "1. Monte Carlo Crudo: Generacion directa de variables aleatorias\n\n"
    "2. Variables Antiteticas: Tecnica de reduccion de varianza que genera pares de variables correlacionadas negativamente"
)
