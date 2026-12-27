# JARVIS — Ecosistema Personal de IA

## Descripción

JARVIS es un proyecto personal de ingeniería de software cuyo objetivo es construir progresivamente un ecosistema de inteligencia artificial inspirado en el concepto de JARVIS de Iron Man.

El proyecto se desarrollará durante meses, avanzando mediante versiones funcionales y manteniendo una arquitectura modular, segura y escalable.

La meta no es construir todo desde el principio, sino comprender y desarrollar cada componente progresivamente.

---

## Objetivo

Construir un asistente personal capaz de evolucionar desde una interfaz básica de conversación hasta un ecosistema capaz de:

- Conversar mediante texto.
- Interactuar mediante voz.
- Mantener memoria.
- Utilizar herramientas y APIs.
- Analizar archivos.
- Automatizar tareas.
- Interactuar con el sistema operativo.
- Utilizar visión artificial.
- Gestionar agentes especializados.
- Proporcionar una interfaz propia.
- Interactuar con dispositivos autorizados.
- Mantener un sistema central de permisos y seguridad.

---

## Uso

Se inicia con `python main.py`. Estas órdenes funcionan sin API ni costo:

| Orden | Qué hace |
|---|---|
| `ayuda` | Muestra todas las órdenes |
| `me llamo Ro` / `¿cómo me llamo?` | Guarda y recuerda tu nombre |
| `nuevo proyecto JARVIS` | Registra un proyecto |
| `mis proyectos` | Lista los proyectos, su avance y su próximo paso |
| `ver proyecto JARVIS` | Muestra un proyecto con sus tareas numeradas |
| `fecha de JARVIS: 15/01/2027` | Pone la fecha límite del proyecto |
| `nueva tarea en JARVIS: probar el menú para mañana` | Agrega una tarea; la fecha es opcional |
| `mis tareas` | Lista las tareas pendientes de todos los proyectos |
| `próximo paso de JARVIS: probar el menú` | Agrega una tarea y la pone primero. Con un número (`próximo paso de JARVIS: 2`) elige una que ya existe |
| `terminé la tarea 1 de JARVIS` | Marca una tarea como hecha |
| `terminé el proyecto JARVIS` | Marca un proyecto como terminado |

Las fechas pueden ser `15/01/2027`, `15/01`, `15 de enero`, `hoy`, `mañana` o un día como `viernes`.

Si una orden tiene un error de escritura, JARVIS pregunta qué quisiste decir. Los registros técnicos se guardan en `logs/jarvis.log`.

---

## Roadmap

### FASE 0 — Planificación

- Definir arquitectura.
- Definir tecnologías.
- Preparar entorno.
- Crear repositorio.
- Definir seguridad.
- Documentar decisiones.

### FASE 1 — Primer prototipo

- Interfaz de texto.
- Núcleo JARVIS.
- Integración con un modelo de IA.
- Conversación básica.

### FASE 2 — Voz

- Speech-to-Text.
- Text-to-Speech.
- Comandos de voz.
- Conversación mediante voz.

### FASE 3 — Memoria

- Memoria temporal.
- Memoria persistente.
- Base de datos.
- Perfil del usuario.
- Preferencias.

### FASE 4 — Herramientas

- APIs.
- Web.
- Archivos.
- Calculadora.
- Fechas.
- Clima.
- Bases de datos.
- Servicios externos.

### FASE 5 — Control del computador

- Abrir aplicaciones.
- Ejecutar comandos autorizados.
- Crear archivos.
- Leer archivos.
- Automatizar tareas.

Las acciones potencialmente destructivas requerirán autorización explícita.

### FASE 6 — Visión

- Captura de pantalla.
- Análisis de imágenes.
- OCR.
- Reconocimiento visual.

### FASE 7 — Interfaz

- Aplicación de escritorio.
- Web.
- Móvil.
- Dashboard.

### FASE 8 — Agentes

- Agente principal.
- Programación.
- Investigación.
- Productividad.
- Archivos.
- Automatización.

### FASE 9 — Automatización

- Recordatorios.
- Rutinas.
- Procesamiento automático.
- Reportes.
- Monitoreo autorizado.

### FASE 10 — IoT

- Sensores.
- Dispositivos inteligentes.
- Automatización del hogar.

### FASE 11 — Ecosistema

Integración de:

- Núcleo.
- Memoria.
- Agentes.
- Herramientas.
- Automatización.
- PC.
- Web.
- IoT.

---

## Arquitectura conceptual

```text
                    USUARIO
                       │
                       ▼
              ┌────────────────┐
              │    INTERFAZ     │
              │  Voz / Texto    │
              └───────┬────────┘
                      │
                      ▼
              ┌────────────────┐
              │  JARVIS CORE   │
              │   Orquestador  │
              └───────┬────────┘
                      │
          ┌───────────┼───────────┐
          ▼           ▼           ▼
       MEMORIA    HERRAMIENTAS   VISIÓN
          │           │           │
          ▼           ▼           ▼
         DB          APIs       IMÁGENES
                      │
                      ▼
              ┌────────────────┐
              │ AUTOMATIZACIÓN │
              └───────┬────────┘
                      │
              ┌───────┼────────┐
              ▼       ▼        ▼
              PC     WEB       IoT

              