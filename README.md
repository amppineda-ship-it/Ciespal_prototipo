# Plan Integral de Desarrollo de Digitalización - Mediateca CIESPAL

Sistema MVP multiplataforma (Android, iOS, Web) para la captura física de documentos, extracción de metadatos bibliográficos mediante **OCR (pytesseract)** + **NLP Regex**, validación manual (*Human-in-the-loop*) y generación de paquetes de exportación en formato **CSV MARC21 / ISBD** compatible con el sistema **Koha**.

---

## 📁 Estructura de Carpetas Recomendada

```
CIESPAL/
├── backend/
│   ├── app/
│   │   ├── main.py                # Servidor FastAPI y configuración de CORS
│   │   ├── database.py            # Persistencia de registros en JSON / SQLite
│   │   ├── schemas.py             # Definición de datos Pydantic (Etiquetas MARC21)
│   │   ├── services/
│   │   │   ├── ocr_service.py     # Procesamiento con pytesseract OCR y preprocesamiento de imagen
│   │   │   ├── nlp_service.py     # Extractor NLP/Regex para etiquetas 020a, 245a, 100a, etc.
│   │   │   └── export_service.py  # Generador de CSV estructurado bajo estándar Koha
│   │   └── routers/
│   │       ├── scan.py            # Endpoint POST /api/v1/scan para recibir y procesar fotos
│   │       ├── records.py         # Endpoints GET/PUT/PATCH/DELETE para edición Human-in-the-loop
│   │       └── export.py          # Endpoint POST /api/v1/export/csv para descargas en lote
│   ├── storage/
│   │   └── uploads/               # Almacenamiento de imágenes y PDFs escaneados
│   └── requirements.txt           # Dependencias de Python (FastAPI, pytesseract, Pillow, uvicorn)
│
└── frontend/
    ├── src/
    │   ├── assets/
    │   │   └── main.css           # Sistema de diseño UI moderno (Dark Glassmorphism)
    │   ├── components/
    │   │   ├── CameraScanner.vue   # Captura con cámara nativa / WebRTC y subida de archivos
    │   │   ├── MarcEditor.vue      # Formulario de revisión Human-in-the-loop con vista de texto OCR
    │   │   └── RecordList.vue      # Catálogo de documentos y botón de exportación CSV a Koha
    │   ├── stores/
    │   │   └── recordStore.ts     # Gestión de estado (Pinia), caché offline e integración con API
    │   ├── App.vue                # Componente principal con barra de navegación y estados
    │   └── main.ts
    ├── capacitor.config.json      # Configuración para compilar aplicaciones nativas (Android APK / iOS)
    ├── package.json               # Dependencias (Vue 3, Capacitor, Axios, Lucide Icons)
    └── vite.config.ts
```

---

## 🏷️ Mapeo de Campos MARC21 para Koha

| Etiqueta MARC21 | Campo Bibliográfico | Descripción / Extracción |
| :--- | :--- | :--- |
| `020 $a / 022 $a` | Identificador Estándar | Extrae ISBN, ISSN o DOI |
| `245 $a` | Título Principal | Título exacto de la obra |
| `245 $b` | Subtítulo | Información secundaria del documento |
| `100 $a` | Autor Principal | Apellidos y Nombres |
| `700 $a` | Autores Secundarios | Coautores, compiladores o editores |
| `264 $a / 260 $a` | Lugar de Publicación | Ciudad o País de edición |
| `264 $b / 260 $b` | Editorial | Entidad responsable (ej. Ediciones CIESPAL) |
| `264 $c / 260 $c` | Año de Publicación | Año de edición |
| `300 $a` | Extensión Física | Extensión total (ej. 284 p. : il. ; 24 cm) |
| `650 $a` | Palabras Clave | Descriptores temáticos o materias |
| `520 $a` | Resumen (Abstract) | Síntesis generada del contenido |
| `856 $u` | Enlace del Documento | Enlace o URL al PDF/Imagen digitalizada |

---

## ⚡ Instrucciones para Ejecutar Localmente

### 1. Iniciar el Backend (Python + FastAPI)

```bash
cd backend

# Crear entorno virtual (Opcional recomendado)
python -m venv venv
# En Windows:
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Iniciar servidor Uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
> La documentación interactiva de la API estará disponible en `http://localhost:8000/docs`.

### 2. Iniciar el Frontend (Vue 3 + Vite)

```bash
cd frontend

# Instalar dependencias
npm install

# Iniciar servidor de desarrollo web
npm run dev
```
> Abre tu navegador en `http://localhost:3000`.

---

## 📱 Pasos y Comandos Exactos para Generar el Archivo APK de Android

Para probar este prototipo en un teléfono Android real, tienes dos opciones sencillas:

### OPCIÓN A: Compilación en la Nube (Gratis sin instalar Android Studio)

Si deseas generar el APK sin instalar gigabytes de SDKs en tu computadora local:

1. **Instalar Capacitor CLI globalmente**:
   ```bash
   npm install -g @capacitor/cli
   ```
2. **Subir tu proyecto a un repositorio en GitHub**.
3. **Usar GitHub Actions o Appflow (Cloud Build)**:
   - Registra tu proyecto en **Ionic Appflow** (plan gratuito) o configura una GitHub Action usando el workflow oficial `Mobile Build APK`.
   - La plataforma compilará el código y te dará un **código QR / enlace directo** para descargar el archivo `.apk` directamente en tu celular Android.

---

### OPCIÓN B: Compilación Local mediante Capacitor + Android Studio

Si tienes Android Studio instalado o deseas compilar localmente:

#### Paso 1: Generar el Build Web del Frontend
```bash
cd frontend
npm run build
```

#### Paso 2: Agregar la plataforma Android
```bash
npx cap add android
```

#### Paso 3: Sincronizar el código compilado con el proyecto nativo Android
```bash
npx cap sync android
```

#### Paso 4: Abrir el proyecto en Android Studio o compilar directamente desde terminal
* **Opción vía GUI**:
  ```bash
  npx cap open android
  ```
  En Android Studio, ve al menú superior: **Build > Build Bundle(s) / APK(s) > Build APK(s)**.
  Una vez finalizado, aparecerá una notificación con el enlace a la carpeta que contiene el archivo `app-debug.apk`.

* **Opción directa por Línea de Comandos**:
  ```bash
  cd android
  ./gradlew assembleDebug
  ```
  El archivo `.apk` listo para instalar se generará en:
  `frontend/android/app/build/outputs/apk/debug/app-debug.apk`

#### Paso 5: Instalación en el celular Android
1. Transfiere el archivo `app-debug.apk` a tu teléfono (por WhatsApp, Google Drive o cable USB).
2. Toca el archivo `.apk` en tu celular.
3. Si el sistema te lo pide, habilita **"Permitir la instalación desde fuentes desconocidas"**.
4. ¡Abre la aplicación **Mediateca CIESPAL** en tu teléfono y empieza a digitalizar!

---

## 💡 Prueba de la Cámara en Teléfono Móvil

Cuando abras la aplicación en tu celular Android:
1. Presiona el botón **Configuración (icono de engranaje)** en la parte superior.
2. Ingresa la dirección IP local de la computadora donde está ejecutándose el backend (ejemplo: `http://192.168.1.45:8000`).
3. Toca **"Abrir Cámara"** para capturar la portada de un libro de la Mediateca CIESPAL.
4. El sistema enviará la foto al servidor, extraerá los campos bibliográficos con OCR y abrirá el formulario *Human-in-the-loop* para revisión.
