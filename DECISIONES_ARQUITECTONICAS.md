# DECISIONES ARQUITECTÓNICAS

**Proyecto:** CRUD de productos y usuarios  
**Arquitectura:** Hexagonal (Ports and Adapters)  
**Tecnologías:** Python, FastAPI, SQLAlchemy y PostgreSQL  
**Versión del documento:** 1.0

---

# 1. Introducción

Este documento describe las principales decisiones arquitectónicas y de diseño adoptadas durante el desarrollo del proyecto CRUD de productos y usuarios.

Su propósito es explicar cómo está organizado el software, cuáles son las responsabilidades de sus componentes, qué principios orientan su diseño y por qué se seleccionaron determinadas tecnologías y patrones.

El proyecto permite gestionar productos y usuarios mediante una API REST, con persistencia en PostgreSQL, autenticación basada en JWT y mecanismos de autorización por roles.

La solución utiliza Arquitectura Hexagonal para separar la lógica del negocio de los detalles técnicos y facilitar el mantenimiento, las pruebas y la evolución del sistema.

# 2. Objetivos arquitectónicos

Los principales objetivos de diseño son:

- Separar las reglas del negocio de los detalles de infraestructura.
- Mantener una estructura modular y organizada por responsabilidades.
- Reducir el acoplamiento entre los componentes.
- Facilitar las pruebas unitarias y de integración.
- Permitir sustituir tecnologías externas sin modificar la lógica central del negocio.
- Centralizar el acceso a los datos mediante repositorios.
- Proteger las operaciones mediante autenticación y autorización.
- Facilitar el mantenimiento y la incorporación de nuevas funcionalidades.

# 3. Decisión arquitectónica: Arquitectura Hexagonal

## 3.1. Decisión

Se seleccionó Arquitectura Hexagonal, también conocida como Ports and Adapters, como modelo de organización del proyecto.

Este enfoque establece que el dominio y los casos de uso no deben depender directamente de frameworks, bases de datos ni mecanismos de comunicación externos.

La interacción entre el núcleo de la aplicación y el exterior se realiza mediante puertos y adaptadores.

## 3.2. Justificación

La elección responde a las siguientes necesidades:

- Mantener independientes las reglas del negocio.
- Evitar que la lógica de aplicación quede condicionada por FastAPI o SQLAlchemy.
- Facilitar las pruebas sin depender necesariamente de una base de datos real.
- Permitir diferentes implementaciones de los repositorios.
- Favorecer la evolución tecnológica del sistema.

## 3.3. Organización conceptual

La arquitectura se puede representar de la siguiente manera:

```text
             CLIENTES EXTERNOS
                     |
                     v
             API REST / FastAPI
                     |
                     v
                ADAPTADORES
                     |
                     v
             PUERTOS DE ENTRADA
                     |
                     v
                CASOS DE USO
                     |
                     v
                  DOMINIO
                     |
                     v
              PUERTOS DE SALIDA
                     |
                     v
               REPOSITORIOS
                     |
                     v
          SQLAlchemy / PostgreSQL
```

El dominio constituye el núcleo de las reglas del negocio. Los adaptadores permiten conectar ese núcleo con los mecanismos externos.

## 3.4. Regla de dependencia

La regla fundamental consiste en dirigir las dependencias hacia el núcleo de la aplicación.

El dominio no debe conocer FastAPI, SQLAlchemy ni PostgreSQL. Los casos de uso deben depender de abstracciones y no de implementaciones concretas.

De esta manera, los detalles técnicos pueden cambiar sin obligar a modificar las reglas centrales del negocio.

# 4. Separación de responsabilidades por capas

El proyecto organiza sus componentes en paquetes que representan responsabilidades diferenciadas.

## 4.1. Capa de dominio

**Ubicación:** `domain/`

Es el núcleo del sistema. Contiene los conceptos y las reglas fundamentales del negocio.

