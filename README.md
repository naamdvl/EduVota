# 🗳️ Sistema de Votaciones Escolares

<div align="center">
  <img src="static/images/Logo/logo_feyalegria.png" alt="Logo Fe y Alegría" width="200"/>
</div>

## 📋 Descripción

Sistema web desarrollado en **Flask** para gestionar procesos de votación en entornos escolares. La aplicación permite a los administradores gestionar candidatos, partidos políticos y visualizar resultados en tiempo real, mientras que los votantes pueden acceder a un panel seguro para emitir su voto.

## ✨ Características

- 🔐 **Autenticación segura** con contraseñas hasheadas usando bcrypt
- 👥 **Gestión de candidatos** - Crear, editar y eliminar candidatos con imágenes
- 🎭 **Gestión de partidos** - Administrar partidos políticos
- 🗳️ **Sistema de votación** - Interfaz intuitiva para votantes
- 📊 **Dashboard de resultados** - Visualización de resultados en tiempo real
- 📱 **Diseño responsivo** - Interfaz adaptada con Tailwind CSS
- 💾 **Base de datos MySQL** - Almacenamiento seguro de datos

## 🛠️ Tecnologías

- **Backend**: Flask (Python)
- **Frontend**: HTML, Tailwind CSS, JavaScript
- **Base de datos**: MySQL
- **Autenticación**: bcrypt
- **Otros**: Pillow (procesamiento de imágenes)

## 📦 Requisitos Previos

- Python 3.8 o superior
- MySQL Server
- pip (gestor de paquetes de Python)

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/naamdvl/EduVota.git
cd EduVota
```

### 2. Crear un entorno virtual

```bash
python -m venv venv
```

Activar el entorno virtual:

**En Windows:**
```bash
venv\Scripts\activate
```

**En macOS/Linux:**
```bash
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar la base de datos

1. Abre MySQL y crea una base de datos:
```sql
CREATE DATABASE votaciones_escolares;
```

2. Importa el schema SQL:
```bash
mysql -u tu_usuario -p votaciones_escolares < votaciones_escolares.sql
```

3. Actualiza las credenciales en `config/database.py` con tus datos de MySQL:
```python
host='localhost',
user='tu_usuario_mysql',
password='tu_contraseña_mysql',
database='votaciones_escolares'
```

### 5. Ejecutar la aplicación

```bash
python app.py
```

La aplicación estará disponible en `http://localhost:5000`

## 📂 Estructura del Proyecto

```
.
├── app.py                      # Archivo principal de la aplicación
├── config/
│   └── database.py            # Configuración de conexión a BD
├── controllers/
│   ├── auth_controller.py      # Gestión de autenticación
│   ├── admin_controller.py     # Rutas administrativas
│   └── voter_controller.py     # Rutas de votantes
├── models/
│   ├── candidate_model.py      # Modelo de candidatos
│   ├── party_model.py          # Modelo de partidos
│   ├── user_model.py           # Modelo de usuarios
│   └── vote_model.py           # Modelo de votos
├── static/
│   ├── css/
│   │   └── styles.css
│   └── images/
│       ├── candidates/         # Fotos de candidatos
│       └── Logo/               # Logotipos
├── templates/
│   ├── auth/                   # Plantillas de autenticación
│   ├── admin/                  # Plantillas administrativas
│   ├── voter/                  # Plantillas de votantes
│   └── layouts/                # Plantillas base
├── utils/
│   └── image_utils.py          # Utilidades de imágenes
├── requirements.txt            # Dependencias del proyecto
└── votaciones_escolares.sql    # Schema de la base de datos
```

## 👤 Usuarios Predeterminados

El sistema viene con usuarios de prueba. Consulta el archivo de base de datos o la documentación de administración para más detalles.

## 🔑 Funcionalidades Principales

### Administrador
- Gestionar candidatos (crear, editar, eliminar)
- Gestionar partidos políticos
- Visualizar resultados de votación
- Ver estadísticas del sistema

### Votante
- Acceder al panel de votación
- Emitir su voto
- Verificar su identidad de forma segura

## 🐛 Troubleshooting

**Error de conexión a MySQL**: Verifica que MySQL esté corriendo y que las credenciales en `config/database.py` sean correctas.

**Error de dependencias**: Asegúrate de haber activado el entorno virtual y ejecutado `pip install -r requirements.txt`.

**Puerto 5000 en uso**: Puedes cambiar el puerto en `app.py` modificando `app.run(debug=True, port=5001)`

## 📝 Licencia

Este proyecto está bajo licencia MIT.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Para cambios importantes, abre primero un issue para discutir los cambios propuestos.

## 📧 Contacto

Si tienes preguntas o sugerencias, por favor crea un issue en el repositorio.

---

<div align="center">
  Hecho con ❤️ para promover la participación democrática en comunidades escolares
</div>
