from datetime import datetime
import os
import pandas as pd
from serpapi import GoogleSearch

# Lee la clave de forma segura desde los secretos de GitHub (o entorno local)
API_KEY = os.environ.get("SERPAPI_KEY")


def consultar_vuelos_lim_gig():
  params = {
      "engine": "google_flights",
      "departure_id": "LIM",
      "arrival_id": "GIG",
      "outbound_date": "2026-09-15",
      "currency": "USD",
      "stops": "1",  # Solo vuelos directos
      "api_key": API_KEY,
  }

  search = GoogleSearch(params)
  results = search.get_dict()

  vuelos_extraidos = []
  best_flights = results.get("best_flights", [])
  fecha_hoy = datetime.now().strftime("%Y-%m-%d")

  for vuelo in best_flights:
    precio = vuelo.get("price")
    extension_vuelo = vuelo.get("flights", [])
    aerolineas = ", ".join(
        [f.get("airline", "") for f in extension_vuelo]
    )

    vuelos_extraidos.append({
        "fecha_consulta": fecha_hoy,
        "fecha_vuelo": "2026-09-15",
        "aerolinea": aerolineas,
        "escala": "Directo",
        "precio_usd": precio,
        "origen": "LIM",
        "destino": "GIG",
    })

  return pd.DataFrame(vuelos_extraidos)


if __name__ == "__main__":
  if not API_KEY:
    print("Error: No se encontró la API Key en las variables de entorno.")
  else:
    df_nuevo = consultar_vuelos_lim_gig()

    if not df_nuevo.empty:
      archivo_csv = "historico_vuelos_lim_gig.csv"
      if os.path.exists(archivo_csv):
        df_historico = pd.read_csv(archivo_csv)
        df_final = pd.concat([df_historico, df_nuevo]).drop_duplicates()
      else:
        df_final = df_nuevo

      df_final.to_csv(archivo_csv, index=False)
      print("¡Datos reales extraídos y guardados con éxito en el histórico!")
    else:
      print("No se encontraron resultados o hubo un error en la consulta.")
