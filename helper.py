import os
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
import pickle
import sklearn
if sklearn.__version__[:4] == '0.20':
    from sklearn.externals import joblib
else:
    import joblib
from coastsat import SDS_download, SDS_preprocess, SDS_shoreline, SDS_tools, SDS_transects



### Archivo con funciones auxiliares para procesar código


def transform_geojson_epsg(input_geojson, output_geojson, settings):
    """
    Identifica el EPSG de un archivo GeoJSON que contiene transectos (LINESTRING) en su segunda columna,
    imprime el EPSG actual y lo transforma al EPSG especificado en settings['output_epsg'].

    :param input_geojson: Ruta del archivo GeoJSON de entrada.
    :param output_geojson: Ruta del archivo GeoJSON de salida (transformado).
    :param settings: Diccionario con configuración, debe contener la clave 'output_epsg'.
    """
    # Cargar el archivo GeoJSON
    gdf = gpd.read_file(input_geojson)

    # Verificar el CRS (EPSG actual)
    if gdf.crs:
        input_epsg = gdf.crs.to_epsg()
        print(f"El EPSG actual del archivo es: {input_epsg}")
    else:
        print("No se encontró información de CRS en el archivo GeoJSON.")
        return

    # Verificar que 'output_epsg' esté en settings
    if 'output_epsg' not in settings:
        raise ValueError("El diccionario 'settings' debe contener la clave 'output_epsg'.")

    # Obtener el EPSG objetivo
    output_epsg = settings['output_epsg']

    # Transformar el GeoDataFrame al EPSG objetivo
    gdf_transformed = gdf.to_crs(epsg=output_epsg)
    print(f"Transformado al EPSG: {output_epsg}")

    # Guardar el archivo transformado en el GeoJSON de salida
    gdf_transformed.to_file(output_geojson, driver="GeoJSON")
    print(f"Archivo GeoJSON transformado guardado en: {output_geojson}")

def convert_geojson_to_excel(geojson_folder):
    """
    Convierte todos los archivos .geojson de una carpeta a formato .xlsx y los guarda en otra carpeta.

    :param geojson_folder: Ruta de la carpeta que contiene los archivos .geojson.
    """

    # Iterar sobre todos los archivos en la carpeta de entrada
    for file_name in os.listdir(geojson_folder):
        if file_name.endswith('.geojson'):
            # Ruta completa del archivo de entrada
            file_path = os.path.join(geojson_folder, file_name)

            # Cargar el archivo .geojson
            data = gpd.read_file(file_path)

            # Convertir geometría a formato WKT
            data['geometry'] = data['geometry'].apply(lambda x: x.wkt)

            # Ruta completa del archivo de salida
            output_path = os.path.join(geojson_folder, file_name.replace('.geojson', '.xlsx'))

            # Guardar en formato Excel
            data.to_excel(output_path, index=False)
            print(f"Archivo convertido y guardado en: {output_path}")

    print("Todos los archivos .geojson han sido procesados.")




