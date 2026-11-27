#!/usr/bin/env python3
"""Build standardized PINHOLE 3DGS / NeRF benchmark packs from FUNES raw COLMAP archives.

Dogfooded both as:
1. FUNES's internal production builder generating `pinhole_1600/<entitySlug>.zip` and
   `metadata/splits_llffhold8.json` from `archives/<entitySlug>.zip`; and
2. The single open-source conversion utility in `Funes-World/open-3d-architecture-dataset`
   for researchers who download raw full-resolution `archives/<entitySlug>.zip` and want
   custom-resolution (`--max-image-size 0` or `3200`) undistorted `PINHOLE` workspaces.

Key capabilities:
- Automatically resolves single-folder nested `.zip` extractions (ignoring `__MACOSX`).
- Undistorts multi-sensor COLMAP cameras (`OPENCV`, `SIMPLE_RADIAL`, `RADIAL`, etc.) into
  zero-distortion `PINHOLE` via either `pycolmap` (headless C++ wheel) or `colmap` CLI,
  normalizing flat `<out>/sparse/*.bin` outputs into `<out>/sparse/0/*.bin` for 3DGS.
- Exports `sparse_pc.ply` (from `points3D.bin`), `transforms.json` (OpenGL `c2w` with
  `ply_file_path` + `train_filenames` / `val_filenames` / `test_filenames` for Nerfstudio
  & gsplat), and deterministic `llffhold=8` `splits/{train.txt,test.txt}` matching
  `graphdeco-inria/gaussian-splatting --eval` bit-for-bit.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile


COLMAP_CAMERA_MODELS: dict[int, tuple[str, int]] = {
    0: ("SIMPLE_PINHOLE", 3),
    1: ("PINHOLE", 4),
    2: ("SIMPLE_RADIAL", 4),
    3: ("RADIAL", 5),
    4: ("OPENCV", 8),
    5: ("OPENCV_FISHEYE", 8),
    6: ("FULL_OPENCV", 12),
    7: ("FOV", 5),
    8: ("SIMPLE_RADIAL_FISHEYE", 4),
    9: ("RADIAL_FISHEYE", 5),
    10: ("THIN_PRISM_FISHEYE", 12),
}


def read_c_string(buf: memoryview, offset: int) -> tuple[str, int]:
    end = offset
    while end < len(buf) and buf[end] != 0:
        end += 1
    text = bytes(buf[offset:end]).decode("utf-8", errors="replace")
    return text, end + 1


def parse_cameras_bin(path: Path) -> dict[int, dict]:
    raw = memoryview(path.read_bytes())
    (num_cameras,) = struct.unpack_from("<Q", raw, 0)
    offset = 8
    cameras: dict[int, dict] = {}
    for _ in range(num_cameras):
        camera_id, model_id, width, height = struct.unpack_from("<iiQQ", raw, offset)
        offset += 24
        model_name, num_params = COLMAP_CAMERA_MODELS.get(
            model_id, (f"UNKNOWN_{model_id}", 0)
        )
        params = list(struct.unpack_from(f"<{num_params}d", raw, offset))
        offset += 8 * num_params
        cameras[camera_id] = {
            "camera_id": camera_id,
            "model_id": model_id,
            "model_name": model_name,
            "width": int(width),
            "height": int(height),
            "params": params,
            "is_pinhole": model_name in ("PINHOLE", "SIMPLE_PINHOLE"),
        }
    return cameras


def parse_cameras_txt(path: Path) -> dict[int, dict]:
    cameras: dict[int, dict] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        camera_id = int(parts[0])
        model_name = parts[1]
        width = int(parts[2])
        height = int(parts[3])
        params = [float(x) for x in parts[4:]]
        cameras[camera_id] = {
            "camera_id": camera_id,
            "model_id": -1,
            "model_name": model_name,
            "width": width,
            "height": height,
            "params": params,
            "is_pinhole": model_name in ("PINHOLE", "SIMPLE_PINHOLE"),
        }
    return cameras


def parse_images_bin(path: Path) -> list[dict]:
    raw = memoryview(path.read_bytes())
    (num_images,) = struct.unpack_from("<Q", raw, 0)
    offset = 8
    images: list[dict] = []
    for _ in range(num_images):
        (image_id,) = struct.unpack_from("<i", raw, offset)
        offset += 4
        qw, qx, qy, qz, tx, ty, tz = struct.unpack_from("<7d", raw, offset)
        offset += 56
        (camera_id,) = struct.unpack_from("<i", raw, offset)
        offset += 4
        image_name, offset = read_c_string(raw, offset)
        (num_points2d,) = struct.unpack_from("<Q", raw, offset)
        offset += 8 + num_points2d * 24
        images.append(
            {
                "image_id": image_id,
                "camera_id": camera_id,
                "name": image_name,
                "qvec": [qw, qx, qy, qz],
                "tvec": [tx, ty, tz],
            }
        )
    return images


def parse_images_txt(path: Path) -> list[dict]:
    images: list[dict] = []
    lines = [
        ln.strip()
        for ln in path.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    for idx in range(0, len(lines), 2):
        parts = lines[idx].split()
        image_id = int(parts[0])
        qw, qx, qy, qz = (float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4]))
        tx, ty, tz = (float(parts[5]), float(parts[6]), float(parts[7]))
        camera_id = int(parts[8])
        image_name = " ".join(parts[9:])
        images.append(
            {
                "image_id": image_id,
                "camera_id": camera_id,
                "name": image_name,
                "qvec": [qw, qx, qy, qz],
                "tvec": [tx, ty, tz],
            }
        )
    return images


def export_points3d_bin_to_ply(points3d_bin: Path, out_ply: Path) -> int:
    """Convert COLMAP `points3D.bin` into a compact binary little-endian `.ply`."""
    raw = memoryview(points3d_bin.read_bytes())
    (num_points,) = struct.unpack_from("<Q", raw, 0)
    offset = 8

    vertex_buf = bytearray(num_points * 15)  # float32 x,y,z (12B) + uint8 r,g,b (3B)
    v_off = 0
    for _ in range(num_points):
        _pt_id, x, y, z, r, g, b, _err, track_len = struct.unpack_from(
            "<QdddBBBdQ", raw, offset
        )
        offset += 51 + track_len * 8
        struct.pack_into("<fffBBB", vertex_buf, v_off, float(x), float(y), float(z), r, g, b)
        v_off += 15

    header = (
        "ply\n"
        "format binary_little_endian 1.0\n"
        f"element vertex {num_points}\n"
        "property float x\n"
        "property float y\n"
        "property float z\n"
        "property uchar red\n"
        "property uchar green\n"
        "property uchar blue\n"
        "end_header\n"
    ).encode("ascii")
    out_ply.write_bytes(header + bytes(vertex_buf))
    return int(num_points)


def load_colmap_sparse(sparse_dir: Path) -> tuple[dict[int, dict], list[dict]]:
    cam_bin = sparse_dir / "cameras.bin"
    img_bin = sparse_dir / "images.bin"
    cam_txt = sparse_dir / "cameras.txt"
    img_txt = sparse_dir / "images.txt"

    if cam_bin.exists() and img_bin.exists():
        return parse_cameras_bin(cam_bin), parse_images_bin(img_bin)
    if cam_txt.exists() and img_txt.exists():
        return parse_cameras_txt(cam_txt), parse_images_txt(img_txt)
    raise FileNotFoundError(
        f"Could not find cameras.bin/images.bin or cameras.txt/images.txt under {sparse_dir}"
    )


def _has_colmap_model_files(directory: Path) -> bool:
    return directory.is_dir() and (
        ((directory / "cameras.bin").is_file() and (directory / "images.bin").is_file())
        or ((directory / "cameras.txt").is_file() and (directory / "images.txt").is_file())
    )


def resolve_scene_dir(root: Path, sparse_subdir: str = "sparse/0") -> tuple[Path, Path]:
    """Locate `(scene_root, sparse_dir)` even when extracted ZIPs nest `<scene_name>/`."""
    if not root.is_dir():
        raise FileNotFoundError(f"Scene directory does not exist: {root}")

    candidates: list[Path] = [root]
    level1 = [
        d
        for d in sorted(root.iterdir())
        if d.is_dir() and d.name != "__MACOSX" and not d.name.startswith(".")
    ]
    candidates.extend(level1)
    for d1 in level1:
        candidates.extend(
            d2
            for d2 in sorted(d1.iterdir())
            if d2.is_dir() and d2.name != "__MACOSX" and not d2.name.startswith(".")
        )

    matches: list[tuple[Path, Path]] = []
    for cand in candidates:
        images_dir = cand / "images"
        if not images_dir.is_dir():
            continue
        sp0 = cand / sparse_subdir
        sp_flat = cand / "sparse"
        if _has_colmap_model_files(sp0):
            matches.append((cand, sp0))
        elif _has_colmap_model_files(sp_flat):
            matches.append((cand, sp_flat))

    if not matches:
        raise FileNotFoundError(
            f"No valid COLMAP scene (containing images/ and {sparse_subdir}/) found under {root}"
        )
    if len(matches) > 1:
        # Prefer shallowest match if unique at shallowest depth
        min_depth = min(len(m[0].relative_to(root).parts) for m in matches)
        shallow = [m for m in matches if len(m[0].relative_to(root).parts) == min_depth]
        if len(shallow) == 1:
            return shallow[0]
        raise RuntimeError(
            f"Ambiguous multiple COLMAP scenes found under {root}: {[str(m[0]) for m in matches]}"
        )
    return matches[0]


def extract_zip_images_and_sparse(zip_path: Path, dest_dir: Path) -> Path:
    """Extract only `images/` and `sparse/` from a raw archive, skipping heavy OBJ/PLY meshes."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = zf.infolist()
        raw_names = [i.filename for i in infos if i.filename and not i.filename.startswith("__MACOSX/")]
        top_dirs = {n.split("/", 1)[0] for n in raw_names if "/" in n}
        root_files = [n for n in raw_names if "/" not in n]
        prefix = ""
        if len(top_dirs) == 1 and not root_files:
            only_top = next(iter(top_dirs))
            if only_top not in {"images", "sparse", "models"}:
                prefix = f"{only_top}/"

        for info in infos:
            name = info.filename
            if not name or name.startswith("__MACOSX/") or info.is_dir():
                continue
            rel = name[len(prefix) :] if prefix and name.startswith(prefix) else name
            if not rel or Path(rel).name.startswith("."):
                continue
            if rel.startswith("images/") or rel.startswith("sparse/"):
                out_file = (dest_dir / rel).resolve()
                if not out_file.is_relative_to(dest_dir.resolve()):
                    raise ValueError(f"Unsafe zip path in {zip_path}: {name}")
                out_file.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info, "r") as src, out_file.open("wb") as dst:
                    shutil.copyfileobj(src, dst, length=4 * 1024 * 1024)
    return dest_dir


