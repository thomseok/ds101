import os

DB_FILE = r"/home/thomseok/Work/ds101/usuarios.txt"

def inicializar_db():
    carpeta = os.path.dirname(DB_FILE)
    if not os.path.exists(carpeta):
        try:
            os.makedirs(carpeta)
        except OSError:
            pass
            
    if not os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "w") as f:
                pass
        except Exception:
            pass

def registrar_usuario(nombre, correo, contraseña):
    try:
        with open(DB_FILE, "r") as f:
            for linea in f:
                datos = linea.strip().split(",")
                if len(datos) == 3:
                    if datos[1] == correo:
                        return False
        
        with open(DB_FILE, "a") as f:
            f.write(f"{nombre},{correo},{contraseña}\n")
        return True
    except Exception:
        return False

def verificar_usuario(correo, contraseña):
    try:
        with open(DB_FILE, "r") as f:
            for linea in f:
                datos = linea.strip().split(",")
                if len(datos) == 3:
                    u_nombre, u_correo, u_pass = datos
                    if u_correo == correo and u_pass == contraseña:
                        return {"nombre": u_nombre, "correo": u_correo}
        return None
    except Exception:
        return None