from dataclasses import dataclass
from typing import Optional
import re
from datetime import datetime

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
        
        # Validar nombre
        if not self.name or len(self.name.strip()) < 2:
            errors.append("El nombre debe tener al menos 2 caracteres")
        elif len(self.name) > 100:
            errors.append("El nombre no puede exceder 100 caracteres")
        
        # Validar descripción
        if len(self.description) > 500:
            errors.append("La descripción no puede exceder 500 caracteres")
        
        # Validar precio
        if self.price < 0:
            errors.append("El precio no puede ser negativo")
        elif self.price > 999999.99:
            errors.append("El precio no puede exceder $999,999.99")
        
        # Validar cantidad
        if self.quantity < 0:
            errors.append("La cantidad no puede ser negativa")
        elif self.quantity > 999999:
            errors.append("La cantidad no puede exceder 999,999 unidades")
        
        # Validar categoría
        if not self.category or len(self.category.strip()) < 2:
            errors.append("La categoría debe tener al menos 2 caracteres")
        elif len(self.category) > 50:
            errors.append("La categoría no puede exceder 50 caracteres")
        
        return len(errors) == 0, "; ".join(errors)

    def to_dict(self) -> dict:
        """Convierte el producto a diccionario"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'quantity': self.quantity,
            'category': self.category,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Product':
        """Crea un producto desde un diccionario"""
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            description=data.get('description', ''),
            price=float(data.get('price', 0)),
            quantity=int(data.get('quantity', 0)),
            category=data.get('category', ''),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

class ProductValidator:
    """Clase para validaciones adicionales"""
    
    @staticmethod
    def is_valid_price(price_str: str) -> tuple[bool, float]:
        """Valida y convierte string de precio a float"""
        try:
            price = float(price_str.replace(',', '.'))
            return True, price
        except ValueError:
            return False, 0.0
    
    @staticmethod
    def is_valid_quantity(quantity_str: str) -> tuple[bool, int]:
        """Valida y convierte string de cantidad a int"""
        try:
            quantity = int(quantity_str)
            return True, quantity
        except ValueError:
            return False, 0
    
    @staticmethod
    def sanitize_string(text: str) -> str:
        """Limpia y sanitiza strings"""
        return text.strip().title() if text else ""