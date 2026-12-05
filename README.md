# CRUD Productos — FastAPI y Arquitectura Hexagonal

API REST para la gestión de productos y usuarios, desarrollada con Python, FastAPI y PostgreSQL, aplicando los principios de Arquitectura Hexagonal (Ports and Adapters).

El proyecto incluye operaciones CRUD, autenticación mediante JWT, autorización basada en roles, persistencia relacional, una interfaz web y pruebas automatizadas.

## 1. Descripción del proyecto

El sistema permite:

- Registrar productos.
- Consultar un producto por su identificador.
- Listar productos.
- Actualizar información de productos.
- Eliminar productos.
- Registrar usuarios.
- Autenticar usuarios mediante JWT.
- Controlar el acceso según los roles asignados.
- Validar los datos de entrada.
- Gestionar errores de persistencia.
- Revertir transacciones cuando ocurren errores en la base de datos.
- Utilizar una interfaz web para interactuar con la aplicación.

## 2. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python 3.12 | Lenguaje de programación |
| FastAPI | Framework para construir la API REST |
| Uvicorn | Servidor ASGI |
| PostgreSQL | Sistema gestor de base de datos |
| SQLAlchemy | ORM para la persistencia |
| Psycopg | Controlador de PostgreSQL |
| Pydantic | Validación de datos y DTO |
| PyJWT | Generación y validación de JWT |
| pwdlib + Argon2 | Hashing de contraseñas |
| python-dotenv | Gestión de variables de entorno |
| pytest | Ejecución de pruebas automatizadas |
| pytest-cov | Medición de cobertura |

## 3. Arquitectura del proyecto

El sistema aplica Arquitectura Hexagonal. Su objetivo es separar las reglas del negocio de los mecanismos de entrada, persistencia y comunicación con sistemas externos.

### 3.1. Estructura de directorios

```text
crud_productos/
│
├── application/
│   ├── use_cases.py
│   └── usuario_use_cases.py
│
├── domain/
│   ├── entities.py
│   ├── exceptions.py
│   └── ports.py
│
├── infrastructure/
│   ├── database.py
│   ├── memory_repo.py
│   ├── postgres_repo.py
│   ├── usuario_repo.py
│   ├── api_router.py
│   ├── usuario_router.py
│   ├── auth_dependencies.py
│   ├── password_hasher.py
│   └── jwt_token.py
│
├── web/
│   ├── index.html
│   ├── css/
│   │   └── styles.css
│   └── js/
│       └── productos.js
│
├── tests/
│   ├── api/
│   │   ├── test_api_router_errors.py
│   │   ├── test_error_repository.py
│   │   └── test_productos_crud.py
│   │
│   ├── integration/
│   │   ├── test_rollback_actualizar_postgres.py
│   │   └── test_rollback_postgres.py
│   │
│   ├── unit/
│   │   ├── test_jwt_token.py
│   │   ├── test_memory_repository.py
│   │   ├── test_postgres_repository_errors.py
│   │   ├── test_producto_validacion.py
│   │   ├── test_rollback_repository.py
│   │   └── test_usuario_repository_errors.py
│   │
│   ├── conftest.py
│   └── test_auth_security.py
│
├── main.py
├── requirements.txt
├── pytest.ini
├── .gitignore
├── .env
└── README.md
```

### 3.2. Responsabilidades de las capas

**Domain**

Contiene las entidades del negocio, sus reglas fundamentales, los puertos y las excepciones del dominio.

**Application**

Contiene los casos de uso y coordina las operaciones del sistema. No debe depender directamente de FastAPI ni de SQLAlchemy.

**Infrastructure**

Contiene los adaptadores tecnológicos: repositorios, conexión a PostgreSQL, controladores HTTP, autenticación, generación de JWT y hashing de contraseñas.

**Web**

Contiene los archivos de la interfaz web:

- `index.html`: estructura de la página.
- `css/styles.css`: estilos visuales.
- `js/productos.js`: lógica JavaScript de la gestión de productos.

**Tests**

Contiene las pruebas unitarias, de integración, API y seguridad.

## 4. Requisitos previos

Para ejecutar el proyecto se necesita:

- Python 3.12 o compatible.
- PostgreSQL instalado y en ejecución.
- pip.
- Acceso a una base de datos PostgreSQL.
- Git, opcional para control de versiones.

Comprobar Python:

```powershell
python --version
```

Comprobar pip:

```powershell
python -m pip --version
```

## 5. Instalación

### 5.1. Obtener el proyecto

Si se dispone de un repositorio Git:

