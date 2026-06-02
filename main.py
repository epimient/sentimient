import tkinter as tk

from model import AnalizadorSentimiento
from controller import ControllerAnalizador
from view import ViewAnalizador


if __name__ == "__main__":
    root = tk.Tk()
    model = AnalizadorSentimiento()
    view = ViewAnalizador(root)
    controller = ControllerAnalizador(model, view)

    view.set_controlador(controller)
    view.run()