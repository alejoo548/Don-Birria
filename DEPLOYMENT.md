# 🚀 Guía de Despliegue - Don Birria Restaurant

## Despliegue en Producción

### Opción 1: Heroku

1. **Instalar Heroku CLI**
   ```bash
   # Descargar desde https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Preparar la aplicación**
   ```bash
   # Crear Procfile
   echo "web: gunicorn main:app" > Procfile
   
   # Agregar gunicorn a requirements.txt
   echo "gunicorn==21.2.0" >> requirements.txt
   ```

3. **Crear aplicación en Heroku**
   ```bash
   heroku login
   heroku create don-birria-restaurant
   ```

4. **Configurar variables de entorno**
   ```bash
   heroku config:set SECRET_KEY=tu_clave_secreta
   heroku config:set MYSQL_HOST=tu_host_mysql
   heroku config:set MYSQL_USER=tu_usuario
   heroku config:set MYSQL_PASSWORD=tu_password
   heroku config:set MYSQL_DB=tu_base_datos
   # ... agregar todas las demás variables
   ```

5. **Agregar ClearDB MySQL**
   ```bash
   heroku addons:create cleardb:ignite
   heroku config | grep CLEARDB_DATABASE_URL
   ```

6. **Desplegar**
   ```bash
   git push heroku main
   heroku open
   ```

### Opción 2: DigitalOcean / VPS

1. **Conectar al servidor**
   ```bash
   ssh root@tu_ip_servidor
   ```

2. **Instalar dependencias del sistema**
   ```bash
   apt update
   apt install python3-pip python3-venv nginx mysql-server
   ```

3. **Clonar el repositorio**
   ```bash
   cd /var/www
   git clone https://github.com/tu-usuario/don-birria-restaurant.git
   cd don-birria-restaurant
   ```

4. **Configurar entorno virtual**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   pip install gunicorn
   ```

5. **Configurar MySQL**
   ```bash
   mysql -u root -p
   CREATE DATABASE donbirriadb;
   CREATE USER 'donbirria'@'localhost' IDENTIFIED BY 'password_seguro';
   GRANT ALL PRIVILEGES ON donbirriadb.* TO 'donbirria'@'localhost';
   FLUSH PRIVILEGES;
   EXIT;
   ```

6. **Configurar variables de entorno**
   ```bash
   nano .env
   # Editar con tus credenciales de producción
   ```

7. **Configurar Gunicorn como servicio**
   ```bash
   nano /etc/systemd/system/donbirria.service
   ```
   
   Contenido:
   ```ini
   [Unit]
   Description=Don Birria Restaurant
   After=network.target

   [Service]
   User=www-data
   Group=www-data
   WorkingDirectory=/var/www/don-birria-restaurant
   Environment="PATH=/var/www/don-birria-restaurant/venv/bin"
   ExecStart=/var/www/don-birria-restaurant/venv/bin/gunicorn --workers 3 --bind unix:donbirria.sock -m 007 main:app

   [Install]
   WantedBy=multi-user.target
   ```

8. **Configurar Nginx**
   ```bash
   nano /etc/nginx/sites-available/donbirria
   ```
   
   Contenido:
   ```nginx
   server {
       listen 80;
       server_name tu_dominio.com;

       location / {
           include proxy_params;
           proxy_pass http://unix:/var/www/don-birria-restaurant/donbirria.sock;
       }

       location /static {
           alias /var/www/don-birria-restaurant/static;
       }
   }
   ```

9. **Activar el sitio**
   ```bash
   ln -s /etc/nginx/sites-available/donbirria /etc/nginx/sites-enabled
   nginx -t
   systemctl restart nginx
   systemctl start donbirria
   systemctl enable donbirria
   ```

10. **Configurar SSL con Let's Encrypt**
    ```bash
    apt install certbot python3-certbot-nginx
    certbot --nginx -d tu_dominio.com
    ```

### Opción 3: PythonAnywhere

1. **Crear cuenta en PythonAnywhere**
   - Ir a https://www.pythonanywhere.com/

2. **Subir archivos**
   - Usar Git o el uploader de archivos

3. **Configurar Web App**
   - Dashboard → Web → Add a new web app
   - Seleccionar Flask
   - Configurar el path del proyecto

4. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configurar variables de entorno**
   - En el dashboard, ir a Files → .env

6. **Reload la aplicación**

## Checklist de Seguridad para Producción

- [ ] Cambiar `SECRET_KEY` a un valor aleatorio y seguro
- [ ] Usar contraseñas fuertes para MySQL
- [ ] Configurar HTTPS/SSL
- [ ] Cambiar PayPal de sandbox a producción
- [ ] Configurar firewall (UFW)
- [ ] Habilitar backups automáticos de la base de datos
- [ ] Configurar logs de errores
- [ ] Deshabilitar modo debug de Flask
- [ ] Configurar rate limiting
- [ ] Revisar permisos de archivos y carpetas

## Variables de Entorno Importantes

Asegúrate de configurar todas estas variables en producción:

```bash
SECRET_KEY=genera_una_clave_aleatoria_segura
MYSQL_HOST=tu_host_produccion
MYSQL_USER=tu_usuario_produccion
MYSQL_PASSWORD=password_seguro_produccion
MYSQL_DB=donbirriadb
RECAPTCHA_SITE_KEY=tu_key_produccion
RECAPTCHA_SECRET_KEY=tu_secret_produccion
MAIL_USERNAME=tu_email_produccion
MAIL_PASSWORD=tu_password_produccion
GOOGLE_CLIENT_ID=tu_client_id_produccion
GOOGLE_CLIENT_SECRET=tu_secret_produccion
PAYPAL_CLIENT_ID=tu_paypal_id_produccion
PAYPAL_CLIENT_SECRET=tu_paypal_secret_produccion
PAYPAL_API_BASE_URL=https://api-m.paypal.com
```

## Monitoreo y Mantenimiento

### Logs
```bash
# Ver logs de la aplicación
journalctl -u donbirria -f

# Ver logs de Nginx
tail -f /var/log/nginx/error.log
```

### Backups de Base de Datos
```bash
# Crear backup
mysqldump -u donbirria -p donbirriadb > backup_$(date +%Y%m%d).sql

# Restaurar backup
mysql -u donbirria -p donbirriadb < backup_20240101.sql
```

### Actualizar la aplicación
```bash
cd /var/www/don-birria-restaurant
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
systemctl restart donbirria
```

## Solución de Problemas Comunes

### Error de conexión a MySQL
- Verificar que MySQL esté corriendo: `systemctl status mysql`
- Verificar credenciales en `.env`
- Verificar permisos del usuario de MySQL

### Error 502 Bad Gateway
- Verificar que Gunicorn esté corriendo: `systemctl status donbirria`
- Revisar logs: `journalctl -u donbirria -n 50`

### Imágenes no se cargan
- Verificar permisos de la carpeta `static/uploads/`
- Configurar Nginx para servir archivos estáticos

### Emails no se envían
- Verificar configuración SMTP
- Verificar que la contraseña de aplicación de Gmail sea correcta
- Revisar logs de la aplicación
