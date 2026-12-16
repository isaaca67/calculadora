
import ast
import json
import os
import operator
from datetime import datetime

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle


class Calculadora(App):

    def build(self):

        Window.size = (420, 650)
        Window.clearcolor = (0.06, 0.08, 0.12, 1)

        self.operacion = ""
        self.historial = []
        self.archivo = os.path.join(self.user_data_dir, "historial.json")

        self.cargar_historial()

        principal = BoxLayout(
            orientation="vertical",
            padding=18,
            spacing=12
        )
        titulo = Label(
            text="MI CALCULADORA",
            font_size=22,
            bold=True,
            color=(0.3, 0.85, 0.85, 1),
            size_hint=(1, 0.08)
        )

        principal.add_widget(titulo)

        self.pantalla = Label(
            text="0",
            font_size=42,
            color=(1, 1, 1, 1),
            halign="right",
            valign="middle",
            size_hint=(1, 0.20)
        )

        self.pantalla.bind(
            size=self.pantalla.setter("text_size")
        )

        principal.add_widget(self.pantalla)

        botones = [
            ["C", "⌫", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["+/-", "0", ".", "="],
            ["Historial", "Borrar", "", ""]
        ]

        teclado = GridLayout(
            cols=4,
            spacing=10,
            size_hint=(1, 0.72)
        )

        for fila in botones:

            for texto in fila:

                if texto == "=":
                    color = (0.10, 0.65, 0.55, 1)

                elif texto in ["+", "-", "×", "÷", "%"]:
                    color = (0.15, 0.35, 0.55, 1)

                elif texto in ["C", "Borrar"]:
                    color = (0.65, 0.20, 0.25, 1)

                elif texto == "Historial":
                    color = (0.40, 0.30, 0.65, 1)

                elif texto == "+/-":
                    color = (0.65, 0.40, 0.15, 1)

                else:
                    color = (0.15, 0.19, 0.27, 1)

                boton = Button(
                    text=texto,
                    font_size=19,
                    color=(1, 1, 1, 1),
                    background_normal="",
                    background_color=(0, 0, 0, 0)
                )

                with boton.canvas.before:
                    Color(*color)
                    boton.rectangulo = RoundedRectangle(
                        pos=boton.pos,
                        size=boton.size,
                        radius=[14]
                    )

                boton.bind(
                    pos=self.actualizar_boton,
                    size=self.actualizar_boton
                )

                boton.bind(on_press=self.presionar)

                teclado.add_widget(boton)

        principal.add_widget(teclado)

        return principal

    # Actualizar la posicion y el tamaño de los botones

    def actualizar_boton(self, boton, valor):

        boton.rectangulo.pos = boton.pos
        boton.rectangulo.size = boton.size

    # Detectar los botones presionados

    def presionar(self, boton):

        texto = boton.text

        if texto == "":
            return

        if texto == "C":

            self.operacion = ""
            self.pantalla.text = "0"

        elif texto == "⌫":

            self.operacion = self.operacion[:-1]
            self.pantalla.text = self.operacion or "0"

        elif texto == "=":

            self.calcular()

        elif texto == "Historial":

            self.mostrar_historial()

        elif texto == "Borrar":

            self.borrar_historial()

        elif texto == "%":

            if self.operacion:
                self.operacion += "/100"
                self.pantalla.text = self.operacion

        elif texto == "+/-":

            if self.operacion:
                self.operacion += "*-1"
                self.pantalla.text = self.operacion

        else:

            if self.pantalla.text == "Error":
                self.operacion = ""

            if texto == "×":
                texto = "*"

            elif texto == "÷":
                texto = "/"

            self.operacion += texto
            self.pantalla.text = self.operacion

    # Evaluar operaciones de forma segura

    def evaluar(self, nodo):

        if isinstance(nodo, ast.Expression):

            return self.evaluar(nodo.body)

        elif isinstance(nodo, ast.Constant):

            if type(nodo.value) in (int, float):
                return nodo.value

        elif isinstance(nodo, ast.BinOp):

            operaciones = {
                ast.Add: operator.add,
                ast.Sub: operator.sub,
                ast.Mult: operator.mul,
                ast.Div: operator.truediv
            }

            tipo = type(nodo.op)

            if tipo in operaciones:

                izquierda = self.evaluar(nodo.left)
                derecha = self.evaluar(nodo.right)

                return operaciones[tipo](
                    izquierda, derecha
                )

        elif isinstance(nodo, ast.UnaryOp):

            if isinstance(nodo.op, ast.USub):

                return -self.evaluar(nodo.operand)

            elif isinstance(nodo.op, ast.UAdd):

                return self.evaluar(nodo.operand)

        raise ValueError("Operacion no permitida")

    # Realizar los calculos

    def calcular(self):

        try:

            expresion = self.operacion

            arbol = ast.parse(expresion, mode="eval")

            resultado = self.evaluar(arbol)

            if not isinstance(resultado, (int, float)):
                raise ValueError

            if isinstance(resultado, float):

                resultado = round(resultado, 8)

                if resultado.is_integer():
                    resultado = int(resultado)

            self.pantalla.text = str(resultado)

            fecha = datetime.now().strftime(
                "%d/%m/%Y %H:%M:%S"
            )

            registro = {
                "operacion": expresion,
                "resultado": resultado,
                "fecha": fecha
            }

            self.historial.append(registro)

            self.guardar_historial()

            self.operacion = str(resultado)

        except Exception:

            self.pantalla.text = "Error"
            self.operacion = ""

    # Cargar historial desde JSON

    def cargar_historial(self):

        if os.path.exists(self.archivo):

            try:

                with open(self.archivo, "r") as archivo:

                    datos = json.load(archivo)

                if isinstance(datos, list):

                    self.historial = []

                    for elemento in datos:

                        if isinstance(elemento, dict):

                            self.historial.append(elemento)

                        elif isinstance(elemento, str):

                            self.historial.append({
                                "operacion": elemento,
                                "resultado": "",
                                "fecha": "Registro anterior"
                            })

                else:

                    self.historial = []

            except (json.JSONDecodeError, OSError):

                self.historial = []

    # Guardar historial en JSON

    def guardar_historial(self):

        with open(self.archivo, "w") as archivo:

            json.dump(
                self.historial,
                archivo,
                indent=4,
                ensure_ascii=False
            )

    # Mostrar ventana del historial

    def mostrar_historial(self):

        contenedor = BoxLayout(
            orientation="vertical",
            padding=12,
            spacing=10
        )

        desplazamiento = ScrollView()

        lista = GridLayout(
            cols=1,
            spacing=12,
            size_hint_y=None
        )

        lista.bind(
            minimum_height=lista.setter("height")
        )

        if self.historial:

            for registro in reversed(self.historial):

                if isinstance(registro, dict):

                    operacion = registro.get("operacion", "")
                    resultado = registro.get("resultado", "")
                    fecha = registro.get("fecha", "")

                    texto = (
                        f"{operacion} = {resultado}\n"
                        f"[size=12][color=66cccc]"
                        f"{fecha}[/color][/size]"
                    )

                else:

                    texto = str(registro)

                etiqueta = Label(
                    text=texto,
                    markup=True,
                    font_size=17,
                    color=(1, 1, 1, 1),
                    size_hint_y=None,
                    height=65
                )

                lista.add_widget(etiqueta)

        else:

            lista.add_widget(
                Label(
                    text="No hay operaciones guardadas",
                    font_size=17,
                    size_hint_y=None,
                    height=50
                )
            )

        desplazamiento.add_widget(lista)

        contenedor.add_widget(desplazamiento)

        botones = BoxLayout(
            size_hint=(1, 0.18),
            spacing=10
        )

        limpiar = Button(
            text="Borrar historial",
            background_normal="",
            background_color=(0.65, 0.20, 0.25, 1)
        )

        cerrar = Button(
            text="Cerrar",
            background_normal="",
            background_color=(0.15, 0.35, 0.55, 1)
        )

        botones.add_widget(limpiar)
        botones.add_widget(cerrar)

        contenedor.add_widget(botones)

        ventana = Popup(
            title="Historial de operaciones",
            content=contenedor,
            size_hint=(0.90, 0.80)
        )

        limpiar.bind(
            on_press=lambda *args:
            self.limpiar_historial(ventana)
        )

        cerrar.bind(
            on_press=ventana.dismiss
        )

        ventana.open()

    # Limpiar historial

    def limpiar_historial(self, ventana):

        self.historial = []

        self.guardar_historial()

        ventana.dismiss()

        self.mostrar_historial()

        self.pantalla.text = "Historial borrado"

    # Boton para borrar todo el historial

    def borrar_historial(self):

        self.historial = []

        self.guardar_historial()

        self.pantalla.text = "Historial borrado"


if __name__ == "__main__":

    Calculadora().run()
