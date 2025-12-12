# Documentación del Proyecto: UNAL-Express

Este documento detalla la implementación manual de las estructuras de datos utilizadas en el proyecto, así como una visión general de la arquitectura del sistema.

## 1. Estructuras de Datos Lineales (Implementación Manual)

Para cumplir con los requisitos del curso de Estructuras de Datos, se han implementado manualmente las estructuras fundamentales (`ListaEnlazada`, `TablaHash`, `Conjunto`) en el archivo `estructuras_lineales.py`, evitando el uso de las implementaciones nativas de Python (`list`, `dict`, `set`) en la lógica principal.

### 1.1. Lista Enlazada (`ListaEnlazada`)

Se implementó una **Lista Simplemente Enlazada**. A diferencia de los arrays dinámicos de Python, esta estructura consiste en nodos donde cada uno apunta al siguiente.

*   **Componentes**:
    *   `Nodo`: Contiene el `dato` y un puntero `siguiente`.
    *   `ListaEnlazada`: Mantiene referencias a la `cabeza` (inicio) y `cola` (fin) para inserciones eficientes al final.

*   **Código Relevante**:
    ```python
    class Nodo:
        def __init__(self, dato=None):
            self.dato = dato
            self.siguiente = None

    class ListaEnlazada:
        def __init__(self):
            self.cabeza = None
            self.cola = None
            self.tamano = 0

        def append(self, dato):
            nuevo_nodo = Nodo(dato)
            if not self.cabeza:
                self.cabeza = nuevo_nodo
                self.cola = nuevo_nodo
            else:
                self.cola.siguiente = nuevo_nodo
                self.cola = nuevo_nodo
            self.tamano += 1
    ```
*   **Uso**: Se utiliza para almacenar listas de adyacencia en el grafo, hijos en el árbol y listas de resultados.

### 1.2. Tabla Hash (`TablaHash`)

Se implementó una **Tabla Hash** (Diccionario) para el almacenamiento de pares clave-valor con acceso promedio O(1).

*   **Manejo de Colisiones**: Se utilizó **Encadenamiento (Chaining)**. Cada "bucket" de la tabla es una `ListaEnlazada`. Si dos claves tienen el mismo hash, se almacenan en la misma lista enlazada.
*   **Función Hash**: Se utiliza la función `hash()` nativa de Python para obtener el índice inicial.

*   **Código Relevante**:
    ```python
    class TablaHash:
        def __init__(self, capacidad=100):
            self.buckets = ListaEnlazada()
            for _ in range(capacidad):
                self.buckets.append(ListaEnlazada()) # Inicializar buckets

        def __setitem__(self, clave, valor):
            indice = self._hash(clave)
            bucket = self.buckets[indice]
            # ... lógica para buscar y actualizar o insertar ...
            bucket.append((clave, valor))

        def __getitem__(self, clave):
            # ... lógica para buscar en el bucket correspondiente ...
    ```
*   **Uso**: Reemplaza a los diccionarios de Python en la estructura del grafo (nodos y aristas).

### 1.3. Conjunto (`Conjunto`)

Se implementó un **Conjunto (Set)** respaldado por la `TablaHash` implementada anteriormente.

*   **Lógica**: Almacena los elementos como claves en la tabla hash (con un valor dummy). Esto garantiza que no haya duplicados y permite búsquedas O(1).

*   **Código Relevante**:
    ```python
    class Conjunto:
        def __init__(self):
            self.mapa = TablaHash()

        def add(self, elemento):
            self.mapa[elemento] = True

        def __contains__(self, elemento):
            return elemento in self.mapa
    ```
*   **Uso**: Se utiliza para llevar el registro de nodos visitados durante los recorridos del grafo (BFS/DFS).

---

## 2. Estructuras de Datos No Lineales

Estas estructuras utilizan las implementaciones lineales manuales descritas anteriormente.

### 2.1. Grafo Ponderado (`GrafoBus`)

Ubicado en `grafo_logica.py`. Representa la red de transporte.

*   **Estructura**: Grafo dirigido y ponderado.
*   **Implementación**:
    *   `lista_adyacencia`: Es una `TablaHash` donde la clave es el nombre del nodo (parada) y el valor es una `ListaEnlazada` de aristas.
    *   Cada arista en la lista enlazada es, a su vez, una `TablaHash` con detalles como destino y peso.
    *   `coordenadas`: `TablaHash` que mapea nombres de paradas a tuplas (lat, lon).

*   **Código Relevante**:
    ```python
    class GrafoBus:
        def __init__(self):
            self.lista_adyacencia = TablaHash() # Diccionario manual
            self.coordenadas = TablaHash()

        def agregar_nodo(self, nombre, lat, lon):
            if nombre not in self.lista_adyacencia:
                self.lista_adyacencia[nombre] = ListaEnlazada() # Lista manual
    ```

### 2.2. Árbol N-ario (`NodoArbol`)

Ubicado en `arbol_soporte.py`. Representa el menú de ayuda y soporte.

*   **Estructura**: Árbol donde cada nodo puede tener múltiples hijos.
*   **Implementación**:
    *   `hijos`: Es una `ListaEnlazada` que contiene referencias a los nodos hijos.

*   **Código Relevante**:
    ```python
    class NodoArbol:
        def __init__(self, texto, ...):
            self.texto = texto
            self.hijos = ListaEnlazada() # Lista manual para los hijos

        def agregar_hijo(self, nodo):
            self.hijos.append(nodo)
    ```

---

## 3. Visión General del Sistema

### 3.1. Persistencia de Datos
*   **Usuarios (`db.py`)**: Sistema simple basado en archivos de texto (`usuarios.txt`). Permite registrar y verificar credenciales leyendo y escribiendo líneas separadas por comas.
*   **Rutas (`db_mongo.py`)**: Actualmente simula una base de datos (como MongoDB) devolviendo una lista estática de diccionarios con la información de las rutas y paradas.

### 3.2. Interfaz de Usuario (`app_unal_express.py`)
*   **Framework**: Se utiliza **Flet** (basado en Flutter) para crear la interfaz gráfica.
*   **Funcionamiento**:
    *   La aplicación gestiona el estado de la página (`page`) y actualiza los componentes visuales dinámicamente.
    *   Integra el grafo para calcular distancias y mostrar rutas en un mapa interactivo (`flet_map`).
    *   Integra el árbol de soporte para navegar por un menú de opciones jerárquico.
