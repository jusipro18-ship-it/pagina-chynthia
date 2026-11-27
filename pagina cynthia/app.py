import streamlit as st

import pandas as pd

import os
 
# -----------------------------------------------------------------------------

# 1. CONFIGURACIÓN DE PÁGINA Y ESTILOS CSS

# -----------------------------------------------------------------------------

st.set_page_config(

    page_title="IngrediFit - Recetas Saludables",

    page_icon="🥗",

    layout="wide",

    initial_sidebar_state="collapsed"

)
 
# Inyección de CSS Personalizado para replicar la identidad visual del prototipo

st.markdown("""
<style>

    /* Estilos generales y fondo crema */

    .stApp {

        background-color: #F8F6F0;

        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;

        color: #2C3E50;

    }
 
    /* Encabezados y títulos */

    h1, h2, h3 {

        color: #2D402B !important;

        font-weight: 700;

    }

    .sub-step-title {

        color: #556B2F;

        font-size: 0.85rem;

        font-weight: 700;

        letter-spacing: 1.5px;

        text-transform: uppercase;

        margin-bottom: 0.3rem;

    }
 
    /* Modal / Tarjeta de Aviso de Responsabilidad */

    .disclaimer-card {

        background-color: #FFFFFF;

        padding: 2.5rem;

        border-radius: 16px;

        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.08);

        border: 1px solid #E2E8F0;

        max-width: 650px;

        margin: 4rem auto;

        text-align: center;

    }
 
    /* Tarjetas de Recetas */

    .recipe-card {

        background-color: #FFFFFF;

        border-radius: 12px;

        padding: 1rem;

        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);

        border: 1px solid #EAEAEA;

        transition: transform 0.2s ease, box-shadow 0.2s ease;

        margin-bottom: 1.5rem;

        height: 100%;

        display: flex;

        flex-direction: column;

        justify-content: space-between;

    }

    .recipe-card:hover {

        transform: translateY(-4px);

        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);

    }
 
    .recipe-badge {

        background-color: #EBF3E8;

        color: #3B5836;

        font-size: 0.75rem;

        font-weight: 600;

        padding: 4px 8px;

        border-radius: 6px;

        display: inline-block;

        margin-bottom: 0.5rem;

    }
 
    .recipe-title {

        font-size: 1.1rem;

        font-weight: 700;

        color: #1E293B;

        margin: 0.5rem 0;

    }
 
    .recipe-meta {

        font-size: 0.82rem;

        color: #64748B;

        margin-bottom: 0.8rem;

    }
 
    /* Botones primarios (Verde Oliva IngrediFit) */

    div.stButton > button {

        background-color: #3B5836 !important;

        color: #FFFFFF !important;

        border: none !important;

        border-radius: 8px !important;

        padding: 0.5rem 1.2rem !important;

        font-weight: 600 !important;

        transition: all 0.2s ease !important;

    }
 
    div.stButton > button:hover {

        background-color: #2D402B !important;

        box-shadow: 0 4px 12px rgba(59, 88, 54, 0.3) !important;

    }
 
    /* Contenedor de ingredientes seleccionables */

    .ingredient-box {

        background-color: #FFFFFF;

        padding: 1.5rem;

        border-radius: 12px;

        border: 1px solid #E2E8F0;

        margin-bottom: 2rem;

    }
</style>

""", unsafe_allow_html=True)
 
 
# -----------------------------------------------------------------------------

# 2. INICIALIZACIÓN DE ESTADO DE SESIÓN (SESSION STATE)

# -----------------------------------------------------------------------------

if 'terminos_aceptados' not in st.session_state:

    st.session_state.terminos_aceptados = False
 
if 'receta_seleccionada' not in st.session_state:

    st.session_state.receta_seleccionada = None
 
if 'filtros_limpiados' not in st.session_state:

    st.session_state.filtros_limpiados = False
 
 
# -----------------------------------------------------------------------------

# 3. CARGA Y PREPROCESAMIENTO DE DATOS

# -----------------------------------------------------------------------------

