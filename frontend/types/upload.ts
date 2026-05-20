export type UploadStatus = "pending" | "processing" | "done" | "error";

export type ExifGPS = {
  latitude: number;
  longitude: number;
};

export type Upload = {
  id: string;
  original_filename: string;
  mime_type: string;
  file_size_bytes: number;
  stored_path: string;
  field_id: string | null;
  status: UploadStatus;
  thumbnail_path: string | null;
  exif_gps: ExifGPS | null;
  error_message: string | null;
  created_at: string;
  updated_at: string;
};

export type UploadCreatePayload = {
  file: File;
  field_id?: string | null;
};
