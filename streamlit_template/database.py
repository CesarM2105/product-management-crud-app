import sqlite3
import os
from typing import List, Optional, Tuple
from datetime import datetime
from models import Product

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
                
                # Crear índices para mejor rendimiento
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_name ON products(name)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON products(category)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_price ON products(price)')
                
                conn.commit()
        except sqlite3.Error as e:
            raise Exception(f"Error al inicializar la base de datos: {e}")
    
    def create_product(self, product: Product) -> Tuple[bool, str, Optional[int]]:
        """Crea un nuevo producto"""
        try:
            # Validar producto
            is_valid, error_msg = product.validate()
            if not is_valid:
                return False, error_msg, None
            
            # Verificar si ya existe un producto con el mismo nombre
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
            # Validar producto
            is_valid, error_msg = product.validate()
            if not is_valid:
                return False, error_msg
            
            # Verificar si el producto existe
            existing_product = self.get_product_by_id(product.id)
            if not existing_product:
                return False, "El producto no existe"
            
            # Verificar si el nuevo nombre ya existe (excluyendo el producto actual)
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
                
                # Total de productos
                cursor.execute('SELECT COUNT(*) FROM products')
                total_products = cursor.fetchone()[0]
                
                # Valor total del inventario
                cursor.execute('SELECT SUM(price * quantity) FROM products')
                total_value = cursor.fetchone()[0] or 0
                
                # Productos con stock bajo (menos de 10)
                cursor.execute('SELECT COUNT(*) FROM products WHERE quantity < 10')
                low_stock = cursor.fetchone()[0]
                
                # Categorías únicas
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