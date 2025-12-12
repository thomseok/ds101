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

    def __iter__(self):
        actual = self.cabeza
        while actual:
            yield actual.dato
            actual = actual.siguiente

    def __len__(self):
        return self.tamano

    def __getitem__(self, index):
        if index < 0 or index >= self.tamano:
            raise IndexError("Índice fuera de rango")
        
        actual = self.cabeza
        contador = 0
        while actual:
            if contador == index:
                return actual.dato
            actual = actual.siguiente
            contador += 1
        raise IndexError("Índice fuera de rango")

    def is_empty(self):
        return self.tamano == 0

class TablaHash:
    def __init__(self, capacidad=100):
        self.capacidad = capacidad
        self.tamano = 0
        # Usamos nuestra ListaEnlazada para los buckets (chaining)
        self.buckets = ListaEnlazada()
        for _ in range(capacidad):
            self.buckets.append(ListaEnlazada())

    def _hash(self, clave):
        return hash(clave) % self.capacidad

    def __setitem__(self, clave, valor):
        indice = self._hash(clave)
        bucket = self.buckets[indice]
        
        # Buscar si la clave ya existe para actualizar
        actual = bucket.cabeza
        while actual:
            k, v = actual.dato
            if k == clave:
                actual.dato = (clave, valor) # Actualizar valor
                return
            actual = actual.siguiente
        
        # Si no existe, agregar
        bucket.append((clave, valor))
        self.tamano += 1

    def __getitem__(self, clave):
        indice = self._hash(clave)
        bucket = self.buckets[indice]
        
        actual = bucket.cabeza
        while actual:
            k, v = actual.dato
            if k == clave:
                return v
            actual = actual.siguiente
        
        raise KeyError(f"Clave no encontrada: {clave}")

    def get(self, clave, default=None):
        try:
            return self[clave]
        except KeyError:
            return default

    def __contains__(self, clave):
        indice = self._hash(clave)
        bucket = self.buckets[indice]
        
        actual = bucket.cabeza
        while actual:
            k, v = actual.dato
            if k == clave:
                return True
            actual = actual.siguiente
        return False

    def items(self):
        resultado = ListaEnlazada()
        for bucket in self.buckets:
            for k, v in bucket:
                resultado.append((k, v))
        return resultado

    def keys(self):
        resultado = ListaEnlazada()
        for bucket in self.buckets:
            for k, v in bucket:
                resultado.append(k)
        return resultado

    def values(self):
        resultado = ListaEnlazada()
        for bucket in self.buckets:
            for k, v in bucket:
                resultado.append(v)
        return resultado

class Conjunto:
    def __init__(self):
        self.mapa = TablaHash()

    def add(self, elemento):
        self.mapa[elemento] = True

    def __contains__(self, elemento):
        return elemento in self.mapa

    def __iter__(self):
        return iter(self.mapa.keys())
