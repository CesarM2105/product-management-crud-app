# 🛍️ Sistema CRUD de Gestión de Productos

Un sistema completo de gestión de inventario desarrollado en Python con Streamlit, diseñado para manejar productos de esoterismo y artículos espirituales.

## 🚀 Características

- ✅ **CRUD Completo**: Crear, leer, actualizar y eliminar productos
- 📊 **Dashboard en Tiempo Real**: Métricas y estadísticas del inventario
- 🔍 **Búsqueda Avanzada**: Filtros por categoría, nombre y descripción
- 💾 **Base de Datos SQLite**: Almacenamiento local persistente
- 🎨 **Interfaz Moderna**: Diseño minimalista con iconos dinámicos
- 📱 **Responsive**: Adaptable a diferentes tamaños de pantalla

## 📦 Datos Incluidos

El sistema viene pre-poblado con **40 productos de esoterismo**:
- Cristales y Gemas (Cuarzo Rosa, Amatista, Obsidiana)
- Cartas y Oráculos (Tarot Rider-Waite, Runas Vikingas)
- Velas y Aromaterapia (Lavanda, Protección)
- Inciensos y Sahumerios (Palo Santo, Sándalo)
- Aceites Esenciales (Mirra, Rosas)
- Instrumentos Sonoros (Cuencos Tibetanos)
- Y muchos más...

## 🛠️ Instalación y Configuración

### Prerrequisitos
- Python 3.7 o superior
- pip (gestor de paquetes de Python)

### Opción 1: Clonar desde GitHub

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/sistema-crud-productos.git
cd sistema-crud-productos

# 2. Crear entorno virtual (recomendado)
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la aplicación
streamlit run app.py
```

### Opción 2: Desde Visual Studio Code

```bash
# 1. Abrir VS Code en el directorio del proyecto
code .

# 2. Abrir terminal integrada (Ctrl+`)
# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar aplicación
streamlit run app.py
```

### Opción 3: Configuración Manual

```bash
# 1. Crear directorio del proyecto
mkdir sistema-crud-productos
cd sistema-crud-productos

# 2. Copiar todos los archivos del proyecto
# 3. Instalar dependencias
pip install streamlit pandas sqlite3

# 4. Ejecutar
streamlit run app.py
```

## 📁 Estructura del Proyecto

```
sistema-crud-productos/
├── app.py                 # Aplicación principal Streamlit
├── models.py             # Modelos de datos y validación
├── database.py           # Operaciones de base de datos SQLite
├── utils.py              # Utilidades y estilos CSS
├── requirements.txt      # Dependencias del proyecto
├── add_sample_data.py    # Script para poblar datos de muestra
├── verify_data.py        # Script de verificación de datos
├── products.db           # Base de datos SQLite (se crea automáticamente)
└── README.md             # Este archivo
```

## 🎯 Uso del Sistema

### Dashboard Principal
- **Métricas en tiempo real**: Total de productos, valor del inventario, categorías
- **Gráficos interactivos**: Distribución por categorías y rangos de precios
- **Indicadores de stock**: Productos con stock bajo

### Gestión de Productos
1. **Ver Productos**: Lista completa con paginación
2. **Buscar**: Por nombre, categoría o descripción
3. **Filtrar**: Por categoría específica
4. **Agregar**: Formulario completo con validación
5. **Editar**: Modificar productos existentes
6. **Eliminar**: Con confirmación de seguridad

### Funcionalidades Avanzadas
- **Validación de datos**: Precios positivos, stock no negativo
- **Fechas automáticas**: Creación y actualización
- **Interfaz intuitiva**: Iconos y colores significativos
- **Mensajes informativos**: Confirmaciones y errores claros

## 🔧 Comandos Útiles

```bash
# Ejecutar aplicación
streamlit run app.py

# Ejecutar en puerto específico
streamlit run app.py --server.port 8501

# Poblar base de datos con productos de muestra
python add_sample_data.py

# Verificar datos en la base de datos
python verify_data.py

# Instalar nueva dependencia
pip install nombre-paquete
pip freeze > requirements.txt
```

## 📊 Métricas del Sistema

- **40 productos** en base de datos
- **$31,234.94** valor total del inventario
- **14 categorías** diferentes
- **Stock**: 12-156 unidades por producto
- **Rango de precios**: $7.25 - $89.99

## 🌐 Despliegue

### Local
```bash
streamlit run app.py
# Acceder en: http://localhost:8501
```

### Streamlit Cloud
1. Subir código a GitHub
2. Conectar repositorio en share.streamlit.io
3. Desplegar automáticamente

### Heroku
```bash
# Crear Procfile
echo "web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0" > Procfile

# Desplegar
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

## 🛡️ Seguridad y Mejores Prácticas

- ✅ Validación de entrada de datos
- ✅ Transacciones de base de datos seguras
- ✅ Manejo de errores robusto
- ✅ Confirmaciones para operaciones críticas
- ✅ Backup automático de base de datos

## 🔄 Próximas Mejoras

- [ ] Autenticación de usuarios
- [ ] Exportación a CSV/Excel
- [ ] Carga de imágenes de productos
- [ ] Sistema de ventas y facturación
- [ ] Reportes avanzados
- [ ] API REST
- [ ] Notificaciones de stock bajo
- [ ] Códigos de barras

## 🤝 Contribuir

1. Fork el proyecto
2. Crear rama para nueva funcionalidad (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

## 👨‍💻 Autor

Desarrollado por **Alex** - Sistema CRUD de Gestión de Productos

## 📞 Soporte

Si tienes preguntas o necesitas ayuda:
- Crear un issue en GitHub
- Contactar al desarrollador
- Revisar la documentación

---

⭐ **¡Si te gusta este proyecto, dale una estrella en GitHub!** ⭐