```powershell
git clone URL_DEL_REPOSITORIO
```

Acceder a la carpeta del proyecto:

```powershell
cd crud_productos
```

Si el proyecto ya está descargado, abrir PowerShell directamente en su directorio raíz.

### 5.2. Crear un entorno virtual

```powershell
python -m venv venv
```

### 5.3. Activar el entorno virtual

En Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Si PowerShell impide la ejecución del script, habilitarla temporalmente para la sesión actual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Activar nuevamente:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5.4. Instalar dependencias

Instalar las dependencias de la aplicación:

```powershell
python -m pip install -r requirements.txt
```

Instalar las herramientas de pruebas, si no están incluidas en el archivo de dependencias:

```powershell
python -m pip install pytest pytest-cov
```

Verificar los paquetes instalados:

```powershell
python -m pip list
```

## 6. Configuración de PostgreSQL

El proyecto utiliza una base de datos denominada:

```text
productosdb
```

Crear la base de datos desde PostgreSQL:

```sql
CREATE DATABASE productosdb;
```

Comprobar que PostgreSQL está activo y que el usuario configurado tiene permisos para conectarse y operar sobre la base de datos.

### 6.1. Configurar las variables de entorno

Crear un archivo `.env` en la raíz del proyecto.

Ejemplo:

```dotenv
DATABASE_URL=postgresql+psycopg://USUARIO:CONTRASENA@localhost:5432/productosdb

SECRET_KEY=REEMPLAZAR_POR_UN_SECRETO_ALEATORIO_DE_AL_MENOS_32_BYTES
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Descripción:

| Variable | Descripción |
|---|---|
| DATABASE_URL | Dirección de conexión a PostgreSQL |
| SECRET_KEY | Clave secreta para firmar los JWT |
| JWT_ALGORITHM | Algoritmo de firma admitido: HS256 |
| ACCESS_TOKEN_EXPIRE_MINUTES | Tiempo de expiración del token en minutos |

Consideraciones de seguridad:

- No publicar el archivo `.env`.
- No subir contraseñas ni claves secretas al repositorio.
- Mantener `.env` incluido en `.gitignore`.
- Utilizar una clave secreta aleatoria de al menos 32 bytes.
- No reutilizar las claves de desarrollo en producción.

La aplicación carga las variables de entorno y utiliza la configuración definida en `infrastructure/database.py`.

### 6.2. Inicialización de tablas

Al iniciar la aplicación, `main.py` ejecuta:

```python
Base.metadata.create_all(bind=engine)
```

Esta instrucción crea las tablas declaradas en los modelos SQLAlchemy que todavía no existan.

Esta inicialización no reemplaza un sistema de migraciones. Para administrar cambios de estructura de la base de datos en producción se recomienda incorporar Alembic.

## 7. Ejecución de la aplicación

Desde la raíz del proyecto, con el entorno virtual activado:

```powershell
python -m uvicorn main:app --reload
```

La opción `--reload` permite reiniciar automáticamente el servidor cuando se detectan cambios durante el desarrollo.

La aplicación estará disponible en:

```text
http://127.0.0.1:8000
```

### 7.1. Interfaz web

La página principal se encuentra disponible en:

```text
http://127.0.0.1:8000/
```

Los archivos estáticos se publican bajo:

```text
http://127.0.0.1:8000/web/
```

FastAPI utiliza `FileResponse` para devolver `web/index.html` y `StaticFiles` para servir los archivos CSS y JavaScript.

### 7.2. Documentación interactiva

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

ReDoc:

```text
http://127.0.0.1:8000/redoc
```

Especificación OpenAPI:

```text
http://127.0.0.1:8000/openapi.json
```

## 8. Endpoints disponibles

### 8.1. Gestión de usuarios

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/usuarios/registro` | Registrar un usuario |
| POST | `/usuarios/login` | Autenticar un usuario |

El registro asigna inicialmente el rol `CONSULTA`. El endpoint público no permite que un usuario se asigne el rol `ADMIN`.

El inicio de sesión devuelve un token de acceso JWT.

### 8.2. Gestión de productos

| Método | Endpoint | Descripción | Autorización |
|---|---|---|---|
| POST | `/productos/` | Crear un producto | ADMIN |
| GET | `/productos/` | Listar productos | Usuario autenticado |
| GET | `/productos/{producto_id}` | Consultar producto por ID | Usuario autenticado |
| PUT | `/productos/{producto_id}` | Actualizar producto | ADMIN |
| DELETE | `/productos/{producto_id}` | Eliminar producto | ADMIN |

### 8.3. Roles de usuario

