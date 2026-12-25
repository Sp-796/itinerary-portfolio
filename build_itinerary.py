# -*- coding: utf-8 -*-  # Fuerza UTF-8 para conservar nombres de calles y lugares europeos sin corrupcion de caracteres.
import csv  # Permite escribir el dataset final con comillas y escapes correctos en formato CSV.
from datetime import datetime, timedelta  # Permite sumar duraciones de tramos a la hora inicial de cada jornada.
from pathlib import Path  # Construye rutas de forma segura y crea directorios intermedios sin depender de comandos de shell.

COORDS = {  # Catalogo central de ubicaciones: mapea cada nombre a (latitud, longitud, direccion de referencia).
    "Hotel Petit Palace Arenal": (40.4172, -3.7064, "Calle del Arenal, 16, 28013 Madrid"),  # Base de alojamiento en Madrid.
    "Palacio Real": (40.4180, -3.7144, "Calle de Bailen, s/n, 28071 Madrid"),  # Monumento historico en centro de Madrid.
    "Catedral de la Almudena": (40.4155, -3.7147, "Calle de Bailen, 10, 28013 Madrid"),  # Catedral junto al Palacio Real.
    "Mercado de San Miguel": (40.4155, -3.7093, "Plaza de San Miguel, s/n, 28005 Madrid"),  # Mercado gastronomico centrico.
    "Plaza Mayor": (40.4155, -3.7074, "Plaza Mayor, 28012 Madrid"),  # Plaza peatonal historica en Madrid.
    "Puerta del Sol": (40.4168, -3.7038, "Puerta del Sol, 28013 Madrid"),  # Nodo central de transporte y calles.
    "Gran Via (Plaza de Callao)": (40.4200, -3.7052, "Plaza de Callao, 28013 Madrid"),  # Eje comercial principal.
    "Barrio de las Letras (Plaza de Santa Ana)": (40.4146, -3.6996, "Plaza de Santa Ana, 28012 Madrid"),  # Zona cultural y de tapas.
    "Museo del Prado": (40.4138, -3.6921, "Calle de Ruiz de Alarcon, 23, 28014 Madrid"),  # Pinacoteca principal de Madrid.
    "Museo Reina Sofia": (40.4079, -3.6943, "Calle de Santa Isabel, 52, 28012 Madrid"),  # Museo de arte moderno y contemporaneo.
    "Templo de Debod": (40.4238, -3.7178, "Calle Ferraz, 1, 28008 Madrid"),  # Mirador occidental junto a Plaza de Espana.
    "Plaza de Cibeles": (40.4192, -3.6927, "Plaza de Cibeles, 28014 Madrid"),  # Interseccion emblematica del paseo del arte.
    "Puerta de Alcala": (40.4203, -3.6885, "Plaza de la Independencia, 28001 Madrid"),  # Acceso historico al Parque del Retiro.
    "Parque del Retiro (estanque)": (40.4153, -3.6838, "Plaza de la Independencia, 7, 28001 Madrid"),  # Punto de referencia dentro del parque.
    "Plaza de Espana": (40.4238, -3.7124, "Plaza de Espana, 28008 Madrid"),  # Plaza de enlace hacia el oeste y metro.
    "Calle San Bernardo 5, oficina Yellow Tours / Big Bus": (40.4231, -3.7036, "Calle de San Bernardo, 5-7, 28013 Madrid"),  # Punto de salida de excursiones.
    "Estadio Santiago Bernabeu": (40.4531, -3.6883, "Av. de Concha Espina, 1, 28036 Madrid"),  # Estadio al norte de la ciudad.
    "Paseo de la Castellana (Plaza de Colon)": (40.4260, -3.6882, "Plaza de Colon, 28001 Madrid"),  # Tramo de corredor norte-sur.
    "Av. de Concha Espina 1 (Tour Bernabeu)": (40.4530, -3.6885, "Av. de Concha Espina, 1, 28036 Madrid"),  # Acceso para recorridos del estadio.
    "Mercado de San Anton": (40.4247, -3.6974, "Calle de Augusto Figueroa, 24, 28004 Madrid"),  # Mercado de barrio en Chueca.
    "Chueca (Plaza de Chueca)": (40.4229, -3.6975, "Plaza de Chueca, 28004 Madrid"),  # Centro del barrio de Chueca.
    "Malasana (Plaza del Dos de Mayo)": (40.4265, -3.7035, "Plaza del Dos de Mayo, 28004 Madrid"),  # Corazon del barrio de Malasana.
    "Hotel Virgilio": (41.8990, 12.4920, "Via Palermo, 30, 00184 Roma (Rione Monti)"),  # Base de alojamiento en Roma.
    "Monti (Piazza della Madonna dei Monti)": (41.8941, 12.4875, "Piazza della Madonna dei Monti, 00184 Roma"),  # Barrio cercano a Termini y Coliseo.
    "Santa Maria Maggiore": (41.8986, 12.4996, "Piazza di Santa Maria Maggiore, 00185 Roma"),  # Basilica mayor en Roma.
    "Fori Imperiali": (41.8947, 12.4853, "Via dei Fori Imperiali, 00186 Roma"),  # Corredor arqueologico central.
    "Via Leone IV 22, retiro de entradas Vaticano": (41.9048, 12.4532, "Via Leone IV, 22, 00192 Roma"),  # Punto previo de recogida de tickets.
    "Museos Vaticanos (entrada)": (41.9065, 12.4536, "Viale Vaticano, 00165 Roma"),  # Acceso principal a los museos.
    "Plaza de San Pedro": (41.9022, 12.4571, "Piazza San Pietro, 00120 Citta del Vaticano"),  # Plaza frente a la basilica.
    "Castel Sant'Angelo": (41.9031, 12.4663, "Lungotevere Castello, 50, 00193 Roma"),  # Cruce del Tiber hacia el centro.
    "Plaza de Espana (Piazza di Spagna)": (41.9057, 12.4823, "Piazza di Spagna, 00187 Roma"),  # Escalinata y zona comercial.
    "Fontana di Trevi": (41.9009, 12.4833, "Piazza di Trevi, 00187 Roma"),  # Fuente monumental en centro historico.
    "Panteon": (41.8986, 12.4769, "Piazza della Rotonda, 00186 Roma"),  # Templo circular en Piazza della Rotonda.
    "Piazza Navona": (41.8992, 12.4731, "Piazza Navona, 00186 Roma"),  # Plaza barroca peatonal.
    "Vittoriano": (41.8955, 12.4829, "Piazza Venezia, 00186 Roma"),  # Mirador y referencia en Piazza Venezia.
    "Bocca della Verita": (41.8886, 12.4815, "Piazza Bocca della Verita, 18, 00186 Roma"),  # Parada al sur cerca del rio.
    "Isla Tiberina": (41.8899, 12.4774, "Isola Tiberina, 00186 Roma"),  # Isla que conecta centro y Trastevere.
    "Trastevere (Santa Maria in Trastevere)": (41.8892, 12.4696, "Piazza di Santa Maria in Trastevere, 00153 Roma"),  # Barrio al otro lado del Tiber.
    "Via del Colosseo 27, retiro de entradas": (41.8902, 12.4933, "Via del Colosseo, 27, 00184 Roma"),  # Punto de canje cercano al anfiteatro.
    "Coliseo": (41.8902, 12.4922, "Piazza del Colosseo, 1, 00184 Roma"),  # Monumento principal del parque arqueologico.
    "Foro Romano (Largo della Salara Vecchia)": (41.8925, 12.4853, "Largo della Salara Vecchia, 5/6, 00186 Roma"),  # Acceso lateral al foro.
    "Palatino (Via di San Gregorio 30)": (41.8864, 12.4868, "Via di San Gregorio, 30, 00186 Roma"),  # Colina historica contigua al foro.
    "Capitolio / Piazza del Campidoglio": (41.8933, 12.4828, "Piazza del Campidoglio, 00186 Roma"),  # Plaza disenada por Miguel Angel.
    "Mercados de Trajano": (41.8955, 12.4868, "Via IV Novembre, 94, 00187 Roma"),  # Complejo arqueologico imperial.
    "Foro de Cesar": (41.8937, 12.4845, "Via dei Fori Imperiali, 00186 Roma"),  # Sector de los foros imperiales.
}  # Cierra el catalogo para garantizar que cada parada tenga coordenadas verificables.

