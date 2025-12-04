
# QuickNote CLI

QuickNote es una herramienta de línea de comandos para tomar notas rápidamente desde Windows o Linux, con soporte para tags, archivado, renumeración y búsquedas avanzadas.  
No requiere interfaz gráfica ni dependencias complejas: es ideal para flujos de trabajo rápidos, terminal-first y productividad personal.

---

## ✨ Características principales

- 📝 **Agregar notas** rápidamente
- 🔠 **Tags automáticamente en minúsculas**
- 🔍 **Búsqueda por texto** (`search`)
- 🏷️ **Búsqueda por tags** (`tag work`)
- 🔢 **Renumeración secuencial** (`renum`)
- 📦 **Archivado seguro** (`archive`)
- 🗑️ **Eliminación de notas** (`delete`)
- 📄 **Listado completo** (`list`)
- 📚 Almacenamiento en **JSON estructurado**
- 📁 Archivos protegidos con lock para evitar corrupción
- 🧩 Código portable (Windows / Linux / macOS)

---

## 📂 Estructura del proyecto

```

quicknote/
│
├── quicknote.py
├── README.md
├── .gitignore
└── data/
    ├── apuntes.json       # notas activas
    └── archive.json       # notas archivadas

````

---

## 🚀 Instalación

Clona el repositorio:

```bash
git clone <tu-repo>
cd quicknote
````

Opcionalmente, instala dependencias:

```bash
pip install -r requirements.txt
```

> **Nota:** El programa funciona sin dependencias externas, excepto si deseas soporte de cifrado o file-locking.

---

## 🛠️ Uso

### ➕ Añadir una nota

```bash
python qn.py add -t work "Revisar el informe mensual"
```

O modo rápido (sin parámetros):

```bash
python quicknote.py
> escribir texto...
```

---

### 📄 Listar notas

```bash
python quicknote.py list
```

---

### 🔍 Buscar por texto

```bash
python quicknote.py search informe
```

---

### 🏷️ Buscar por tag

```bash
python quicknote.py tag work
```

---

### 🗑️ Borrar nota por número

```bash
python quicknote.py delete 3
```

---

### 📦 Archivar nota (en vez de borrarla)

```bash
python quicknote.py archive 3
```

---

### 🔢 Renumerar todas las notas

Esto reasigna secuencias desde 1, manteniendo el orden temporal original:

```bash
python quicknote.py renum
```

---

## 📁 Ubicación de los archivos

QuickNote guarda los datos en la carpeta `data/` en la raíz del proyecto:

```
data/apuntes.json   → notas activas
data/archive.json   → notas archivadas
```

Ambos son **JSON legibles por humanos** y pueden versionarse con Git si lo deseas.

---

## 🔐 Seguridad

* Escritura atómica → evita corrupción si se corta la energía
* Bloqueo de archivos (`FileLock`) para entornos multi-proceso
* JSON limpio y portable
* Soporte opcional para cifrado (si se activa)

---

## 📜 Licencia

MIT License. Libre para uso personal o profesional.

---

## 🤖 Autor

QuickNote CLI – 
* Desarrollado por =Chubasco=.
* Evaluado y optimizado con la ayuda de *Python Copilot (v2)*.
 