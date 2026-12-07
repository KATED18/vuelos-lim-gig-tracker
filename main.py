from datetime import datetime, timedelta
import os
import pandas as pd
from serpapi import GoogleSearch

API_KEY = os.environ.get("SERPAPI_KEY")


def consultar_vuelos_lim_gig():
  # Ventana móvil de anticipación (90 días)
  dias_de_anticipacion = 90
  fecha_hoy_dt = datetime.now()
  fecha_vuelo_dt = fecha_hoy_dt + timedelta(days=dias_de_anticipacion)

  fecha_consulta_str = fecha_hoy_dt.strftime("%Y-%m-%d")
  fecha_vuelo_str = fecha_vuelo_dt.strftime("%Y-%m-%d")

  params = {
      "engine": "google_flights",
      "departure_id": "LIM",
      "arrival_id": "GIG",
      "outbound_date": fecha_vuelo_str,
      "type": "2",  # Solo ida
      "currency": "USD",
      "stops": "1",  # Solo vuelos directos
      "hl": "es",
      "api_key": API_KEY,
  }

  search = GoogleSearch(params)
  results = search.get_dict()

  todos_los_vuelos = results.get("best_flights", []) + results.get(
      "other_flights", []
  )
  vuelos_extraidos = []

  for vuelo in todos_los_vuelos:
    tramos = vuelo.get("flights", [])

    # Verificamos que sea un vuelo directo de 1 solo tramo
    if len(tramos) == 1:
      tramo = tramos[0]
      precio = vuelo.get("price")
      aerolinea = tramo.get("airline", "Desconocida")
      numero_vuelo = tramo.get("flight_number", "")

      # Extracción de horas y duración
      hora_salida = tramo.get("departure_airport", {}).get("time", "")
      hora_llegada = tramo.get("arrival_airport", {}).get("time", "")

      # La duración viene en minutos totales desde la API
      duracion_minutos = tramo.get("duration", 0)
      # Convertimos los minutos a un formato legible de horas y minutos (ej. "5h 25m")
      horas = duracion_minutos // 60
      minutos = duracion_minutos % 60
      duracion_formateada = (
          f"{horas}h {minutos}m" if duracion_minutos > 0 else "N/D"
      )

      vuelos_extraidos.append({
          "fecha_consulta": fecha_consulta_str,
          "fecha_vuelo": fecha_vuelo_str,
          "aerolinea": aerolinea,
          "numero_vuelo": numero_vuelo,
          "hora_salida": hora_salida,
          "hora_llegada": hora_llegada,
          "duracion": duracion_formateada,
          "escala": "Directo",
          "precio_usd": precio,
          "origen": "LIM",
          "destino": "GIG",
      })

  # Si no hay vuelos directos en esa fecha exacta
  if not vuelos_extraidos:
    vuelos_extraidos.append({
        "fecha_consulta": fecha_consulta_str,
        "fecha_vuelo": fecha_vuelo_str,
        "aerolinea": "Sin vuelos directos este día",
        "numero_vuelo": "-",
        "hora_salida": "-",
        "hora_llegada": "-",
        "duracion": "-",
        "escala": "Directo",
        "precio_usd": None,
        "origen": "LIM",
        "destino": "GIG",
    })

  return pd.DataFrame(vuelos_extraidos)


if __name__ == "__main__":
  if not API_KEY:
    print("Error: No se encontró la API Key.")
  else:
    df_nuevo = consultar_vuelos_lim_gig()
    archivo_csv = "historico_vuelos_lim_gig.csv"

    if os.path.exists(archivo_csv):
      df_historico = pd.read_csv(archivo_csv)
      # Limpiar registros de prueba anteriores con precio 0.0 o nulos mal formateados
      df_historico = df_historico[
          (df_historico["precio_usd"].notna())
          & (df_historico["precio_usd"] != 0.0)
      ]
      df_final = pd.concat(
          [df_historico, df_nuevo], ignore_index=True
      ).drop_duplicates()
    else:
      df_final = df_nuevo

    df_final.to_csv(archivo_csv, index=False)
    print(f"Proceso completado. Registros procesados hoy: {len(df_nuevo)}")