def colmap_w2c_to_opengl_c2w(qvec: list[float], tvec: list[float]) -> list[list[float]]:
    """Convert COLMAP Hamilton unit quaternion + translation (OpenCV w2c) to OpenGL 4x4 c2w."""
    qw, qx, qy, qz = qvec
    norm = math.sqrt(qw * qw + qx * qx + qy * qy + qz * qz)
    if norm > 0.0:
        qw, qx, qy, qz = qw / norm, qx / norm, qy / norm, qz / norm

    r00 = 1.0 - 2.0 * (qy * qy + qz * qz)
    r01 = 2.0 * (qx * qy - qz * qw)
    r02 = 2.0 * (qx * qz + qy * qw)
    r10 = 2.0 * (qx * qy + qz * qw)
    r11 = 1.0 - 2.0 * (qx * qx + qz * qz)
    r12 = 2.0 * (qy * qz - qx * qw)
    r20 = 2.0 * (qx * qz - qy * qw)
    r21 = 2.0 * (qy * qz + qx * qw)
    r22 = 1.0 - 2.0 * (qx * qx + qy * qy)

    tx, ty, tz = tvec
    # c2w_cv = [R^T | -R^T t]
    cx = -(r00 * tx + r10 * ty + r20 * tz)
    cy = -(r01 * tx + r11 * ty + r21 * tz)
    cz = -(r02 * tx + r12 * ty + r22 * tz)

    # Flip local camera Y and Z columns (OpenCV +X right, +Y down, +Z forward -> OpenGL +X right, +Y up, -Z forward)
    raw_mat = [
        [r00, -r10, -r20, cx],
        [r01, -r11, -r21, cy],
        [r02, -r12, -r22, cz],
        [0.0, 0.0, 0.0, 1.0],
    ]
    return [[0.0 if val == 0.0 else val for val in row] for row in raw_mat]


