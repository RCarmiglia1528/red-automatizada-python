# Auditoría y Respaldo de Redes

### Ejercicio práctico – Telecom Transandina

Este programa se desarrolló como parte de una tarea de la asignatura Programación y Automatización de Redes Inteligentes. Su propósito es aprender a utilizar herramientas que permitan realizar auditorías y respaldos de configuración de equipos de red utilizando Python y la librería Netmiko mediante conexiones SSH.

Para desarrollar el ejercicio, definimos una secuencia de trabajo: identificar el equipo, preparar los datos de conexión, intentar establecer comunicación y comprobar si esta fue exitosa. Si la conexión funciona, el programa obtiene la configuración del equipo y genera un archivo de respaldo con fecha y hora. Si ocurre algún problema, captura el error, lo registra y entrega un mensaje al usuario.

El programa incorpora distintas opciones para realizar pruebas de respaldo, simular errores de conexión, simular una auditoría SSH y conectarse a un equipo Cisco real. También cuenta con manejo de excepciones, registro de eventos mediante Logging y solicitud segura de credenciales, evitando almacenarlas directamente en el código.

Además, se incorporó un menú interactivo centrado, con colores para facilitar su lectura, limpieza de pantalla y mensajes de advertencia sobre la confidencialidad de los respaldos.

### Herramientas utilizadas

- Python 3.14.
- Netmiko y SSH.
- Logging para el registro de eventos.
- PowerShell.
- GitHub.
- Equipo Cisco ISR 1100 de laboratorio propio.

### Mi experiencia y aporte personal

Quise aprovechar este ejercicio para ir un poco más allá de lo solicitado. Por eso decidí complementar la actividad realizando pruebas con equipos Cisco reales de laboratorio.

Mi intención es relacionar los conocimientos que he adquirido durante mi experiencia laboral en redes con lo que estoy aprendiendo en programación, enfrentando nuevos desafíos, cometiendo errores y buscando soluciones.

No soy experto en programación, estoy aprendiendo, pero creo que llevar los contenidos a la práctica es una buena forma de comprenderlos mejor y seguir creciendo profesionalmente.

En relación con la prueba de acceso SSH, realicé una conexión con mi propio equipo Cisco ISR 1100 y comprobé que se generara correctamente el archivo de respaldo. En las evidencias adjuntas mostraré la ejecución y la generación del archivo, pero no su contenido, ya que la configuración del equipo es información confidencial.

Este repositorio es parte de ese proceso de aprendizaje.
