class ControllerAnalizador:
    def __init__(self, model, view):
        self.model = model
        self.view = view

    def analizar_texto(self):
        texto = self.view.obtener_texto()

        if texto.strip() == "":
            self.view.mostrar_advertencia("Por favor ingrese un texto para analizar.")
            return

        try:
            resultado = self.model.analizar_sentimiento(texto)
            self.view.mostrar_resultado(resultado)
        except Exception as e:
            self.view.mostrar_error(f"Error al analizar el texto: {str(e)}")
