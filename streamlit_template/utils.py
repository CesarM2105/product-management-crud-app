import streamlit as st
from typing import Dict, Any
import pandas as pd
from models import Product

def apply_custom_css():
    """Aplica estilos CSS personalizados con paleta minimalista y profesional"""
    st.markdown("""
    <style>
    /* Paleta de colores minimalista y profesional */
    :root {
        --primary-color: #2E3440;
        --secondary-color: #3B4252;
        --accent-color: #5E81AC;
        --success-color: #A3BE8C;
        --warning-color: #EBCB8B;
        --error-color: #BF616A;
        --text-primary: #2E3440;
        --text-secondary: #4C566A;
        --background-light: #ECEFF4;
        --background-card: #FFFFFF;
        --border-color: #D8DEE9;
    }
    
    /* Estilos generales */
    .main {
        padding: 1rem 2rem;
        background-color: var(--background-light);
    }
    
    /* Cards personalizadas */
    .custom-card {
        background: var(--background-card);
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(46, 52, 64, 0.1);
        border: 1px solid var(--border-color);
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    
    .custom-card:hover {
        box-shadow: 0 4px 16px rgba(46, 52, 64, 0.15);
        transform: translateY(-2px);
    }
    
    /* Botones interactivos */
    .stButton > button {
        background: linear-gradient(135deg, var(--accent-color), #81A1C1);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(94, 129, 172, 0.3);
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #4C7AA7, var(--accent-color));
        transform: translateY(-1px);
        box-shadow: 0 4px 8px rgba(94, 129, 172, 0.4);
    }
    
    /* Botones de acción específicos */
    .btn-success {
        background: linear-gradient(135deg, var(--success-color), #93C47D) !important;
    }
    
    .btn-warning {
        background: linear-gradient(135deg, var(--warning-color), #F1C232) !important;
    }
    
    .btn-danger {
        background: linear-gradient(135deg, var(--error-color), #E06666) !important;
    }
    
    /* Métricas con iconos */
    .metric-card {
        background: var(--background-card);
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 2px 8px rgba(46, 52, 64, 0.1);
        border-left: 4px solid var(--accent-color);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 16px rgba(46, 52, 64, 0.15);
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: var(--accent-color);
        margin: 0.5rem 0;
    }
    
    .metric-label {
        color: var(--text-secondary);
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Sidebar personalizada */
    .css-1d391kg {
        background: linear-gradient(180deg, var(--primary-color), var(--secondary-color));
    }
    
    .css-1d391kg .stSelectbox label,
    .css-1d391kg .stRadio label {
        color: white !important;
        font-weight: 600;
    }
    
    /* Tablas mejoradas */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(46, 52, 64, 0.1);
    }
    
    /* Alertas personalizadas */
    .alert-success {
        background: linear-gradient(90deg, var(--success-color), #A8D5A8);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        font-weight: 600;
    }
    
    .alert-error {
        background: linear-gradient(90deg, var(--error-color), #E8A8A8);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        font-weight: 600;
    }
    
    /* Animaciones */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .fade-in {
        animation: fadeIn 0.5s ease-out;
    }
    
    /* Iconos dinámicos */
    .icon-bounce {
        animation: bounce 2s infinite;
    }
    
    @keyframes bounce {
        0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
        40% { transform: translateY(-10px); }
        60% { transform: translateY(-5px); }
    }
    
    /* Formularios mejorados */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > select {
        border-radius: 8px;
        border: 2px solid var(--border-color);
        transition: border-color 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stSelectbox > div > div > select:focus {
        border-color: var(--accent-color);
        box-shadow: 0 0 0 3px rgba(94, 129, 172, 0.1);
    }
    </style>
    """, unsafe_allow_html=True)

def show_success_message(message: str):
    """Muestra mensaje de éxito con estilo personalizado"""
    st.markdown(f'<div class="alert-success">✅ {message}</div>', unsafe_allow_html=True)

def show_error_message(message: str):
    """Muestra mensaje de error con estilo personalizado"""
    st.markdown(f'<div class="alert-error">❌ {message}</div>', unsafe_allow_html=True)

def create_metric_card(title: str, value: str, icon: str):
    """Crea una tarjeta de métrica con icono"""
    return f"""
    <div class="metric-card fade-in">
        <div style="font-size: 2rem; margin-bottom: 0.5rem;" class="icon-bounce">{icon}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-label">{title}</div>
    </div>
    """

