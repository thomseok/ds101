import flet as ft
import flet_map as fm

from db import registrar_usuario, verificar_usuario, inicializar_db
from db_mongo import inicializar_rutas_si_vacio, obtener_todas_las_rutas
from arbol_soporte import construir_arbol_ayuda, guardar_reporte_txt
from grafo_logica import GrafoBus

def main(page: ft.Page):
    inicializar_db()
    inicializar_rutas_si_vacio()

    page.title = "UNAL-Express"
    page.bgcolor = "#AD8181"
    page.window.min_width = 800
    page.window.min_height = 600
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER

    mensaje = ft.SnackBar(content=ft.Text(""), open=False, bgcolor="#333333")
    page.overlay.append(mensaje)

    def mostrar_mensaje(texto, color="white"):
        mensaje.content = ft.Text(texto, color=color)
        mensaje.open = True
        page.update()

    nombre_field = ft.TextField(label="Nombre completo", width=300)
    correo_field = ft.TextField(label="Correo institucional", width=300)
    contraseña_field = ft.TextField(label="Contraseña", password=True, can_reveal_password=True, width=300)

    def mostrar_dashboard(usuario):
        page.clean()
        contenido_principal = ft.Container(expand=True, padding=20, alignment=ft.alignment.top_center)

        def mostrar_vista_rutas(e):
            lista_de_rutas = obtener_todas_las_rutas()
            controles_rutas = []
            if not lista_de_rutas:
                controles_rutas.append(ft.Text("No se encontraron rutas.", color="white", size=16))
            else:
                for ruta in lista_de_rutas:
                    paradas_controls = []
                    for parada in ruta.get('paradas', []):
                        paradas_controls.append(ft.Row([
                            ft.Icon(ft.Icons.PLACE, color="#00A86B", size=16),
                            ft.Text(parada.get('nombre', 'Parada'), size=14)
                        ]))
                    tarjeta = ft.Container(
                        bgcolor="#925858", border_radius=10, padding=20, margin=ft.margin.only(bottom=15),
                        content=ft.Column([
                            ft.Text(ruta.get('nombre', 'Ruta'), size=20, weight=ft.FontWeight.BOLD),
                            ft.Text(ruta.get('horario', ''), size=14),
                            ft.Divider(),
                            ft.Column(paradas_controls)
                        ])
                    )
                    controles_rutas.append(tarjeta)
            
            contenido_principal.content = ft.Column([
                ft.Text("Rutas Disponibles", size=24, weight=ft.FontWeight.BOLD, color="white"),
                ft.Divider(),
                ft.ListView(controls=controles_rutas, expand=True, spacing=10)
            ], expand=True)
            page.update()

        def mostrar_vista_mapa(e):
            lista_rutas_db = obtener_todas_las_rutas()
            mi_grafo = GrafoBus()
            centro_mapa = [4.636, -74.084]
            marcadores = []
            
            if not lista_rutas_db:
                mostrar_mensaje("Sin datos.", "red")
                return

            try:
                ruta_principal = lista_rutas_db[0]
                paradas = ruta_principal.get('paradas', [])
                
                for p in paradas:
                    lat, lon = float(p['lat']), float(p['lon'])
                    mi_grafo.agregar_nodo(p['nombre'], lat, lon)
                    marcadores.append(
                        fm.Marker(
                            content=ft.Icon(name=ft.Icons.LOCATION_ON, color=ft.Colors.RED, size=40),
                            coordinates=fm.MapLatitudeLongitude(lat, lon),
                        )
                    )

                for i in range(len(paradas)):
                    origen = paradas[i]['nombre']
                    if i == len(paradas) - 1:
                        destino = paradas[0]['nombre']
                    else:
                        destino = paradas[i+1]['nombre']
                    mi_grafo.agregar_arista(origen, destino)

                info_conexiones, distancia_total = mi_grafo.obtener_info_grafo()

                info_panel = ft.Container(
                    content=ft.Column([
                        ft.Text("Info Grafo (Lógico):", weight=ft.FontWeight.BOLD, color="black", size=12),
                        ft.Text(f"Distancia Total: {int(distancia_total)} m", color="blue", size=12, weight=ft.FontWeight.BOLD),
                        ft.Divider(height=5, color="grey"),
                        ft.Column([ft.Text(t, size=10, color="#333") for t in info_conexiones], scroll=ft.ScrollMode.AUTO, height=120)
                    ]),
                    bgcolor="#F2FFFFFF", padding=10, border_radius=10, width=280, top=10, left=10
                )

                mapa = fm.Map(
                    initial_center=fm.MapLatitudeLongitude(centro_mapa[0], centro_mapa[1]),
                    initial_zoom=15,
                    layers=[
                        fm.TileLayer(url_template="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"),
                        fm.MarkerLayer(markers=marcadores)
                    ]
                )

                contenido_principal.content = ft.Column([
                    ft.Text("Grafo de Transporte UNAL", size=24, weight=ft.FontWeight.BOLD, color="white"),
                    ft.Divider(),
                    ft.Stack(controls=[mapa, info_panel], expand=True)
                ], expand=True)

            except Exception as ex:
                mostrar_mensaje(f"Error: {ex}", "red")
            
            page.update()

        def mostrar_vista_ayuda(e):
            arbol_actual = [construir_arbol_ayuda()]
            titulo = ft.Text(arbol_actual[0].texto, size=20, weight=ft.FontWeight.BOLD, color="white", text_align=ft.TextAlign.CENTER)
            area_botones = ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            input_desc = ft.TextField(width=400, multiline=True, bgcolor="white", color="black")
            btn_enviar = ft.ElevatedButton("Enviar", bgcolor="#00FF7F", color="black")
            area_input = ft.Column(visible=False, controls=[input_desc, btn_enviar], horizontal_alignment=ft.CrossAxisAlignment.CENTER)

            def actualizar(modo_input=False):
                nodo = arbol_actual[0]
                titulo.value = nodo.texto
                if modo_input:
                    area_botones.visible = False
                    area_input.visible = True
                    input_desc.label = nodo.etiqueta_input
                    def enviar_click(e):
                        if guardar_reporte_txt(usuario['correo'], nodo.texto, input_desc.value):
                            mostrar_mensaje("Enviado exitosamente.", "#00FF7F")
                            input_desc.value = ""
                            mostrar_vista_ayuda(None) 
                        else:
                            mostrar_mensaje("Error al guardar.", "red")
                    btn_enviar.on_click = enviar_click
                else:
                    area_botones.visible = True
                    area_input.visible = False
                    area_botones.controls.clear()
                    for hijo in nodo.hijos:
                        btn = ft.ElevatedButton(text=hijo.texto, width=300, bgcolor="#5C3636", color="white", on_click=lambda e, h=hijo: navegar(h))
                        area_botones.controls.append(btn)
                    if nodo.texto != "¿En qué te podemos ayudar?":
                        area_botones.controls.append(ft.TextButton("Volver al Inicio", on_click=lambda e: mostrar_vista_inicio(None), style=ft.ButtonStyle(color="white")))
                page.update()

            def navegar(nodo):
                if nodo.es_hoja:
                    if nodo.accion == "IR_RUTAS": mostrar_vista_rutas(None)
                    elif nodo.accion == "IR_MAPA": mostrar_vista_mapa(None)
                    elif nodo.accion == "INPUT_REPORTE": 
                        arbol_actual[0] = nodo
                        actualizar(modo_input=True)
                else:
                    arbol_actual[0] = nodo
                    actualizar()

            contenido_principal.content = ft.Container(
                bgcolor="#925858", border_radius=15, padding=30,
                content=ft.Column([ft.Icon(ft.Icons.SUPPORT_AGENT, size=50, color="white"), titulo, ft.Divider(color="white"), area_botones, area_input], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                alignment=ft.alignment.center
            )
            actualizar()
            page.update()

        def mostrar_vista_inicio(e=None):
            contenido_principal.content = ft.Column([
                ft.Text("Panel Principal", size=30, weight=ft.FontWeight.BOLD, color="white"),
                ft.Text("Bienvenido al sistema de gestión UNAL.", color="#dddddd"),
                ft.Container(height=40),
                
                ft.ElevatedButton(
                    "Asistente Virtual y Reportes", 
                    icon=ft.Icons.SUPPORT_AGENT, 
                    on_click=mostrar_vista_ayuda, 
                    bgcolor="#E09F3E", 
                    color="white", 
                    width=350, 
                    height=60,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10))
                ),
                
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15)
            page.update()

        header = ft.Container(
            bgcolor="#7A3E3E", padding=20,
            content=ft.Row([
                ft.Text(f"Hola, {usuario['nombre']}", size=20, color="white", weight=ft.FontWeight.BOLD),
                ft.Row([
                    ft.IconButton(ft.Icons.HOME, icon_color="white", on_click=mostrar_vista_inicio),
                    ft.ElevatedButton("Salir", bgcolor="#00A86B", color="white", on_click=lambda e: reiniciar_app())
                ])
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
        )
        page.add(ft.Column([header, contenido_principal], expand=True))
        mostrar_vista_inicio()

    def reiniciar_app():
        page.clean()
        nombre_field.value = ""
        correo_field.value = ""
        contraseña_field.value = ""
        mostrar_login()

    def registrar_click(e):
        if registrar_usuario(nombre_field.value, correo_field.value, contraseña_field.value):
            mostrar_mensaje("Registrado.", "#00FF7F")
            mostrar_login()
        else:
            mostrar_mensaje("Error.", "red")

    def login_click(e):
        user = verificar_usuario(correo_field.value, contraseña_field.value)
        if user:
            mostrar_mensaje(f"Bienvenido {user['nombre']}", "#00FF7F")
            mostrar_dashboard(user)
        else:
            mostrar_mensaje("Datos incorrectos", "red")

    panel_der = ft.Container(bgcolor="#925858", border_radius=10, padding=40, col={"sm": 12, "md": 5})
    
    def mostrar_login(e=None):
        panel_der.content = ft.Column([
            ft.Text("Login", size=28, weight=ft.FontWeight.BOLD, color="white"),
            correo_field, contraseña_field,
            ft.ElevatedButton("Entrar", width=300, bgcolor="#00A86B", color="white", on_click=login_click),
            ft.TextButton("Crear cuenta", style=ft.ButtonStyle(color="#00A86B"), on_click=lambda e: mostrar_registro())
        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15)
        page.update()

    def mostrar_registro(e=None):
        panel_der.content = ft.Column([
            ft.Text("Registro", size=28, weight=ft.FontWeight.BOLD, color="white"),
            nombre_field, correo_field, contraseña_field,
            ft.ElevatedButton("Registrar", width=300, bgcolor="#00A86B", color="white", on_click=registrar_click),
            ft.TextButton("Volver", style=ft.ButtonStyle(color="#00A86B"), on_click=lambda e: mostrar_login())
        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15)
        page.update()

    page.add(ft.ResponsiveRow([
        ft.Container(bgcolor="#925858", border_radius=10, padding=40, col={"sm": 12, "md": 7}, content=ft.Column([
            ft.Text("UNAL-Express", size=40, color="white", weight=ft.FontWeight.BOLD),
            ft.Text("Gestión de transporte", color="#dddddd")
        ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER)),
        panel_der
    ], alignment=ft.MainAxisAlignment.CENTER))
    mostrar_login()

if __name__ == "__main__":
    ft.app(target=main)