Responsabilidades:

- Definir las entidades del dominio.
- Establecer las reglas y validaciones propias del negocio.
- Definir las interfaces o puertos que necesita la aplicación.
- Evitar dependencias de frameworks y tecnologías externas.

Entre sus componentes se encuentran:

- Entidades de productos y usuarios.
- Interfaces de repositorios.
- Excepciones del dominio y de la aplicación, según su ubicación en el proyecto.

**Decisión:** las reglas del negocio deben permanecer independientes de la tecnología utilizada para exponer o almacenar la información.

## 4.2. Capa de aplicación

**Ubicación:** `application/`

Contiene los casos de uso que coordinan las operaciones del sistema.

Responsabilidades:

- Implementar las operaciones disponibles para los usuarios del sistema.
- Coordinar la interacción con las entidades del dominio.
- Utilizar los puertos definidos para acceder a servicios externos.
- Aplicar las reglas necesarias para completar cada operación.
- Mantenerse independiente de los detalles de persistencia y comunicación HTTP.

Entre sus componentes se encuentran:

| Archivo | Responsabilidad |
|---|---|
| `use_cases.py` | Casos de uso relacionados con productos |
| `usuario_use_cases.py` | Casos de uso relacionados con usuarios |
| `__init__.py` | Identifica el paquete Python |

**Decisión:** los casos de uso representan las operaciones del sistema y no deben contener detalles específicos de HTTP, SQL o configuración de infraestructura.

## 4.3. Capa de infraestructura

**Ubicación:** `infrastructure/`

Contiene las implementaciones técnicas que permiten conectar la aplicación con tecnologías y servicios externos.

Responsabilidades:

- Implementar los puertos de persistencia.
- Gestionar las conexiones y sesiones con PostgreSQL.
- Utilizar SQLAlchemy para las operaciones de persistencia.
- Proporcionar los mecanismos de integración con FastAPI.
- Implementar los mecanismos técnicos de autenticación y autorización.
- Gestionar la comunicación entre la aplicación y los componentes externos.

