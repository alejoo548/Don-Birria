# ⚡ Inicio Rápido - Don Birria Restaurant

## 🚀 Configuración en 5 Minutos

### 1️⃣ Clonar el Repositorio

```bash
git clone https://github.com/tu-usuario/don-birria-restaurant.git
cd don-birria-restaurant
```

### 2️⃣ Ejecutar Setup (Windows)

```bash
setup.bat
```

O manualmente:

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3️⃣ Configurar Base de Datos

```bash
# Entrar a MySQL
mysql -u root -p

# Ejecutar el script
source database_schema.sql
```

O importar manualmente:
```bash
mysql -u root -p < database_schema.sql
```

### 4️⃣ Configurar Variables de Entorno

```bash
# Copiar el archivo de ejemplo
copy .env.example .env

# Editar .env con tus credenciales
notepad .env
```

**Mínimo requerido para empezar:**
```env
SECRET_KEY=cualquier_texto_aleatorio
MYSQL_PASSWORD=tu_password_mysql
```

### 5️⃣ Ejecutar la Aplicación

```bash
run.bat
```

O manualmente:
```bash
python main.py
```

Abre tu navegador en: **http://localhost:5000**

## 🔑 Credenciales por Defecto

**Usuario Administrador:**
- Usuario: `admin`
- Contraseña: `Admin123`

**Usuario Normal:**
- Regístrate desde la página de login

## 📝 Configuración Opcional

### Google OAuth (Opcional)

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un proyecto
3. Habilita Google+ API
4. Crea credenciales OAuth 2.0
5. Agrega al `.env`:
   ```env
   GOOGLE_CLIENT_ID=tu_client_id
   GOOGLE_CLIENT_SECRET=tu_client_secret
   ```

### reCAPTCHA (Opcional)

1. Ve a [Google reCAPTCHA](https://www.google.com/recaptcha/admin)
2. Registra un sitio (v2)
3. Agrega al `.env`:
   ```env
   RECAPTCHA_SITE_KEY=tu_site_key
   RECAPTCHA_SECRET_KEY=tu_secret_key
   ```

### PayPal (Opcional)

1. Ve a [PayPal Developer](https://developer.paypal.com/)
2. Crea una app en Sandbox
3. Agrega al `.env`:
   ```env
   PAYPAL_CLIENT_ID=tu_client_id
   PAYPAL_CLIENT_SECRET=tu_client_secret
   ```

### Email (Opcional)

1. Habilita 2FA en Gmail
2. Genera contraseña de aplicación
3. Agrega al `.env`:
   ```env
   MAIL_USERNAME=tu_email@gmail.com
   MAIL_PASSWORD=tu_app_password
   ```

## 🎯 Funcionalidades Principales

### Como Usuario
1. **Registrarse** → Crear cuenta
2. **Explorar Menú** → Ver platillos disponibles
3. **Agregar al Carrito** → Seleccionar platillos
4. **Pagar con PayPal** → Completar compra
5. **Ver Historial** → Revisar pedidos

### Como Administrador
1. **Dashboard** → Ver estadísticas
2. **Gestionar Platillos** → Agregar/Editar/Eliminar
3. **Gestionar Usuarios** → Administrar cuentas
4. **Ver Reportes** → Descargar PDF
5. **Soporte** → Responder mensajes

## 🐛 Solución de Problemas

### Error: "No module named 'flask'"
```bash
# Asegúrate de activar el entorno virtual
venv\Scripts\activate
pip install -r requirements.txt
```

### Error: "Access denied for user"
```bash
# Verifica las credenciales en .env
MYSQL_USER=root
MYSQL_PASSWORD=tu_password_correcto
```

### Error: "Unknown database 'donbirriadb'"
```bash
# Crea la base de datos
mysql -u root -p < database_schema.sql
```

### La aplicación no inicia
```bash
# Verifica que el puerto 5000 esté libre
netstat -ano | findstr :5000

# Si está ocupado, mata el proceso o cambia el puerto en main.py
```

## 📚 Documentación Completa

- [README.md](README.md) - Documentación completa
- [DEPLOYMENT.md](DEPLOYMENT.md) - Guía de despliegue
- [CONTRIBUTING.md](CONTRIBUTING.md) - Guía de contribución
- [SECURITY.md](SECURITY.md) - Política de seguridad

## 💡 Consejos

1. **Desarrollo Local**: Usa las credenciales de ejemplo
2. **Producción**: Cambia TODAS las keys y passwords
3. **Backups**: Haz backups regulares de la base de datos
4. **Logs**: Revisa los logs si algo no funciona

## 🆘 Ayuda

¿Problemas? Abre un issue en GitHub o contacta a:
- Email: tu_email@ejemplo.com
- GitHub: [@tu-usuario](https://github.com/tu-usuario)

---

¡Listo! Ahora puedes empezar a usar Don Birria Restaurant 🌮
