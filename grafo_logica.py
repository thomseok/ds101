import math
from estructuras_lineales import ListaEnlazada, TablaHash, Conjunto

class GrafoBus:
    def __init__(self):
        self.lista_adyacencia = TablaHash()
        self.coordenadas = TablaHash()

    def agregar_nodo(self, nombre, lat, lon):
        if nombre not in self.lista_adyacencia:
            self.lista_adyacencia[nombre] = ListaEnlazada()
            self.coordenadas[nombre] = (lat, lon)

    def agregar_arista(self, origen, destino):
        if origen in self.lista_adyacencia and destino in self.lista_adyacencia:
            lat1, lon1 = self.coordenadas[origen]
            lat2, lon2 = self.coordenadas[destino]
            distancia = self.calcular_haversine(lat1, lon1, lat2, lon2)
            
            datos_arista = TablaHash()
            datos_arista["destino"] = destino
            datos_arista["peso_metros"] = round(distancia, 2)
            datos_arista["coords_destino"] = (lat2, lon2)

            self.lista_adyacencia[origen].append(datos_arista)

    def calcular_haversine(self, lat1, lon1, lat2, lon2):
        R = 6371000 
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)
        
        a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
        return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    def obtener_ruta_ordenada_coords(self, nodo_inicio):
        camino = ListaEnlazada()
        visitados = Conjunto()
        actual = nodo_inicio
        
        if actual in self.coordenadas:
            camino.append(self.coordenadas[actual])

        while actual not in visitados and actual in self.lista_adyacencia:
            visitados.add(actual)
            vecinos = self.lista_adyacencia[actual]
            if vecinos.is_empty(): break
            
            # vecinos es ListaEnlazada, accedemos al primer elemento (índice 0)
            # el elemento es un TablaHash
            siguiente_nodo = vecinos[0]["destino"]
            camino.append(self.coordenadas[siguiente_nodo])
            actual = siguiente_nodo
            
        return camino

    def obtener_info_grafo(self):
        info = ListaEnlazada()
        total_dist = 0
        # items() devuelve ListaEnlazada de tuplas (clave, valor)
        for nodo, vecinos in self.lista_adyacencia.items():
            for v in vecinos:
                dist = v["peso_metros"]
                total_dist += dist
                info.append(f"{nodo} --> {v['destino']} ({dist} m)")
        return info, total_dist