El sistema contempla dos roles:

**ADMIN**

Puede consultar y realizar operaciones de creación, actualización y eliminación de productos.

**CONSULTA**

Puede consultar productos, pero no puede realizar operaciones de escritura.

La autorización se comprueba en el servidor mediante dependencias de FastAPI.

### 8.4. Autenticación de solicitudes

Para acceder a los endpoints protegidos, el cliente debe enviar el token JWT en la cabecera HTTP:

```http
Authorization: Bearer TOKEN_DE_ACCESO
```

El servidor verifica la firma, expiración, claims obligatorios y estado del usuario.

## 9. Validaciones de productos

Las reglas principales de validación incluyen:

- El nombre es obligatorio.
- El precio debe ser mayor que cero.
- El precio admite hasta 10 dígitos y 2 decimales.
- El stock debe ser mayor o igual a cero.
- Las operaciones sobre un identificador deben verificar que el producto exista.

Los DTO y las entidades participan en la validación de los datos de entrada y las reglas del dominio.

## 10. Ejecución de pruebas

El proyecto utiliza pytest para comprobar el comportamiento de sus componentes.

### 10.1. Ejecutar todas las pruebas

```powershell
python -m pytest -v
```

### 10.2. Ejecutar pruebas unitarias

```powershell
python -m pytest tests/unit -v
```

### 10.3. Ejecutar pruebas de API

```powershell
python -m pytest tests/api -v
```

### 10.4. Ejecutar pruebas de integración

```powershell
python -m pytest tests/integration -v
```

### 10.5. Ejecutar pruebas de seguridad

```powershell
python -m pytest tests/test_auth_security.py -v
```

### 10.6. Medir la cobertura

Ejecutar:

```powershell
python -m pytest --cov=domain --cov=application --cov=infrastructure --cov-report=term-missing
```

Para generar un informe HTML:

```powershell
python -m pytest --cov=domain --cov=application --cov=infrastructure --cov-report=html
```

El informe se genera en:

```text
htmlcov/index.html
```

Abrir el informe:

```powershell
Start-Process .\htmlcov\index.html
```

### 10.7. Resultados de las pruebas

En la última ejecución registrada de la suite completa se obtuvieron los siguientes resultados:

| Indicador | Resultado |
|---|---:|
| Pruebas ejecutadas | 69 |
| Pruebas aprobadas | 69 |
| Pruebas fallidas | 0 |
| Cobertura total | 96 % |
| Instrucciones sin cubrir | 17 |
| Tiempo de ejecución | 2,92 segundos |

La cobertura corresponde a los módulos `domain`, `application` e `infrastructure`, según el comando utilizado.

Los resultados pueden variar cuando se modifica el código o se agregan nuevas pruebas.

## 11. Manejo de errores y transacciones

Los repositorios implementan mecanismos para gestionar errores de persistencia y proteger la consistencia de los datos.

Entre los mecanismos utilizados se encuentran:

- Manejo de excepciones de SQLAlchemy.
- Tratamiento de errores de integridad.
- Confirmación de transacciones mediante `commit()`.
- Reversión de operaciones fallidas mediante `rollback()`.
- Conversión de errores técnicos en excepciones del repositorio.
- Separación entre errores de infraestructura y respuestas HTTP.

Se definió `RepositoryError` para representar errores controlados de persistencia.

Además, `main.py` incorpora un manejador global que registra los errores del repositorio y devuelve una respuesta HTTP 500 sin exponer detalles internos de la base de datos.

## 12. Seguridad

El proyecto incorpora los siguientes mecanismos:

- Autenticación mediante JWT.
- Verificación de firma y expiración de los tokens.
- Validación de claims obligatorios.
- Hashing de contraseñas mediante Argon2.
- Autorización basada en roles.
- Rechazo de usuarios inexistentes o inactivos.
- Protección de operaciones de escritura.
- Validación de datos mediante DTO y Pydantic.
- Gestión de secretos mediante variables de entorno.

## 13. Decisiones de diseño de la Arquitectura Hexagonal

### 13.1. Separación del dominio

Se decidió mantener las reglas de negocio dentro de la capa `domain`, evitando dependencias directas con FastAPI, SQLAlchemy o PostgreSQL.

La entidad `Producto` contiene sus atributos y reglas de validación.

**Justificación:** permite que las reglas del negocio permanezcan independientes de los frameworks y de la infraestructura.

### 13.2. Uso de puertos

Se definieron interfaces en `domain/ports.py` para establecer los contratos que deben cumplir los repositorios y otros componentes.