def camera_intrinsics_dict(cam: dict) -> dict[str, float | int | str]:
    model = cam["model_name"]
    p = cam["params"]
    w, h = cam["width"], cam["height"]
    base: dict[str, float | int | str] = {
        "w": w,
        "h": h,
        "camera_model": "OPENCV_FISHEYE" if "FISHEYE" in model else "OPENCV",
        "k1": 0.0,
        "k2": 0.0,
        "p1": 0.0,
        "p2": 0.0,
    }
    if model == "SIMPLE_PINHOLE":
        base.update({"fl_x": p[0], "fl_y": p[0], "cx": p[1], "cy": p[2]})
    elif model == "PINHOLE":
        base.update({"fl_x": p[0], "fl_y": p[1], "cx": p[2], "cy": p[3]})
    elif model == "SIMPLE_RADIAL":
        base.update({"fl_x": p[0], "fl_y": p[0], "cx": p[1], "cy": p[2], "k1": p[3]})
    elif model == "RADIAL":
        base.update(
            {"fl_x": p[0], "fl_y": p[0], "cx": p[1], "cy": p[2], "k1": p[3], "k2": p[4]}
        )
    elif model == "OPENCV":
        base.update(
            {
                "fl_x": p[0],
                "fl_y": p[1],
                "cx": p[2],
                "cy": p[3],
                "k1": p[4],
                "k2": p[5],
                "p1": p[6],
                "p2": p[7],
            }
        )
    elif model == "OPENCV_FISHEYE":
        base.update(
            {
                "fl_x": p[0],
                "fl_y": p[1],
                "cx": p[2],
                "cy": p[3],
                "k1": p[4],
                "k2": p[5],
                "k3": p[6],
                "k4": p[7],
            }
        )
    elif model == "FULL_OPENCV":
        base.update(
            {
                "fl_x": p[0],
                "fl_y": p[1],
                "cx": p[2],
                "cy": p[3],
                "k1": p[4],
                "k2": p[5],
                "p1": p[6],
                "p2": p[7],
                "k3": p[8],
                "k4": p[9],
            }
        )
    else:
        fx = p[0] if len(p) > 0 else float(max(w, h))
        fy = p[1] if len(p) > 1 else fx
        cx = p[2] if len(p) > 2 else w / 2.0
        cy = p[3] if len(p) > 3 else h / 2.0
        base.update({"fl_x": fx, "fl_y": fy, "cx": cx, "cy": cy})
    return base