DATE_MAP = {  # Traduce las etiquetas cortas de la hoja original a fechas ISO para ordenar y filtrar sin ambiguedad.
    "30 Dic": "2026-12-30", "31 Dic": "2026-12-31", "1 Ene": "2027-01-01",  # Cierre de anio y arranque en Madrid.
    "2 Ene": "2027-01-02", "3 Ene": "2027-01-03", "4 Ene": "2027-01-04",  # Excursiones y actividades en Madrid.
    "5 Ene": "2027-01-05", "6 Ene": "2027-01-06", "7 Ene": "2027-01-07",  # Ultimos dias en Madrid y salto a Roma.
    "8 Ene": "2027-01-08", "9 Ene": "2027-01-09", "10 Ene": "2027-01-10",  # Recorridos nucleares en Roma.
    "11 Ene": "2027-01-11", "12 Ene": "2027-01-12",  # Cierre del itinerario en Roma.
}  # Mantiene alineada la secuencia de 14 jornadas del viaje.

DAYS = [  # Estructura fuente: (etiqueta_fecha, ciudad, hora_inicio, hora_confirmada, lista_de_tramos).
    ("30 Dic", "Madrid", "13:16", True, [  # Cada tupla de tramo guarda (destino, metros, minutos, modo, nota_opcional).
        ("Palacio Real", 748, 10, "walking", "Entrada reservada 13:30"),  # Primer desplazamiento desde el hotel.
        ("Catedral de la Almudena", 191, 3, "walking", None),  # Continuidad peatonal inmediata.
        ("Mercado de San Miguel", 538, 8, "walking", None),  # Pausa gastronimica en el trayecto.
        ("Plaza Mayor", 326, 5, "walking", None),  # Enlace corto dentro del casco historico.
        ("Puerta del Sol", 391, 6, "walking", None),  # Cierre del circuito antes de volver.
        ("Hotel Petit Palace Arenal", 234, 4, "walking", "Regreso al hotel"),  # Retorno a la base del dia.
    ]),  # Dia 1 completo.
    ("31 Dic", "Madrid", "09:00", False, [  # Hora estimada al no venir fija en el archivo original.
        ("Gran Via (Plaza de Callao)", 415, 6, "walking", None),  # Inicio hacia eje comercial.
        ("Barrio de las Letras (Plaza de Santa Ana)", 860, 12, "walking", None),  # Desvio hacia zona literaria.
        ("Museo del Prado", 1146, 16, "walking", None),  # Tramo hacia el triangulo del arte.
        ("Museo Reina Sofia", 836, 12, "walking", None),  # Enlace entre museos.
        ("Templo de Debod", 3169, 43, "transit", None),  # Marcado como transit porque cruzar la ciudad a pie es largo.
        ("Hotel Petit Palace Arenal", 1520, 21, "walking", "Regreso al hotel"),  # Vuelta al alojamiento.
    ]),  # Dia 2 completo.
    ("1 Ene", "Madrid", "09:00", False, [  # Jornada de anio nuevo con estimacion base.
        ("Plaza de Cibeles", 1319, 18, "walking", None),  # Salida hacia el paseo principal.
        ("Puerta de Alcala", 334, 5, "walking", None),  # Aproximacion al acceso del parque.
        ("Parque del Retiro (estanque)", 754, 11, "walking", None),  # Recorrido interior de referencia.
        ("Plaza de Espana", 2846, 38, "transit", None),  # Tramo largo transversal en transporte.
        ("Hotel Petit Palace Arenal", 948, 13, "walking", "Regreso al hotel"),  # Cierre de jornada.
    ]),  # Dia 3 completo.
    ("2 Ene", "Madrid", "10:27", True, [  # Hora de salida alineada con excursion programada.
        ("Calle San Bernardo 5, oficina Yellow Tours / Big Bus", 584, 8, "walking", "Salida excursion a Toledo 11:00"),  # Embarque del tour.
        ("Hotel Petit Palace Arenal", 584, 8, "walking", "Regreso estimado al terminar excursion"),  # Referencia de retorno al finalizar.
    ]),  # Dia 4 completo.
    ("3 Ene", "Madrid", "12:44", True, [  # Jornada condicionada por evento deportivo.
        ("Estadio Santiago Bernabeu", 4879, 66, "transit", "Partido 16:15; tramo largo"),  # Desplazamiento largo en transporte.
        ("Hotel Petit Palace Arenal", 4879, 66, "transit", "Regreso estimado tras partido"),  # Vuelta estimada al hotel.
    ]),  # Dia 5 completo.
    ("4 Ene", "Madrid", "09:14", True, [  # Salida matinal con ventana de tour.
        ("Paseo de la Castellana (Plaza de Colon)", 1923, 26, "transit", None),  # Avance por corredor norte.
        ("Av. de Concha Espina 1 (Tour Bernabeu)", 3357, 45, "transit", "Tour Bernabeu 10:30"),  # Llegada al recorrido.
        ("Hotel Petit Palace Arenal", 4925, 66, "transit", "Regreso estimado; tramo largo"),  # Retorno tras visita.
    ]),  # Dia 6 completo.
    ("5 Ene", "Madrid", "07:27", True, [  # Madrugada por excursion de dia completo.
        ("Calle San Bernardo 5, oficina Yellow Tours / Big Bus", 584, 8, "walking", "Salida excursion Segovia-Avila 07:45/08:00"),  # Punto de reunion.
        ("Hotel Petit Palace Arenal", 584, 8, "walking", "Regreso estimado al terminar excursion"),  # Referencia de regreso.
    ]),  # Dia 7 completo.
    ("6 Ene", "Madrid", "09:00", False, [  # Recorrido de barrios con hora estimada.
        ("Mercado de San Anton", 1181, 16, "walking", None),  # Primera parada de barrio.
        ("Chueca (Plaza de Chueca)", 86, 2, "walking", None),  # Salto contiguo.
        ("Malasana (Plaza del Dos de Mayo)", 957, 13, "walking", None),  # Continuacion hacia Malasana.
        ("Hotel Petit Palace Arenal", 1433, 20, "walking", "Regreso al hotel"),  # Cierre en Madrid.
    ]),  # Dia 8 completo.
    ("7 Ene", "Roma", "09:00", False, [  # Cambio de ciudad: la nota aclara que el traslado a Roma es estimado.
        ("Monti (Piazza della Madonna dei Monti)", 564, 8, "transit", "Traslado Madrid->Roma: hora estimada"),  # Primer hito romano.
        ("Santa Maria Maggiore", 813, 11, "walking", None),  # Enlace hacia basilica.
        ("Fori Imperiali", 1462, 20, "walking", None),  # Recorrido arqueologico inicial.
        ("Hotel Virgilio", 1028, 14, "walking", "Regreso al hotel"),  # Base en Roma.
    ]),  # Dia 9 completo.
    ("8 Ene", "Roma", "08:00", True, [  # Agenda estricta por reserva vaticana.
        ("Via Leone IV 22, retiro de entradas Vaticano", 3708, 50, "transit", "Salida 30 min antes de entrada 09:00"),  # Margen para recoger boletos.
        ("Museos Vaticanos (entrada)", 396, 6, "walking", None),  # Acceso a la visita.
        ("Plaza de San Pedro", 965, 13, "walking", None),  # Continuidad en el Vaticano.
        ("Castel Sant'Angelo", 978, 14, "walking", None),  # Cruce hacia el centro.
        ("Hotel Virgilio", 2796, 38, "transit", "Regreso al hotel"),  # Vuelta en transporte.
    ]),  # Dia 10 completo.
    ("9 Ene", "Roma", "09:00", False, [  # Circuito clasico del centro historico.
        ("Plaza de Espana (Piazza di Spagna)", 1252, 17, "walking", "Hora de llegada no consta; salida 09:00"),  # Primer punto del dia.
        ("Fontana di Trevi", 629, 9, "walking", None),  # Tramo corto peatonal.
        ("Panteon", 655, 9, "walking", None),  # Enlace hacia la Rotonda.
        ("Piazza Navona", 419, 6, "walking", None),  # Continuacion peatonal.
        ("Vittoriano", 1323, 18, "walking", None),  # Cierre del circuito urbano.
        ("Hotel Virgilio", 1337, 18, "walking", "Regreso al hotel"),  # Retorno al alojamiento.
    ]),  # Dia 11 completo.
    ("10 Ene", "Roma", "09:00", False, [  # Enfoque en ribera del Tiber y Trastevere.
        ("Bocca della Verita", 2092, 28, "walking", None),  # Desplazamiento sur inicial.
        ("Isla Tiberina", 613, 9, "walking", None),  # Paso sobre el rio.
        ("Trastevere (Santa Maria in Trastevere)", 824, 11, "walking", None),  # Entrada al barrio.
        ("Hotel Virgilio", 2806, 38, "transit", "Regreso al hotel"),  # Regreso largo en transporte.
    ]),  # Dia 12 completo.
    ("11 Ene", "Roma", "10:36", True, [  # Ventana coordinada con acceso al Coliseo.
        ("Via del Colosseo 27, retiro de entradas", 1020, 14, "walking", "Llegada prevista 11:00"),  # Canje de entradas.
        ("Coliseo", 248, 4, "walking", None),  # Entrada al anfiteatro.
        ("Foro Romano (Largo della Salara Vecchia)", 485, 7, "walking", None),  # Transicion al foro.
        ("Palatino (Via di San Gregorio 30)", 787, 11, "walking", None),  # Subida a la colina.
        ("Hotel Virgilio", 1552, 21, "walking", "Regreso al hotel"),  # Retorno al hotel.
    ]),  # Dia 13 completo.
    ("12 Ene", "Roma", "09:00", False, [  # Ultimo dia de recorridos en la ciudad.
        ("Capitolio / Piazza del Campidoglio", 1262, 17, "walking", None),  # Inicio en la colina capitolina.
        ("Mercados de Trajano", 693, 10, "walking", None),  # Enlace arqueologico.
        ("Foro de Cesar", 734, 10, "walking", None),  # Continuacion por los foros.
        ("Vittoriano", 903, 13, "walking", None),  # Repaso final en Piazza Venezia.
        ("Hotel Virgilio", 1337, 18, "walking", "Regreso al hotel; ultimo dia"),  # Cierre del viaje.
    ]),  # Dia 14 completo.
]  # Fin de la definicion de dias.

