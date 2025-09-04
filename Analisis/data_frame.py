import pandas as pd
import os
import re

def procesar_y_unificar_archivos(base_path, country_info, region, ruta_resumen):
    dataframes = []
    fechas = None
    columnas_finales = []

    # Lista temporal para ordenar después [(codigo_playa_int, df_renombrado)]
    dataframes_con_codigo = []

    for beach_code, beach_data in country_info.items():
        ruta_carpeta = os.path.join(base_path, beach_data['name'])
        ruta_csv = os.path.join(ruta_carpeta, 'transect_time_series_tidally_corrected.csv')

        if not os.path.isdir(ruta_carpeta) or not os.path.isfile(ruta_csv):
            print(f"❌ No se encontró archivo para: {beach_code}")
            continue

        df = pd.read_csv(ruta_csv)

        # Eliminar columnas "Unnamed"
        df = df.loc[:, ~df.columns.str.contains('^Unnamed')]

        df['dates'] = pd.to_datetime(df['dates']).dt.tz_localize(None)

        if fechas is None:
            fechas = df[['dates']].copy()

        transect_cols = [col for col in df.columns if col != 'dates']

        # Ordenar transectos ascendentemente dentro de la playa
        transect_cols_ordenados = sorted(transect_cols, key=lambda x: int(re.search(r'\d+$', x).group()))

        # Renombrar columnas a formato: chi0357-0000, etc.
        df_renombrado = df[['dates'] + transect_cols_ordenados].copy()
        nuevo_nombre_cols = {
            old: f"{beach_code}-{old}" for old in transect_cols_ordenados
        }
        df_renombrado.rename(columns=nuevo_nombre_cols, inplace=True)

        # Guardamos el código numérico para orden descendente
        cod_playa_int = int(re.search(r'\d+', beach_code).group())
        dataframes_con_codigo.append((cod_playa_int, df_renombrado.set_index('dates')))

    # Ordenar por código de playa descendente (más al sur primero)
    dataframes_ordenados = sorted(dataframes_con_codigo, key=lambda x: -x[0])

    # Concatenar columnas en el orden correcto
    columnas_ordenadas = []
    df_total = fechas.set_index('dates')

    for cod_playa, df_playa in dataframes_ordenados:
        cols = df_playa.columns
        columnas_ordenadas.extend(cols)
        df_total = df_total.join(df_playa[cols], how='left')

    df_total = df_total.reset_index()

    # Guardar
    ruta_csv = os.path.join(ruta_resumen, f"archivo_unificado_{region}.csv")
    ruta_excel = os.path.join(ruta_resumen, f"archivo_unificado_{region}.xlsx")
    df_total.to_csv(ruta_csv, index=False)
    df_total.to_excel(ruta_excel, index=False)

    print(f"✅ Guardado correctamente:\n- CSV: {ruta_csv}\n- Excel: {ruta_excel}")
    return df_total