def generate_llffhold_split_and_transforms(
    cameras: dict[int, dict],
    images: list[dict],
    llffhold: int = 8,
    ply_rel_path: str | None = None,
) -> tuple[dict, dict]:
    sorted_images = sorted(images, key=lambda item: item["name"])
    train_names: list[str] = []
    test_names: list[str] = []
    per_camera_counts: dict[str, dict[str, int]] = {}
    frames: list[dict] = []

    for idx, img in enumerate(sorted_images):
        cam_id = img["camera_id"]
        cam = cameras[cam_id]
        cam_key = str(cam_id)
        stats = per_camera_counts.setdefault(
            cam_key, {"total": 0, "train": 0, "test": 0}
        )
        stats["total"] += 1
        rel_file_path = f"images/{img['name']}"
        if idx % llffhold == 0:
            test_names.append(img["name"])
            stats["test"] += 1
        else:
            train_names.append(img["name"])
            stats["train"] += 1

        frame_entry: dict[str, object] = {
            "file_path": rel_file_path,
            "colmap_im_id": img["image_id"],
            **camera_intrinsics_dict(cam),
            "transform_matrix": colmap_w2c_to_opengl_c2w(img["qvec"], img["tvec"]),
        }
        frames.append(frame_entry)

    camera_summaries = []
    for cam_id, cam in sorted(cameras.items()):
        counts = per_camera_counts.get(str(cam_id), {"total": 0, "train": 0, "test": 0})
        camera_summaries.append(
            {
                "camera_id": cam_id,
                "model_name": cam["model_name"],
                "resolution": f"{cam['width']}x{cam['height']}",
                "is_pinhole": cam["is_pinhole"],
                "registered_images": counts["total"],
                "train_images": counts["train"],
                "test_images": counts["test"],
            }
        )

    requires_undistortion = any(not cam["is_pinhole"] for cam in cameras.values())
    split_manifest = {
        "protocol": f"llffhold={llffhold} (lexicographic sort, index % {llffhold} == 0 held out for test)",
        "llffhold": llffhold,
        "num_cameras": len(cameras),
        "is_multi_sensor": len(cameras) > 1,
        "requires_pinhole_undistortion": requires_undistortion,
        "total_registered_images": len(sorted_images),
        "train_count": len(train_names),
        "test_count": len(test_names),
        "cameras": camera_summaries,
        "train_images": train_names,
        "test_images": test_names,
    }

    transforms_doc: dict[str, object] = {
        "frames": frames,
        "train_filenames": [f"images/{n}" for n in train_names],
        "val_filenames": [f"images/{n}" for n in test_names],
        "test_filenames": [f"images/{n}" for n in test_names],
    }
    if len(cameras) == 1:
        only_cam = next(iter(cameras.values()))
        transforms_doc.update(camera_intrinsics_dict(only_cam))
    if ply_rel_path:
        transforms_doc["ply_file_path"] = ply_rel_path

    return split_manifest, transforms_doc


def normalize_jpeg_exif_orientation_bytes(data: bytes) -> tuple[bytes, list[int]]:
    """Inspect JPEG APP1 EXIF IFDs and losslessly reset non-1 Orientation (0x0112) tags to 1.

    COLMAP / pycolmap `undistort_images` operates on raw unrotated sensor buffers when solving
    camera intrinsics/poses, yet copies original camera EXIF headers (e.g. Orientation=3/6/8 from
    portrait or rotated Sony/iPhone frames) into output JPEGs. Resetting 0x0112 -> 1 in-place
    prevents OpenCV `cv2.imread()` / PIL `exif_transpose()` from rotating pixels away from
    `cameras.bin` / `transforms.json` dimensions without recompressing scan data.
    """
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return data, []

    buf = bytearray(data)
    found_orientations: list[int] = []
    mutated = False
    pos = 2
    n = len(buf)

    while pos < n:
        while pos < n and buf[pos] == 0xFF:
            pos += 1
        if pos >= n:
            break
        marker = buf[pos]
        pos += 1
        if marker in (0xD9, 0xDA):  # EOI or SOS (start of entropy-coded scan)
            break
        if marker == 0x01 or (0xD0 <= marker <= 0xD7):
            continue
        if pos + 2 > n:
            break
        (seg_len,) = struct.unpack_from(">H", buf, pos)
        if seg_len < 2 or pos + seg_len > n:
            break
        seg_end = pos + seg_len

        if (
            marker == 0xE1
            and seg_len >= 16
            and bytes(buf[pos + 2 : pos + 8]) == b"Exif\x00\x00"
        ):
            tiff_start = pos + 8
            bo = bytes(buf[tiff_start : tiff_start + 2])
            endian = "<" if bo == b"II" else (">" if bo == b"MM" else "")
            if endian and tiff_start + 8 <= seg_end:
                (magic, ifd_rel) = struct.unpack_from(f"{endian}HI", buf, tiff_start + 2)
                if magic == 42:
                    visited: set[int] = set()
                    while ifd_rel != 0 and ifd_rel not in visited:
                        visited.add(ifd_rel)
                        ifd_abs = tiff_start + ifd_rel
                        if ifd_abs + 2 > seg_end:
                            break
                        (num_entries,) = struct.unpack_from(f"{endian}H", buf, ifd_abs)
                        entries_end = ifd_abs + 2 + num_entries * 12
                        if entries_end > seg_end:
                            break
                        for i in range(num_entries):
                            e_abs = ifd_abs + 2 + i * 12
                            tag, ftype, count = struct.unpack_from(
                                f"{endian}HHI", buf, e_abs
                            )
                            if tag == 0x0112 and count == 1:
                                if ftype == 3:  # SHORT
                                    (val,) = struct.unpack_from(
                                        f"{endian}H", buf, e_abs + 8
                                    )
                                    found_orientations.append(int(val))
                                    if val != 1:
                                        struct.pack_into(
                                            f"{endian}HH", buf, e_abs + 8, 1, 0
                                        )
                                        mutated = True
                                elif ftype == 4:  # LONG
                                    (val,) = struct.unpack_from(
                                        f"{endian}I", buf, e_abs + 8
                                    )
                                    found_orientations.append(int(val))
                                    if val != 1:
                                        struct.pack_into(
                                            f"{endian}I", buf, e_abs + 8, 1
                                        )
                                        mutated = True
                        if entries_end + 4 <= seg_end:
                            (ifd_rel,) = struct.unpack_from(
                                f"{endian}I", buf, entries_end
                            )
                        else:
                            break

        pos = seg_end

    return (bytes(buf) if mutated else data), found_orientations


