from datetime import datetime, timedelta
import os
import pandas as pd
from serpapi import GoogleSearch

API_KEY = os.environ.get("SERPAPI_KEY")


def consultar_vuelos_lim_gig():
  # Ventana móvil constante de 90 días de anticipación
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
      "type": "2",  # 2 = Solo ida (One way). Obligatorio si no hay fecha de retorno
      "currency": "USD",
      "stops": "1",  # 1 = Solo vuelos directos (Nonstop)
      "hl": "es",
      "api_key": API_KEY,
  }

  search = GoogleSearch(params)
  results = search.get_dict()

  # Si SerpApi devuelve un mensaje de error, lo mostramos en los logs de GitHub Actions
  if "error" in results:
    print(f"Error reportado por SerpApi: {results['error']}")

  # Unir tanto los "mejores vuelos" como "otros vuelos" donde suelen caer las low-cost
  todos_los_vuelos = results.get("best_flights", []) + results.get(
      "other_flights", []
  )
  vuelos_extraidos = []

  for vuelo in todos_los_vuelos:
    tramos = vuelo.get("flights", [])

    # Verificación estricta: 1 solo tramo garantiza que no hay escalas
    if len(tramos) == 1:
      precio = vuelo.get("price")
      aerolinea = tramos[0].get("airline", "Desconocida")
      numero_vuelo = tramos[0].get("flight_number", "")

      vuelos_extraidos.append({
          "fecha_consulta": fecha_consulta_str,
          "fecha_vuelo": fecha_vuelo_str,
          "aerolinea": aerolinea,
          "numero_vuelo": numero_vuelo,
          "escala": "Directo",
          "precio_usd": precio,
          "origen": "LIM",
          "destino": "GIG",
      })

  # Si realmente no operan vuelos directos ese día de la semana (ej. algunas rutas operan solo ciertos días)
  if not vuelos_extraidos:
    vuelos_extraidos.append({
        "fecha_consulta": fecha_consulta_str,
        "fecha_vuelo": fecha_vuelo_str,
        "aerolinea": "Sin vuelos directos este día",
        "numero_vuelo": "-",
        "escala": "Directo",
        "precio_usd": None,
        "origen": "LIM",
        "destino": "GIG",
    })

  return pd.DataFrame(vuelos_extraidos)


if __name__ == "__main__":
  if not API_KEY:
    print("Error: No se encontró la API Key en los secretos.")
  else:
    df_nuevo = consultar_vuelos_lim_gig()
    archivo_csv = "historico_vuelos_lim_gig.csv"

    if os.path.exists(archivo_csv):
      df_historico = pd.read_csv(archivo_csv)
      # Limpiar filas antiguas de prueba con precio 0.0 si existen
      df_historico = df_historico[df_historico["precio_usd"] != 0.0]
      df_final = pd.concat(
          [df_historico, df_nuevo], ignore_index=True
      ).drop_duplicates()
    else:
      df_final = df_nuevo

    df_final.to_csv(archivo_csv, index=False)
    print(f"Proceso completado. Filas extraídas hoy: {len(df_nuevo)}")