def save_jpg(jpg_sat_list, metadata, settings, use_matplotlib=False):
    """
    Saves a .jpg image for all the images contained in metadata.

    KV WRL 2018

    Arguments:
    -----------
    jpg_sat_list: list
        List of satellites to process
    metadata: dict
        Contains all the information about the satellite images that were downloaded
    settings: dict
        Dictionary with configuration settings
    use_matplotlib: boolean
        False to save a .jpg and True to save as matplotlib plots

    Returns:
    -----------
    Stores the images as .jpg in a folder named /preprocessed
    """

    sitename = settings['inputs']['sitename']
    cloud_thresh = settings['cloud_thresh']
    s2cloudless_prob = settings['s2cloudless_prob']
    filepath_data = settings['inputs']['filepath']

    # Create subfolder to store the jpg files
    filepath_jpg = os.path.join(filepath_data, sitename, 'jpg_files', 'preprocessed')
    if not os.path.exists(filepath_jpg):
        os.makedirs(filepath_jpg)

    # Loop through satellite list
    for satname in jpg_sat_list:
        
        if satname not in metadata:
            print(f'Warning: {satname} not found in metadata. Skipping...')
            continue

        print(f'Saving images as jpg for {satname}:')
        filepath = SDS_tools.get_filepath(settings['inputs'], satname)
        filenames = metadata[satname]['filenames']
        print('%s: %d images' % (satname, len(filenames)))

        # Loop through images
        for i in range(len(filenames)):
            
            date = filenames[i][:19]  # Extract date from filename
            jpg_filename = os.path.join(filepath_jpg, f"{date}_{satname}.jpg")

            # Check if the image already exists
            if os.path.exists(jpg_filename):
                continue  # Skip to the next image

            print('\r%d%%' % int((i + 1) / len(filenames) * 100), end='')

            # Image filename
            fn = SDS_tools.get_filenames(filenames[i], filepath, satname)

            # Read and preprocess image
            im_ms, georef, cloud_mask, im_extra, im_QA, im_nodata = SDS_preprocess.preprocess_single(
                fn, satname, settings['cloud_mask_issue'], settings['pan_off'], s2cloudless_prob
            )

            # Compute cloud_cover percentage (with no data pixels)
            cloud_cover_combined = np.divide(sum(sum(cloud_mask.astype(int))),
                                             (cloud_mask.shape[0] * cloud_mask.shape[1]))
            if cloud_cover_combined > 0.99:  # If 99% of cloudy pixels in image, skip
                continue

            # Remove no data pixels from the cloud mask
            cloud_mask_adv = np.logical_xor(cloud_mask, im_nodata)

            # Compute updated cloud cover percentage (without no data pixels)
            cloud_cover = np.divide(sum(sum(cloud_mask_adv.astype(int))),
                                    (sum(sum((~im_nodata).astype(int)))))
            # Skip image if cloud cover is above threshold
            if cloud_cover > cloud_thresh or cloud_cover == 1:
                continue

            # Save .jpg
            plt.ioff()  # Turning interactive plotting off
            SDS_preprocess.create_jpg(im_ms, cloud_mask, date, satname, filepath_jpg, use_matplotlib)

        print('')

    # Print the location where the images have been saved
    print('Satellite images saved as .jpg in ' + filepath_jpg)