def parse_jpeg_sof_dimensions(data: bytes) -> tuple[int, int] | None:
    """Return `(width, height)` from a JPEG SOF0/SOF1/SOF2 header."""
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    pos = 2
    n = len(data)
    while pos < n:
        while pos < n and data[pos] == 0xFF:
            pos += 1
        if pos >= n:
            break
        marker = data[pos]
        pos += 1
        if marker in (0xD9, 0xDA):
            break
        if marker == 0x01 or (0xD0 <= marker <= 0xD7):
            continue
        if pos + 2 > n:
            break
        (seg_len,) = struct.unpack_from(">H", data, pos)
        if seg_len < 2 or pos + seg_len > n:
            break
        if marker in (0xC0, 0xC1, 0xC2) and seg_len >= 7:
            h, w = struct.unpack_from(">HH", data, pos + 3)
            return int(w), int(h)
        pos += seg_len
    return None


def strip_non_unit_exif_orientations_in_dir(images_dir: Path) -> int:
    """Reset any non-1 JPEG EXIF Orientation tags inside `images_dir` in-place."""
    fixed_files = 0
    if not images_dir.is_dir():
        return 0
    for img_path in sorted(images_dir.rglob("*")):
        if not img_path.is_file() or img_path.suffix.lower() not in (".jpg", ".jpeg"):
            continue
        raw = img_path.read_bytes()
        patched, orientations = normalize_jpeg_exif_orientation_bytes(raw)
        if any(o != 1 for o in orientations):
            img_path.write_bytes(patched)
            fixed_files += 1
    return fixed_files


def normalize_undistorted_layout(undistorted_dir: Path) -> Path:
    """Move flat `sparse/*.bin` into `sparse/0/*.bin`, strip non-1 EXIF orientations, and clean MVS stubs."""
    sparse_root = undistorted_dir / "sparse"
    sparse_zero = sparse_root / "0"
    sparse_zero.mkdir(parents=True, exist_ok=True)

    for ext in (".bin", ".txt"):
        for model_file in list(sparse_root.glob(f"*{ext}")):
            if model_file.is_file():
                target = sparse_zero / model_file.name
                if target.exists():
                    target.unlink()
                shutil.move(str(model_file), str(target))

    # Remove MVS shell scripts and empty stereo folder created by colmap image_undistorter
    stereo_dir = undistorted_dir / "stereo"
    if stereo_dir.is_dir():
        shutil.rmtree(stereo_dir, ignore_errors=True)
    for stub in undistorted_dir.glob("run-colmap-*.sh"):
        stub.unlink(missing_ok=True)

    fixed_exif = strip_non_unit_exif_orientations_in_dir(undistorted_dir / "images")
    if fixed_exif > 0:
        print(
            f"[exif] Reset non-1 EXIF Orientation -> 1 in-place on {fixed_exif} undistorted JPEG(s)",
            flush=True,
        )

    if not _has_colmap_model_files(sparse_zero):
        raise RuntimeError(
            f"Undistortion completed but no valid COLMAP model files found in {sparse_zero}"
        )
    return sparse_zero


def run_undistortion(
    *,
    images_in_dir: Path,
    sparse_in_dir: Path,
    undistorted_out: Path,
    max_image_size: int,
    backend: str = "auto",
    colmap_bin: str | None = None,
) -> Path:
    undistorted_out.mkdir(parents=True, exist_ok=True)

    used_pycolmap = False
    if backend in ("auto", "pycolmap"):
        try:
            import pycolmap  # type: ignore

            opts = pycolmap.UndistortCameraOptions()
            if max_image_size > 0:
                opts.max_image_size = int(max_image_size)
            print(
                f"[pycolmap] Undistorting {images_in_dir} (max_image_size={max_image_size}) -> {undistorted_out}",
                flush=True,
            )
            pycolmap.undistort_images(
                output_path=str(undistorted_out),
                input_path=str(sparse_in_dir),
                image_path=str(images_in_dir),
                output_type="COLMAP",
                undistort_options=opts,
            )
            used_pycolmap = True
        except ImportError:
            if backend == "pycolmap":
                raise RuntimeError(
                    "Requested --backend pycolmap, but `pycolmap` is not installed (`pip install pycolmap`)."
                )

    if not used_pycolmap:
        resolved_colmap = colmap_bin or shutil.which("colmap")
        if not resolved_colmap:
            raise RuntimeError(
                "Neither `pycolmap` Python package nor `colmap` CLI binary found. "
                "Install headless bindings with `pip install pycolmap` or install `colmap`."
            )
        cmd = [
            resolved_colmap,
            "image_undistorter",
            "--image_path",
            str(images_in_dir),
            "--input_path",
            str(sparse_in_dir),
            "--output_path",
            str(undistorted_out),
            "--output_type",
            "COLMAP",
        ]
        if max_image_size > 0:
            cmd.extend(["--max_image_size", str(max_image_size)])
        print(f"[colmap] Running: {' '.join(cmd)}", flush=True)
        subprocess.run(cmd, check=True)

    return normalize_undistorted_layout(undistorted_out)