@st.cache_data
def cargar_datos():
    archivo_csv = "recetas.xlsx"
    if not os.path.exists(archivo_csv):
        st.error(f"❌ No se encontró el archivo `{archivo_csv}` en la carpeta del proyecto.")
        return pd.DataFrame()
 
    df = pd.read_csv(archivo_csv, encoding='utf-8')
    # Normalizar nombres de columnas a minúsculas para evitar errores de tildes o mayúsculas
    df.columns = df.columns.str.strip().str.lower()
    # Buscar la columna de categoría sin importar si tiene tilde o no
    col_cat = next((c for c in df.columns if 'categor' in c), None)
    if col_cat:
        mapa_categorias = {
            'saludables': 'Sabores mexicanos',
            'italianas': 'Sabores italianos',
            'saludable': 'Sabores mexicanos',
            'italiana': 'Sabores italianos'
        }
        df['categoria_visual'] = df[col_cat].astype(str).str.strip().str.lower().map(mapa_categorias)
        df['categoria_visual'] = df['categoria_visual'].fillna(df[col_cat].astype(str).str.title())
    else:
        df['categoria_visual'] = 'Sabores mexicanos'
    # Normalizar la columna de ingredientes
    col_ing = next((c for c in df.columns if 'ingrediente' in c), None)
    if col_ing:
        df['ingredientes_lista'] = df[col_ing].astype(str).apply(
            lambda x: [ing.strip().lower() for ing in x.split(';') if ing.strip()]
        )
    else:
        df['ingredientes_lista'] = [[] for _ in range(len(df))]
    # Asegurar que exista una columna de título/receta
    col_rec = next((c for c in df.columns if c in ['receta', 'titulo', 'nombre']), None)
    if col_rec and col_rec != 'receta':
        df['receta'] = df[col_rec]
    if 'id' not in df.columns:
        df['id'] = range(len(df))
 
    return df
 
df_recetas = cargar_datos()
 
 
# -----------------------------------------------------------------------------

# 4. AVISO DE RESPONSABILIDAD (PANTALLA INICIAL MODAL/TARJETA)

# -----------------------------------------------------------------------------