Entre sus operaciones se encuentran las relacionadas con guardar, consultar, listar, actualizar y eliminar productos.

**Justificación:** los casos de uso dependen de abstracciones y no de implementaciones concretas de almacenamiento.

### 13.3. Separación de los casos de uso

La clase `ProductoUseCases`, ubicada en `application/use_cases.py`, contiene la lógica de aplicación y coordina las operaciones sobre productos.

La gestión de usuarios se organiza en `UsuarioUseCases`.

**Justificación:** centralizar las operaciones de aplicación evita que los controladores HTTP o los repositorios contengan reglas de negocio.

### 13.4. Adaptador de persistencia PostgreSQL

Se implementaron `PostgresProductoRepository` y `PostgresUsuarioRepository`.

Estos adaptadores utilizan SQLAlchemy para interactuar con PostgreSQL.

**Justificación:** la persistencia permanece aislada del dominio. Esto permite sustituir o ampliar los mecanismos de almacenamiento sin modificar las reglas principales del negocio.

### 13.5. Adaptador de entrada mediante FastAPI

Los routers `api_router.py` y `usuario_router.py` reciben las solicitudes HTTP y coordinan la ejecución de los casos de uso.

Los DTO permiten validar la información recibida antes de procesarla.

**Justificación:** separar la comunicación HTTP de la lógica de aplicación mantiene los controladores sencillos y facilita las pruebas.

### 13.6. Inyección de dependencias

La aplicación utiliza `Depends` y `dependency_overrides` para proporcionar los casos de uso a los routers.

En `main.py` se configuran las dependencias que construyen los repositorios PostgreSQL y sus respectivos casos de uso.

**Justificación:** desacopla los controladores de las implementaciones concretas y permite sustituir dependencias durante las pruebas.

### 13.7. Manejo de errores y transacciones

Se definió `RepositoryError` para representar errores controlados de persistencia.

Los repositorios gestionan las transacciones mediante `commit()` y `rollback()` según el resultado de las operaciones.

La aplicación dispone de un manejador global para `RepositoryError`.

**Justificación:** permite controlar los errores de infraestructura, evitar que operaciones fallidas dejen transacciones sin revertir y ofrecer respuestas HTTP controladas.

### 13.8. Repositorio en memoria

Se implementó `InMemoryProductoRepository` como adaptador alternativo del puerto de productos.

Este repositorio permite probar operaciones sin depender de PostgreSQL.

**Justificación:** facilita las pruebas unitarias y demuestra que los casos de uso pueden trabajar con diferentes implementaciones del mismo contrato.

### 13.9. Autenticación y autorización

Se separaron las responsabilidades de autenticación, hashing de contraseñas, generación de tokens y autorización.

Los componentes principales son:

- `password_hasher.py`: hashing y verificación de contraseñas mediante Argon2.
- `jwt_token.py`: generación y validación de tokens.
- `auth_dependencies.py`: identificación del usuario autenticado y comprobación de permisos.
- `usuario_use_cases.py`: reglas de aplicación para registro y autenticación.

**Justificación:** evita concentrar toda la lógica de seguridad en los controladores y permite probar cada responsabilidad de manera independiente.

### 13.10. Estrategia de pruebas

Las pruebas se organizan en:

- **Unitarias:** verifican entidades, casos de uso y repositorios.
- **API:** verifican endpoints, validaciones y respuestas HTTP.
- **Integración:** verifican persistencia y transacciones.
- **Seguridad:** verifican autenticación, autorización, tokens y protección de operaciones.

**Justificación:** permite comprobar el comportamiento individual de los componentes y su integración.

## 14. Consideraciones para despliegue

La configuración descrita está orientada al desarrollo local.

Antes de desplegar en producción se recomienda:

- Ejecutar Uvicorn sin `--reload`.
- Utilizar HTTPS.
- Gestionar los secretos mediante un mecanismo seguro.
- Configurar permisos adecuados en PostgreSQL.
- Incorporar migraciones de base de datos.
- Configurar registros y monitoreo.
- Revisar CORS y las políticas de seguridad.
- Ejecutar las pruebas antes de publicar una nueva versión.
- Configurar copias de seguridad de la base de datos.

## 15. Licencia

Definir la licencia correspondiente antes de distribuir públicamente el proyecto.

## 16. Documentación complementaria

La documentación de las decisiones arquitectónicas se puede ampliar en un documento independiente:

```text
docs/
└── DECISIONES_ARQUITECTONICAS.md
```

Este documento permitirá detallar los criterios técnicos, alternativas evaluadas, justificaciones y consecuencias de las principales decisiones de diseño.