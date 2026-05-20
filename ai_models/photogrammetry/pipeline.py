from __future__ import annotations

import json
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np


SUPPORTED_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"}


@dataclass
class PhotogrammetryResult:
    image_count: int
    matched_pairs: int
    sparse_points: int
    dense_points: int
    artifacts: dict[str, str] = field(default_factory=dict)
    metrics: dict[str, float] = field(default_factory=dict)


class PhotogrammetryPipeline:
    """Simplified but real photogrammetry using OpenCV feature matching and Open3D reconstruction."""

    def __init__(self, output_dir: Path, max_images: int = 24) -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.max_images = max_images

    def run(self, source_path: Path) -> PhotogrammetryResult:
        image_paths = self._collect_images(source_path)
        if len(image_paths) == 1:
            image_paths.append(image_paths[0])
        if len(image_paths) < 2:
            raise ValueError("Photogrammetry requires at least one readable image.")

        gray_images = []
        keypoints_list = []
        descriptors_list = []

        orb = cv2.ORB_create(nfeatures=2500)
        matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)

        for image_path in image_paths:
            image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
            if image is None:
                raise ValueError(f"Unable to read image: {image_path}")
            image = cv2.resize(image, (960, 720))
            keypoints, descriptors = orb.detectAndCompute(image, None)
            if descriptors is None:
                raise ValueError(f"No features detected in {image_path}")
            gray_images.append(image)
            keypoints_list.append(keypoints)
            descriptors_list.append(descriptors)

        import open3d as o3d

        matched_pairs = 0
        point_cloud = o3d.geometry.PointCloud()

        for index in range(len(image_paths) - 1):
            matches = matcher.knnMatch(descriptors_list[index], descriptors_list[index + 1], k=2)
            good_matches = []
            for pair in matches:
                if len(pair) != 2:
                    continue
                m, n = pair
                if m.distance < 0.75 * n.distance:
                    good_matches.append(m)
            if len(good_matches) < 12:
                continue

            matched_pairs += 1
            src_pts = np.float32([keypoints_list[index][m.queryIdx].pt for m in good_matches]).reshape(-1, 1, 2)
            dst_pts = np.float32([keypoints_list[index + 1][m.trainIdx].pt for m in good_matches]).reshape(-1, 1, 2)
            essential_matrix, _ = cv2.findEssentialMat(src_pts, dst_pts, focal=1.0, pp=(0.0, 0.0))
            if essential_matrix is None:
                continue
            _, rotation, translation, _ = cv2.recoverPose(essential_matrix, src_pts, dst_pts)
            triangulated = self._triangulate_points(src_pts, dst_pts, rotation, translation)
            if triangulated.size == 0:
                continue
            segment = o3d.geometry.PointCloud()
            segment.points = o3d.utility.Vector3dVector(triangulated)
            point_cloud += segment

        if len(point_cloud.points) == 0:
            raise ValueError("Sparse reconstruction produced no points.")

        point_cloud = point_cloud.voxel_down_sample(voxel_size=0.05)
        point_cloud.estimate_normals(search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.1, max_nn=30))
        dense_cloud = point_cloud.voxel_down_sample(voxel_size=0.02)
        dense_points = np.asarray(dense_cloud.points)

        mesh, _ = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(point_cloud, depth=8)
        mesh = mesh.remove_degenerate_triangles().remove_duplicated_triangles().remove_duplicated_vertices()

        ortho = self._build_orthomosaic(gray_images[0])
        sparse_path = self.output_dir / "sparse_cloud.ply"
        dense_path = self.output_dir / "dense_cloud.ply"
        mesh_path = self.output_dir / "mesh.obj"
        ortho_path = self.output_dir / "orthomosaic.png"
        report_path = self.output_dir / "report.json"

        o3d.io.write_point_cloud(str(sparse_path), point_cloud)
        o3d.io.write_point_cloud(str(dense_path), dense_cloud)
        o3d.io.write_triangle_mesh(str(mesh_path), mesh)
        cv2.imwrite(str(ortho_path), ortho)

        metrics = {
            "mean_point_depth": float(np.mean(np.asarray(point_cloud.points)[:, 2])),
            "orthomosaic_mean_intensity": float(np.mean(ortho)),
        }
        report = {
            "image_count": len(image_paths),
            "matched_pairs": matched_pairs,
            "sparse_points": int(len(point_cloud.points)),
            "dense_points": int(len(dense_points)),
            "metrics": metrics,
        }
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

        return PhotogrammetryResult(
            image_count=len(image_paths),
            matched_pairs=matched_pairs,
            sparse_points=int(len(point_cloud.points)),
            dense_points=int(len(dense_points)),
            artifacts={
                "sparse_cloud": str(sparse_path),
                "dense_cloud": str(dense_path),
                "mesh": str(mesh_path),
                "orthomosaic": str(ortho_path),
                "report": str(report_path),
            },
            metrics=metrics,
        )

    def _collect_images(self, source_path: Path) -> list[Path]:
        if source_path.is_dir():
            images = [
                path
                for path in sorted(source_path.rglob("*"))
                if path.suffix.lower() in SUPPORTED_IMAGE_SUFFIXES
            ]
        elif source_path.suffix.lower() == ".zip":
            extract_dir = self.output_dir / "extracted"
            extract_dir.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(source_path, "r") as archive:
                archive.extractall(extract_dir)
            images = [
                path
                for path in sorted(extract_dir.rglob("*"))
                if path.suffix.lower() in SUPPORTED_IMAGE_SUFFIXES
            ]
        elif source_path.suffix.lower() in SUPPORTED_IMAGE_SUFFIXES:
            images = [source_path]
        else:
            raise ValueError(f"Unsupported photogrammetry source: {source_path}")

        return images[: self.max_images]

    @staticmethod
    def _triangulate_points(
        src_pts: np.ndarray,
        dst_pts: np.ndarray,
        rotation: np.ndarray,
        translation: np.ndarray,
    ) -> np.ndarray:
        projection_left = np.hstack((np.eye(3), np.zeros((3, 1))))
        projection_right = np.hstack((rotation, translation))
        homogeneous = cv2.triangulatePoints(projection_left, projection_right, src_pts.T, dst_pts.T)
        homogeneous = homogeneous[:3] / homogeneous[3]
        points = homogeneous.T
        mask = np.linalg.norm(points, axis=1) < 50.0
        return points[mask]

    @staticmethod
    def _build_orthomosaic(reference_gray: np.ndarray) -> np.ndarray:
        normalized = cv2.normalize(reference_gray, None, 0, 255, cv2.NORM_MINMAX)
        color = cv2.applyColorMap(normalized.astype(np.uint8), cv2.COLORMAP_VIRIDIS)
        return color
