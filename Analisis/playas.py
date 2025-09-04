import os
import pandas as pd

country_info = {
    "country": "CHILE",
    "country_code": "chi",
    "region": {
        "VALPARAISO": {
            "chi0301": {
                "name": "PLAYA_LOS_MOLLES",
                "slope": 0.0632,
                "long term trend": -0.13
            },
            "chi0302": {
                "name": "PLAYA_LA_BALLENA",
                "slope": 0.0620,
                "long term trend": -0.24
            },
            "chi0303": {
                "name": "PLAYA_PICHICUY",
                "slope": 0.0742,
                "long term trend": -0.03
            },
            "chi0304": {
                "name": "PLAYA_LAS_SALINAS_DE_PULLALLY",
                "slope": 0.0552,
                "long term trend": 0.31
            },
            "chi0305": {
                "name": "PLAYA_LAS_PLAILLAS",
                "slope": 0.0650,
                "long term trend": 0.41
            },
            "chi0306": {
                "name": "PLAYA_PAPUDO",
                "slope": 0.1188,
                "long term trend": -0.06
            },
            "chi0307": {
                "name": "PLAYA_ZAPALLAR",
                "slope": 0.1320,
                "long term trend": -0.06
            },
            "chi0308": {
                "name": "PLAYA_CACHAGUA",
                "slope": 0.0476,
                "long term trend": -0.09
            },
            "chi0309": {
                "name": "PLAYA_LA_LAGUNA",
                "slope": 0.0400,
                "long term trend": -0.03
            },
            "chi0310": {
                "name": "PLAYA_ABANICO_MAITENCILLO",
                "slope": 0.0579,
                "long term trend": -0.15
            },
            "chi0311": {
                "name": "PLAYA_AGUAS_BLANCAS_MAITENCILLO",
                "slope": 0.0497,
                "long term trend": 0.00
            },
            "chi0312": {
                "name": "PLAYA_ACANTILADOS_QUIRILLUCA",
                "slope": 0.0964,
                "long term trend": -0.07
            },
            "chi0313": {
                "name": "PLAYA_QUIRILLUCA",
                "slope": 0.0596,
                "long term trend": -0.01
            },
            "chi0314": {
                "name": "PLAYA_LOS_TEBOS",
                "slope": 0.0756,
                "long term trend": -0.12
            },
            "chi0315": {
                "name": "PLAYA_CAU_CAU",
                "slope": 0.0683,
                "long term trend": -0.06
            },
            "chi0316": {
                "name": "PLAYA_VENTANAS_1",
                "slope": 0.0485,
                "long term trend": 0.28
            },
            "chi0317": {
                "name": "PLAYA_VENTANAS_2",
                "slope": 0.0563,
                "long term trend": 0.36
            },
            "chi0318": {
                "name": "PLAYA_VENTANAS_3",
                "slope": 0.0630,
                "long term trend": 0.09
            },
            "chi0319": {
                "name": "PLAYA_VENTANAS_4",
                "slope": 0.0667,
                "long term trend": 0.07
            },
            "chi0320": {
                "name": "PLAYA_QUINTERO",
                "slope": 0.0674,
                "long term trend": -0.02
            },
            "chi0321": {
                "name": "PLAYA_RITOQUE",
                "slope": 0.0547,
                "long term trend": -0.01
            },
            "chi0322": {
                "name": "PLAYA_LA_BOCA_CONCON",
                "slope": 0.0533,
                "long term trend": -0.72
            },
            "chi0323": {
                "name": "PLAYA_AMARILLA_CONCON",
                "slope": 0.0920,
                "long term trend": 0.23
            },
            "chi0324": {
                "name": "PLAYA_REÑACA",
                "slope": 0.0716,
                "long term trend": 0.03
            },
            "chi0325": {
                "name": "PLAYA_VIÑA_DEL_MAR",
                "slope": 0.1372,
                "long term trend": 0.00
            },
            "chi0326": {
                "name": "PLAYA_GRANDE_LAGUNA_VERDE",
                "slope": 0.1176,
                "long term trend": -0.22
            },
            "chi0327": {
                "name": "PLAYA_GRANDE_QUINTAY",
                "slope": 0.0681,
                "long term trend": -0.17
            },
            "chi0328": {
                "name": "PLAYA_TUNQUEN",
                "slope": 0.0666,
                "long term trend": 0.20
            },
            "chi0329": {
                "name": "PLAYA_GRANDE_EL_YECO",
                "slope": 0.0664,
                "long term trend": -0.01
            },
            "chi0330": {
                "name": "PLAYA_INTERNACIONAL_ALGARROBO",
                "slope": 0.0955,
                "long term trend": -0.35
            },
            "chi0331": {
                "name": "PLAYA_PEJERREY_ALGARROBO",
                "slope": 0.0613,
                "long term trend": -0.03
            },
            "chi0332": {
                "name": "PLAYA_LOS_TUBOS_ALGARROBO",
                "slope": 0.0577,
                "long term trend": -0.33
            },
            "chi0333": {
                "name": "PLAYA_EL_CANELO_ALGARROBO",
                "slope": 0.0871,
                "long term trend": -0.11
            },
            "chi0334": {
                "name": "PLAYA_EL_QUISCO",
                "slope": 0.0933,
                "long term trend": -0.28
            },
            "chi0335": {
                "name": "PLAYA_PUNTA_DE_TRALCA",
                "slope": 0.0996,
                "long term trend": -0.25
            },
            "chi0336": {
                "name": "PLAYA_NEGRA_EL_TABO",
                "slope": 0.0516,
                "long term trend": -0.97
            },
            "chi0337": {
                "name": "PLAYA_LA_CHEPICA_EL_TABO",
                "slope": 0.0576,
                "long term trend": -0.28
            },
            "chi0338": {
                "name": "PLAYA_GRANDE_LAS_CRUCES_CARTAGENA",
                "slope": 0.0645,
                "long term trend": 0.34
            },
            "chi0339": {
                "name": "PLAYA_LLOLLEO",
                "slope": 0.0737,
                "long term trend": -0.63
            },
            "chi0340": {
                "name": "PLAYA_MARBELLA_SANTO_DOMINGO",
                "slope": 0.0662,
                "long term trend": -3.32
            },
            "chi0341": {
                "name": "PLAYA_SANTO_DOMINGO_EL_YALI",
                "slope": 0.0628,
                "long term trend": -1.36
            },
            "chi0342": {
                "name": "PLAYA_PUNTA_CULEBRA_EL_YALI",
                "slope": 0.0754,
                "long term trend": -0.88
            },
            "chi0343": {
                "name": "PLAYA_BOBADILLO",
                "slope": 0.0965,
                "long term trend": 0.13
            },
            "chi0344": {
                "name": "PLAYA_LA_BOCA_MATANZAS",
                "slope": 0.0866,
                "long term trend": -0.05
            }
        },
        "OHIGGINS": {
            "chi0345": {
                "name": "PLAYA_MATANZAS",
                "slope": 0.0815, # tan()
                "long term trend": -0.02 # m/year
            },
            "chi0346": {
                "name": "PLAYA_PUPUYA",
                "slope": 0.0776,
                "long term trend": 0.2
            },
            "chi0347":{
                "name": "PLAYA_PUERTECILLO",
                "slope": 0.0803,
                "long term trend": 0.26
            },
            "chi0348": {
                "name": "PLAYA_TOPOCALMA",
                "slope": 0.0658,
                "long term trend": -0.07
            },
            "chi0349": {
                "name": "PLAYA_SN1",
                "slope": 0.0918,
                "long term trend": 0.46
            },
            "chi0350": {
                "name": "PLAYA_SN2",
                "slope": 0.0983,
                "long term trend": 1.28
            },
            "chi0351": {
                "name": "PLAYA_SN3",
                "slope": 0.1270,
                "long term trend": 0.38
            },
            "chi0352": {
                "name": "PLAYA_TANUME",
                "slope": 0.1271,
                "long term trend": 0.64
            },
            "chi0353": {
                "name": "PLAYA_MONACO",
                "slope": 0.1124,
                "long term trend": 0.93
            },
            "chi0354": {
                "name": "PLAYA_PICHILEMU",
                "slope": 0.0712,
                "long term trend": 0.70
            },
            "chi0355": {
                "name": "PLAYA_INFIERNILLO",
                "slope": 0.1149,
                "long term trend": 0.21
            },
            "chi0356": {
                "name": "PLAYA_PUNTA_DE_LOBOS",
                "slope": 0.0928,
                "long term trend": -0.08
            },
            "chi0357": {
                "name": "PLAYA_CAHUIL",
                "slope": 0.0896,
                "long term trend": -0.13
            },
            "chi0358": {
                "name": "PLAYA_SN4",
                "slope": 0.1252,
                "long term trend": 0.23
            },
            "chi0359": {
                "name": "PLAYA_SN5",
                "slope": 0.1020,
                "long term trend": 0.21
            },
            "chi0360": {
                "name": "PLAYA_BUCALEMU",
                "slope": 0.1032,
                "long term trend": 0.42
            },
            "chi0361": {
                "name": "PLAYA_SN6",
                "slope": 0.1436,
                "long term trend": 0.39
            },
            "chi0362": {
                "name": "PLAYA_BOYERUCA",
                "slope": 0.1258,
                "long term trend": -0.03
            }
        }
    }
}


