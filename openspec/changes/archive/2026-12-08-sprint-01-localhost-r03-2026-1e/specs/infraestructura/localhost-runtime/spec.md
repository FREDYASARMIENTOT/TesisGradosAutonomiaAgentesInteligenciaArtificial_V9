# Spec Delta — infraestructura/localhost-runtime

## Purpose

Establece cómo la plataforma se ejecuta localmente en Windows 11, cómo comprueba que el
servicio está sano y cómo se detiene de forma controlada, sin exponer la aplicación a la
red local ni a internet. Define además el contrato del estado del sistema que la pantalla
de inicio consume.

## ADDED Requirements

### Requirement: Enlace exclusivo a loopback

El servidor SHALL enlazarse exclusivamente a `127.0.0.1`. El servidor MUST NOT enlazarse a
`0.0.0.0` ni a cualquier otra interfaz de red, ni siquiera cuando el usuario no lo
especifique.

#### Scenario: Arranque por omisión

- **WHEN** el operador inicia la plataforma mediante el script de arranque sin indicar host
- **THEN** el servicio queda escuchando en `127.0.0.1` y la URL informada contiene esa
  dirección

#### Scenario: Intento de exponer el servicio

- **WHEN** se solicita un host distinto de una dirección de loopback
- **THEN** el arranque se rechaza y se explica que la plataforma no se expone a la red

### Requirement: Detección de puerto ocupado

El script de arranque SHALL comprobar la disponibilidad del puerto antes de iniciar el
servicio y SHALL NOT arrancar sobre un puerto ya ocupado. El puerto por omisión SHALL ser
`8077`, que es el puerto ya documentado por la plataforma.

#### Scenario: Puerto libre

- **WHEN** el puerto configurado no tiene ningún proceso escuchando
- **THEN** el servicio arranca en ese puerto y se informa la URL local exacta

#### Scenario: Puerto ocupado

- **WHEN** el puerto configurado ya está en uso
- **THEN** el arranque se detiene sin matar el proceso ajeno, se informa qué proceso lo
  ocupa y se indica cómo elegir otro puerto

### Requirement: Verificación de dependencias antes de arrancar

El script de arranque SHALL verificar que el intérprete de Python y las dependencias
declaradas en `requirements.txt` están disponibles antes de iniciar el servicio. Si falta
una dependencia, SHALL informarlo y SHALL NOT arrancar un servicio que vaya a fallar al
importar.

#### Scenario: Dependencia ausente

- **WHEN** el intérprete no puede importar un paquete requerido
- **THEN** el script informa cuál falta y termina sin dejar procesos iniciados

#### Scenario: Entorno completo

- **WHEN** el intérprete y todas las dependencias declaradas están disponibles
- **THEN** el script continúa y arranca el servicio

### Requirement: Comprobación de salud con contenido

El sistema SHALL exponer un endpoint de salud que informe el estado del backend, el estado
de la base de datos y la versión de la aplicación. El script de arranque SHALL consultarlo
tras iniciar el servicio y SHALL NOT declarar arranque exitoso basándose sólo en que el
proceso exista.

#### Scenario: Backend saludable

- **WHEN** el script consulta el endpoint de salud después de arrancar
- **THEN** recibe una respuesta con estado operativo, tipo de base de datos y versión, y la
  muestra al operador

#### Scenario: Backend que no responde

- **WHEN** el proceso existe pero el endpoint de salud no responde dentro del plazo
- **THEN** el arranque se declara fallido, se muestran las últimas líneas del registro y
  se indica cómo detener el proceso residual

### Requirement: Estado del sistema en la pantalla de inicio

La pantalla de inicio SHALL mostrar el nombre de la plataforma, el estado del backend, el
estado de la base de datos, el estado de los datos experimentales, la versión de la
aplicación y el acceso a los experimentos disponibles. El estado de los datos
experimentales SHALL reflejar si el experimento externo está cargado y verificado, y
SHALL NOT declararse disponible cuando sus artefactos esenciales falten.

#### Scenario: Servicio operativo con experimento verificado

- **WHEN** el operador abre la página principal con el servicio en marcha y el experimento
  externo verificado
- **THEN** se muestra el indicador de servicio activo, el estado de la base de datos, los
  datos experimentales como verificados, la versión y el enlace a experimentos

#### Scenario: Servicio operativo sin experimento

- **WHEN** el servicio está en marcha pero los artefactos del experimento externo no están
  accesibles
- **THEN** la pantalla informa que los datos experimentales no están disponibles y explica
  la causa, sin mostrar cifras del experimento

### Requirement: Registro de actividad sin datos personales

Los scripts y el servicio SHALL escribir registros que permitan diagnosticar fallos y
SHALL NOT incluir datos personales ni credenciales en ellos. Los registros SHALL
permanecer dentro del área local del proyecto.

#### Scenario: Registro de arranque

- **WHEN** el servicio arranca y se escribe su registro
- **THEN** el registro contiene marcas de tiempo, puerto, versión y errores, y no contiene
  nombres, documentos, correos ni claves

### Requirement: Detención controlada

El sistema SHALL proporcionar un script de detención que termine únicamente los procesos
que él mismo inició, identificados por un archivo de estado local. El script SHALL NOT
terminar procesos ajenos que casualmente ocupen el mismo puerto. El script de estado SHALL
informar si el servicio está activo, su URL y su identificador de proceso.

#### Scenario: Detención del servicio iniciado por el script

- **WHEN** el operador ejecuta el script de detención con el servicio en marcha
- **THEN** el proceso registrado termina, el archivo de estado se limpia y el puerto queda
  libre

#### Scenario: Detención sin servicio activo

- **WHEN** el operador ejecuta el script de detención sin servicio en marcha
- **THEN** el script informa que no había nada que detener y termina sin error

#### Scenario: Proceso ajeno en el puerto

- **WHEN** el puerto está ocupado por un proceso que no fue iniciado por el script
- **THEN** el script de detención se niega a terminarlo e informa su identificador y nombre

### Requirement: Reproducibilidad del arranque

El procedimiento de arranque SHALL estar documentado en una guía de ejecución local que
indique el comando de inicio, el comando de detención, el comando de estado, la URL exacta
y el puerto utilizado. La guía SHALL NOT depender de rutas absolutas de una máquina
concreta para las instrucciones de la aplicación.

#### Scenario: Guía publicada

- **WHEN** el operador consulta la guía de ejecución local
- **THEN** encuentra los tres comandos, la URL, el puerto y la ubicación de los registros
