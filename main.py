from datetime import datetime
import os
import pandas as pd
from serpapi import GoogleSearch

API_KEY = os.environ.get("SERPAPI_KEY")


def consultar_vuelos_lim_gig():
  # Cambiamos a una fecha futura de prueba (puedes ajustarla después)
  params = {
      "engine": "google_flights",
      "departure_id": "LIM",
      "arrival_id": "GIG",
      "outbound_date": "2026-08-10",
      "currency": "USD",
      "stops": "1",  # Solo vuelos directos
      "api_key": API_KEY,
  }

  search = GoogleSearch(params)
  results = search.get_dict()

  vuelos_extraidos = []
  best_flights = results.get("best_flights", [])
  fecha_hoy = datetime.now().strftime("%Y-%m-%d")

  # Si la API encuentra vuelos directos, los extrae
  if best_flights:
    for vuelo in best_flights:
      precio = vuelo.get("price")
      extension_vuelo = vuelo.get("flights", [])
      aerolineas = ", ".join(
          [f.get("airline", "") for f in extension_vuelo]
      )

      vuelos_extraidos.append({
          "fecha_consulta": fecha_hoy,
          "fecha_vuelo": "2026-08-10",
          "aerolinea": aerolineas,
          "escala": "Directo",
          "precio_usd": precio,
          "origen": "LIM",
          "destino": "GIG",
      })
  else:
    # Si no hay vuelos directos en esa fecha exacta, dejamos un registro de control
    vuelos_extraidos.append({
        "fecha_consulta": fecha_hoy,
        "fecha_vuelo": "2026-08-10",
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
      df_final = pd.concat([df_historico, df_nuevo]).drop_duplicates()
    else:
      df_final = df_nuevo

    # Guardar localmente en el runner
    df_final.to_csv(archivo_csv, index=False)
    print("¡Archivo CSV generado correctamente!")
