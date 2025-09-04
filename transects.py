import geopandas as gpd
import pandas as pd
from pyproj import Transformer

def procesar_transectos_por_codigo(codigo_playa, epsg, input_geojson, output_csv):
    """
    Procesa transectos asociados a un código de playa (siteid) y transforma las coordenadas
    a formato easting-northing (UTM). Genera un archivo CSV con las columnas X1, Y1, X2, Y2.

    :param codigo_playa: Código de playa (e.g., 'chi0356').
    :param input_geojson: Ruta del archivo GeoJSON de entrada.
    :param output_csv: Ruta del archivo CSV de salida.
    :return: Una tupla con (lista de TransectsId, ruta del archivo CSV generado).
    """
    # Leer datos del archivo GeoJSON
    geo_data = gpd.read_file(input_geojson)
    
    # Filtrar por código playa en la columna 'SiteId'
    transectos = geo_data[geo_data['SiteId'] == codigo_playa]
    
    # Obtener la lista de TransectId si existe
    lista_transectos = []
    if 'TransectId' in transectos.columns:
        lista_transectos = transectos['TransectId'].tolist()
        print("Lista de TransectId para el código de playa:", lista_transectos)
    else:
        print("La columna 'TransectId' no existe en el archivo GeoJSON.")
    
    # Preparar transformador de WGS84 a UTM (EPSG:32718)
    transformer = Transformer.from_crs("EPSG:4326", f"EPSG:{epsg}", always_xy=True)
    
    # Lista para almacenar resultados
    resultados = []
    
    # Procesar cada transecto
    for _, row in transectos.iterrows():
        # Extraer geometría (LINESTRING) y transformarla
        line = row.geometry
        if line and line.geom_type == 'LineString':
            # Obtener los dos extremos de la línea
            start_point = line.coords[0]
            end_point = line.coords[-1]
            
            # Transformar ambos puntos
            x1, y1 = transformer.transform(start_point[0], start_point[1])
            x2, y2 = transformer.transform(end_point[0], end_point[1])
            
            # Agregar al resultado
            resultados.append((x1, y1, x2, y2))
    
    # Crear DataFrame y guardar como CSV
    df_resultados = pd.DataFrame(resultados, columns=["X1", "Y1", "X2", "Y2"])
    df_resultados.to_csv(output_csv, index=False)
    
    # Retornar la lista de TransectsId y el archivo CSV generado
    return lista_transectos, output_csv

def procesar_varios_codigos(codigos_playa, epsg, input_geojson, output_dir):
    """
    Procesa los transectos para varios códigos de playa, generando un archivo CSV por cada uno.

    :param codigos_playa: Lista de códigos de playa (e.g., ['chi0001', 'chi0002', ...]).
    :param epsg: Código EPSG del sistema de coordenadas de destino (e.g., 32718).
    :param input_geojson: Ruta del archivo GeoJSON de entrada.
    :param output_dir: Directorio donde se guardarán los archivos CSV generados.
    :return: Diccionario con el código de playa y el archivo CSV generado.
    """
    resultados = {}
    
    for codigo_playa in codigos_playa:
        output_csv_path = f"{output_dir}/{codigo_playa}_transects.csv"
        transects_list, csv_path = procesar_transectos_por_codigo(codigo_playa, epsg, input_geojson, output_csv_path)
        resultados[codigo_playa] = csv_path
    
    return resultados


"""
# Parámetros de entrada
epsg = 32719
input_geojson_path = 'C:/Users/Rafael/Desktop/CoastSat-master/Transectos/CoastSat_transect_layer.geojson'
output_dir = 'C:/Users/Rafael/Desktop/CoastSat-master/Transectos'

# Generar el rango de códigos de playa
codigos_playa = [f"chi{str(i).zfill(4)}" for i in range(345, 363)]

# Ejecutar la función para varios códigos de playa
resultados = procesar_varios_codigos(codigos_playa, epsg, input_geojson_path, output_dir)

# Mostrar los resultados
for codigo_playa, csv_path in resultados.items():
    print(f"Archivo CSV generado para {codigo_playa}: {csv_path}")

    
    
dicccionario_playas = {
    'PLAYA_MATANZAS': 'chi0345',
    'PLAYA_PUPUYA': 'chi0346',
    'PLAYA_PUERTECILLO': 'chi0347',
    'PLAYA_TOPOCALMA': 'chi0348',
    'PLAYA_SN1': 'chi0349',
    'PLAYA_SN2': 'chi0350',
    'PLAYA_SN3': 'chi0351',
    'PLAYA_TANUME': 'chi0352',
    'PLAYA_MONACO': 'chi0353',
    'PLAYA_PICHILEMU': 'chi0354',
    'PLAYA_INFIERNILLO': 'chi0355',
    'PLAYA_PUNTA_DE_LOBOS': 'chi0356',
    'PLAYA_CAHUIL': 'chi0357',
    'PLAYA_SN4': 'chi0358',
    'PLAYA_SN5': 'chi0359',
    'PLAYA_BUCALEMU': 'chi0360',
    'PLAYA_SN6': 'chi0361',
    'PLAYA_BOYERUCA': 'chi0362',

}    
"""