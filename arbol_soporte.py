import os
from datetime import datetime
from estructuras_lineales import ListaEnlazada

RUTA_BASE = r"/home/thomseok/Work/ds101"
FILE_REPORTES = os.path.join(RUTA_BASE, "reportes.txt")

class NodoArbol:
    def __init__(self, texto, es_hoja=False, accion=None, etiqueta_input=None):
        self.texto = texto
        self.hijos = ListaEnlazada()
        self.es_hoja = es_hoja
        self.accion = accion 
        self.etiqueta_input = etiqueta_input 

    def agregar_hijo(self, nodo):
        self.hijos.append(nodo)

def guardar_reporte_txt(usuario, tipo_reporte, descripcion):
    if not os.path.exists(FILE_REPORTES):
        with open(FILE_REPORTES, "w") as f:
            pass
    
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = f"{fecha}|{usuario}|{tipo_reporte}|{descripcion}\n"
    
    try:
        with open(FILE_REPORTES, "a") as f:
            f.write(linea)
        return True
    except Exception:
        return False

def construir_arbol_ayuda():
    raiz = NodoArbol("¿En qué te podemos ayudar?")

    nodo_info = NodoArbol("Información de Rutas")
    hoja_rutas = NodoArbol("Ver Lista de Rutas", es_hoja=True, accion="IR_RUTAS")
    hoja_mapa = NodoArbol("Ver Mapa en vivo", es_hoja=True, accion="IR_MAPA")
    nodo_info.agregar_hijo(hoja_rutas)
    nodo_info.agregar_hijo(hoja_mapa)

    nodo_reportes = NodoArbol("Realizar un Reporte")
    hoja_objeto = NodoArbol("Reportar Objeto Perdido", es_hoja=True, accion="INPUT_REPORTE", etiqueta_input="Describe el objeto y dónde lo perdiste:")
    hoja_queja = NodoArbol("Queja de Conductor/Bus", es_hoja=True, accion="INPUT_REPORTE", etiqueta_input="Describe la situación, placa o número de bus:")
    nodo_reportes.agregar_hijo(hoja_objeto)
    nodo_reportes.agregar_hijo(hoja_queja)

    raiz.agregar_hijo(nodo_info)
    raiz.agregar_hijo(nodo_reportes)

    return raiz