def generar_lista_playas(filepath, country_info, region):
    """
    Genera un diccionario de playas y transectos a partir de un archivo CSV unificado y un diccionario de playas.

    Parameters:
    - ruta_series: La ruta donde se encuentran los archivos CSV unificados de cada playa.
    - diccionario_playas: Diccionario con los nombres de las playas y sus códigos (por ejemplo, 'PLAYA_MATANZAS': 'chi0345').

    Returns:
    - lista_playas: Diccionario con los códigos de playa como claves y los transectos correspondientes como valores.
    """
    lista_playas = {}


    for beach in reversed(list(country_info.keys())):
        beach_data = country_info[beach]

        # Construir la ruta del archivo CSV de cada playa
        ruta_archivo = os.path.join(filepath, beach_data['name'], 'transect_time_series_tidally_corrected.csv')

        if os.path.exists(ruta_archivo):  # Verificar si el archivo existe
            # Leer el archivo CSV de la playa
            serie = pd.read_csv(ruta_archivo, sep=',')
            
            # Identificar los transectos disponibles en el archivo de la playa
            transectos = [col for col in serie.columns if col != 'dates']  # Suponiendo que 'dates' es la columna de fechas

            # Guardar el rango de transectos para esa playa
            lista_playas[beach_data['name']] = beach, range(len(transectos))  # Número de transectos en esta playa
            print(f"Se encontró el archivo para {beach_data['name']}")

        else:
            print(f"Advertencia: No se encontró el archivo para {beach_data['name']}")

    return lista_playas