**Decisión:** los detalles técnicos se concentran en esta capa para evitar que contaminen el dominio y los casos de uso.
```


# 5. Inversión de dependencias y puertos

## 5.1. Inversión de dependencias

Se aplica el principio de inversión de dependencias para reducir el acoplamiento entre los casos de uso y las implementaciones concretas de infraestructura.

La capa de aplicación trabaja con abstracciones definidas mediante interfaces o puertos. La infraestructura proporciona las implementaciones correspondientes.

Esto permite que los casos de uso no dependan directamente de SQLAlchemy ni de PostgreSQL.

## 5.2. Patrón Repository

Se utiliza el patrón Repository para separar la lógica de acceso a datos de la lógica de negocio.

Los repositorios encapsulan las operaciones de persistencia y proporcionan una interfaz que puede ser utilizada por los casos de uso.

Entre sus responsabilidades están:

- Guardar entidades.
- Consultar entidades por identificador.
- Recuperar colecciones de entidades.
- Actualizar información.
- Eliminar registros, cuando la operación está implementada.

**Decisión:** los casos de uso acceden a los datos mediante los puertos de repositorio y no ejecutan consultas SQL directamente.

## 5.3. Beneficios

- Facilita las pruebas utilizando implementaciones simuladas.
- Permite cambiar el mecanismo de persistencia.
- Reduce el acoplamiento entre aplicación e infraestructura.
- Centraliza las operaciones de acceso a datos.

# 6. Persistencia: PostgreSQL y SQLAlchemy

## 6.1. Selección de PostgreSQL

Se seleccionó PostgreSQL como sistema gestor de bases de datos relacional.

La elección permite disponer de persistencia estructurada, integridad referencial y transacciones para proteger las operaciones de datos.

## 6.2. Selección de SQLAlchemy

Se utiliza SQLAlchemy como herramienta de mapeo objeto-relacional (ORM).

Su función es facilitar la interacción entre los objetos Python y las tablas de PostgreSQL.

La infraestructura contiene los modelos ORM y la configuración necesaria para establecer las conexiones y sesiones de base de datos.

## 6.3. Gestión de sesiones

Las sesiones permiten ejecutar operaciones de persistencia dentro de un contexto controlado.

La gestión adecuada de las sesiones es importante para liberar recursos y mantener la consistencia de las operaciones.

**Decisión:** la configuración de la conexión y los detalles de SQLAlchemy permanecen en infraestructura.

## 6.4. Configuración externa

Los parámetros de conexión y otros valores de configuración se gestionan mediante variables de entorno.

El archivo `.env` permite mantener la configuración local fuera del código fuente.

El archivo `.env` debe excluirse del control de versiones mediante `.gitignore`.

Las credenciales y claves secretas nunca deben incorporarse directamente al repositorio.

# 7. API REST y FastAPI

## 7.1. Selección de FastAPI

Se seleccionó FastAPI como framework para exponer las funcionalidades del sistema mediante una API REST.

Entre sus características relevantes se encuentran:

- Definición de endpoints mediante operaciones HTTP.
- Validación de datos de entrada.
- Integración con modelos Pydantic.
- Sistema de dependencias.
- Generación automática de documentación OpenAPI.
- Compatibilidad con programación asíncrona cuando se requiere.

## 7.2. Responsabilidades de la API

La API representa el punto de entrada para los clientes externos.

Sus responsabilidades incluyen:

- Recibir solicitudes HTTP.
- Validar los datos recibidos.
- Invocar los casos de uso correspondientes.
- Transformar los resultados en respuestas HTTP.
- Comunicar los errores mediante códigos de estado apropiados.

**Decisión:** los endpoints no deben implementar directamente las reglas centrales del negocio ni contener consultas SQL.

## 7.3. Documentación automática

FastAPI genera documentación interactiva a partir de los endpoints y sus esquemas.

Las interfaces disponibles son:

- `/docs`: documentación interactiva Swagger UI.
- `/redoc`: documentación ReDoc.
- `/openapi.json`: especificación OpenAPI.

# 8. Inyección de dependencias

Se utiliza el mecanismo de inyección de dependencias de FastAPI para proporcionar a los endpoints los componentes que necesitan.

Este mecanismo permite construir y entregar las dependencias requeridas por las operaciones de la API.

Entre los componentes que pueden suministrarse están:

- Casos de uso.
- Repositorios.
- Sesiones de base de datos.
- Servicios relacionados con autenticación.

**Decisión:** la creación y provisión de dependencias se centraliza para reducir el acoplamiento y facilitar las pruebas.

En las pruebas se pueden sustituir dependencias reales por implementaciones controladas o simuladas.

# 9. Gestión de errores

La gestión de errores permite comunicar fallos de forma controlada y mantener separadas las responsabilidades de cada capa.

## 9.1. Errores del dominio

Representan situaciones en las que se incumplen reglas de negocio.

Por ejemplo, un producto no debe tener un precio menor o igual a cero ni un stock negativo, de acuerdo con las validaciones definidas para la entidad.

## 9.2. Errores de persistencia

Los errores producidos durante las operaciones de base de datos se gestionan en la infraestructura.

El repositorio puede encapsular los errores técnicos y exponer excepciones propias de la aplicación, evitando propagar detalles internos de SQLAlchemy hacia los endpoints.

## 9.3. Traducción a respuestas HTTP

La API transforma los errores de aplicación en respuestas HTTP adecuadas.

Se busca que el cliente reciba información útil sin exponer credenciales, consultas SQL, trazas internas ni detalles sensibles de infraestructura.

**Decisión:** los errores deben gestionarse de acuerdo con la capa en la que se producen y traducirse a respuestas comprensibles en el límite de la API.

# 10. Seguridad: autenticación y autorización

## 10.1. Autenticación mediante JWT

El proyecto utiliza JSON Web Tokens (JWT) para gestionar la autenticación de los usuarios.

Después de validar las credenciales, el sistema puede generar un token que permite identificar al usuario en solicitudes posteriores.

El token contiene información de identidad y los datos necesarios para validar la sesión, de acuerdo con la configuración de seguridad de la aplicación.

## 10.2. Protección de contraseñas

Las contraseñas no deben almacenarse en texto plano.

Se utiliza Argon2 mediante la biblioteca de hashing configurada en el proyecto para almacenar verificadores de contraseña de forma segura.

La validación de credenciales compara la contraseña proporcionada con el hash almacenado.

## 10.3. Autorización por roles

El sistema contempla mecanismos de autorización basados en roles para controlar el acceso a determinadas operaciones.

La autenticación permite comprobar quién realiza una solicitud; la autorización determina qué operaciones puede realizar ese usuario.

**Decisión:** la seguridad se implementa mediante mecanismos reutilizables, evitando duplicar las validaciones de identidad y permisos en cada operación.

## 10.4. Protección de información sensible

Las claves secretas, contraseñas de base de datos y demás credenciales se gestionan mediante variables de entorno.

No deben registrarse en archivos de control de versiones ni exponerse en mensajes de error.

# 11. Interfaz web

El proyecto incorpora una interfaz web ubicada en el directorio `web/`.

Esta interfaz permite interactuar con las funcionalidades del sistema desde un navegador.

La aplicación FastAPI proporciona el acceso a los recursos estáticos y sirve el documento HTML principal desde la ruta raíz, según la configuración de la aplicación.

La interfaz web se comunica con la API para ejecutar las operaciones disponibles.

**Decisión:** mantener los recursos de presentación separados de la lógica de negocio y de los componentes de persistencia.

Esta separación facilita que la interfaz pueda evolucionar sin modificar las reglas del dominio.

# 12. Pruebas y calidad del software

Las pruebas permiten verificar el comportamiento de los componentes y reducir el riesgo de introducir errores durante los cambios.

## 12.1. Pruebas unitarias

Verifican el comportamiento de componentes individuales, como entidades y casos de uso.

Permiten comprobar las reglas del negocio sin depender necesariamente de servicios externos.

## 12.2. Pruebas de integración

Comprueban la interacción entre distintos componentes del sistema.

Permiten detectar problemas relacionados con la conexión entre capas y con los mecanismos de persistencia o integración.

## 12.3. Pruebas de API

Verifican el comportamiento de los endpoints, sus respuestas HTTP, la validación de datos y los mecanismos de seguridad.

## 12.4. Cobertura de código

Se utiliza pytest para ejecutar las pruebas y pytest-cov para medir la cobertura.

En una ejecución documentada del proyecto se obtuvieron los siguientes resultados:

| Indicador | Resultado |
|---|---:|
| Pruebas ejecutadas | 69 |
| Pruebas aprobadas | 69 |
| Pruebas fallidas | 0 |
| Cobertura | 96 % |
| Instrucciones sin cubrir | 17 |
| Tiempo de ejecución | 2,92 segundos |

La cobertura del 96 % corresponde a los módulos `domain`, `application` e `infrastructure` incluidos en aquella medición. No representa necesariamente la cobertura total de `main.py` ni de la interfaz web.

## 12.5. Calidad y mantenibilidad

Se consideran prácticas importantes:

- Mantener responsabilidades bien delimitadas.
- Evitar duplicación de código.
- Utilizar nombres descriptivos.
- Mantener las dependencias controladas.
- Ejecutar las pruebas después de los cambios.
- Excluir archivos temporales, secretos y resultados de pruebas del repositorio.

# 13. Principios y patrones de diseño aplicados

Las principales decisiones de diseño se apoyan en los siguientes principios y patrones.

| Principio o patrón | Aplicación en el proyecto |
|---|---|
| Arquitectura Hexagonal | Separación entre núcleo y mecanismos externos |
| Inversión de dependencias | Uso de abstracciones para conectar las capas |
| Repository | Encapsulación del acceso a datos |
| Inyección de dependencias | Provisión de componentes requeridos por los endpoints |
| Separación de responsabilidades | Distribución del código por capas |
| Bajo acoplamiento | Reducción de dependencias entre componentes |
| Alta cohesión | Agrupación de funcionalidades relacionadas |
| Principio de responsabilidad única | Cada componente mantiene una responsabilidad definida |

Estos principios ayudan a mantener una estructura comprensible y preparada para evolucionar.

# 14. Decisiones descartadas y alternativas

Durante el diseño se consideran alternativas que pueden resultar válidas en otros contextos, pero que no se seleccionaron como enfoque principal para este proyecto.

## 14.1. Acceso directo a la base de datos desde los endpoints

Se evita que los endpoints ejecuten directamente consultas SQL.

Esta alternativa habría mezclado responsabilidades de comunicación HTTP, lógica de negocio y persistencia.

Se prefirió utilizar casos de uso y repositorios.

## 14.2. Lógica de negocio dentro de los modelos ORM

Se evita utilizar los modelos de persistencia como único lugar para implementar las reglas del negocio.

La separación entre entidades del dominio y modelos ORM permite reducir la dependencia de la lógica central respecto de SQLAlchemy.

## 14.3. Arquitectura monolítica sin separación de capas

Aunque el proyecto se ejecuta como una aplicación desplegable única, se decidió mantener una separación interna de responsabilidades.

La organización hexagonal permite estructurar el código sin requerir una arquitectura distribuida ni microservicios.

# 15. Ventajas de las decisiones adoptadas

Las decisiones arquitectónicas ofrecen los siguientes beneficios:

- Mayor independencia de las tecnologías externas.
- Mejor organización del código fuente.
- Facilidad para localizar y modificar funcionalidades.
- Posibilidad de probar componentes de forma aislada.
- Mayor control sobre el acceso a datos.
- Separación entre reglas del negocio y mecanismos técnicos.
- Mejor preparación para incorporar nuevas funcionalidades.
- Mayor claridad en las responsabilidades de cada capa.

# 16. Limitaciones y mejoras futuras

La arquitectura proporciona una base organizada, pero el proyecto puede evolucionar mediante nuevas mejoras.

Entre las posibles líneas de trabajo se encuentran:

- Incorporar Alembic para gestionar las migraciones de la base de datos.
- Ampliar la cobertura de pruebas de los puntos de entrada y la interfaz web.
- Mejorar los registros de eventos y errores.
- Incorporar pruebas de rendimiento.
- Reforzar las políticas de autorización y auditoría.
- Automatizar las pruebas mediante integración continua.
- Incorporar validaciones adicionales de seguridad.
- Mejorar la gestión de configuración para distintos entornos.
- Ampliar la documentación técnica y de despliegue.

Estas mejoras se consideran posibles evoluciones y no deben interpretarse como funcionalidades ya implementadas.

# 17. Conclusión

El proyecto adopta Arquitectura Hexagonal para separar las reglas del negocio de los detalles técnicos y organizar el código mediante responsabilidades claramente definidas.

La combinación de Python, FastAPI, SQLAlchemy y PostgreSQL proporciona una base tecnológica para desarrollar una API REST con persistencia de datos.

La utilización de puertos, repositorios e inyección de dependencias reduce el acoplamiento y facilita las pruebas.

Los mecanismos de autenticación, autorización y protección de contraseñas contribuyen a la seguridad del sistema.

Finalmente, la documentación de estas decisiones permite comprender los criterios utilizados durante el desarrollo y proporciona una referencia para el mantenimiento y la evolución futura del software.

---

**Fin del documento.**
