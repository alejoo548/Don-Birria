# 🔧 Configuración de Git - Don Birria Restaurant

## 📋 Pasos para Subir tu Proyecto a GitHub

### 1️⃣ Inicializar Git (si no está inicializado)

```bash
git init
```

### 2️⃣ Verificar que .gitignore está funcionando

```bash
# Ver qué archivos serán incluidos
git status

# Asegúrate que .env NO aparece en la lista
# Si aparece, ejecuta:
git rm --cached .env
```

### 3️⃣ Agregar todos los archivos

```bash
git add .
```

### 4️⃣ Hacer el primer commit

```bash
git commit -m "Initial commit: Don Birria Restaurant v1.0.0"
```

### 5️⃣ Crear repositorio en GitHub

1. Ve a [GitHub](https://github.com)
2. Click en "New repository"
3. Nombre: `don-birria-restaurant`
4. Descripción: "Sistema de gestión para restaurante mexicano con Flask y MySQL"
5. **NO** inicialices con README (ya tienes uno)
6. Click en "Create repository"

### 6️⃣ Conectar con GitHub

```bash
# Reemplaza 'tu-usuario' con tu nombre de usuario de GitHub
git remote add origin https://github.com/tu-usuario/don-birria-restaurant.git

# Verificar que se agregó correctamente
git remote -v
```

### 7️⃣ Subir el código

```bash
# Primera vez
git push -u origin main

# O si tu rama se llama 'master'
git push -u origin master
```

Si te pide credenciales, usa un Personal Access Token:
1. GitHub → Settings → Developer settings → Personal access tokens
2. Generate new token (classic)
3. Selecciona `repo` scope
4. Copia el token y úsalo como contraseña

## 🔐 Verificación de Seguridad

### ✅ Archivos que DEBEN estar en Git:
- ✅ main.py (sin credenciales hardcodeadas)
- ✅ config.py
- ✅ requirements.txt
- ✅ .gitignore
- ✅ .env.example
- ✅ README.md
- ✅ Todos los archivos de templates/
- ✅ Todos los archivos de static/ (excepto uploads/)

### ❌ Archivos que NO deben estar en Git:
- ❌ .env (contiene tus credenciales reales)
- ❌ venv/ (entorno virtual)
- ❌ __pycache__/
- ❌ static/uploads/ (imágenes de usuarios)
- ❌ *.pyc
- ❌ .vscode/
- ❌ .idea/

### Verificar antes de hacer push:

```bash
# Ver qué archivos se van a subir
git ls-files

# Si ves .env en la lista, DETENTE y ejecuta:
git rm --cached .env
git commit -m "Remove .env from tracking"
```

## 📝 Comandos Git Útiles

### Trabajo Diario

```bash
# Ver estado de archivos
git status

# Ver cambios
git diff

# Agregar archivos específicos
git add archivo.py

# Agregar todos los cambios
git add .

# Hacer commit
git commit -m "Descripción del cambio"

# Subir cambios
git push

# Descargar cambios
git pull
```

### Ramas

```bash
# Crear nueva rama
git checkout -b feature/nueva-funcionalidad

# Cambiar de rama
git checkout main

# Ver todas las ramas
git branch -a

# Eliminar rama
git branch -d nombre-rama
```

### Deshacer Cambios

```bash
# Deshacer cambios en un archivo (antes de add)
git checkout -- archivo.py

# Deshacer add (antes de commit)
git reset HEAD archivo.py

# Deshacer último commit (mantiene cambios)
git reset --soft HEAD~1

# Deshacer último commit (elimina cambios)
git reset --hard HEAD~1
```

## 🚨 Emergencia: Subí .env por error

Si accidentalmente subiste el archivo .env con tus credenciales:

### Paso 1: Remover del repositorio

```bash
# Remover del tracking
git rm --cached .env

# Commit
git commit -m "Remove .env from repository"

# Push
git push
```

### Paso 2: Limpiar historial (IMPORTANTE)

```bash
# Instalar BFG Repo-Cleaner
# Descargar de: https://rtyley.github.io/bfg-repo-cleaner/

# Limpiar .env del historial
java -jar bfg.jar --delete-files .env

# Limpiar referencias
git reflog expire --expire=now --all
git gc --prune=now --aggressive

# Force push (CUIDADO: esto reescribe el historial)
git push --force
```

### Paso 3: Rotar TODAS las credenciales

**CRÍTICO**: Cambia inmediatamente:
- ✅ SECRET_KEY de Flask
- ✅ Contraseña de MySQL
- ✅ RECAPTCHA keys
- ✅ Contraseña de email
- ✅ Google OAuth credentials
- ✅ PayPal credentials

## 📊 Estructura Recomendada de Commits

### Formato de Mensajes

```
tipo(alcance): descripción corta

Descripción más detallada si es necesario.

Fixes #123
```

### Tipos de Commit

- `feat`: Nueva funcionalidad
- `fix`: Corrección de bug
- `docs`: Cambios en documentación
- `style`: Formato, punto y coma, etc
- `refactor`: Refactorización de código
- `test`: Agregar tests
- `chore`: Tareas de mantenimiento

### Ejemplos

```bash
git commit -m "feat(menu): agregar filtro por precio"
git commit -m "fix(cart): corregir cálculo de total"
git commit -m "docs(readme): actualizar instrucciones de instalación"
git commit -m "refactor(auth): simplificar lógica de login"
```

## 🏷️ Tags y Releases

### Crear un Tag

```bash
# Tag simple
git tag v1.0.0

# Tag con mensaje
git tag -a v1.0.0 -m "Primera versión estable"

# Subir tags
git push origin v1.0.0

# Subir todos los tags
git push --tags
```

### Crear Release en GitHub

1. Ve a tu repositorio en GitHub
2. Click en "Releases"
3. Click en "Create a new release"
4. Selecciona el tag
5. Título: "v1.0.0 - Primera Versión"
6. Descripción: Copia el contenido de CHANGELOG.md
7. Click en "Publish release"

## 🔄 Mantener el Repositorio Actualizado

### Sincronizar con Fork Original

```bash
# Agregar upstream (solo una vez)
git remote add upstream https://github.com/original/don-birria-restaurant.git

# Descargar cambios
git fetch upstream

# Merge con tu rama
git merge upstream/main

# Push a tu fork
git push origin main
```

## 📚 Recursos Adicionales

- [Git Documentation](https://git-scm.com/doc)
- [GitHub Guides](https://guides.github.com/)
- [Git Cheat Sheet](https://education.github.com/git-cheat-sheet-education.pdf)
- [Conventional Commits](https://www.conventionalcommits.org/)

## 💡 Consejos

1. **Commits frecuentes**: Haz commits pequeños y frecuentes
2. **Mensajes claros**: Escribe mensajes descriptivos
3. **Revisa antes de push**: Siempre revisa qué vas a subir
4. **Branches para features**: Usa ramas para nuevas funcionalidades
5. **Pull antes de push**: Descarga cambios antes de subir los tuyos

---

¿Dudas? Consulta la [documentación oficial de Git](https://git-scm.com/doc)