def write_scene_metadata_bundle(
    target_scene_dir: Path,
    sparse_dir: Path,
    *,
    llffhold: int = 8,
    splits_out: Path | None = None,
) -> dict:
    cameras, images = load_colmap_sparse(sparse_dir)

    ply_rel: str | None = None
    pts_bin = sparse_dir / "points3D.bin"
    if pts_bin.is_file():
        ply_path = target_scene_dir / "sparse_pc.ply"
        export_points3d_bin_to_ply(pts_bin, ply_path)
        ply_rel = "sparse_pc.ply"

    split_manifest, transforms_doc = generate_llffhold_split_and_transforms(
        cameras, images, llffhold=llffhold, ply_rel_path=ply_rel
    )

    splits_dir = splits_out or (target_scene_dir / "splits")
    splits_dir.mkdir(parents=True, exist_ok=True)
    (splits_dir / f"llffhold{llffhold}_manifest.json").write_text(
        json.dumps(split_manifest, indent=2) + "\n", encoding="utf-8"
    )
    (splits_dir / "train.txt").write_text(
        "\n".join(split_manifest["train_images"]) + "\n", encoding="utf-8"
    )
    (splits_dir / "test.txt").write_text(
        "\n".join(split_manifest["test_images"]) + "\n", encoding="utf-8"
    )
    (target_scene_dir / "transforms.json").write_text(
        json.dumps(transforms_doc, indent=2) + "\n", encoding="utf-8"
    )
    return split_manifest


