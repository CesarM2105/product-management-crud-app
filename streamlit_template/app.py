import streamlit as st
import pandas as pd
import sqlite3
import os
from datetime import datetime
from typing import List, Optional, Tuple
from dataclasses import dataclass

# Configuración de la página
st.set_page_config(
    page_title="Sistema CRUD - Gestión de Productos",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

@dataclass
class Product:
    """Modelo de datos para productos"""
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    price: float = 0.0
    quantity: int = 0
    category: str = ""
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def validate(self) -> tuple[bool, str]:
        """Valida los datos del producto"""
        errors = []
        
        if not self.name or len(self.name.strip()) < 2:
            errors.append("El nombre debe tener al menos 2 caracteres")
        elif len(self.name) > 100:
            errors.append("El nombre no puede exceder 100 caracteres")
        
        if len(self.description) > 500:
            errors.append("La descripción no puede exceder 500 caracteres")
        
        if self.price < 0:
            errors.append("El precio no puede ser negativo")
        elif self.price > 999999.99:
            errors.append("El precio no puede exceder $999,999.99")
        
        if self.quantity < 0:
            errors.append("La cantidad no puede ser negativa")
        elif self.quantity > 999999:
            errors.append("La cantidad no puede exceder 999,999 unidades")
        
        if not self.category or len(self.category.strip()) < 2:
            errors.append("La categoría debe tener al menos 2 caracteres")
        elif len(self.category) > 50:
            errors.append("La categoría no puede exceder 50 caracteres")
        
        return len(errors) == 0, "; ".join(errors)

class ProductDatabase:
    """Manejo de base de datos SQLite para productos"""
    
    def __init__(self, db_path: str = "products.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Inicializa la base de datos y crea las tablas necesarias"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS products (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        description TEXT,
                        price REAL NOT NULL,
                        quantity INTEGER NOT NULL,
                        category TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                ''')
                
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_name ON products(name)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON products(category)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_price ON products(price)')
                
                conn.commit()
        except sqlite3.Error as e:
            raise Exception(f"Error al inicializar la base de datos: {e}")
    
    def create_product(self, product: Product) -> Tuple[bool, str, Optional[int]]:
        """Crea un nuevo producto"""
        try:
            is_valid, error_msg = product.validate()
            if not is_valid:
                return False, error_msg, None
            
            if self.product_exists(product.name):
                return False, "Ya existe un producto con ese nombre", None
            
            current_time = datetime.now().isoformat()
            product.created_at = current_time
            product.updated_at = current_time
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO products (name, description, price, quantity, category, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (product.name, product.description, product.price, product.quantity, 
                     product.category, product.created_at, product.updated_at))
                
                product_id = cursor.lastrowid
                conn.commit()
                return True, "Producto creado exitosamente", product_id
                
        except sqlite3.Error as e:
            return False, f"Error de base de datos: {e}", None
        except Exception as e:
            return False, f"Error inesperado: {e}", None
    
    def get_all_products(self) -> List[Product]:
        """Obtiene todos los productos"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM products ORDER BY created_at DESC')
                rows = cursor.fetchall()
                
                products = []
                for row in rows:
                    product = Product(
                        id=row[0], name=row[1], description=row[2],
                        price=row[3], quantity=row[4], category=row[5],
                        created_at=row[6], updated_at=row[7]
                    )
                    products.append(product)
                
                return products
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener productos: {e}")
    
    def get_product_by_id(self, product_id: int) -> Optional[Product]:
        """Obtiene un producto por ID"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
                row = cursor.fetchone()
                
                if row:
                    return Product(
                        id=row[0], name=row[1], description=row[2],
                        price=row[3], quantity=row[4], category=row[5],
                        created_at=row[6], updated_at=row[7]
                    )
                return None
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener producto: {e}")
    
    def update_product(self, product: Product) -> Tuple[bool, str]:
        """Actualiza un producto existente"""
        try:
            is_valid, error_msg = product.validate()
            if not is_valid:
                return False, error_msg
            
            existing_product = self.get_product_by_id(product.id)
            if not existing_product:
                return False, "El producto no existe"
            
            if existing_product.name != product.name and self.product_exists(product.name):
                return False, "Ya existe un producto con ese nombre"
            
            product.updated_at = datetime.now().isoformat()
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE products 
                    SET name=?, description=?, price=?, quantity=?, category=?, updated_at=?
                    WHERE id=?
                ''', (product.name, product.description, product.price, product.quantity,
                     product.category, product.updated_at, product.id))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True, "Producto actualizado exitosamente"
                else:
                    return False, "No se pudo actualizar el producto"
                    
        except sqlite3.Error as e:
            return False, f"Error de base de datos: {e}"
        except Exception as e:
            return False, f"Error inesperado: {e}"
    
    def delete_product(self, product_id: int) -> Tuple[bool, str]:
        """Elimina un producto"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM products WHERE id = ?', (product_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True, "Producto eliminado exitosamente"
                else:
                    return False, "El producto no existe"
                    
        except sqlite3.Error as e:
            return False, f"Error de base de datos: {e}"
        except Exception as e:
            return False, f"Error inesperado: {e}"
    
    def search_products(self, query: str) -> List[Product]:
        """Busca productos por nombre o categoría"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                search_query = f"%{query}%"
                cursor.execute('''
                    SELECT * FROM products 
                    WHERE name LIKE ? OR category LIKE ? OR description LIKE ?
                    ORDER BY name
                ''', (search_query, search_query, search_query))
                
                rows = cursor.fetchall()
                products = []
                for row in rows:
                    product = Product(
                        id=row[0], name=row[1], description=row[2],
                        price=row[3], quantity=row[4], category=row[5],
                        created_at=row[6], updated_at=row[7]
                    )
                    products.append(product)
                
                return products
        except sqlite3.Error as e:
            raise Exception(f"Error en la búsqueda: {e}")
    
    def get_categories(self) -> List[str]:
        """Obtiene todas las categorías únicas"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT DISTINCT category FROM products ORDER BY category')
                rows = cursor.fetchall()
                return [row[0] for row in rows]
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener categorías: {e}")
    
    def product_exists(self, name: str) -> bool:
        """Verifica si existe un producto con el nombre dado"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT COUNT(*) FROM products WHERE LOWER(name) = LOWER(?)', (name,))
                count = cursor.fetchone()[0]
                return count > 0
        except sqlite3.Error:
            return False
    
    def get_stats(self) -> dict:
        """Obtiene estadísticas de la base de datos"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('SELECT COUNT(*) FROM products')
                total_products = cursor.fetchone()[0]
                
                cursor.execute('SELECT SUM(price * quantity) FROM products')
                total_value = cursor.fetchone()[0] or 0
                
                cursor.execute('SELECT COUNT(*) FROM products WHERE quantity < 10')
                low_stock = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(DISTINCT category) FROM products')
                categories_count = cursor.fetchone()[0]
                
                return {
                    'total_products': total_products,
                    'total_value': total_value,
                    'low_stock': low_stock,
                    'categories_count': categories_count
                }
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener estadísticas: {e}")

# Aplicar estilos CSS personalizados
def apply_custom_css():
    """Aplica estilos CSS personalizados con paleta minimalista y profesional"""
    st.markdown("""
    <style>
    /* Importar fuentes modernas */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Variables CSS para paleta de colores */
    :root {
        --primary-color: #1e293b;
        --secondary-color: #334155;
        --accent-color: #3b82f6;
        --success-color: #10b981;
        --warning-color: #f59e0b;
        --error-color: #ef4444;
        --text-primary: #0f172a;
        --text-secondary: #64748b;
        --background-light: #f8fafc;
        --background-card: #ffffff;
        --border-color: #e2e8f0;
        --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
        --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
        --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1);
    }
    
    /* Reset y estilos base */
    .main {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        min-height: 100vh;
    }
    
    .block-container {
        padding: 2rem 1rem;
        max-width: 1200px;
    }
    
    /* Títulos con gradiente */
    h1, h2, h3 {
        background: linear-gradient(135deg, var(--primary-color) 0%, var(--accent-color) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700;
        margin-bottom: 1.5rem;
    }
    
    /* Cards modernas con glassmorphism */
    .metric-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        box-shadow: var(--shadow-lg);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, var(--accent-color), var(--success-color));
        border-radius: 16px 16px 0 0;
    }
    
    .metric-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 20px 25px -5px rgb(0 0 0 / 0.1), 0 8px 10px -6px rgb(0 0 0 / 0.1);
    }
    
    .metric-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
        display: block;
        animation: float 3s ease-in-out infinite;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, var(--accent-color), var(--success-color));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0.5rem 0;
    }
    
    .metric-label {
        color: var(--text-secondary);
        font-size: 0.875rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Product cards */
    .product-card {
        background: var(--background-card);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: var(--shadow-md);
        border: 1px solid var(--border-color);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .product-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, var(--accent-color), var(--success-color));
    }
    
    .product-card:hover {
        transform: translateY(-4px);
        box-shadow: var(--shadow-lg);
        border-color: var(--accent-color);
    }
    
    .product-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 1rem;
    }
    
    .product-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: var(--text-primary);
        margin: 0;
    }
    
    .stock-indicator {
        font-size: 1.5rem;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    
    .product-description {
        color: var(--text-secondary);
        margin-bottom: 1rem;
        line-height: 1.5;
    }
    
    .product-tags {
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
        margin-bottom: 1rem;
    }
    
    .tag {
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
        color: white;
        display: inline-flex;
        align-items: center;
        gap: 0.25rem;
    }
    
    .tag-price {
        background: linear-gradient(135deg, var(--accent-color), #1d4ed8);
    }
    
    .tag-quantity {
        background: linear-gradient(135deg, var(--success-color), #059669);
    }
    
    .tag-category {
        background: linear-gradient(135deg, var(--secondary-color), var(--primary-color));
    }
    
    /* Botones modernos */
    .stButton > button {
        background: linear-gradient(135deg, var(--accent-color) 0%, #1d4ed8 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        font-size: 0.875rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: var(--shadow-sm);
        position: relative;
        overflow: hidden;
    }
    
    .stButton > button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        transition: left 0.5s;
    }
    
    .stButton > button:hover::before {
        left: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-lg);
        background: linear-gradient(135deg, #1d4ed8 0%, var(--accent-color) 100%);
    }
    
    /* Botones de acción específicos */
    .btn-edit {
        background: linear-gradient(135deg, var(--warning-color), #d97706) !important;
    }
    
    .btn-delete {
        background: linear-gradient(135deg, var(--error-color), #dc2626) !important;
    }
    
    .btn-view {
        background: linear-gradient(135deg, var(--secondary-color), var(--primary-color)) !important;
    }
    
    /* Sidebar moderna */
    .css-1d391kg {
        background: linear-gradient(180deg, var(--primary-color) 0%, var(--secondary-color) 100%);
    }
    
    .sidebar-content {
        padding: 2rem 1rem;
    }
    
    .sidebar-title {
        text-align: center;
        color: white;
        margin-bottom: 2rem;
    }
    
    .sidebar-stats {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 1rem;
        margin-top: 2rem;
        backdrop-filter: blur(10px);
    }
    
    /* Formularios mejorados */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > select,
    .stNumberInput > div > div > input {
        border-radius: 12px;
        border: 2px solid var(--border-color);
        padding: 0.75rem;
        font-size: 0.875rem;
        transition: all 0.3s ease;
        background: var(--background-card);
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stSelectbox > div > div > select:focus,
    .stNumberInput > div > div > input:focus {
        border-color: var(--accent-color);
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
        outline: none;
    }
    
    /* Alertas modernas */
    .alert {
        padding: 1rem 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        font-weight: 500;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    
    .alert-success {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1), rgba(5, 150, 105, 0.1));
        border: 1px solid var(--success-color);
        color: var(--success-color);
    }
    
    .alert-error {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.1), rgba(220, 38, 38, 0.1));
        border: 1px solid var(--error-color);
        color: var(--error-color);
    }
    
    .alert-warning {
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.1), rgba(217, 119, 6, 0.1));
        border: 1px solid var(--warning-color);
        color: var(--warning-color);
    }
    
    /* Tablas mejoradas */
    .dataframe {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: var(--shadow-md);
        border: 1px solid var(--border-color);
    }
    
    .dataframe thead tr {
        background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
        color: white;
    }
    
    .dataframe tbody tr:nth-child(even) {
        background-color: var(--background-light);
    }
    
    .dataframe tbody tr:hover {
        background-color: rgba(59, 130, 246, 0.05);
    }
    
    /* Animaciones de entrada */
    .fade-in {
        animation: fadeIn 0.6s ease-out;
    }
    
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .slide-in {
        animation: slideIn 0.5s ease-out;
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(-30px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .block-container {
            padding: 1rem 0.5rem;
        }
        
        .metric-card {
            padding: 1rem;
        }
        
        .metric-value {
            font-size: 2rem;
        }
        
        .product-card {
            padding: 1rem;
        }
    }
    </style>
    """, unsafe_allow_html=True)

# Funciones de utilidad
def format_currency(amount: float) -> str:
    """Formatea un monto como moneda"""
    return f"${amount:,.2f}"

def format_date(date_str: str) -> str:
    """Formatea una fecha para mostrar"""
    try:
        dt = datetime.fromisoformat(date_str)
        return dt.strftime("%d/%m/%Y %H:%M")
    except:
        return date_str

def get_stock_status_icon(quantity: int) -> str:
    """Retorna icono según el estado del stock"""
    if quantity == 0:
        return "🔴"
    elif quantity < 10:
        return "🟡"
    elif quantity < 50:
        return "🟢"
    else:
        return "🔵"

def show_alert(message: str, alert_type: str = "success"):
    """Muestra una alerta con estilo personalizado"""
    icon_map = {
        "success": "✅",
        "error": "❌",
        "warning": "⚠️",
        "info": "ℹ️"
    }
    
    icon = icon_map.get(alert_type, "ℹ️")
    st.markdown(f"""
    <div class="alert alert-{alert_type} fade-in">
        <span style="font-size: 1.2rem;">{icon}</span>
        <span>{message}</span>
    </div>
    """, unsafe_allow_html=True)

def create_metric_card(title: str, value: str, icon: str, description: str = ""):
    """Crea una tarjeta de métrica moderna"""
    return f"""
    <div class="metric-card fade-in">
        <div class="metric-icon">{icon}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-label">{title}</div>
        {f'<div style="color: var(--text-secondary); font-size: 0.75rem; margin-top: 0.5rem;">{description}</div>' if description else ''}
    </div>
    """

def show_product_card(product: Product, show_actions: bool = True) -> dict:
    """Muestra una tarjeta de producto moderna"""
    stock_icon = get_stock_status_icon(product.quantity)
    
    # Determinar color del indicador de stock
    stock_color = "#ef4444" if product.quantity == 0 else "#f59e0b" if product.quantity < 10 else "#10b981"
    
    st.markdown(f"""
    <div class="product-card slide-in">
        <div class="product-header">
            <h3 class="product-title">{product.name}</h3>
            <span class="stock-indicator" style="color: {stock_color};">{stock_icon}</span>
        </div>
        
        <p class="product-description">
            {product.description if product.description else 'Sin descripción disponible'}
        </p>
        
        <div class="product-tags">
            <span class="tag tag-price">
                💰 {format_currency(product.price)}
            </span>
            <span class="tag tag-quantity">
                📦 {product.quantity} unidades
            </span>
            <span class="tag tag-category">
                🏷️ {product.category}
            </span>
        </div>
        
        <div style="font-size: 0.75rem; color: var(--text-secondary); margin-top: 1rem;">
            Creado: {format_date(product.created_at) if product.created_at else 'N/A'}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    actions = {}
    if show_actions:
        col1, col2, col3 = st.columns(3)
        with col1:
            actions['edit'] = st.button("✏️ Editar", key=f"edit_{product.id}", use_container_width=True)
        with col2:
            actions['delete'] = st.button("🗑️ Eliminar", key=f"delete_{product.id}", use_container_width=True)
        with col3:
            actions['view'] = st.button("👁️ Ver Detalles", key=f"view_{product.id}", use_container_width=True)
    
    return actions

# Inicializar estado de sesión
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

# Inicializar base de datos
@st.cache_resource
def init_database():
    return ProductDatabase()

# Páginas de la aplicación
def show_dashboard():
    """Dashboard principal con estadísticas y métricas"""
    st.markdown('<h1 class="fade-in">📊 Dashboard - Sistema de Gestión de Productos</h1>', unsafe_allow_html=True)
    
    try:
        db = init_database()
        stats = db.get_stats()
        
        # Métricas principales en grid
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(create_metric_card(
                "Total Productos", 
                str(stats['total_products']), 
                "📦",
                "Productos registrados"
            ), unsafe_allow_html=True)
        
        with col2:
            st.markdown(create_metric_card(
                "Valor Total", 
                format_currency(stats['total_value']), 
                "💰",
                "Valor del inventario"
            ), unsafe_allow_html=True)
        
        with col3:
            st.markdown(create_metric_card(
                "Stock Bajo", 
                str(stats['low_stock']), 
                "⚠️",
                "Productos < 10 unidades"
            ), unsafe_allow_html=True)
        
        with col4:
            st.markdown(create_metric_card(
                "Categorías", 
                str(stats['categories_count']), 
                "🏷️",
                "Categorías únicas"
            ), unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Productos recientes
        st.markdown('<h2 class="slide-in">📋 Productos Recientes</h2>', unsafe_allow_html=True)
        
        products = db.get_all_products()
        
        if products:
            # Mostrar los últimos 6 productos
            recent_products = products[:6]
            
            # Organizar en dos columnas
            col1, col2 = st.columns(2)
            
            for i, product in enumerate(recent_products):
                with col1 if i % 2 == 0 else col2:
                    show_product_card(product, show_actions=False)
        else:
            st.markdown("""
            <div style="text-align: center; padding: 3rem; background: var(--background-card); border-radius: 16px; margin: 2rem 0;">
                <div style="font-size: 4rem; margin-bottom: 1rem;">📦</div>
                <h3 style="color: var(--text-secondary); margin-bottom: 1rem;">No hay productos registrados</h3>
                <p style="color: var(--text-secondary);">¡Comienza agregando tu primer producto para gestionar tu inventario!</p>
            </div>
            """, unsafe_allow_html=True)
            
    except Exception as e:
        show_alert(f"Error al cargar el dashboard: {e}", "error")

def show_products_list():
    """Lista completa de productos con filtros"""
    st.markdown('<h1 class="fade-in">📋 Gestión de Productos</h1>', unsafe_allow_html=True)
    
    try:
        db = init_database()
        
        # Panel de filtros
        st.markdown('<div class="slide-in">', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            search_query = st.text_input(
                "🔍 Buscar productos", 
                placeholder="Buscar por nombre, categoría o descripción...",
                help="Busca productos por cualquier campo"
            )
        
        with col2:
            categories = ["Todas las categorías"] + db.get_categories()
            selected_category = st.selectbox("🏷️ Categoría", categories)
        
        with col3:
            sort_options = ["Más recientes", "Nombre A-Z", "Precio mayor", "Stock mayor"]
            sort_by = st.selectbox("📊 Ordenar por", sort_options)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Obtener y filtrar productos
        if search_query:
            products = db.search_products(search_query)
        else:
            products = db.get_all_products()
        
        if selected_category != "Todas las categorías":
            products = [p for p in products if p.category == selected_category]
        
        # Ordenar productos
        if sort_by == "Nombre A-Z":
            products.sort(key=lambda x: x.name.lower())
        elif sort_by == "Precio mayor":
            products.sort(key=lambda x: x.price, reverse=True)
        elif sort_by == "Stock mayor":
            products.sort(key=lambda x: x.quantity, reverse=True)
        # "Más recientes" ya viene ordenado por defecto
        
        # Mostrar resultados
        if products:
            st.markdown(f"""
            <div class="fade-in" style="margin: 2rem 0 1rem 0;">
                <h3 style="color: var(--accent-color);">
                    📦 {len(products)} producto(s) encontrado(s)
                </h3>
            </div>
            """, unsafe_allow_html=True)
            
            # Grid de productos
            for i in range(0, len(products), 2):
                col1, col2 = st.columns(2)
                
                # Producto en columna izquierda
                with col1:
                    if i < len(products):
                        actions = show_product_card(products[i])
                        handle_product_actions(products[i], actions)
                
                # Producto en columna derecha
                with col2:
                    if i + 1 < len(products):
                        actions = show_product_card(products[i + 1])
                        handle_product_actions(products[i + 1], actions)
        else:
            st.markdown("""
            <div style="text-align: center; padding: 3rem; background: var(--background-card); border-radius: 16px; margin: 2rem 0;">
                <div style="font-size: 4rem; margin-bottom: 1rem;">🔍</div>
                <h3 style="color: var(--text-secondary); margin-bottom: 1rem;">No se encontraron productos</h3>
                <p style="color: var(--text-secondary);">Intenta ajustar los filtros de búsqueda o agrega nuevos productos.</p>
            </div>
            """, unsafe_allow_html=True)
            
    except Exception as e:
        show_alert(f"Error al cargar productos: {e}", "error")

def handle_product_actions(product: Product, actions: dict):
    """Maneja las acciones de los botones de producto"""
    if actions.get('edit'):
        st.session_state.current_page = 'edit_product'
        st.session_state.selected_product = product
        st.rerun()
    
    if actions.get('delete'):
        st.session_state.show_delete_confirmation = True
        st.session_state.product_to_delete = product
        st.rerun()
    
    if actions.get('view'):
        st.session_state.current_page = 'view_product'
        st.session_state.selected_product = product
        st.rerun()

def show_add_product():
    """Formulario para agregar nuevo producto"""
    st.markdown('<h1 class="fade-in">➕ Agregar Nuevo Producto</h1>', unsafe_allow_html=True)
    
    with st.form("add_product_form", clear_on_submit=True):
        st.markdown('<div class="slide-in">', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input(
                "📝 Nombre del Producto *", 
                max_chars=100,
                help="Nombre único del producto"
            )
            price = st.number_input(
                "💰 Precio *", 
                min_value=0.0, 
                step=0.01,
                format="%.2f",
                help="Precio unitario del producto"
            )
            category = st.text_input(
                "🏷️ Categoría *", 
                max_chars=50,
                help="Categoría o tipo de producto"
            )
        
        with col2:
            description = st.text_area(
                "📄 Descripción", 
                max_chars=500, 
                height=100,
                help="Descripción detallada del producto (opcional)"
            )
            quantity = st.number_input(
                "📦 Cantidad en Stock *", 
                min_value=0, 
                step=1,
                help="Cantidad disponible en inventario"
            )
        
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            submit_button = st.form_submit_button("✅ Crear Producto", use_container_width=True)
        
        with col2:
            clear_button = st.form_submit_button("🔄 Limpiar Formulario", use_container_width=True)
        
        if submit_button:
            if not name.strip():
                show_alert("El nombre del producto es obligatorio", "error")
            elif not category.strip():
                show_alert("La categoría es obligatoria", "error")
            elif price <= 0:
                show_alert("El precio debe ser mayor a cero", "error")
            else:
                try:
                    db = init_database()
                    product = Product(
                        name=name.strip(),
                        description=description.strip(),
                        price=float(price),
                        quantity=int(quantity),
                        category=category.strip()
                    )
                    
                    success, message, product_id = db.create_product(product)
                    
                    if success:
                        show_alert(f"✅ {message} (ID: {product_id})", "success")
                        st.balloons()
                        
                        # Botón para ir a la lista
                        if st.button("📋 Ver en Lista de Productos"):
                            st.session_state.current_page = 'products_list'
                            st.rerun()
                    else:
                        show_alert(message, "error")
                        
                except Exception as e:
                    show_alert(f"Error inesperado: {e}", "error")
        
        if clear_button:
            st.rerun()

def show_edit_product():
    """Formulario para editar producto existente"""
    if not st.session_state.selected_product:
        show_alert("No se ha seleccionado ningún producto para editar", "error")
        return
    
    product = st.session_state.selected_product
    st.markdown(f'<h1 class="fade-in">✏️ Editar: {product.name}</h1>', unsafe_allow_html=True)
    
    with st.form("edit_product_form"):
        st.markdown('<div class="slide-in">', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("📝 Nombre del Producto *", value=product.name, max_chars=100)
            price = st.number_input("💰 Precio *", value=float(product.price), min_value=0.0, step=0.01, format="%.2f")
            category = st.text_input("🏷️ Categoría *", value=product.category, max_chars=50)
        
        with col2:
            description = st.text_area("📄 Descripción", value=product.description, max_chars=500, height=100)
            quantity = st.number_input("📦 Cantidad *", value=int(product.quantity), min_value=0, step=1)
        
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            submit_button = st.form_submit_button("💾 Actualizar Producto", use_container_width=True)
        
        with col2:
            cancel_button = st.form_submit_button("❌ Cancelar", use_container_width=True)
        
        if submit_button:
            if not name.strip() or not category.strip():
                show_alert("Nombre y categoría son obligatorios", "error")
            else:
                try:
                    db = init_database()
                    updated_product = Product(
                        id=product.id,
                        name=name.strip(),
                        description=description.strip(),
                        price=float(price),
                        quantity=int(quantity),
                        category=category.strip(),
                        created_at=product.created_at
                    )
                    
                    success, message = db.update_product(updated_product)
                    
                    if success:
                        show_alert(message, "success")
                        st.session_state.selected_product = None
                        st.session_state.current_page = 'products_list'
                        st.rerun()
                    else:
                        show_alert(message, "error")
                        
                except Exception as e:
                    show_alert(f"Error inesperado: {e}", "error")
        
        if cancel_button:
            st.session_state.selected_product = None
            st.session_state.current_page = 'products_list'
            st.rerun()

def show_view_product():
    """Vista detallada de un producto"""
    if not st.session_state.selected_product:
        show_alert("No se ha seleccionado ningún producto", "error")
        return
    
    product = st.session_state.selected_product
    stock_icon = get_stock_status_icon(product.quantity)
    
    st.markdown(f'<h1 class="fade-in">👁️ Detalles del Producto</h1>', unsafe_allow_html=True)
    
    # Card detallada del producto
    st.markdown(f"""
    <div class="product-card fade-in" style="margin: 2rem 0;">
        <div style="text-align: center; margin-bottom: 2rem;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">{stock_icon}</div>
            <h2 style="margin: 0; color: var(--primary-color);">{product.name}</h2>
            <p style="color: var(--text-secondary); margin: 0.5rem 0;">ID: #{product.id}</p>
        </div>
        
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-bottom: 2rem;">
            <div>
                <h4 style="color: var(--accent-color); margin-bottom: 1rem; display: flex; align-items: center; gap: 0.5rem;">
                    📄 Descripción
                </h4>
                <div style="background: var(--background-light); padding: 1rem; border-radius: 8px; min-height: 60px;">
                    {product.description if product.description else '<em style="color: var(--text-secondary);">Sin descripción disponible</em>'}
                </div>
                
                <h4 style="color: var(--accent-color); margin: 1.5rem 0 1rem 0; display: flex; align-items: center; gap: 0.5rem;">
                    🏷️ Categoría
                </h4>
                <div class="tag tag-category" style="display: inline-block;">
                    {product.category}
                </div>
            </div>
            
            <div>
                <h4 style="color: var(--accent-color); margin-bottom: 1rem; display: flex; align-items: center; gap: 0.5rem;">
                    💰 Precio Unitario
                </h4>
                <div style="font-size: 2rem; font-weight: bold; color: var(--success-color); margin-bottom: 1.5rem;">
                    {format_currency(product.price)}
                </div>
                
                <h4 style="color: var(--accent-color); margin-bottom: 1rem; display: flex; align-items: center; gap: 0.5rem;">
                    📦 Stock Disponible
                </h4>
                <div style="font-size: 2rem; font-weight: bold; color: var(--accent-color);">
                    {product.quantity} unidades
                </div>
                
                <div style="margin-top: 1rem;">
                    <div class="tag tag-quantity">
                        Valor total: {format_currency(product.price * product.quantity)}
                    </div>
                </div>
            </div>
        </div>
        
        <div style="border-top: 1px solid var(--border-color); padding-top: 1.5rem;">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem;">
                <div>
                    <h4 style="color: var(--accent-color); margin-bottom: 0.5rem;">📅 Fecha de Creación</h4>
                    <p style="color: var(--text-secondary); margin: 0;">
                        {format_date(product.created_at) if product.created_at else 'No disponible'}
                    </p>
                </div>
                
                <div>
                    <h4 style="color: var(--accent-color); margin-bottom: 0.5rem;">🔄 Última Actualización</h4>
                    <p style="color: var(--text-secondary); margin: 0;">
                        {format_date(product.updated_at) if product.updated_at else 'No disponible'}
                    </p>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Botones de acción
    st.markdown('<div class="slide-in">', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("✏️ Editar Producto", use_container_width=True):
            st.session_state.current_page = 'edit_product'
            st.rerun()
    
    with col2:
        if st.button("🗑️ Eliminar Producto", use_container_width=True):
            st.session_state.show_delete_confirmation = True
            st.session_state.product_to_delete = product
            st.rerun()
    
    with col3:
        if st.button("📋 Ver Lista Completa", use_container_width=True):
            st.session_state.selected_product = None
            st.session_state.current_page = 'products_list'
            st.rerun()
    
    with col4:
        if st.button("🏠 Ir al Dashboard", use_container_width=True):
            st.session_state.selected_product = None
            st.session_state.current_page = 'dashboard'
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_delete_confirmation():
    """Modal de confirmación para eliminar producto"""
    if not st.session_state.product_to_delete:
        return
    
    product = st.session_state.product_to_delete
    
    st.markdown("""
    <div style="background: var(--background-card); padding: 2rem; border-radius: 16px; border: 2px solid var(--error-color); margin: 2rem 0;">
        <div style="text-align: center; margin-bottom: 2rem;">
            <div style="font-size: 4rem; color: var(--error-color); margin-bottom: 1rem;">⚠️</div>
            <h2 style="color: var(--error-color); margin: 0;">Confirmar Eliminación</h2>
        </div>
    """, unsafe_allow_html=True)
    
    st.warning(f"¿Estás seguro de que deseas eliminar el producto **{product.name}**?")
    st.error("**Esta acción no se puede deshacer y eliminará permanentemente:**")
    
    st.markdown(f"""
    <ul style="color: var(--text-secondary); margin: 1rem 0;">
        <li>📝 Nombre: {product.name}</li>
        <li>🏷️ Categoría: {product.category}</li>
        <li>💰 Precio: {format_currency(product.price)}</li>
        <li>📦 Stock: {product.quantity} unidades</li>
    </ul>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        if st.button("🗑️ Sí, Eliminar", use_container_width=True, type="primary"):
            try:
                db = init_database()
                success, message = db.delete_product(product.id)
                if success:
                    show_alert(message, "success")
                    st.session_state.show_delete_confirmation = False
                    st.session_state.product_to_delete = None
                    st.session_state.selected_product = None
                    st.session_state.current_page = 'products_list'
                    st.rerun()
                else:
                    show_alert(message, "error")
            except Exception as e:
                show_alert(f"Error al eliminar: {e}", "error")
    
    with col2:
        if st.button("❌ Cancelar", use_container_width=True):
            st.session_state.show_delete_confirmation = False
            st.session_state.product_to_delete = None
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def main():
    """Función principal de la aplicación"""
    # Aplicar estilos CSS
    apply_custom_css()
    
    # Inicializar estado
    initialize_session_state()
    
    # Sidebar para navegación
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-content">
            <div class="sidebar-title">
                <div style="font-size: 3rem; margin-bottom: 0.5rem;">📦</div>
                <h2 style="margin: 0; color: white;">Sistema CRUD</h2>
                <p style="color: #cbd5e1; margin: 0.5rem 0 0 0;">Gestión de Productos</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Menú de navegación
        menu_options = {
            "🏠 Dashboard": "dashboard",
            "📋 Lista de Productos": "products_list", 
            "➕ Agregar Producto": "add_product"
        }
        
        for label, page in menu_options.items():
            if st.button(label, use_container_width=True):
                st.session_state.current_page = page
                st.session_state.selected_product = None
                st.session_state.show_delete_confirmation = False
                st.rerun()
        
        # Estadísticas en sidebar
        try:
            db = init_database()
            stats = db.get_stats()
            
            st.markdown(f"""
            <div class="sidebar-stats">
                <h4 style="color: white; text-align: center; margin-bottom: 1rem;">📊 Resumen Rápido</h4>
                <div style="color: #cbd5e1; text-align: center;">
                    <p style="margin: 0.5rem 0;"><strong>🎯 {stats['total_products']}</strong> productos</p>
                    <p style="margin: 0.5rem 0;"><strong>💰 {format_currency(stats['total_value'])}</strong> valor total</p>
                    <p style="margin: 0.5rem 0;"><strong>⚠️ {stats['low_stock']}</strong> stock bajo</p>
                    <p style="margin: 0.5rem 0;"><strong>🏷️ {stats['categories_count']}</strong> categorías</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
        except:
            pass
        
        st.markdown("---")
        
        # Información del sistema
        st.markdown("""
        <div style="color: #94a3b8; font-size: 0.75rem; text-align: center;">
            <p>Sistema CRUD v1.0</p>
            <p>Desarrollado con Streamlit</p>
            <p>Base de datos SQLite</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Contenido principal basado en la página actual
    if st.session_state.show_delete_confirmation:
        show_delete_confirmation()
    elif st.session_state.current_page == "dashboard":
        show_dashboard()
    elif st.session_state.current_page == "products_list":
        show_products_list()
    elif st.session_state.current_page == "add_product":
        show_add_product()
    elif st.session_state.current_page == "edit_product":
        show_edit_product()
    elif st.session_state.current_page == "view_product":
        show_view_product()

if __name__ == "__main__":
    main()