# Sentimient

Aplicación de escritorio para análisis de sentimientos en español construida con Python, tkinter y TextBlob.

---

## ¿Qué hace esta aplicación?

El usuario escribe un texto (por ejemplo, "Hoy es un día maravilloso") y la aplicación determina si el sentimiento de ese texto es **Positivo**, **Negativo** o **Neutro**.

Usa la librería [TextBlob](https://textblob.readthedocs.io/) para calcular la **polaridad** del texto, un valor entre -1.0 (muy negativo) y 1.0 (muy positivo).

| Polaridad | Sentimiento | Ejemplo |
|---|---|---|
| > 0 | Positivo | "Me encanta esta canción" |
| < 0 | Negativo | "Odio el tráfico" |
| = 0 | Neutro | "La puerta es azul" |

---

## Arquitectura MVC (Modelo-Vista-Controlador)

El código está organizado en **tres capas separadas**, cada una con una responsabilidad distinta. Esto se llama **MVC** y es una forma de mantener el código ordenado, fácil de cambiar y de entender.

### Los 3 archivos y sus responsabilidades

```
sentimient/
├── main.py         # El "director de orquesta" — junta todo
├── model.py        # El "cerebro" — analiza el texto
├── view.py         # La "pantalla" — lo que el usuario ve y toca
└── controller.py   # El "mensajero" — conecta la pantalla con el cerebro
```

### Diagrama de flujo

```
Usuario escribe texto
        │
        ▼
┌─────────────────┐
│     VISTA       │  (view.py)
│  ViewAnalizador │  Recibe el click del botón
└────────┬────────┘
         │ llama a
         ▼
┌─────────────────┐
│  CONTROLADOR    │  (controller.py)
│ Controller...   │  Valida, coordina
└────────┬────────┘
         │ pide análisis
         ▼
┌─────────────────┐
│    MODELO       │  (model.py)
│ Analizador...   │  Calcula sentimiento
└────────┬────────┘
         │ devuelve "Positivo"
         ▼
┌─────────────────┐
│  CONTROLADOR    │  Recibe el resultado
└────────┬────────┘
         │ actualiza
         ▼
┌─────────────────┐
│     VISTA       │  Muestra "Resultado: Positivo"
└─────────────────┘
```

### Explicación con una analogía

Imagina un restaurante:

| Componente | Rol en el restaurante | Rol en Sentimient |
|---|---|---|
| **Modelo** | El cocinero. Sabe cocinar (la lógica). | Sabe analizar sentimientos. |
| **Vista** | La mesera y el menú. Muestra opciones al cliente. | Muestra la ventana, botones, y resultados. |
| **Controlador** | El mesero que toma el pedido y se lo lleva al cocinero. | Toma el texto del usuario, se lo pasa al modelo, y trae el resultado a la pantalla. |

La **Vista** NO sabe cómo se cocina (no conoce la lógica de análisis).
El **Modelo** NO sabe que existe una ventana (no importa tkinter).
El **Controlador** es el único que conoce a ambos y los conecta.

---

## Recorrido del código (para dummies)

### main.py — El punto de partida

```python
import tkinter as tk
from model import AnalizadorSentimiento
from controller import ControllerAnalizador
from view import ViewAnalizador

if __name__ == "__main__":
    root = tk.Tk()                          # Crea la ventana principal
    model = AnalizadorSentimiento()         # Crea el modelo (cerebro)
    view = ViewAnalizador(root)             # Crea la vista (pantalla)
    controller = ControllerAnalizador(model, view)  # Crea el controlador (mensajero)

    view.set_controlador(controller)        # Le dice a la vista quién es el controlador
    view.run()                              # Arranca la aplicación
```

Este archivo **no hace nada por sí mismo**. Solo crea los tres componentes y los conecta entre sí.

---

### model.py — El cerebro (lógica de negocio)

```python
from abc import ABC, abstractmethod
from textblob import TextBlob

# ─── Clase abstracta ───────────────────────────────────
# Es como un "molde" o "contrato". Dice: cualquier analizador
# de sentimientos DEBE tener un método llamado analizar_sentimiento.
class Sentimiento(ABC):

    @abstractmethod
    def analizar_sentimiento(self, texto):
        pass  # No hace nada aquí, solo obliga a las hijas a implementarlo

# ─── Clase concreta ────────────────────────────────────
# Esta SÍ hace el trabajo real.
class AnalizadorSentimiento(Sentimiento):
    def __init__(self):
        self._texto = ""          # El "_" significa: "esto es privado, no tocar desde fuera"
        self._resultado = None    # También privado

    # ─── Propiedades (getters y setters) ───────────────
    # Permiten acceder a los atributos privados de forma controlada.

    @property
    def texto(self):
        return self._texto

    @texto.setter
    def texto(self, texto):
        self._texto = texto

    @property
    def resultado(self):
        return self._resultado  # Solo getter — no se puede asignar desde fuera

    # ─── Método principal ──────────────────────────────
    def analizar_sentimiento(self, texto):
        blob = TextBlob(texto)                     # Convierte el texto en un objeto analizable
        polaridad = blob.sentiment.polarity        # Obtiene un número entre -1.0 y 1.0

        if polaridad > 0:
            self._resultado = "Positivo"
        elif polaridad < 0:
            self._resultado = "Negativo"
        else:
            self._resultado = "Neutro"

        return self._resultado
```

#### ¿Por qué una clase abstracta?

Porque si mañana quieres usar otro método de análisis (por ejemplo, VADER o BERT), solo creas una nueva clase que herede de `Sentimiento`:

```python
class AnalizadorVader(Sentimiento):
    def analizar_sentimiento(self, texto):
        # Aquí iría la lógica con VADER
        return "Positivo"

# Y en main.py solo cambias:
# model = AnalizadorVader()   # en vez de AnalizadorSentimiento()
# ¡Todo lo demás sigue funcionando igual!
```

A esto se le llama **polimorfismo**: distintos objetos entienden el mismo mensaje (`analizar_sentimiento`) pero cada uno lo hace a su manera.

#### ¿Qué es @property?

Es una forma de hacer que un método se vea como un atributo:

```python
# Sin property tendrías que hacer:
obj.texto()        # llamar como método

# Con property puedes hacer:
obj.texto          # parece un atributo, pero por dentro es un método
```

Esto permite controlar **cómo se lee y escribe** cada atributo. Por ejemplo, podrías validar que el texto no esté vacío en el setter:

```python
@texto.setter
def texto(self, valor):
    if valor.strip() == "":
        raise ValueError("El texto no puede estar vacío")
    self._texto = valor
```

---

### view.py — La pantalla (interfaz gráfica)

```python
import tkinter as tk
from tkinter import messagebox

class ViewAnalizador:
    def __init__(self, root):
        self.controller = None              # Aún no sabemos quién es el controlador
        self.root = root
        self.root.title("Analizador de Sentimientos")
        self.root.geometry("500x300")
        self.root.resizable(False, False)   # La ventana no se puede redimensionar
        self.crear_interfaz()               # Construye todos los widgets

    def set_controlador(self, controller):
        # Le "inyectan" el controlador después de crearla
        self.controller = controller

    def crear_interfaz(self):
        # ─── Título ────────────────────────────────────
        self.titulo = tk.Label(self.root, text="Analizador de Sentimientos",
                               font=("Arial", 16, "bold"))
        self.titulo.pack(pady=15)

        # ─── Instrucción ───────────────────────────────
        self.label = tk.Label(self.root, text="Ingrese un texto para analizar:")
        self.label.pack(pady=5)

        # ─── Campo de texto ────────────────────────────
        self.text_entry = tk.Entry(self.root, width=60)
        self.text_entry.pack(pady=10)

        # ─── Botón ─────────────────────────────────────
        # Cuando el usuario hace click, se llama a _on_analizar
        self.analyze_button = tk.Button(self.root, text="Analizar",
                                        width=15, command=self._on_analizar)
        self.analyze_button.pack(pady=10)

        # ─── Etiqueta del resultado ────────────────────
        self.result_label = tk.Label(self.root, text="Resultado: ",
                                     font=("Arial", 12))
        self.result_label.pack(pady=10)

    def _on_analizar(self):
        """Se ejecuta cuando el usuario hace click en 'Analizar'"""
        if self.controller:                     # Si hay un controlador...
            self.controller.analizar_texto()    # ...que él se encargue

    def obtener_texto(self):
        """Devuelve lo que el usuario escribió"""
        return self.text_entry.get()

    def mostrar_resultado(self, resultado):
        """Actualiza la etiqueta con el resultado"""
        self.result_label.config(text=f"Resultado: {resultado}")

    def mostrar_advertencia(self, mensaje):
        """Muestra una ventana de advertencia"""
        messagebox.showwarning("Advertencia", mensaje)

    def mostrar_error(self, mensaje):
        """Muestra una ventana de error"""
        messagebox.showerror("Error", mensaje)

    def run(self):
        """Arranca el bucle principal de la aplicación"""
        self.root.mainloop()
```

**Detalle clave:** la vista NUNCA importa el modelo. No sabe que existe `AnalizadorSentimiento`. Solo conoce a su `controller` y le pide que haga las cosas. Esto es **desacoplamiento**: si cambias el modelo, la vista no se entera ni le importa.

---

### controller.py — El mensajero (lógica de coordinación)

```python
class ControllerAnalizador:
    def __init__(self, model, view):
        self.model = model    # Guarda una referencia al modelo
        self.view = view      # Guarda una referencia a la vista

    def analizar_texto(self):
        """Orquesta el flujo completo: vista → validación → modelo → vista"""
        # 1. Pide el texto a la vista
        texto = self.view.obtener_texto()

        # 2. Valida que no esté vacío
        if texto.strip() == "":
            self.view.mostrar_advertencia("Por favor ingrese un texto para analizar.")
            return

        # 3. Llama al modelo para que haga el análisis
        try:
            resultado = self.model.analizar_sentimiento(texto)
            # 4. Envía el resultado de vuelta a la vista
            self.view.mostrar_resultado(resultado)
        except Exception as e:
            # Si algo sale mal, muestra un error
            self.view.mostrar_error(f"Error al analizar el texto: {str(e)}")
```

El controlador es el único que conoce tanto al modelo como a la vista. Él se encarga de:

1. **Obtener datos** de la vista (`self.view.obtener_texto()`)
2. **Validarlos** (¿está vacío?)
3. **Procesarlos** con el modelo (`self.model.analizar_sentimiento(texto)`)
4. **Mostrar el resultado** en la vista (`self.view.mostrar_resultado(resultado)`)
5. **Manejar errores** (try/except)

---

## POO (Programación Orientada a Objetos)

### Las 4 clases del proyecto

| Clase | Archivo | ¿Qué es? |
|---|---|---|
| `Sentimiento` | `model.py` | Clase abstracta (molde/contrato) |
| `AnalizadorSentimiento` | `model.py` | Clase concreta que hereda de `Sentimiento` |
| `ViewAnalizador` | `view.py` | Clase concreta (la interfaz gráfica) |
| `ControllerAnalizador` | `controller.py` | Clase concreta (el coordinador) |

### 1. Abstracción

La clase `Sentimiento` es **abstracta**: no se puede usar directamente, solo sirve para que otras clases hereden de ella. Define un **contrato**: "todo analizador de sentimientos debe tener un método `analizar_sentimiento`".

```python
class Sentimiento(ABC):
    @abstractmethod
    def analizar_sentimiento(self, texto):
        pass  # No implementa nada
```

Si alguien intenta crear un `Sentimiento()` directamente, Python lanza un error:
```python
s = Sentimiento()  # ❌ TypeError: Can't instantiate abstract class
```

### 2. Herencia

`AnalizadorSentimiento` **hereda** de `Sentimiento`. Esto significa que:

- **Obliga** a implementar `analizar_sentimiento` (si no lo hace, Python también da error al instanciar).
- `AnalizadorSentimiento` **es un** `Sentimiento` (relación "es-un" / IS-A).

```python
class AnalizadorSentimiento(Sentimiento):  # Hereda de Sentimiento
    def analizar_sentimiento(self, texto):  # Implementa el método
        # ... lógica real aquí ...
```

### 3. Encapsulamiento

Los atributos `_texto` y `_resultado` tienen un guión bajo al inicio. Por convención en Python, eso significa "no tocar desde fuera". Se accede a ellos mediante **propiedades** (getters y setters):

```python
class AnalizadorSentimiento(Sentimiento):
    def __init__(self):
        self._texto = ""       # Privado
        self._resultado = None # Privado

    @property
    def texto(self):           # Getter — permite leer _texto
        return self._texto

    @texto.setter
    def texto(self, valor):    # Setter — permite escribir _texto
        self._texto = valor

    @property
    def resultado(self):       # Getter — solo lectura (no hay setter)
        return self._resultado
```

Esto permite que en el futuro agregues validación sin cambiar el código que usa la clase. Por ejemplo, podrías hacer que el setter de `texto` limpie espacios o rechace strings vacíos.

### 4. Polimorfismo

El polimorfismo significa "muchas formas". El método `analizar_sentimiento` tiene la misma **forma** (mismos parámetros, mismo nombre) pero puede tener distinto **comportamiento** según la clase que lo implemente.

```python
# Ambas clases entienden "analizar_sentimiento" pero funcionan distinto:
analizador_textblob = AnalizadorSentimiento()  # Usa TextBlob
analizador_vader = AnalizadorVader()           # Usa VADER

# El controlador no necesita saber cuál es cuál:
resultado = modelo.analizar_sentimiento("Texto de prueba")
# Funciona con cualquiera de los dos.
```

### 5. Inyección de dependencias (explicación para dummies)

**"Inyección de dependencias"** suena complicado, pero es simple:

> En lugar de que un objeto **cree** sus propias herramientas, las **recibe desde fuera**.

#### Sin inyección de dependencias (MAL):

```python
class ControllerAnalizador:
    def __init__(self):
        # El controlador CREA sus propias dependencias
        self.model = AnalizadorSentimiento()  # Acoplado
        self.view = ViewAnalizador(tk.Tk())   # Acoplado
```

**Problemas:**
- Si quieres cambiar `AnalizadorSentimiento` por `AnalizadorVader`, tienes que modificar el controlador.
- Si quieres probar el controlador sin abrir una ventana gráfica (por ejemplo, en un test automático), no puedes, porque `ViewAnalizador` crea un `tk.Tk()` en su constructor.

#### Con inyección de dependencias (BIEN):

```python
class ControllerAnalizador:
    def __init__(self, model, view):
        # Recibe todo desde fuera
        self.model = model
        self.view = view
```

**Ventajas:**
- **Desacoplamiento**: el controlador no sabe qué modelo concreto usa. Solo sabe que entiende `analizar_sentimiento(texto)`.
- **Testeabilidad**: puedes probar el controlador con modelos y vistas falsos:

```python
# En un test:
class ModeloFalso:
    def analizar_sentimiento(self, texto):
        return "Positivo"

class VistaFalsa:
    def __init__(self):
        self.resultado = None
    def obtener_texto(self):
        return "Texto de prueba"
    def mostrar_resultado(self, r):
        self.resultado = r
    def mostrar_advertencia(self, m):
        pass
    def mostrar_error(self, m):
        pass

modelo = ModeloFalso()
vista = VistaFalsa()
controller = ControllerAnalizador(modelo, vista)
controller.analizar_texto()
assert vista.resultado == "Positivo"  # ✅ Pasa la prueba
```

- **Flexibilidad**: cambiar el analizador es tan simple como pasar otra instancia:

```python
model = AnalizadorVader()   # Solo cambias esta línea
view = ViewAnalizador(root)
controller = ControllerAnalizador(model, view)  # Todo igual
```

En `main.py` esto se ve claramente:

```python
model = AnalizadorSentimiento()       # ← Crea el modelo
view = ViewAnalizador(root)           # ← Crea la vista
controller = ControllerAnalizador(
    model,                            # ← Inyecta el modelo
    view                              # ← Inyecta la vista
)
```

El controlador **recibe** el modelo y la vista ya creados. Él no los crea, solo los usa.

---

## ¿Y por qué todo esto es útil?

1. **Separación de responsabilidades**: cada archivo hace una cosa y la hace bien. Si hay un bug en el análisis, sabes que está en `model.py`. Si un botón no funciona, está en `view.py`.

2. **Fácil de modificar**: puedes cambiar cómo se ve la interfaz sin tocar la lógica. Puedes cambiar cómo se analiza el sentimiento sin tocar la interfaz.

3. **Fácil de probar**: puedes probar el modelo por separado, el controlador por separado, y la vista por separado.

4. **Escalable**: si quieres agregar una nueva forma de analizar sentimientos (ej: con una API, con machine learning, etc.), solo creas una nueva clase que herede de `Sentimiento`. El resto del código ni se entera.

---

## Requisitos

- Python 3.12 o superior
- pip

## Instalación

```bash
# 1. Crear entorno virtual
python -m venv venv

# 2. Activar el entorno
source venv/bin/activate    # Linux/Mac
# venv\Scripts\activate     # Windows

# 3. Instalar dependencias
pip install textblob

# 4. Descargar corpus de NLTK (necesario para TextBlob)
python -m textblob.download_corpora
```

## Uso

```bash
python main.py
```

Se abrirá una ventana. Escribe un texto y haz clic en **Analizar**.

## Licencia

MIT
