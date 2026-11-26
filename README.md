# FUNES Open 3D Architecture Dataset

Official companion repository for the **FUNES Open 3D Architecture Dataset** — **10,594 high-resolution photographs across 20 diverse buildings in 6 countries (~75 GB)** captured between June 2024 and March 2025 in **under 1 hour (`< 1 hour`)** per scene, shipped with **COLMAP Structure-from-Motion (SfM) camera poses** and **reference OBJ and PLY meshes** for **3D Gaussian Splatting**, **NeRF**, and architectural photogrammetry research.

- **Dataset Page**: <https://funes.world/datasets/open-3d-architecture>
- **Primary Download Repository (Hugging Face, ~75 GB)**: <https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset>
- **Secondary Mirror (Google Drive, ~75 GB)**: <https://drive.google.com/drive/folders/1YGBLjINI2JPrpAE3iCDpxER6agJtC6lq?usp=sharing>
- **Zenodo DOI**: <https://doi.org/10.5281/zenodo.24435910> (Concept DOI: <https://doi.org/10.5281/zenodo.24435909>)
- **Wikidata**: <https://www.wikidata.org/wiki/Q142281052>
- **Per-Scene Capture Specifications (`dataset_specs.pdf`)**: <https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/docs/dataset_specs.pdf> ([Google Drive Mirror](https://drive.google.com/file/d/1tIjiUCfo8zjfxF1pP3wNN9GsU8Cf1d-X/view))
- **License**: [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) (Non-Commercial Research & Education)

## Highlights

- **20 Diverse Architectural Scenes Across 6 Countries**: Spanning historic monuments, civic towers, temples, fortresses, bridges, and urban heritage across China, South Korea, Singapore, Japan, Türkiye, and the United States.
- **10,594 High-Resolution Photographs**: Dense `.jpg` multi-view coverage suitable for novel-view synthesis and geometric reconstruction research (9 multi-sensor, 7 drone-only, and 4 handheld-only captures).
- **Short `< 1 hour` Capture Windows**: Minimizes solar movement and illumination drift across views.
- **COLMAP + Reference OBJ and PLY Meshes**: Ready for vanilla `gaussian-splatting`, `2DGS`, `Nerfstudio` (`splatfacto` / `nerfacto`), and Multi-View Stereo workflows.

## Download & Directory Layout

Download individual building `.zip` archives or the complete ~75 GB repository (alongside `metadata/scenes.parquet`, `metadata/SHA256SUMS.txt`, `docs/dataset_specs.pdf`, `_README.txt`, and `_licence.txt`) from **Hugging Face Datasets** (primary) or the **Google Drive** mirror:

```bash
pip install -U "huggingface_hub[hf_xet]"
export HF_XET_HIGH_PERFORMANCE=1

# Download one building archive + SHA-256 manifest
hf download FUNESWORLD/open-3d-architecture-dataset \
  --repo-type dataset \
  --include "archives/city-train-model-7500.zip" "metadata/SHA256SUMS.txt" \
  --local-dir ./open-3d-architecture

# Or download the full ~75 GB dataset
hf download FUNESWORLD/open-3d-architecture-dataset \
  --repo-type dataset \
  --local-dir ./open-3d-architecture

# Verify checksums
cd open-3d-architecture && sha256sum -c metadata/SHA256SUMS.txt --ignore-missing
```

Expected per-scene layout after extraction:

```text
<scene_name>/
├── images/             # High-resolution .jpg RGB photographs
├── sparse/0/           # COLMAP SfM cameras.bin, images.bin, points3D.bin
└── models/
    ├── OBJ/            # Reference photogrammetric triangle mesh (.obj)
    └── PLY/            # Reference photogrammetric triangle mesh (.ply)
```

## Included 20 Scenes

| # | Building | Location | Capture Date | Devices | Photos | `.zip` Size | FUNES Archive Page | Direct `.zip` | Mirror |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- | --- |
| 1 | Selimiye Mosque and Selimiye Arasta Bazaar | Edirne, Türkiye | 2025-01-07 | DJI Mini 3 + DJI Mini 4 Pro | 1,122 | 6.90 GB | [Entity Page](https://funes.world/entities/selimiye-mosque-and-selimiye-arasta-bazaar) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/selimiye-mosque-and-selimiye-arasta-bazaar.zip) | [Google Drive Folder](https://drive.google.com/drive/folders/1EP36WwOsmrrNpvl1gdlcTDaUjFuxP7Ju) |
| 2 | Fullerton Hotel | Singapore | 2024-09-07 | iPhone + DJI Mini 4 Pro | 1,981 | 8.56 GB | [Entity Page](https://funes.world/entities/fullerton-hotel) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/fullerton-hotel.zip) | [Google Drive Folder](https://drive.google.com/drive/folders/1L3BD5jI5EWRjjVJsHXTCbD9CevkkRDfN) |
| 3 | Yuhuang Pavilion (`玉皇阁`) | Hebei, China | 2024-11-25 | Sony A7CR + DJI Mini 4 Pro | 1,433 | 11.74 GB | [Entity Page](https://funes.world/entities/yuhuang-pavilion) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/yuhuang-pavilion.zip) | [Google Drive Folder](https://drive.google.com/drive/folders/1GIBA9jKE1LBDgxe8suACP1w7_7e3B0Tf) |
| 4 | BIFF Cinema Center (`영화의전당`) | Busan, South Korea | 2025-03-08 | Sony ZV1 + DJI Air 3S | 704 | 5.07 GB | [Entity Page](https://funes.world/entities/biff-cinema-center) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/biff-cinema-center.zip) | [Google Drive](https://drive.google.com/file/d/1-8Ql-EluwDG02WXaLBzIO247qiLxfxUN/view) |
| 5 | Sri Mariamman Temple | Singapore | 2024-09-07 | DJI Mini 4 Pro | 1,054 | 4.97 GB | [Entity Page](https://funes.world/entities/sri-mariamman-temple) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/sri-mariamman-temple.zip) | [Google Drive](https://drive.google.com/file/d/1DgUfjPNrRFZndHUWG5BrUw1WAPNNUJqN/view) |
| 6 | Ali Pasha Bazaar (`Ali Paşa Çarşısı`) | Edirne, Türkiye | 2025-01-07 | DJI Mini 4 Pro + DJI Mini 3 | 728 | 3.94 GB | [Entity Page](https://funes.world/entities/ali-pasha-bazaar) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/ali-pasha-bazaar.zip) | [Google Drive](https://drive.google.com/file/d/1wd5bEeR1Xsm6InIHc5F7rK2TugiwevNx/view) |
| 7 | Gyeongju Tower (`경주타워`) | Gyeongju, South Korea | 2025-03-09 | Sony a6700 + DJI Air 3S | 706 | 5.84 GB | [Entity Page](https://funes.world/entities/gyeongju-tower) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/gyeongju-tower.zip) | [Google Drive](https://drive.google.com/file/d/1qNoaT-y957P_Uh_lPlzphSc1yHsorJYg/view) |
| 8 | Pfeiffer Beach Keyhole Rock | California, United States | 2024-12-25 | DJI Mini 4 Pro | 442 | 2.85 GB | [Entity Page](https://funes.world/entities/pfeiffer-beach-keyhole-rock) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/pfeiffer-beach-keyhole-rock.zip) | [Google Drive](https://drive.google.com/file/d/1Z80kRXVm98Tn3piBg-XmSIM1VhAQVSxB/view) |
| 9 | Kentucky's Stonehenge | Munfordville, Kentucky, United States | 2024-12-16 | Sony a6700 + DJI Mini 4 Pro | 387 | 3.95 GB | [Entity Page](https://funes.world/entities/kentucky-s-stonehenge) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/kentucky-s-stonehenge.zip) | [Google Drive](https://drive.google.com/file/d/1CHpbwk-KzBUs1Bj16rJjzpcBUYRQ04rg/view) |
| 10 | Xidashen Fortress (`西大神堡`) | Hebei, China | 2024-11-26 | DJI Mini 4 Pro | 380 | 1.80 GB | [Entity Page](https://funes.world/entities/xidashen-fortress) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/xidashen-fortress.zip) | [Google Drive](https://drive.google.com/file/d/1vwOI3wTKdfrsSQf54k5cMnYPrXO-md7g/view) |
| 11 | Coffee Pot Inn | Brookhaven, Mississippi, United States | 2024-12-19 | Sony a6700 + DJI Mini 4 Pro | 269 | 2.77 GB | [Entity Page](https://funes.world/entities/coffee-pot-inn) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/coffee-pot-inn.zip) | [Google Drive](https://drive.google.com/file/d/1v0JPYvO9Ou1aTRXDAjYUQtJO41cITtDc/view) |
| 12 | Clive | Covington, Kentucky, United States | 2024-12-15 | Sony a6700 + DJI Mini 4 Pro | 255 | 1.98 GB | [Entity Page](https://funes.world/entities/clive) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/clive.zip) | [Google Drive](https://drive.google.com/file/d/1pWs0RLVsmMKpWIJaEjjIw8EulQYVVVet/view) |
| 13 | Detroit Observatory | Ann Arbor, Michigan, United States | 2024-06-08 | DJI Mini 3 | 217 | 1.44 GB | [Entity Page](https://funes.world/entities/detroit-observatory) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/detroit-observatory.zip) | [Google Drive](https://drive.google.com/file/d/1f7nx4_-RgFiDhfbOCBlXvKvnwrDJSV1X/view) |
| 14 | Shangsha Urban Village (`上沙城中村`) | Shenzhen, Guangdong, China | 2024-08-12 | DJI Mini 4 Pro | 184 | 1.37 GB | [Entity Page](https://funes.world/entities/shangsha-urban-village) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/shangsha-urban-village.zip) | [Google Drive](https://drive.google.com/file/d/1K-PgwygWceMElnBaucSkhb2MHl0lNOg9/view) |
| 15 | Cendere Bridge (`Cendere Köprüsü`) | Adıyaman, Türkiye | 2025-01-20 | DJI Air 3S | 174 | 5.10 GB | [Entity Page](https://funes.world/entities/cendere-bridge) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/cendere-bridge.zip) | [Google Drive](https://drive.google.com/file/d/1MjXWlqc52wpe6EQU_wv-o_qBtIFvJQYY/view) |
| 16 | Haines Shoe House | York, Pennsylvania, United States | 2024-12-11 | DJI Mini 4 Pro | 171 | 1.13 GB | [Entity Page](https://funes.world/entities/haines-shoe-house) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/haines-shoe-house.zip) | [Google Drive](https://drive.google.com/file/d/1D5me41hNamNRhYnV6BK12fvvpwwXTq5E/view) |
| 17 | Sundial in Singapore Botanic Gardens | Singapore | 2025-02-26 | iPhone | 151 | 1.63 GB | [Entity Page](https://funes.world/entities/sundial-in-singapore-botanic-gardens) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/sundial-in-singapore-botanic-gardens.zip) | [Google Drive](https://drive.google.com/file/d/1To1dD-rdeFM45vpNEuKA0UJhhKI-stD8/view) |
| 18 | Bulguk Monastery Yeonhwa and Chilbo Bridges (`연화교 및 칠보교`) | Gyeongju, South Korea | 2025-03-09 | Sony a6700 | 99 | 1.59 GB | [Entity Page](https://funes.world/entities/bulguk-monastery-yeonhwa-and-chilbo-bridges) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/bulguk-monastery-yeonhwa-and-chilbo-bridges.zip) | [Google Drive](https://drive.google.com/file/d/1VmEDLjVqmwg0lm-POtg1AmdJVy2_ru2J/view) |
| 19 | Police Box At The Mansei Bridge (`まんせいばしこうばん`) | Tokyo, Japan | 2024-08-14 | Sony A7M4 | 78 | 583.7 MB | [Entity Page](https://funes.world/entities/police-box-at-the-mansei-bridge) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/police-box-at-the-mansei-bridge.zip) | [Google Drive](https://drive.google.com/file/d/1ya9mc4bE-fbx9On4wa0kbJBtbO2_jMLL/view) |
| 20 | City Train Model 7500 (`都電7500形`) | Tokyo, Japan | 2024-08-14 | Sony A7M4 | 59 | 421.1 MB | [Entity Page](https://funes.world/entities/city-train-model-7500) | [Hugging Face](https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset/resolve/main/archives/city-train-model-7500.zip) | [Google Drive](https://drive.google.com/file/d/1IzS1lhPskiH-F_DEE0bTktcYnw_aCKPz/view) |

## Quickstart with 3D Gaussian Splatting / Nerfstudio

### 1. Inspect COLMAP Camera Models & Undistort if Needed

Nine scenes pair distinct aerial and handheld cameras, so `sparse/0/cameras.bin` stores per-sensor intrinsics and distortion parameters. Inspect the sparse model before training and run `colmap image_undistorter` when your trainer assumes distortion-free pinhole frames:

```bash
colmap model_analyzer \
  --path ./<scene_name>/sparse/0
```

### 2. Train Baseline 3D Gaussian Splatting

```bash
python train.py \
  -s ./<scene_name> \
  -m ./output/<scene_name>_3dgs \
  --eval
```

### 3. Train with Nerfstudio (`splatfacto`)

```bash
ns-train splatfacto \
  --data ./<scene_name> \
  colmap
```

## Technical Scope & Evaluation Notes

- **Photogrammetric Meshes & Scale**: The reference `models/OBJ/` and `models/PLY/` meshes are photogrammetric reconstructions rather than terrestrial laser scanning (LiDAR) ground truth, and `sparse/0/` poses carry arbitrary Structure-from-Motion scale unless aligned to known architectural dimensions.
- **Train/Test Splits & Masks**: No baked-in train/test split JSON, transient mask, or official PSNR/SSIM/LPIPS leaderboard is shipped; follow deterministic real-world protocols (such as `llffhold=8`) and note aerial/ground sensor coverage in held-out frames.

## Curated FUNES.WORLD 3D Gaussian Splatting Showcase

FUNES.WORLD also publishes four public real-time WebGL2 and WebGPU browser-rendered `.sog` 3D Gaussian Splatting cultural heritage scenes—accessible interactively via [3D Gaussian Splatting Galleries](https://funes.world/3dgs), on the [Collection Dataset Page](https://funes.world/datasets/3dgs-cultural-heritage), and as a downloadable dataset on Hugging Face at [`FUNESWORLD/3dgs-cultural-heritage`](https://huggingface.co/datasets/FUNESWORLD/3dgs-cultural-heritage):

| Site | Location | Interactive 3D Gaussian Splatting App | Canonical Archive Link | Direct `.sog` (Hugging Face) | `.sog` Size |
| --- | --- | --- | --- | --- | ---: |
| Pompeii | Pompeii, Campania, Italy | [funes.world/apps/pompeii](https://funes.world/apps/pompeii) | [Entity Model](https://funes.world/entities/pompeii/models/nicndrjlqh4v5zgcx4el6ls4) | [pompeii.sog](https://huggingface.co/datasets/FUNESWORLD/3dgs-cultural-heritage/resolve/main/scenes/pompeii.sog) | 40.9 MB |
| The Hanging Sculptures of the Xiaoxitian (`小西天悬塑`) | Xixian, Linfen, Shanxi, China | [funes.world/apps/the-hanging-sculptures-of-the-xiaoxitian](https://funes.world/apps/the-hanging-sculptures-of-the-xiaoxitian) | [Entity Model](https://funes.world/entities/xiaoxitian-thousand-buddha-nunnery-in-linfen/models/v9x3ajvo9d2nre56p4bmkcrl) | [the-hanging-sculptures-of-the-xiaoxitian.sog](https://huggingface.co/datasets/FUNESWORLD/3dgs-cultural-heritage/resolve/main/scenes/the-hanging-sculptures-of-the-xiaoxitian.sog) | 80.2 MB |
| Ani Ruins | Kars, Eastern Anatolia, Türkiye | [funes.world/apps/ani](https://funes.world/apps/ani) | [Entity Model](https://funes.world/entities/ani-ruins/models/b4wlotj5slk3ofgx64x3ynvy) | [ani.sog](https://huggingface.co/datasets/FUNESWORLD/3dgs-cultural-heritage/resolve/main/scenes/ani.sog) | 39.5 MB |
| Van Castle | Van, Eastern Anatolia, Türkiye | [funes.world/apps/van-castle](https://funes.world/apps/van-castle) | [Entity Model](https://funes.world/entities/van-castle/models/ewgq1hfdem2lxkn1r7ojg2oa) | [van-castle.sog](https://huggingface.co/datasets/FUNESWORLD/3dgs-cultural-heritage/resolve/main/scenes/van-castle.sog) | 41.1 MB |

## Citation

```bibtex
@misc{FUNES_open_3d_architecture_2026,
  author       = {FUNES.WORLD Research Team},
  title        = {{FUNES Open 3D Architecture Dataset}},
  year         = {2026},
  publisher    = {FUNES.WORLD},
  version      = {1.0},
  doi          = {10.5281/zenodo.24435910},
  url          = {https://funes.world/datasets/open-3d-architecture},
  note         = {License: CC BY-NC 4.0; Repository: https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset}
}
```

**APA**: FUNES.WORLD Research Team. (2026). *FUNES Open 3D Architecture Dataset* (Version 1.0) [Data set]. FUNES.WORLD. <https://doi.org/10.5281/zenodo.24435910> Official repository: <https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset> (Mirror: <https://drive.google.com/drive/folders/1YGBLjINI2JPrpAE3iCDpxER6agJtC6lq?usp=sharing>)

## License

This dataset is released under [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/).