def format_currency(amount: float) -> str:
    """Formatea un monto como moneda"""
    return f"${amount:,.2f}"

def format_date(date_str: str) -> str:
    """Formatea una fecha para mostrar"""
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(date_str)
        return dt.strftime("%d/%m/%Y %H:%M")
    except:
        return date_str

def products_to_dataframe(products: list[Product]) -> pd.DataFrame:
    """Convierte lista de productos a DataFrame de pandas"""
    if not products:
        return pd.DataFrame()
    
    data = []
    for product in products:
        data.append({
            'ID': product.id,
            'Nombre': product.name,
            'Descripción': product.description[:50] + '...' if len(product.description) > 50 else product.description,
            'Precio': format_currency(product.price),
            'Cantidad': product.quantity,
            'Categoría': product.category,
            'Creado': format_date(product.created_at) if product.created_at else 'N/A'
        })
    
    return pd.DataFrame(data)

def get_stock_status_icon(quantity: int) -> str:
    """Retorna icono según el estado del stock"""
    if quantity == 0:
        return "🔴"  # Sin stock
    elif quantity < 10:
        return "🟡"  # Stock bajo
    elif quantity < 50:
        return "🟢"  # Stock normal
    else:
        return "🔵"  # Stock alto

def validate_form_data(name: str, price: str, quantity: str, category: str) -> tuple[bool, str]:
    """Valida los datos del formulario"""
    errors = []
    
    if not name.strip():
        errors.append("El nombre es obligatorio")
    
    try:
        price_val = float(price.replace(',', '.'))
        if price_val < 0:
            errors.append("El precio no puede ser negativo")
    except ValueError:
        errors.append("El precio debe ser un número válido")
    
    try:
        quantity_val = int(quantity)
        if quantity_val < 0:
            errors.append("La cantidad no puede ser negativa")
    except ValueError:
        errors.append("La cantidad debe ser un número entero")
    
    if not category.strip():
        errors.append("La categoría es obligatoria")
    
    return len(errors) == 0, "; ".join(errors)

def show_product_card(product: Product, show_actions: bool = True) -> dict:
    """Muestra una tarjeta de producto con acciones"""
    stock_icon = get_stock_status_icon(product.quantity)
    
    with st.container():
        st.markdown(f"""
        <div class="custom-card">
            <div style="display: flex; justify-content: space-between; align-items: start;">
                <div style="flex: 1;">
                    <h3 style="color: var(--primary-color); margin: 0 0 0.5rem 0;">
                        {stock_icon} {product.name}
                    </h3>
                    <p style="color: var(--text-secondary); margin: 0 0 1rem 0;">
                        {product.description if product.description else 'Sin descripción'}
                    </p>
                    <div style="display: flex; gap: 1rem; flex-wrap: wrap;">
                        <span style="background: var(--accent-color); color: white; padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.8rem;">
                            💰 {format_currency(product.price)}
                        </span>
                        <span style="background: var(--success-color); color: white; padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.8rem;">
                            📦 {product.quantity} unidades
                        </span>
                        <span style="background: var(--secondary-color); color: white; padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.8rem;">
                            🏷️ {product.category}
                        </span>
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        actions = {}
        if show_actions:
            col1, col2, col3 = st.columns(3)
            with col1:
                actions['edit'] = st.button(f"✏️ Editar", key=f"edit_{product.id}", use_container_width=True)
            with col2:
                actions['delete'] = st.button(f"🗑️ Eliminar", key=f"delete_{product.id}", use_container_width=True)
            with col3:
                actions['view'] = st.button(f"👁️ Ver", key=f"view_{product.id}", use_container_width=True)
        
        return actions

def initialize_session_state():
    """Inicializa el estado de la sesión"""
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'dashboard'
    
    if 'selected_product' not in st.session_state:
        st.session_state.selected_product = None
    
    if 'show_delete_confirmation' not in st.session_state:
        st.session_state.show_delete_confirmation = False
    
    if 'product_to_delete' not in st.session_state:
        st.session_state.product_to_delete = None

def reset_form_state():
    """Resetea el estado del formulario"""
    form_keys = ['product_name', 'product_description', 'product_price', 
                'product_quantity', 'product_category']
    for key in form_keys:
        if key in st.session_state:
            del st.session_state[key]