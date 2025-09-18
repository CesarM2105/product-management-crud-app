import sqlite3
from datetime import datetime

def add_sample_products():
    """Agrega productos de esoterismo como datos de muestra"""
    
    # Conectar a la base de datos
    conn = sqlite3.connect('products.db')
    cursor = conn.cursor()
    
    # Crear tabla si no existe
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
    
    # Productos de esoterismo
    productos_esotericos = [
        {
            'name': 'Cristal de Cuarzo Rosa',
            'description': 'Cristal natural para el amor y la sanación emocional. Ideal para meditación y equilibrio energético.',
            'price': 25.99,
            'quantity': 45,
            'category': 'Cristales'
        },
        {
            'name': 'Baraja Tarot Rider-Waite',
            'description': 'Baraja clásica de 78 cartas para lectura del tarot. Incluye manual de interpretación en español.',
            'price': 32.50,
            'quantity': 28,
            'category': 'Tarot'
        },
        {
            'name': 'Vela Aromática de Lavanda',
            'description': 'Vela artesanal con aceites esenciales de lavanda para relajación y purificación energética.',
            'price': 15.75,
            'quantity': 67,
            'category': 'Velas'
        },
        {
            'name': 'Péndulo de Amatista',
            'description': 'Péndulo de amatista natural con cadena de plata. Perfecto para radiestesia y consultas espirituales.',
            'price': 42.00,
            'quantity': 18,
            'category': 'Péndulos'
        },
        {
            'name': 'Incienso Palo Santo',
            'description': 'Pack de 10 varillas de Palo Santo peruano para limpieza energética y meditación profunda.',
            'price': 18.90,
            'quantity': 89,
            'category': 'Inciensos'
        },
        {
            'name': 'Runa Set Completo',
            'description': 'Juego completo de 25 runas de madera grabadas a mano con bolsa de terciopelo incluida.',
            'price': 35.80,
            'quantity': 22,
            'category': 'Runas'
        },
        {
            'name': 'Bola de Cristal 8cm',
            'description': 'Esfera de cristal de roca natural de 8cm de diámetro con base de madera tallada.',
            'price': 85.00,
            'quantity': 12,
            'category': 'Cristales'
        },
        {
            'name': 'Aceite Esencial Sándalo',
            'description': 'Aceite esencial puro de sándalo 10ml. Ideal para rituales de protección y meditación.',
            'price': 28.60,
            'quantity': 34,
            'category': 'Aceites'
        },
        {
            'name': 'Dreamcatcher Tradicional',
            'description': 'Atrapasueños artesanal de 15cm con plumas naturales y cuentas de madera.',
            'price': 22.40,
            'quantity': 41,
            'category': 'Amuletos'
        },
        {
            'name': 'Libro "Magia Blanca Práctica"',
            'description': 'Guía completa de 300 páginas sobre rituales de magia blanca, protección y sanación.',
            'price': 39.95,
            'quantity': 26,
            'category': 'Libros'
        },
        {
            'name': 'Cuenco Tibetano 12cm',
            'description': 'Cuenco tibetano de bronce con mazo incluido. Produce sonidos sanadores para meditación.',
            'price': 65.50,
            'quantity': 15,
            'category': 'Instrumentos'
        },
        {
            'name': 'Sal del Himalaya Rosa',
            'description': 'Sal rosa del Himalaya 500g para baños de purificación y limpieza energética.',
            'price': 12.30,
            'quantity': 78,
            'category': 'Sales'
        },
        {
            'name': 'Collar Chakras 7 Piedras',
            'description': 'Collar con 7 piedras naturales representando los chakras principales. Ajustable.',
            'price': 45.20,
            'quantity': 31,
            'category': 'Joyería'
        },
        {
            'name': 'Vela Negra Protección',
            'description': 'Vela negra ritual de 20cm para rituales de protección y absorción de energías negativas.',
            'price': 8.95,
            'quantity': 95,
            'category': 'Velas'
        },
        {
            'name': 'Cristal Obsidiana Negra',
            'description': 'Piedra de obsidiana negra pulida de 5cm. Excelente para protección y enraizamiento.',
            'price': 16.75,
            'quantity': 52,
            'category': 'Cristales'
        },
        {
            'name': 'Tarot Marsella Clásico',
            'description': 'Baraja tradicional del Tarot de Marsella con cartas de alta calidad y caja rígida.',
            'price': 29.80,
            'quantity': 19,
            'category': 'Tarot'
        },
        {
            'name': 'Sahumerio Ruda y Romero',
            'description': 'Pack de 12 sahumerios naturales de ruda y romero para limpieza de espacios.',
            'price': 14.50,
            'quantity': 63,
            'category': 'Inciensos'
        },
        {
            'name': 'Amuleto Ojo Turco',
            'description': 'Amuleto tradicional turco de cristal azul de 3cm para protección contra mal de ojo.',
            'price': 11.20,
            'quantity': 87,
            'category': 'Amuletos'
        },
        {
            'name': 'Pirámide Orgonita',
            'description': 'Pirámide de orgonita de 6cm con cuarzo y metales. Neutraliza energías electromagnéticas.',
            'price': 38.90,
            'quantity': 24,
            'category': 'Orgonitas'
        },
        {
            'name': 'Agua de Florida Original',
            'description': 'Agua de Florida auténtica 270ml para limpiezas espirituales y rituales de purificación.',
            'price': 21.60,
            'quantity': 36,
            'category': 'Aguas'
        }
    ]
    
    current_time = datetime.now().isoformat()
    
    # Insertar productos
    for producto in productos_esotericos:
        cursor.execute('''
            INSERT INTO products (name, description, price, quantity, category, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            producto['name'],
            producto['description'],
            producto['price'],
            producto['quantity'],
            producto['category'],
            current_time,
            current_time
        ))
    
    conn.commit()
    conn.close()
    
    print(f"✅ Se agregaron {len(productos_esotericos)} productos de esoterismo exitosamente!")
    print("📊 Categorías agregadas:")
    categorias = list(set([p['category'] for p in productos_esotericos]))
    for categoria in sorted(categorias):
        count = len([p for p in productos_esotericos if p['category'] == categoria])
        print(f"   🏷️ {categoria}: {count} productos")

if __name__ == "__main__":
    add_sample_products()