def pack_directory_to_zip(scene_dir: Path, slug: str, out_zip: Path) -> Path:
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    part_zip = out_zip.with_suffix(out_zip.suffix + ".part")
    if part_zip.exists():
        part_zip.unlink()

    all_files = sorted(
        p for p in scene_dir.rglob("*") if p.is_file() and not p.name.startswith(".")
    )
    with zipfile.ZipFile(part_zip, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as zf:
        for file_path in all_files:
            rel = file_path.relative_to(scene_dir).as_posix()
            zf.write(file_path, arcname=f"{slug}/{rel}")

    part_zip.replace(out_zip)
    return out_zip


def validate_pinhole_zip(zip_path: Path, slug: str, max_image_size: int) -> dict:
    if not zip_path.is_file() or zip_path.stat().st_size == 0:
        return {"valid": False, "reason": "missing_or_empty"}
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            names = set(zf.namelist())
            required = {
                f"{slug}/sparse/0/cameras.bin",
                f"{slug}/sparse/0/images.bin",
                f"{slug}/sparse/0/points3D.bin",
                f"{slug}/transforms.json",
                f"{slug}/splits/train.txt",
                f"{slug}/splits/test.txt",
            }
            if not required.issubset(names):
                return {"valid": False, "reason": f"missing_required:{required - names}"}
            img_files = [
                n for n in names if n.startswith(f"{slug}/images/") and not n.endswith("/")
            ]
            if not img_files:
                return {"valid": False, "reason": "no_images"}

            cam_bytes = zf.read(f"{slug}/sparse/0/cameras.bin")
            img_bytes = zf.read(f"{slug}/sparse/0/images.bin")
            with (
                tempfile.NamedTemporaryFile(suffix=".bin") as tmp_cam,
                tempfile.NamedTemporaryFile(suffix=".bin") as tmp_img,
            ):
                Path(tmp_cam.name).write_bytes(cam_bytes)
                Path(tmp_img.name).write_bytes(img_bytes)
                cams = parse_cameras_bin(Path(tmp_cam.name))
                imgs = parse_images_bin(Path(tmp_img.name))

            for cam in cams.values():
                if not cam["is_pinhole"]:
                    return {"valid": False, "reason": f"non_pinhole:{cam['model_name']}"}
                if max_image_size > 0 and max(cam["width"], cam["height"]) > max_image_size:
                    return {
                        "valid": False,
                        "reason": f"exceeds_max_size:{cam['width']}x{cam['height']}",
                    }

            expected_wh_by_rel = {
                f"{slug}/images/{im['name']}": (
                    cams[im["camera_id"]]["width"],
                    cams[im["camera_id"]]["height"],
                )
                for im in imgs
            }
            for img_entry in img_files:
                raw_img = zf.read(img_entry)
                if img_entry.lower().endswith((".jpg", ".jpeg")):
                    _patched, orientations = normalize_jpeg_exif_orientation_bytes(raw_img)
                    bad_ori = [o for o in orientations if o != 1]
                    if bad_ori:
                        return {
                            "valid": False,
                            "reason": f"non_unit_exif_orientation:{img_entry}:{bad_ori}",
                        }
                    sof_wh = parse_jpeg_sof_dimensions(raw_img)
                    exp_wh = expected_wh_by_rel.get(img_entry)
                    if sof_wh is not None and exp_wh is not None and sof_wh != exp_wh:
                        return {
                            "valid": False,
                            "reason": f"jpeg_dim_mismatch:{img_entry}:{sof_wh}!={exp_wh}",
                        }

            return {
                "valid": True,
                "image_count": len(img_files),
                "size_bytes": zip_path.stat().st_size,
            }
    except Exception as exc:
        return {"valid": False, "reason": str(exc)}


def run_batch_staging(
    staging_dir: Path,
    *,
    scenes_filter: set[str] | None,
    max_image_size: int,
    llffhold: int,
    backend: str,
    colmap_bin: str | None,
    out_subdir: str,
    force: bool,
) -> int:
    archives_dir = staging_dir / "archives"
    if not archives_dir.is_dir():
        print(f"Error: archives directory not found: {archives_dir}", file=sys.stderr)
        return 2

    pinhole_dir = staging_dir / out_subdir
    pinhole_dir.mkdir(parents=True, exist_ok=True)
    metadata_dir = staging_dir / "metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)

    zip_paths = sorted(archives_dir.glob("*.zip"), key=lambda p: (p.stat().st_size, p.name))
    if scenes_filter is not None:
        zip_paths = [p for p in zip_paths if p.stem in scenes_filter]

    if not zip_paths:
        print("Error: no matching scene archives found.", file=sys.stderr)
        return 2

    global_splits: dict[str, dict] = {}
    splits_global_path = metadata_dir / f"splits_llffhold{llffhold}.json"
    if splits_global_path.is_file():
        try:
            existing = json.loads(splits_global_path.read_text(encoding="utf-8"))
            global_splits = existing.get("scenes", {})
        except Exception:
            global_splits = {}

    for idx, raw_zip in enumerate(zip_paths, start=1):
        slug = raw_zip.stem
        out_zip = pinhole_dir / f"{slug}.zip"
        if not force and out_zip.is_file():
            check = validate_pinhole_zip(out_zip, slug, max_image_size)
            if check.get("valid") and slug in global_splits:
                print(
                    f"[{idx}/{len(zip_paths)}] [skip] {slug}: valid {out_subdir}/{slug}.zip "
                    f"({check['size_bytes'] / (1024**2):.1f} MB, {check['image_count']} images)",
                    flush=True,
                )
                continue

        print(
            f"[{idx}/{len(zip_paths)}] [build] {slug}: extracting images/ + sparse/ from {raw_zip.name}...",
            flush=True,
        )
        with tempfile.TemporaryDirectory(prefix=f"funes-pinhole-{slug}-") as tmp_root_str:
            tmp_root = Path(tmp_root_str)
            raw_extract = extract_zip_images_and_sparse(raw_zip, tmp_root / "raw")
            scene_root, sparse_in = resolve_scene_dir(raw_extract)
            undistorted_scene = tmp_root / "out" / slug
            sparse_out = run_undistortion(
                images_in_dir=scene_root / "images",
                sparse_in_dir=sparse_in,
                undistorted_out=undistorted_scene,
                max_image_size=max_image_size,
                backend=backend,
                colmap_bin=colmap_bin,
            )
            manifest = write_scene_metadata_bundle(
                undistorted_scene, sparse_out, llffhold=llffhold
            )
            pack_directory_to_zip(undistorted_scene, slug, out_zip)

        check = validate_pinhole_zip(out_zip, slug, max_image_size)
        if not check.get("valid"):
            print(f"[ERROR] Validation failed for {out_zip}: {check}", file=sys.stderr)
            return 1

        global_splits[slug] = manifest
        splits_global_path.write_text(
            json.dumps(
                {
                    "dataset": "FUNES Open 3D Architecture Dataset",
                    "llffhold": llffhold,
                    "max_image_size": max_image_size,
                    "scene_count": len(global_splits),
                    "scenes": dict(sorted(global_splits.items())),
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        print(
            f"[{idx}/{len(zip_paths)}] [ok] {slug}: packed {out_zip.relative_to(staging_dir)} "
            f"({check['size_bytes'] / (1024**2):.1f} MB, {manifest['train_count']} train / {manifest['test_count']} test)",
            flush=True,
        )

    print(f"[done] Wrote global split manifest: {splits_global_path}", flush=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build PINHOLE 3DGS / NeRF benchmark workspaces and deterministic splits."
    )
    parser.add_argument(
        "--scene-dir",
        type=Path,
        help="Path to an extracted scene folder (auto-resolves nested `<scene_name>/` folders).",
    )
    parser.add_argument(
        "--zip-path",
        type=Path,
        help="Path to a raw `archives/<slug>.zip` file to extract and process.",
    )
    parser.add_argument(
        "--batch-staging-dir",
        type=Path,
        help="Batch-build `pinhole_1600/<slug>.zip` across `<staging_dir>/archives/*.zip`.",
    )
    parser.add_argument(
        "--scenes",
        type=str,
        help="Comma-separated scene slugs when running `--batch-staging-dir`.",
    )
    parser.add_argument(
        "--out-subdir",
        default="pinhole_1600",
        help="Output subdirectory inside `--batch-staging-dir` (default: pinhole_1600).",
    )
    parser.add_argument(
        "--sparse-subdir",
        default="sparse/0",
        help="Relative COLMAP sparse model path inside scene (default: sparse/0).",
    )
    parser.add_argument(
        "--llffhold",
        type=int,
        default=8,
        help="Deterministic holdout stride (default: 8).",
    )
    parser.add_argument(
        "--splits-out",
        type=Path,
        help="Custom output directory for split files in single-scene mode.",
    )
    parser.add_argument(
        "--undistort",
        action="store_true",
        help="Undistort cameras into zero-distortion PINHOLE layout (`sparse/0/`).",
    )
    parser.add_argument(
        "--undistorted-out",
        type=Path,
        help="Destination directory for undistorted scene in single-scene mode.",
    )
    parser.add_argument(
        "--max-image-size",
        type=int,
        default=1600,
        help="Max long-edge image dimension during undistortion (default: 1600; pass 0 for full native resolution).",
    )
    parser.add_argument(
        "--backend",
        choices=("auto", "pycolmap", "colmap"),
        default="auto",
        help="Undistortion backend (`auto` prefers `pycolmap`, then `colmap` CLI).",
    )
    parser.add_argument(
        "--colmap-bin",
        type=str,
        default=None,
        help="Explicit path to `colmap` executable when using CLI backend.",
    )
    parser.add_argument(
        "--pack-zip",
        type=Path,
        help="Optional output `.zip` path to bundle the processed single scene.",
    )
    parser.add_argument(
        "--slug",
        type=str,
        help="Scene slug used as top-level folder name when `--pack-zip` is passed.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Rebuild archives in `--batch-staging-dir` even if valid output `.zip` exists.",
    )
    args = parser.parse_args(argv)

    if args.llffhold < 2:
        print("Error: --llffhold must be >= 2", file=sys.stderr)
        return 2

    if args.batch_staging_dir:
        scenes_filter = (
            {s.strip() for s in args.scenes.split(",") if s.strip()}
            if args.scenes
            else None
        )
        return run_batch_staging(
            args.batch_staging_dir,
            scenes_filter=scenes_filter,
            max_image_size=args.max_image_size,
            llffhold=args.llffhold,
            backend=args.backend,
            colmap_bin=args.colmap_bin,
            out_subdir=args.out_subdir,
            force=args.force,
        )

    if not args.scene_dir and not args.zip_path:
        print(
            "Error: specify one of --scene-dir, --zip-path, or --batch-staging-dir.",
            file=sys.stderr,
        )
        return 2

    temp_ctx = tempfile.TemporaryDirectory(prefix="funes-scene-") if args.zip_path else None
    try:
        if args.zip_path:
            assert temp_ctx is not None
            extracted = extract_zip_images_and_sparse(
                args.zip_path, Path(temp_ctx.name) / "raw"
            )
            scene_root, sparse_dir = resolve_scene_dir(extracted, args.sparse_subdir)
            inferred_slug = args.slug or args.zip_path.stem
        else:
            assert args.scene_dir is not None
            scene_root, sparse_dir = resolve_scene_dir(
                args.scene_dir, args.sparse_subdir
            )
            inferred_slug = args.slug or scene_root.name

        if args.undistort:
            if not args.undistorted_out:
                print(
                    "Error: --undistorted-out is required when --undistort is set.",
                    file=sys.stderr,
                )
                return 2
            sparse_out = run_undistortion(
                images_in_dir=scene_root / "images",
                sparse_in_dir=sparse_dir,
                undistorted_out=args.undistorted_out,
                max_image_size=args.max_image_size,
                backend=args.backend,
                colmap_bin=args.colmap_bin,
            )
            target_dir = args.undistorted_out
            target_sparse = sparse_out
        else:
            target_dir = scene_root
            target_sparse = sparse_dir

        manifest = write_scene_metadata_bundle(
            target_dir,
            target_sparse,
            llffhold=args.llffhold,
            splits_out=args.splits_out,
        )
        print(
            f"[ok] Processed {manifest['total_registered_images']} registered frames across "
            f"{manifest['num_cameras']} camera model(s) at {target_dir}"
        )
        for cam in manifest["cameras"]:
            print(
                f"  - Camera #{cam['camera_id']}: {cam['model_name']} ({cam['resolution']}) -> "
                f"{cam['train_images']} train / {cam['test_images']} test"
            )
        if manifest["requires_pinhole_undistortion"]:
            print(
                "[note] Non-pinhole distortion parameters present; pass --undistort for "
                "pinhole-only 3DGS rasterizers."
            )

        if args.pack_zip:
            pack_directory_to_zip(target_dir, inferred_slug, args.pack_zip)
            print(f"[ok] Packed archive: {args.pack_zip}")

        return 0
    finally:
        if temp_ctx is not None:
            temp_ctx.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
