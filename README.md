# 📊 Dashboard Financiero Ejecutivo

¡Hola Juan! Hemos refactorizado el proyecto para que sea **mucho más fácil de mantener, leer y modificar a futuro con IA**. 

Anteriormente todo el proyecto vivía en un solo archivo de 2,000 líneas (`indicador6.py`), lo cual dificultaba pedirle modificaciones a herramientas como ChatGPT o Claude porque el código era muy largo y se perdía el contexto. 

Ahora, **la lógica y las fórmulas son exactamente las mismas**, pero el proyecto está organizado por piezas (como legos).

---

## 📁 ¿Qué hace cada carpeta y archivo?

```text
JuanProyecto/
├── app.py                 ← 🚀 PUNTO DE ENTRADA: Ejecuta este archivo para arrancar el servidor.
├── Procfile               ← ☁️ Configuración para subir a Render (Producción).
├── requirements.txt       ← 📦 Lista de paquetes necesarios (Flask, Dash, Pandas, etc).
├── assets/
│   └── Logo.png           ← 🖼️ Carpeta para imágenes (aquí va el logo).
│
├── core/                  ← 🧠 CEREBRO DEL PROYECTO (Lógica y Fórmulas)
│   ├── config.py          ← Catálogos de cuentas, meses y variables globales.
│   ├── procesador.py      ← Lee el Excel y calcula el Balance y Estado de Resultados.
│   ├── indicadores.py     ← Calcula los 8 KPIs (Días CxC, Prueba Ácida, etc).
│   └── flujo.py           ← Calcula el Flujo de Efectivo (Método Indirecto / YTD).
│
├── ui/                    ← 🎨 DISEÑO Y APARIENCIA
│   └── layout.py          ← Todo el HTML, colores, estructura de las pestañas y tablas.
│
└── callbacks/             ← ⚙️ INTERACCIONES (Cuando el usuario hace clic)
    ├── cb_upload.py       ← ¿Qué pasa cuando subes los Excels? (Integra todo el `core/`).
    ├── cb_vistas.py       ← ¿Cómo se muestran las tablas transpuestas y los gráficos de barras/líneas?
    └── cb_comparacion.py  ← Todo el código de las comparativas entre "Mes A" y "Mes B".
```

---

## 🤖 ¿Cómo pedirle cambios a la IA a futuro?

Si quieres cambiar algo, **ya no tienes que pasarle todo el proyecto a la IA**. Solo pásale el archivo específico de lo que quieres cambiar:

1. **"Quiero agregar un nuevo indicador financiero"**
   👉 Pásale a la IA el archivo: `core/indicadores.py`
2. **"Quiero cambiar colores, mover una pestaña o cambiar la tabla"**
   👉 Pásale a la IA el archivo: `ui/layout.py`
3. **"Quiero cambiar la fórmula del Flujo de Efectivo"**
   👉 Pásale a la IA el archivo: `core/flujo.py`
4. **"Las cuentas del Balance cambiaron de nombre en el Excel"**
   👉 Pásale a la IA el archivo: `core/config.py` (ahí están los catálogos).
5. **"Quiero cambiar cómo se ve el panel de comparación entre meses"**
   👉 Pásale a la IA el archivo: `callbacks/cb_comparacion.py`

---

## 💻 ¿Cómo correrlo en tu computadora (Local)?

1. Asegúrate de tener **Python 3.11, 3.12 o 3.13** instalado.
2. Abre la terminal en la carpeta del proyecto.
3. Instala las dependencias (solo se hace la primera vez):
   ```bash
   pip install -r requirements.txt
   ```
4. Arranca el servidor:
   ```bash
   python app.py
   ```
5. Ve a tu navegador y abre: `http://localhost:8050/`

---

## ☁️ ¿Cómo subirlo a Render (Producción)?

Para que las modificaciones se apliquen en Render:

1. **Borra el archivo viejo**: Puedes eliminar `indicador6.py` o `est_res_pru_5.py` de la carpeta, ya no se usan.
2. **Sube los nuevos archivos a GitHub**: Sube toda esta nueva estructura (las carpetas `core`, `ui`, `callbacks`, `assets` y los archivos `app.py`, `Procfile`, `requirements.txt`).
3. **Render lo hará automático**: Cuando hagas "Commit & Push" a la rama `main` en GitHub, Render detectará el cambio y usará el `Procfile` y el `requirements.txt` para instalar y levantar la aplicación (usando `app.py`). ¡No tienes que configurar nada más en Render!

> **Nota:** El `Procfile` ya fue actualizado a `web: gunicorn app:server` para que Render sepa que ahora debe ejecutar `app.py`.
