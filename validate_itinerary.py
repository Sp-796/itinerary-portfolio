import argparse  # Permite recibir argumentos desde terminal (como --path) para reutilizar el validador en distintos archivos.
import csv  # Provee lectura estructurada de archivos CSV para inspeccionar encabezados y filas por nombre de columna.
import re  # Permite compilar expresiones regulares para validar formatos estrictos de fecha y hora.
import sys  # Da acceso a sys.exit() para devolver codigos de estado (0 exito, 1 error) a pipelines o CI.
from pathlib import Path  # Maneja rutas de archivos de forma segura y portable entre Windows, macOS y Linux.

REQUIRED = ["day", "date", "time", "duration_min", "mode", "name", "lat", "lng"]  # Contrato minimo: si falta alguna, el CSV no sirve para el generador.
OPTIONAL = ["address", "notes", "booking_ref_hint"]  # Columnas informativas o futuras que pueden venir vacias sin romper la validacion.
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")  # Exige fecha ISO (AAAA-MM-DD) para evitar ambiguedades entre formatos locales.
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")  # Exige hora de 24 horas (00:00 a 23:59) con ceros a la izquierda.
MODES = {"walking", "driving", "transit"}  # Catalogo cerrado de modos de desplazamiento que entienden el mapa y las reglas del proyecto.


def to_minutes(hhmm: str) -> int:  # Traduce una hora HH:MM a minutos desde medianoche para comparar orden cronologico facilmente.
    hh, mm = hhmm.split(":")  # Divide la cadena por el separador de hora y minuto.
    return int(hh) * 60 + int(mm)  # Multiplica horas por 60 y suma minutos para obtener un entero comparable.


