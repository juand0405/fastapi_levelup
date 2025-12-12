# Levelup FastAPI - Migración desde Flask

Este es el proyecto **Levelup** migrado de **Flask** a **FastAPI**, manteniendo toda la funcionalidad original pero con una arquitectura más modular y escalable.

## Estructura del Proyecto

```
levelup_fastapi/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Punto de entrada de la aplicación
│   ├── crud/
│   │   ├── __init__.py
│   │   └── crud.py            # Funciones CRUD para todas las entidades
│   ├── db/
│   │   ├── __init__.py
│   │   └── database.py        # Configuración de SQLAlchemy
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py          # Modelos de SQLAlchemy
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py            # Endpoints de autenticación
│   │   ├── users.py           # Endpoints de usuarios
│   │   ├── games.py           # Endpoints de juegos
│   │   ├── donations.py       # Endpoints de donaciones
│   │   └── notifications.py   # Endpoints de notificaciones
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── schemas.py         # Esquemas Pydantic para validación
│   └── security/
│       ├── __init__.py
│       └── security.py        # Funciones de seguridad y autenticación
├── static/
│   └── uploads/               # Carpeta para archivos subidos
├── requirements.txt           # Dependencias del proyecto
└── README.md                  # Este archivo
```

## Características Principales

### 1. **Autenticación y Autorización**
- Registro de usuarios con roles (Usuario, Creador, Administrador)
- Login con JWT (JSON Web Tokens)
- Recuperación de contraseña con códigos de verificación
- Protección de endpoints según roles

### 2. **Gestión de Juegos**
- Crear, leer, actualizar y eliminar juegos
- Subir archivos de juegos e imágenes
- Comentarios en juegos
- Descargas de juegos

### 3. **Sistema de Donaciones**
- Crear donaciones a creadores
- Historial de donaciones
- Integración con pasarelas de pago (Wompi, Mercado Pago, etc.)
- Webhooks para notificaciones de pago

### 4. **Notificaciones**
- Publicar avances y notificaciones
- Envío de correos electrónicos
- Imágenes en notificaciones

### 5. **Panel de Administración**
- Estadísticas de donaciones, descargas y usuarios
- Gráficas de actividad
- Gestión de usuarios y juegos

## Instalación

### Requisitos
- Python 3.8+
- pip

### Pasos

1. **Clonar o descargar el proyecto**
```bash
cd levelup_fastapi
```

2. **Crear un entorno virtual**
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Ejecutar la aplicación**
```bash
python -m uvicorn app.main:app --reload
```

La aplicación estará disponible en `http://localhost:8000`

## Documentación de API

Una vez que la aplicación está ejecutándose, puedes acceder a:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Endpoints Principales

### Autenticación
- `POST /api/auth/register` - Registrar nuevo usuario
- `POST /api/auth/login` - Iniciar sesión
- `POST /api/auth/request-password-reset` - Solicitar restablecimiento de contraseña
- `POST /api/auth/verify-code` - Verificar código de restablecimiento
- `POST /api/auth/reset-password` - Restablecer contraseña
- `GET /api/auth/me` - Obtener usuario actual

### Usuarios
- `GET /api/users/` - Obtener todos los usuarios (admin)
- `GET /api/users/{user_id}` - Obtener usuario específico
- `PUT /api/users/{user_id}` - Actualizar usuario
- `DELETE /api/users/{user_id}` - Eliminar usuario (admin)
- `GET /api/users/{user_id}/downloads` - Obtener descargas del usuario

### Juegos
- `GET /api/games/` - Obtener todos los juegos
- `GET /api/games/{game_id}` - Obtener juego específico
- `POST /api/games/` - Crear juego (creador)
- `PUT /api/games/{game_id}` - Actualizar juego
- `DELETE /api/games/{game_id}` - Eliminar juego
- `POST /api/games/{game_id}/download` - Descargar juego
- `GET /api/games/{game_id}/comments` - Obtener comentarios
- `POST /api/games/{game_id}/comments` - Crear comentario

### Donaciones
- `GET /api/donations/` - Obtener todas las donaciones
- `GET /api/donations/creator/{creator_id}` - Donaciones recibidas
- `GET /api/donations/donor/{donor_id}` - Donaciones realizadas
- `POST /api/donations/` - Crear donación
- `POST /api/donations/create-payment` - Crear preferencia de pago
- `GET /api/donations/history` - Historial de donaciones (creador)

### Notificaciones
- `GET /api/notifications/` - Obtener notificaciones recientes
- `GET /api/notifications/{notification_id}` - Obtener notificación específica
- `GET /api/notifications/creator/{creator_id}` - Notificaciones de creador
- `POST /api/notifications/` - Crear notificación (creador)
- `POST /api/notifications/with-image` - Crear notificación con imagen
- `DELETE /api/notifications/{notification_id}` - Eliminar notificación

## Configuración

### Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
# Base de datos
DATABASE_URL=sqlite:///./levelup.db

# Seguridad
SECRET_KEY=tu-clave-secreta-aqui

# Correo electrónico
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=tu-email@gmail.com
MAIL_PASSWORD=tu-contraseña
MAIL_DEFAULT_SENDER=tu-email@gmail.com

# Pasarela de pago (Wompi)
WOMPI_PUBLIC_KEY=tu-clave-publica
WOMPI_INTEGRITY_KEY=tu-clave-integridad
WOMPI_CURRENCY=COP
```

## Migración desde Flask

### Cambios principales

1. **Estructura modular**: Los endpoints están organizados en routers separados
2. **Validación de datos**: Se usan esquemas Pydantic en lugar de WTForms
3. **Autenticación**: JWT en lugar de sesiones Flask
4. **Dependencias**: FastAPI usa dependencias inyectables
5. **Documentación automática**: Swagger y ReDoc generados automáticamente

### Comparación de endpoints

| Flask | FastAPI |
|-------|---------|
| `@app.route("/login", methods=["POST"])` | `@router.post("/login")` |
| `@login_required` | `Depends(get_current_user)` |
| `request.form` | Modelos Pydantic |
| `render_template()` | JSON responses |
| `session["user_id"]` | JWT tokens |

## Próximos Pasos

1. **Implementar envío de correos**: Integrar con servicio de correo (Gmail, SendGrid, etc.)
2. **Integrar pasarela de pago**: Conectar con Wompi, Mercado Pago, etc.
3. **Frontend**: Crear interfaz con React, Vue o similar
4. **Tests**: Agregar pruebas unitarias e integración
5. **Documentación**: Expandir documentación de API

## Licencia

Este proyecto es una migración de Levelup y mantiene la misma licencia del proyecto original.

## Soporte

Para reportar problemas o sugerencias, por favor crea un issue en el repositorio.
