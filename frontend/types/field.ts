export type GeoJSONPolygon = {
  type: "Polygon";
  coordinates: number[][][];
};

export type FieldProperties = {
  name: string;
  crop_type: string;
  area_hectares: number;
  soil_type: string;
  irrigation_type: string;
  owner_id: string;
  created_at: string;
  updated_at: string;
};

export type Field = {
  type: "Feature";
  id: string;
  geometry: GeoJSONPolygon | null;
  properties: FieldProperties;
};

export type FieldCreate = {
  name: string;
  crop_type: string;
  area_hectares: number;
  soil_type: string;
  irrigation_type: string;
  boundary: GeoJSONPolygon;
};