HOTELS = {"Madrid": "Hotel Petit Palace Arenal", "Roma": "Hotel Virgilio"}  # Define el hotel ancla por ciudad para iniciar y cerrar cada dia.

out_dir = Path("data")  # Carpeta donde se aloja el CSV consumido por el validador y el generador HTML.
out_dir.mkdir(parents=True, exist_ok=True)  # Crea la carpeta (y padres si faltan) para evitar FileNotFoundError en entornos limpios.
out_path = out_dir / "itinerary.csv"  # Ruta final del archivo exportado.

rows = []  # Lista plana de diccionarios que se convertira en las filas del CSV.
for day_idx, (fecha_txt, ciudad, start_time, known, legs) in enumerate(DAYS, start=1):  # Numera los dias de 1 a 14.
    date_iso = DATE_MAP[fecha_txt]  # Convierte la etiqueta legible a fecha ISO.
    t = datetime.strptime(f"{date_iso} {start_time}", "%Y-%m-%d %H:%M")  # Inicializa el reloj del dia con la hora de partida.
    hotel_name = HOTELS[ciudad]  # Selecciona el hotel correspondiente a Madrid o Roma.
    hlat, hlng, haddr = COORDS[hotel_name]  # Extrae coordenadas y direccion del hotel base.
    note0 = "Hora confirmada en archivo" if known else "Hora estimada (no consta en archivo original)"  # Deja trazabilidad de certeza horaria.
    rows.append({  # Inserta la fila inicial del dia para anclar el origen de la ruta en el mapa.
        "day": day_idx, "date": date_iso, "time": t.strftime("%H:%M"),  # Identificacion temporal de salida.
        "duration_min": 0, "mode": "walking", "name": hotel_name,  # 0 min iniciales porque aun no hay tramo recorrido.
        "lat": hlat, "lng": hlng, "address": haddr,  # Ubicacion exacta del hotel.
        "notes": note0, "booking_ref_hint": "",  # Origen de la hora; referencia reservada para fase posterior.
    })  # Fin de fila de salida.
    for name, meters, minutes, mode, note in legs:  # Avanza secuencialmente por cada parada planificada del dia.
        t = t + timedelta(minutes=minutes)  # Acumula la duracion del tramo sobre el reloj del dia.
        lat, lng, addr = COORDS[name]  # Recupera coordenadas y direccion del destino actual.
        notes_parts = [f"{meters} m desde parada anterior (duracion_min=tramo)"]  # Aclara en texto que duration_min mide el tramo, no la estancia.
        if note:  # Suma observaciones operativas (reservas, alertas de distancia o cierres) si existen.
            notes_parts.append(note)  # Conserva la nota original junto a la distancia.
        rows.append({  # Registra la parada con su hora estimada de llegada.
            "day": day_idx, "date": date_iso, "time": t.strftime("%H:%M"),  # Dia, fecha y hora acumulada.
            "duration_min": minutes, "mode": mode, "name": name,  # Duracion del tramo, modo de ruta y nombre.
            "lat": lat, "lng": lng, "address": addr,  # Coordenadas y direccion para Leaflet y enlaces externos.
            "notes": "; ".join(notes_parts), "booking_ref_hint": "",  # Une las notas en un solo campo legible.
        })  # Fin de fila de parada.

cols = ["day", "date", "time", "duration_min", "mode", "name", "lat", "lng", "address", "notes", "booking_ref_hint"]  # Orden fijo de columnas del contrato.
with out_path.open("w", newline="", encoding="utf-8") as f:  # Abre el destino en modo escritura limpia.
    w = csv.DictWriter(f, fieldnames=cols)  # Garantiza que todas las filas respeten el mismo esquema de columnas.
    w.writeheader()  # Escribe la fila de encabezados.
    w.writerows(rows)  # Vuelca todas las paradas generadas de los 14 dias.

print(f"Filas escritas en {out_path}: {len(rows)}")  # Confirma ruta y volumen generado para verificacion rapida.
