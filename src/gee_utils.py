import ee

def get_sentinel_data(roi, start_date, end_date):
    """Fetches median Sentinel-2 composite."""
    dataset = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
                  .filterBounds(roi) \
                  .filterDate(start_date, end_date) \
                  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
    return dataset.median().clip(roi)

def calculate_ndvi(image):
    """Calculates NDVI for Sentinel-2."""
    ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
    return ndvi