def main() -> int:  # Coordina todo el ciclo de validacion y devuelve el codigo de salida final del script.
    parser = argparse.ArgumentParser(description="Valida itinerary.csv")  # Configura la interfaz de linea de comandos del validador.
    parser.add_argument("--path", default="data/itinerary.csv", help="Ruta al CSV")  # Define donde buscar el CSV si no se pasa ruta explicita.
    args = parser.parse_args()  # Ejecuta el parseo de argumentos que envio el usuario o el sistema.

    csv_path = Path(args.path)  # Envuelve la ruta en Path para comprobar existencia y abrir el archivo sin errores de barra.
    if not csv_path.exists():  # Corta temprano si el archivo no existe para evitar excepciones no controladas.
        print(f"ERROR: No existe el archivo {csv_path}")  # Muestra ruta exacta que fallo para facilitar el diagnostico.
        return 1  # Codigo 1 indica fallo de ejecucion ante scripts externos o GitHub Actions.

    errors = []  # Acumula fallos graves (estructura, tipos o rangos) que impiden aprobar el itinerario.
    warnings = []  # Acumula alertas de coherencia (como saltos hacia atras en el reloj) que conviene revisar.
    last_time_by_day = {}  # Lleva el registro de la ultima hora vista por dia para detectar desorden temporal.

    with csv_path.open(newline="", encoding="utf-8") as f:  # Abre el CSV en UTF-8 y con newline="" como exige el modulo csv.
        reader = csv.DictReader(f)  # Convierte cada fila en un diccionario usando la primera fila como claves.
        header = reader.fieldnames  # Recupera la lista de encabezados detectados en el archivo.
        if header is None:  # Protege contra archivos completamente vacios donde fieldnames es None.
            print("ERROR: CSV vacio o sin encabezado.")  # Explica por que no se pudo auditar el contenido.
            return 1  # Aborta antes de iterar filas inexistentes.

        for col in REQUIRED:  # Verifica columna por columna que el contrato obligatorio este completo.
            if col not in header:  # Detecta ausencia de campos criticos antes de validar registros.
                errors.append(f"Falta columna obligatoria: {col}")  # Registra exactamente que columna falta.

        if errors:  # Si falta alguna columna base, no tiene sentido validar filas que fallarian en cascada.
            for e in errors:  # Recorre cada columna faltante detectada.
                print(" -", e)  # Imprime el detalle con sangria para lectura rapida.
            return 1  # Termina con error bloqueante.

        for i, row in enumerate(reader, start=2):  # Empieza en 2 porque la linea 1 corresponde al encabezado del CSV.
            day = (row.get("day") or "").strip()  # Normaliza day evitando None y espacios accidentales.
            date_val = (row.get("date") or "").strip()  # Normaliza date para comprobar el patron ISO sin espacios ocultos.
            time_val = (row.get("time") or "").strip()  # Normaliza time antes de evaluar formato de 24 horas.
            mode_val = (row.get("mode") or "").strip()  # Normaliza mode para compararlo contra el conjunto permitido.
            name_val = (row.get("name") or "").strip()  # Normaliza name para asegurar que la parada tenga etiqueta visible.
            lat_raw = (row.get("lat") or "").strip()  # Conserva el texto crudo de latitud para reportarlo si falla float().
            lng_raw = (row.get("lng") or "").strip()  # Conserva el texto crudo de longitud para reportarlo si falla float().
            dur_raw = (row.get("duration_min") or "").strip()  # Conserva duracion como texto para diagnosticar entradas no enteras.

            if not day:  # Evita filas huerfanas sin identificador de jornada.
                errors.append(f"L{i}: day vacio")  # Anota linea y campo afectado.
            if not DATE_RE.match(date_val):  # Rechaza fechas mal formateadas o con separadores incorrectos.
                errors.append(f"L{i}: date invalida -> {date_val}")  # Incluye el valor recibido para corregir rapido.
            if not TIME_RE.match(time_val):  # Rechaza horas fuera de rango o sin formato HH:MM.
                errors.append(f"L{i}: time invalida -> {time_val}")  # Incluye el valor recibido para corregir rapido.
            if mode_val not in MODES:  # Impide valores libres que romperian el selector de ruta del mapa.
                errors.append(f"L{i}: mode invalido -> {mode_val}")  # Muestra el modo no soportado.
            if not name_val:  # Evita marcadores sin nombre en la linea de tiempo ni en el popup.
                errors.append(f"L{i}: name vacio")  # Reporta la linea sin titulo.

            try:  # Agrupa conversion y rangos geograficos para capturar textos no numericos en un solo bloque.
                lat = float(lat_raw)  # Convierte latitud a decimal para operaciones geometricas.
                lng = float(lng_raw)  # Convierte longitud a decimal para operaciones geometricas.
                if not (-90.0 <= lat <= 90.0):  # Valida limite fisico del hemisferio norte/sur.
                    errors.append(f"L{i}: lat fuera de rango -> {lat}")  # Reporta coordenada imposible.
                if not (-180.0 <= lng <= 180.0):  # Valida limite fisico del meridiano este/oeste.
                    errors.append(f"L{i}: lng fuera de rango -> {lng}")  # Reporta coordenada imposible.
            except ValueError:  # Se dispara si lat o lng contienen letras, comas decimales o celdas vacias.
                errors.append(f"L{i}: lat/lng no numericos -> {lat_raw}, {lng_raw}")  # Ayuda a ubicar el error de captura.

            try:  # Valida que duration_min sea entero y no negativo (0 se permite para anclas como salida de hotel).
                dur = int(dur_raw)  # Convierte duracion a entero.
                if dur < 0:  # Impide tiempos negativos que distorsionarian totales y margenes.
                    errors.append(f"L{i}: duration_min negativo -> {dur}")  # Reporta valor invalido.
            except ValueError:  # Se dispara si hay decimales, texto o vacios en duration_min.
                errors.append(f"L{i}: duration_min no entero -> {dur_raw}")  # Reporta el dato problematico.

            if TIME_RE.match(time_val) and day:  # Solo compara cronologia si ambos campos ya pasaron su chequeo basico.
                mins = to_minutes(time_val)  # Convierte la hora actual a minutos para comparar con la anterior.
                if day in last_time_by_day and mins < last_time_by_day[day]:  # Detecta retrocesos de hora dentro del mismo dia.
                    warnings.append(f"L{i}: hora {time_val} anterior a parada previa en dia {day}")  # Avisa sin frenar el build.
                last_time_by_day[day] = mins  # Actualiza el marcador temporal del dia con la fila actual.

    for w in warnings:  # Muestra primero las advertencias para que el usuario revise posibles saltos o cruces de medianoche.
        print("AVISO:", w)  # Imprime cada advertencia en consola.

    if errors:  # Si existe al menos un error, el archivo no debe publicarse ni usarse para generar el HTML.
        print(f"{len(errors)} problema(s):")  # Resume cuantos fallos se encontraron.
        for e in errors:  # Lista cada fallo con su numero de linea.
            print(" -", e)  # Imprime el detalle del error.
        return 1  # Devuelve fallo para bloquear el paso siguiente.

    print(f"OK: {csv_path} cumple el contrato (columnas, formatos, rangos).")  # Confirma que el dataset paso la auditoria.
    return 0  # Devuelve 0 indicando validacion limpia.


if __name__ == "__main__":  # Evita que main() corra si este archivo se importa como modulo en pruebas.
    sys.exit(main())  # Propaga el codigo de salida al sistema operativo.