if not st.session_state.terminos_aceptados:

    st.markdown("<br><br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:

        st.markdown("""
<div class="disclaimer-card">
<h1 style="font-size: 2.2rem; margin-bottom: 0.5rem;">🥗 IngrediFit</h1>
<p style="color: #64748B; font-weight: 500;">Tu asistente inteligente de cocina saludable</p>
<hr style="margin: 1.5rem 0; border: 0; border-top: 1px solid #E2E8F0;">
<h3 style="font-size: 1.1rem; margin-bottom: 1rem;">Aviso de Responsabilidad</h3>
<p style="font-size: 0.92rem; color: #475569; text-align: justify; line-height: 1.6;">

                    Las recetas e información nutrimental presentadas en <strong>IngrediFit</strong> son de carácter informativo y orientativo.

                    No sustituyen el diagnóstico, tratamiento ni la recomendación personalizada de un profesional de la salud o nutricionista. 

                    Por favor, verifica los ingredientes para evitar posibles alergias o intolerancias alimentarias.
</p>
<br>
</div>

        """, unsafe_allow_html=True)

        # Botón centrado para aceptar términos

        if st.button("Aceptar términos y condiciones", use_container_width=True):

            st.session_state.terminos_aceptados = True

            st.rerun()
 
    st.stop()  # Detiene la ejecución para no mostrar el resto de la interfaz
 
 
# -----------------------------------------------------------------------------

# 5. DICCIONARIOS Y BÚSQUEDA DE INGREDIENTES

# -----------------------------------------------------------------------------

# Categorías predefinidas de ingredientes comunes en cocina mexicana e italiana

OPCIONES_INGREDIENTES = {

    "🥩 Proteínas": ["Pollo", "Carne de res", "Huevos", "Frijoles", "Queso mozzarella", "Queso queso fresco", "Atún", "Camarones"],

    "🥦 Vegetales y verduras": ["Jitomate", "Cebolla", "Ajo", "Espinaca", "Calabacita", "Aguacate", "Chile serrano", "Nopales", "Albahaca", "Pimiento"],

    "🌾 Carbohidratos y granos": ["Arroz", "Tortillas de maíz", "Pasta", "Pan integral", "Avena", "Quinoa"],

    "🥑 Sazonadores y grasas": ["Aceite de oliva", "Sal", "Pimienta", "Orégano", "Cilantro", "Limón", "Salsa de tomate"]

}
 
 
# -----------------------------------------------------------------------------

# 6. VISTA DETALLADA DE RECETA

# -----------------------------------------------------------------------------

if st.session_state.receta_seleccionada is not None:

    receta = st.session_state.receta_seleccionada

    if st.button("← Regresar al buscador"):

        st.session_state.receta_seleccionada = None

        st.rerun()
 
    st.markdown("<br>", unsafe_allow_html=True)

    col_img, col_info = st.columns([1, 1.2], gap="large")

    with col_img:

        # Carga de imagen local desde carpeta assets/ o images/ con fallback inteligente

        id_receta = receta.get('id', 'default')

        ruta_img_asset = f"assets/receta_{id_receta}.jpg"

        ruta_img_images = f"images/receta_{id_receta}.jpg"

        if os.path.exists(ruta_img_asset):

            st.image(ruta_img_asset, use_container_width=True)

        elif os.path.exists(ruta_img_images):

            st.image(ruta_img_images, use_container_width=True)

        else:

            # Imagen genérica de alta calidad si no existe el archivo local

            st.image("https://images.unsplash.com/photo-1498837167922-ddd27525d352?q=80&w=800", use_container_width=True)
 
    with col_info:

        st.markdown(f"<span class='recipe-badge'>{receta.get('categoria_visual', 'Saludable')}</span>", unsafe_allow_html=True)

        st.title(receta['receta'])

        # Metadatos aproximados/estimados

        m1, m2, m3 = st.columns(3)

        m1.metric("⏱️ Tiempo", "25-30 min")

        m2.metric("📊 Dificultad", "Fácil")

        m3.metric("🍽️ Porciones", "2 porciones")

        st.markdown("---")

        st.subheader("📋 Ingredientes y cantidades")

        ingredientes_raw = str(receta['ingredientes']).split(';')

        for ing in ingredientes_raw:

            if ing.strip():

                st.markdown(f"• {ing.strip().capitalize()}")
 
    st.markdown("---")

    st.subheader("👨‍🍳 Preparación sencilla")

    pasos = str(receta['preparacion']).split('.')

    paso_num = 1

    for paso in pasos:

        if len(paso.strip()) > 3:

            st.markdown(f"**Paso {paso_num}:** {paso.strip()}.")

            paso_num += 1
 
    st.stop()  # Detiene la ejecución en la vista detallada
 
 
# -----------------------------------------------------------------------------

# 7. INTERFAZ PRINCIPAL (PASO 01 Y PASO 02)

# -----------------------------------------------------------------------------
 
# --- ENCABEZADO PRINCIPAL ---

st.markdown("""
<div style="text-align: center; margin-bottom: 2rem;">
<h1 style="font-size: 2.8rem; margin-bottom: 0.2rem;">🥗 IngrediFit</h1>
<p style="color: #64748B; font-size: 1.1rem;">Combina lo que tienes en casa y descubre recetas saludables y deliciosas</p>
</div>

""", unsafe_allow_html=True)
 
# --- PASO 01: SELECCIÓN DE INGREDIENTES ---

st.markdown("<div class='sub-step-title'>PASO 01 · ELIGE LO QUE TIENES</div>", unsafe_allow_html=True)

st.subheader("¿Qué ingredientes tienes en tu cocina?")
 
# Manejo del restablecimiento de filtros

if st.session_state.filtros_limpiados:

    st.session_state.filtros_limpiados = False
 
with st.container():

    st.markdown("<div class='ingredient-box'>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    with c1:

        prot = st.multiselect("Proteínas", OPCIONES_INGREDIENTES["🥩 Proteínas"], key="ms_prot")

        carb = st.multiselect("Carbohidratos y granos", OPCIONES_INGREDIENTES["🌾 Carbohidratos y granos"], key="ms_carb")

    with c2:

        veg = st.multiselect("Vegetales y verduras", OPCIONES_INGREDIENTES["🥦 Vegetales y verduras"], key="ms_veg")

        saz = st.multiselect("Sazonadores y grasas", OPCIONES_INGREDIENTES["🥑 Sazonadores y grasas"], key="ms_saz")

    col_btn1, col_btn2 = st.columns([4, 1])

    with col_btn2:

        if st.button("🧹 Limpiar selección", use_container_width=True):

            for key in ["ms_prot", "ms_carb", "ms_veg", "ms_saz"]:

                if key in st.session_state:

                    st.session_state[key] = []

            st.session_state.filtros_limpiados = True

            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)
 
# Consolidar lista de ingredientes seleccionados

ingredientes_usuario = [ing.lower() for ing in (prot + veg + carb + saz)]
 
# --- LÓGICA DE FILTRADO INTELIGENTE (SIN RESULTADOS VACÍOS) ---

def calcular_coincidencias(row, seleccion):

    if not seleccion:

        return 0

    ing_receta = row['ingredientes_lista']

    # Contar cuántos de los ingredientes seleccionados están presentes en la receta

    coincidencias = sum(1 for item in seleccion if any(item in ing for ing in ing_receta))

    return coincidencias
 
if not df_recetas.empty:

    df_recetas['coincidencias'] = df_recetas.apply(lambda r: calcular_coincidencias(r, ingredientes_usuario), axis=1)

    if ingredientes_usuario:

        # Ordenar por mayor cantidad de coincidencias

        df_filtrado = df_recetas.sort_values(by='coincidencias', ascending=False)

    else:

        df_filtrado = df_recetas.copy()

else:

    df_filtrado = pd.DataFrame()
 
 
# --- PASO 02: DESCUBRE Y EXPLORA ---

st.markdown("<br>", unsafe_allow_html=True)

st.markdown("<div class='sub-step-title'>PASO 02 · DESCUBRE TUS RECETAS</div>", unsafe_allow_html=True)
 
tab_mex, tab_ita, tab_todas = st.tabs(["🇲🇽 Sabores mexicanos", "🇮🇹 Sabores italianos", "📖 Explora todas las recetas"])
 
# Función para renderizar una cuadrícula de tarjetas de recetas

def renderizar_grid_recetas(df_subseccion):

    if df_subseccion.empty:

        st.info("No hay recetas disponibles en esta categoría.")

        return
 
    cols = st.columns(3)

    for idx, (_, receta) in enumerate(df_subseccion.iterrows()):

        col_actual = cols[idx % 3]

        with col_actual:

            with st.container():

                st.markdown("<div class='recipe-card'>", unsafe_allow_html=True)

                # Imagen

                id_receta = receta.get('id', 'default')

                ruta_img = f"assets/receta_{id_receta}.jpg"

                if os.path.exists(ruta_img):

                    st.image(ruta_img, use_container_width=True)

                else:

                    st.image("https://images.unsplash.com/photo-1498837167922-ddd27525d352?q=80&w=400", use_container_width=True)

                st.markdown(f"<div class='recipe-title'>{receta['receta']}</div>", unsafe_allow_html=True)

                # Indicador de coincidencias si el usuario seleccionó ingredientes

                if ingredientes_usuario and receta['coincidencias'] > 0:

                    st.markdown(f"<span class='recipe-badge'>✨ Coincide con {receta['coincidencias']} ingrediente(s)</span>", unsafe_allow_html=True)

                elif ingredientes_usuario:

                    st.markdown("<span class='recipe-badge' style='background-color:#F1F5F9; color:#64748B;'>Sugerencia recomendada</span>", unsafe_allow_html=True)
 
                st.markdown("<div class='recipe-meta'>⏱️ 20-30 min · 📊 Dificultad Fácil</div>", unsafe_allow_html=True)

                if st.button(f"Ver receta", key=f"btn_{receta['id']}_{idx}", use_container_width=True):

                    st.session_state.receta_seleccionada = receta

                    st.rerun()

                st.markdown("</div>", unsafe_allow_html=True)
 
with tab_mex:

    df_mex = df_filtrado[df_filtrado['categoria_visual'] == 'Sabores mexicanos']

    renderizar_grid_recetas(df_mex)
 
with tab_ita:

    df_ita = df_filtrado[df_filtrado['categoria_visual'] == 'Sabores italianos']

    renderizar_grid_recetas(df_ita)
 
with tab_todas:

    renderizar_grid_recetas(df_filtrado)
 