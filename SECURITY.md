# 🔒 Política de Seguridad

## Versiones Soportadas

| Versión | Soportada          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reportar una Vulnerabilidad

Si descubres una vulnerabilidad de seguridad en Don Birria Restaurant, por favor repórtala de manera responsable.

### Proceso de Reporte

1. **NO** abras un issue público
2. Envía un email a: [tu_email_seguridad@ejemplo.com]
3. Incluye:
   - Descripción detallada de la vulnerabilidad
   - Pasos para reproducirla
   - Impacto potencial
   - Sugerencias de solución (si las tienes)

### Qué Esperar

- Confirmaremos la recepción en 48 horas
- Te mantendremos informado del progreso
- Publicaremos un fix lo antes posible
- Te daremos crédito por el descubrimiento (si lo deseas)

## Mejores Prácticas de Seguridad

### Para Desarrolladores

1. **Variables de Entorno**
   - NUNCA commitees el archivo `.env`
   - Usa `.env.example` como plantilla
   - Rota las keys regularmente

2. **Contraseñas**
   - Usa contraseñas fuertes
   - Habilita 2FA cuando sea posible
   - No reutilices contraseñas

3. **Dependencias**
   - Mantén las dependencias actualizadas
   - Revisa vulnerabilidades con `pip-audit`
   - Usa versiones específicas en `requirements.txt`

4. **Código**
   - Valida TODAS las entradas de usuario
   - Usa prepared statements para SQL
   - Sanitiza datos antes de mostrarlos
   - Implementa rate limiting

### Para Usuarios

1. **Cuenta**
   - Usa contraseñas únicas y fuertes
   - No compartas tus credenciales
   - Cierra sesión en dispositivos compartidos

2. **Pagos**
   - Verifica que la URL sea HTTPS
   - Revisa tus estados de cuenta
   - Reporta transacciones sospechosas

## Medidas de Seguridad Implementadas

### Autenticación
- ✅ Contraseñas hasheadas con SHA-256
- ✅ Sesiones seguras con Flask
- ✅ OAuth 2.0 con Google
- ✅ Recuperación de contraseña con tokens temporales

### Protección de Datos
- ✅ Validación de entrada de usuario
- ✅ Sanitización de datos
- ✅ Protección contra XSS
- ✅ Protección contra SQL Injection
- ✅ CSRF tokens en formularios

### Infraestructura
- ✅ Variables de entorno para secretos
- ✅ HTTPS en producción
- ✅ reCAPTCHA en formularios
- ✅ Validación de imágenes subidas
- ✅ Límites de tamaño de archivo

### Pagos
- ✅ Integración con PayPal (PCI compliant)
- ✅ No almacenamos datos de tarjetas
- ✅ Confirmaciones por email

## Configuración de Seguridad Recomendada

### Producción

```python
# En config.py
class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    
    # Sesiones seguras
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # HTTPS
    PREFERRED_URL_SCHEME = 'https'
```

### Nginx

```nginx
# Agregar headers de seguridad
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "no-referrer-when-downgrade" always;
add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;
```

### MySQL

```sql
-- Crear usuario con permisos limitados
CREATE USER 'donbirria_app'@'localhost' IDENTIFIED BY 'password_seguro';
GRANT SELECT, INSERT, UPDATE, DELETE ON donbirriadb.* TO 'donbirria_app'@'localhost';
FLUSH PRIVILEGES;
```

## Auditoría de Seguridad

### Herramientas Recomendadas

```bash
# Escanear vulnerabilidades en dependencias
pip install pip-audit
pip-audit

# Análisis estático de código
pip install bandit
bandit -r .

# Verificar secretos en el código
pip install detect-secrets
detect-secrets scan
```

## Checklist de Seguridad

Antes de desplegar a producción:

- [ ] Todas las keys están en variables de entorno
- [ ] `.env` está en `.gitignore`
- [ ] DEBUG = False
- [ ] SECRET_KEY es aleatorio y seguro
- [ ] HTTPS está configurado
- [ ] Certificado SSL válido
- [ ] Contraseñas de base de datos son fuertes
- [ ] Backups automáticos configurados
- [ ] Logs de seguridad habilitados
- [ ] Rate limiting implementado
- [ ] Firewall configurado
- [ ] Actualizaciones de seguridad aplicadas

## Contacto

Para reportes de seguridad: [tu_email_seguridad@ejemplo.com]

Para otras consultas: [tu_email@ejemplo.com]

---

Última actualización: 2024
