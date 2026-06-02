import tkinter as tk
from tkinter import messagebox


class ViewAnalizador:
    def __init__(self, root):
        self.controller = None
        self.root = root
        self.root.title("Analizador de Sentimientos")
        self.root.geometry("500x300")
        self.root.resizable(False, False)

        self.crear_interfaz()

    def set_controlador(self, controller):
        self.controller = controller

    def crear_interfaz(self):
        self.titulo = tk.Label(
            self.root,
            text="Analizador de Sentimientos",
            font=("Arial", 16, "bold")
        )
        self.titulo.pack(pady=15)

        self.label = tk.Label(
            self.root,
            text="Ingrese un texto para analizar:"
        )
        self.label.pack(pady=5)

        self.text_entry = tk.Entry(
            self.root,
            width=60
        )
        self.text_entry.pack(pady=10)

        self.analyze_button = tk.Button(
            self.root,
            text="Analizar",
            width=15,
            command=self._on_analizar
        )
        self.analyze_button.pack(pady=10)

        self.result_label = tk.Label(
            self.root,
            text="Resultado: ",
            font=("Arial", 12)
        )
        self.result_label.pack(pady=10)

    def _on_analizar(self):
        if self.controller:
            self.controller.analizar_texto()

    def obtener_texto(self):
        return self.text_entry.get()

    def mostrar_resultado(self, resultado):
        self.result_label.config(text=f"Resultado: {resultado}")

    def mostrar_advertencia(self, mensaje):
        messagebox.showwarning("Advertencia", mensaje)

    def mostrar_error(self, mensaje):
        messagebox.showerror("Error", mensaje)

    def run(self):
        self.root.mainloop()