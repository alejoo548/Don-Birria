# 📝 Changelog

Todos los cambios notables en este proyecto serán documentados en este archivo.

## [1.0.0] - 2024-11-24

### 🔒 Seguridad
- Migración de credenciales hardcodeadas a variables de entorno
- Implementación de archivo `.env` para configuración sensible
- Creación de `.gitignore` para proteger datos sensibles
- Documentación de mejores prácticas de seguridad

### 📚 Documentación
- README.md completo con instrucciones de instalación
- QUICKSTART.md para inicio rápido
- DEPLOYMENT.md con guías de despliegue
- CONTRIBUTING.md para colaboradores
- SECURITY.md con políticas de seguridad
- Comentarios mejorados en el código

### 🛠️ Configuración
- Archivo `config.py` para centralizar configuración
- `requirements.txt` con todas las dependencias
- Scripts de setup automatizados (setup.bat, run.bat)
- Schema SQL para inicialización de base de datos
- Archivo `.env.example` como plantilla

### ✨ Características Existentes

#### Para Usuarios
- Sistema de registro e inicio de sesión
- Autenticación con Google OAuth 2.0
- Menú interactivo con búsqueda y filtros
- Carrito de compras
- Integración con PayPal para pagos
- Confirmación de pedidos por email
- Historial de compras
- Sistema de contacto
- Recuperación de contraseña

#### Para Administradores
- Dashboard con estadísticas en tiempo real
- Gestión completa de platillos (CRUD)
- Administración de usuarios
- Gestión de carrusel de imágenes
- Generación de reportes en PDF
- Sistema de soporte al cliente
- Notificaciones por email

### 🔧 Mejoras Técnicas
- Validación robusta de entrada de usuario
- Protección contra XSS y SQL Injection
- reCAPTCHA en formularios críticos
- Validación de imágenes subidas
- Límites de tamaño de archivo
- Sesiones seguras

### 📦 Dependencias
- Flask 3.0.0
- Flask-MySQLdb 2.0.0
- Google Auth 2.25.2
- Flask-Mail 0.9.1
- Pillow 10.1.0
- ReportLab 4.0.7
- python-dotenv 1.0.0

---

## Formato

Este changelog sigue el formato de [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/),
y este proyecto adhiere a [Semantic Versioning](https://semver.org/lang/es/).

### Tipos de Cambios
- `Added` - Para nuevas funcionalidades
- `Changed` - Para cambios en funcionalidades existentes
- `Deprecated` - Para funcionalidades que serán removidas
- `Removed` - Para funcionalidades removidas
- `Fixed` - Para corrección de bugs
- `Security` - Para cambios de seguridad
