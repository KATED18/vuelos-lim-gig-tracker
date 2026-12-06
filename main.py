from datetime import datetime, timedelta
import os
import pandas as pd
from serpapi import GoogleSearch

API_KEY = os.environ.get("SERPAPI_KEY")


def consultar_vuelos_lim_gig():
  # 1. Definir la ventana móvil de anticipación (Ej: Vuelo programado siempre a 90 días de hoy)
  dias_de_anticipacion = 90
  fecha_hoy_dt = datetime.now()
  fecha_vuelo_dt = fecha_hoy_dt + timedelta(days=dias_de_anticipacion)

  # Formatear las fechas en texto plano (YYYY-MM-DD)
  fecha_consulta_str = fecha_hoy_dt.strftime("%Y-%m-%d")
  fecha_vuelo_str = fecha_vuelo_dt.strftime("%Y-%m-%d")

  print(
      f"Consultando vuelos para fecha: {fecha_vuelo_str} (con {dias_de_anticipacion}"
      " días de anticipación)..."
  )

  params = {
      "engine": "google_flights",
      "departure_id": "LIM",
      "arrival_id": "GIG",
      "outbound_date": fecha_vuelo_str,  # Fecha móvil calculada automáticamente
      "currency": "USD",
      "stops": "1",  # Solo vuelos directos
      "api_key": API_KEY,
  }

  search = GoogleSearch(params)
  results = search.get_dict()

  vuelos_extraidos = []
  best_flights = results.get("best_flights", [])

  if best_flights:
    for vuelo in best_flights:
      precio = vuelo.get("price")
      extension_vuelo = vuelo.get("flights", [])
      aerolineas = ", ".join(
          [f.get("airline", "") for f in extension_vuelo]
      )

      vuelos_extraidos.append({
          "fecha_consulta": fecha_consulta_str,
          "fecha_vuelo": fecha_vuelo_str,
          "aerolinea": aerolineas,
          "escala": "Directo",
          "precio_usd": precio,
          "origen": "LIM",
          "destino": "GIG",
      })
  else:
    vuelos_extraidos.append({
        "fecha_consulta": fecha_consulta_str,
        "fecha_vuelo": fecha_vuelo_str,
        "aerolinea": "Sin vuelos directos o consultando",
        "escala": "Directo",
        "precio_usd": 0.0,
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
      # Unimos el histórico con el nuevo registro diario evitando duplicados exactos
      df_final = pd.concat([df_historico, df_nuevo]).drop_duplicates()
    else:
      df_final = df_nuevo

    df_final.to_csv(archivo_csv, index=False)
    print("¡Histórico actualizado con fecha móvil correctamente!")