def extract_shorelines(shoreline_sat_list, metadata, settings):
    """
    Main function to extract shorelines from satellite images.
    """

    sitename = settings['inputs']['sitename']
    filepath_data = settings['inputs']['filepath']
    filepath_models = os.path.join(os.getcwd(), 'classification', 'models')

    # Ruta del archivo de salida
    filepath = os.path.join(filepath_data, sitename)
    output_file = os.path.join(filepath, sitename + '_output.pkl')

    # Intentar cargar output.pkl si ya existe
    if os.path.exists(output_file):
        with open(output_file, 'rb') as f:
            output = pickle.load(f)  # Cargar datos previos
    else:
        output = {}  # Inicializar si no existe

    # Crear carpeta para guardar imágenes de detección si no existe
    filepath_jpg = os.path.join(filepath, 'jpg_files', 'detection')
    os.makedirs(filepath_jpg, exist_ok=True)

    plt.close('all')
    print('Mapping shorelines:')

    default_min_length_sl = settings['min_length_sl']

    # Iterar sobre los satélites seleccionados en shoreline_sat_list
    for satname in shoreline_sat_list:
        if satname not in metadata:
            print(f'Warning: {satname} not found in metadata. Skipping...')
            continue

        # Obtener rutas de imágenes y archivos asociados al satélite
        filepath = SDS_tools.get_filepath(settings['inputs'], satname)
        filenames = metadata[satname]['filenames']

        # Inicializar listas de salida
        output_timestamp, output_shoreline, output_filename = [], [], []
        output_cloudcover, output_geoaccuracy, output_idxkeep, output_t_mndwi = [], [], [], []

        # Cargar clasificador correspondiente al satélite
        str_new = '_new' if not sklearn.__version__.startswith('0.20') else ''
        if satname in ['L5', 'L7', 'L8', 'L9']:
            pixel_size = 15
            model_name = f'NN_4classes_Landsat{str_new}.pkl'
            if settings['sand_color'] in ['dark', 'bright', 'latest']:
                model_name = f'NN_4classes_Landsat_{settings["sand_color"]}{str_new}.pkl'
        elif satname == 'S2':
            pixel_size = 10
            model_name = f'NN_4classes_S2{str_new}.pkl'
        clf = joblib.load(os.path.join(filepath_models, model_name))

        # Convertir área mínima de playa a píxeles
        min_beach_area_pixels = np.ceil(settings['min_beach_area'] / pixel_size ** 2)
        settings['min_length_sl'] = 200 if satname == 'L7' else default_min_length_sl

        # Procesar imágenes del satélite
        for i, filename in enumerate(filenames):
            print(f'\r{satname}: {int(((i+1)/len(filenames)) * 100)}%', end='')

            fn = SDS_tools.get_filenames(filename, filepath, satname)
            im_ms, georef, cloud_mask, im_extra, im_QA, im_nodata = SDS_preprocess.preprocess_single(
                fn, satname, settings['cloud_mask_issue'], settings['pan_off'], settings['s2cloudless_prob']
            )

            image_epsg = metadata[satname]['epsg'][i]
            cloud_cover = np.sum(cloud_mask) / cloud_mask.size

            if cloud_cover > settings['cloud_thresh']:
                continue  # Saltar imagen si supera umbral de nubes

            im_ref_buffer = SDS_shoreline.create_shoreline_buffer(
                cloud_mask.shape, georef, image_epsg, pixel_size, settings
            )

            im_classif, im_labels = SDS_shoreline.classify_image_NN(im_ms, cloud_mask, min_beach_area_pixels, clf)

            # Ajuste manual si está habilitado
            if settings['adjust_detection']:
                date = filename[:19]
                skip_image, shoreline, t_mndwi = SDS_shoreline.adjust_detection(
                    im_ms, cloud_mask, im_nodata, im_labels, im_ref_buffer, image_epsg, georef, settings, date, satname
                )
                if skip_image:
                    continue
            else:
                try:
                    if np.sum(im_labels[im_ref_buffer, 0]) < 50:
                        im_mndwi = SDS_tools.nd_index(im_ms[:, :, 4], im_ms[:, :, 1], cloud_mask)
                        contours_mwi, t_mndwi = SDS_shoreline.find_wl_contours1(im_mndwi, cloud_mask, im_ref_buffer)
                    else:
                        contours_mwi, t_mndwi = SDS_shoreline.find_wl_contours2(im_ms, im_labels, cloud_mask, im_ref_buffer)
                except:
                    print(f'Could not map shoreline for this image: {filename}')
                    continue

                shoreline = SDS_shoreline.process_shoreline(contours_mwi, cloud_mask, im_nodata, georef, image_epsg, settings)

                if settings['check_detection'] or settings['save_figure']:
                    date = filename[:19]
                    plt.ioff() if not settings['check_detection'] else None
                    skip_image = SDS_shoreline.show_detection(im_ms, cloud_mask, im_labels, shoreline, image_epsg, georef, settings, date, satname)
                    if skip_image:
                        continue

            # Guardar resultados en listas
            output_timestamp.append(metadata[satname]['dates'][i])
            output_shoreline.append(shoreline)
            output_filename.append(filename)
            output_cloudcover.append(cloud_cover)
            output_geoaccuracy.append(metadata[satname]['acc_georef'][i])
            output_idxkeep.append(i)
            output_t_mndwi.append(t_mndwi)

        # Almacenar los resultados del satélite en el diccionario de salida
        output[satname] = {
            'dates': output_timestamp,
            'shorelines': output_shoreline,
            'filename': output_filename,
            'cloud_cover': output_cloudcover,
            'geoaccuracy': output_geoaccuracy,
            'idx': output_idxkeep,
            'MNDWI_threshold': output_t_mndwi,
        }
        print('')

    # Cerrar figuras abiertas
    if plt.get_fignums():
        plt.close()

    # Fusionar el nuevo output con el anterior y guardar
    with open(output_file, 'wb') as f:
        pickle.dump(output, f)

    return output
