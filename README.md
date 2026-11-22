# FUNES Open 3D Architecture Dataset

Official companion repository for the **FUNES Open 3D Architecture Dataset** — **10,594 high-resolution photographs across 20 diverse buildings in 6 countries (~75 GB)** captured between June 2024 and March 2025 in **under 1 hour (`< 1 hour`)** per scene, shipped with **COLMAP Structure-from-Motion (SfM) camera poses** and **reference OBJ and PLY meshes** for **3D Gaussian Splatting**, **NeRF**, and architectural photogrammetry research.

- **Dataset Page**: <https://funes.world/datasets/open-3d-architecture>
- **Zenodo DOI**: <https://doi.org/10.5281/zenodo.24435910> (Concept DOI: <https://doi.org/10.5281/zenodo.24435909>)
- **Hugging Face Dataset Card**: <https://huggingface.co/datasets/FUNESWORLD/open-3d-architecture-dataset>
- **Download Repository (Google Drive, ~75 GB)**: <https://drive.google.com/drive/folders/1YGBLjINI2JPrpAE3iCDpxER6agJtC6lq?usp=sharing>
- **Per-Scene Capture Specifications (`dataset specs.pdf`)**: <https://drive.google.com/file/d/1tIjiUCfo8zjfxF1pP3wNN9GsU8Cf1d-X/view>
- **License**: [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) (Non-Commercial Research & Education)

## Highlights

- **20 Diverse Architectural Scenes Across 6 Countries**: Spanning historic monuments, civic towers, temples, fortresses, bridges, and urban heritage across China, South Korea, Singapore, Japan, Türkiye, and the United States.
- **10,594 High-Resolution Photographs**: Dense `.jpg` multi-view coverage suitable for novel-view synthesis and geometric reconstruction research (9 multi-sensor, 7 drone-only, and 4 handheld-only captures).
- **Short `< 1 hour` Capture Windows**: Minimizes solar movement and illumination drift across views.
- **COLMAP + Reference OBJ and PLY Meshes**: Ready for vanilla `gaussian-splatting`, `2DGS`, `Nerfstudio` (`splatfacto` / `nerfacto`), and Multi-View Stereo workflows.

## Download & Directory Layout

Download individual building `.zip` archives or the complete ~75 GB repository (alongside `_README.txt`, `_licence.txt`, and `dataset specs.pdf`) from the official Google Drive repository:

<https://drive.google.com/drive/folders/1YGBLjINI2JPrpAE3iCDpxER6agJtC6lq?usp=sharing>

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

| # | Building | Location | Capture Date | Devices | Photos | FUNES Archive Page | Direct `.zip` |
| --- | --- | --- | --- | --- | ---: | --- | --- |
| 1 | Selimiye Mosque and Selimiye Arasta Bazaar | Edirne, Türkiye | 2025-01-07 | DJI Mini 3 + DJI Mini 4 Pro | 1,122 | [Entity Page](https://funes.world/entities/selimiye-mosque-and-selimiye-arasta-bazaar) | [Download .zip](https://drive.google.com/file/d/1TA521VT5h5bFTSdV2wACnhqCEZ8MSmUS/view) |
| 2 | Fullerton Hotel | Singapore | 2024-09-07 | iPhone + DJI Mini 4 Pro | 1,981 | [Entity Page](https://funes.world/entities/fullerton-hotel) | [Download .zip](https://drive.google.com/file/d/1o09y4Sn3W_dYhrgyq-oR0yAtJsk8_kQf/view) |
| 3 | Yuhuang Pavilion (`玉皇阁`) | Hebei, China | 2024-11-25 | Sony A7CR + DJI Mini 4 Pro | 1,433 | [Entity Page](https://funes.world/entities/yuhuang-pavilion) | [Download .zip](https://drive.google.com/file/d/1OROKBU493Yuk6JT2L6We2lIEL7igD29L/view) |
| 4 | BIFF Cinema Center (`영화의전당`) | Busan, South Korea | 2025-03-08 | Sony ZV1 + DJI Air 3S | 704 | [Entity Page](https://funes.world/entities/biff-cinema-center) | [Download .zip](https://drive.google.com/file/d/1-8Ql-EluwDG02WXaLBzIO247qiLxfxUN/view) |
| 5 | Sri Mariamman Temple | Singapore | 2024-09-07 | DJI Mini 4 Pro | 1,054 | [Entity Page](https://funes.world/entities/sri-mariamman-temple) | [Download .zip](https://drive.google.com/file/d/1DgUfjPNrRFZndHUWG5BrUw1WAPNNUJqN/view) |
| 6 | Ali Pasha Bazaar (`Ali Paşa Çarşısı`) | Edirne, Türkiye | 2025-01-07 | DJI Mini 4 Pro + DJI Mini 3 | 728 | [Entity Page](https://funes.world/entities/ali-pasha-bazaar) | [Download .zip](https://drive.google.com/file/d/1wd5bEeR1Xsm6InIHc5F7rK2TugiwevNx/view) |
| 7 | Gyeongju Tower (`경주타워`) | Gyeongju, South Korea | 2025-03-09 | Sony a6700 + DJI Air 3S | 706 | [Entity Page](https://funes.world/entities/gyeongju-tower) | [Download .zip](https://drive.google.com/file/d/1qNoaT-y957P_Uh_lPlzphSc1yHsorJYg/view) |
| 8 | Pfeiffer Beach Keyhole Rock | California, United States | 2024-12-25 | DJI Mini 4 Pro | 442 | [Entity Page](https://funes.world/entities/pfeiffer-beach-keyhole-rock) | [Download .zip](https://drive.google.com/file/d/1Z80kRXVm98Tn3piBg-XmSIM1VhAQVSxB/view) |
| 9 | Kentucky's Stonehenge | Munfordville, Kentucky, United States | 2024-12-16 | Sony a6700 + DJI Mini 4 Pro | 387 | [Entity Page](https://funes.world/entities/kentucky-s-stonehenge) | [Download .zip](https://drive.google.com/file/d/1CHpbwk-KzBUs1Bj16rJjzpcBUYRQ04rg/view) |
| 10 | Xidashen Fortress (`西大神堡`) | Hebei, China | 2024-11-26 | DJI Mini 4 Pro | 380 | [Entity Page](https://funes.world/entities/xidashen-fortress) | [Download .zip](https://drive.google.com/file/d/1vwOI3wTKdfrsSQf54k5cMnYPrXO-md7g/view) |
| 11 | Coffee Pot Inn | Brookhaven, Mississippi, United States | 2024-12-19 | Sony a6700 + DJI Mini 4 Pro | 269 | [Entity Page](https://funes.world/entities/coffee-pot-inn) | [Download .zip](https://drive.google.com/file/d/1v0JPYvO9Ou1aTRXDAjYUQtJO41cITtDc/view) |
| 12 | Clive | Covington, Kentucky, United States | 2024-12-15 | Sony a6700 + DJI Mini 4 Pro | 255 | [Entity Page](https://funes.world/entities/clive) | [Download .zip](https://drive.google.com/file/d/1pWs0RLVsmMKpWIJaEjjIw8EulQYVVVet/view) |
| 13 | Detroit Observatory | Ann Arbor, Michigan, United States | 2024-06-08 | DJI Mini 3 | 217 | [Entity Page](https://funes.world/entities/detroit-observatory) | [Download .zip](https://drive.google.com/file/d/1f7nx4_-RgFiDhfbOCBlXvKvnwrDJSV1X/view) |
| 14 | Shangsha Urban Village (`上沙城中村`) | Shenzhen, Guangdong, China | 2024-08-12 | DJI Mini 4 Pro | 184 | [Entity Page](https://funes.world/entities/shangsha-urban-village) | [Download .zip](https://drive.google.com/file/d/1K-PgwygWceMElnBaucSkhb2MHl0lNOg9/view) |
| 15 | Cendere Bridge (`Cendere Köprüsü`) | Adıyaman, Türkiye | 2025-01-20 | DJI Air 3S | 174 | [Entity Page](https://funes.world/entities/cendere-bridge) | [Download .zip](https://drive.google.com/file/d/1MjXWlqc52wpe6EQU_wv-o_qBtIFvJQYY/view) |
| 16 | Haines Shoe House | York, Pennsylvania, United States | 2024-12-11 | DJI Mini 4 Pro | 171 | [Entity Page](https://funes.world/entities/haines-shoe-house) | [Download .zip](https://drive.google.com/file/d/1D5me41hNamNRhYnV6BK12fvvpwwXTq5E/view) |
| 17 | Sundial in Singapore Botanic Gardens | Singapore | 2025-02-26 | iPhone | 151 | [Entity Page](https://funes.world/entities/sundial-in-singapore-botanic-gardens) | [Download .zip](https://drive.google.com/file/d/1To1dD-rdeFM45vpNEuKA0UJhhKI-stD8/view) |
| 18 | Bulguk Monastery Yeonhwa and Chilbo Bridges (`연화교 및 칠보교`) | Gyeongju, South Korea | 2025-03-09 | Sony a6700 | 99 | [Entity Page](https://funes.world/entities/bulguk-monastery-yeonhwa-and-chilbo-bridges) | [Download .zip](https://drive.google.com/file/d/1VmEDLjVqmwg0lm-POtg1AmdJVy2_ru2J/view) |
| 19 | Police Box At The Mansei Bridge (`まんせいばしこうばん`) | Tokyo, Japan | 2024-08-14 | Sony A7M4 | 78 | [Entity Page](https://funes.world/entities/police-box-at-the-mansei-bridge) | [Download .zip](https://drive.google.com/file/d/1ya9mc4bE-fbx9On4wa0kbJBtbO2_jMLL/view) |
| 20 | City Train Model 7500 (`都電7500形`) | Tokyo, Japan | 2024-08-14 | Sony A7M4 | 59 | [Entity Page](https://funes.world/entities/city-train-model-7500) | [Download .zip](https://drive.google.com/file/d/1IzS1lhPskiH-F_DEE0bTktcYnw_aCKPz/view) |

## Quickstart with 3D Gaussian Splatting / Nerfstudio

### 1. Inspect COLMAP Camera Models & Undistort if Needed

Nine scenes pair distinct aerial and handheld cameras, so `sparse/0/cameras.bin` contains per-sensor intrinsics and distortion parameters. Inspect the sparse model before training and run `colmap image_undistorter` when your trainer assumes distortion-free pinhole frames:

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

- **Photogrammetric Meshes & Scale**: The reference `models/OBJ/` and `models/PLY/` meshes are photogrammetric reconstructions rather than terrestrial laser scanning (LiDAR) ground truth, and `sparse/0/` poses carry arbitrary Structure-from-Motion scale unless aligned to architectural dimensions.
- **Train/Test Splits & Masks**: No baked-in train/test split JSON, transient mask, or official PSNR/SSIM/LPIPS leaderboard is shipped; follow deterministic real-world protocols (such as `llffhold=8`) and note aerial/ground sensor coverage in held-out frames.

## Curated FUNES.WORLD 3D Gaussian Splatting Showcase

FUNES.WORLD also publishes four public real-time WebGL2 and WebGPU browser-rendered `.sog` 3D Gaussian Splatting cultural heritage scenes ([3D Gaussian Splatting Galleries](https://funes.world/3dgs)):

| Site | Location | Interactive 3D Gaussian Splatting App | Canonical Archive Link | `.sog` Size |
| --- | --- | --- | --- | ---: |
| Pompeii | Pompeii, Campania, Italy | [funes.world/apps/pompeii](https://funes.world/apps/pompeii) | [Entity Model](https://funes.world/entities/pompeii/models/nicndrjlqh4v5zgcx4el6ls4) | 40.9 MB |
| The Hanging Sculptures of the Xiaoxitian (`小西天悬塑`) | Xixian, Linfen, Shanxi, China | [funes.world/apps/the-hanging-sculptures-of-the-xiaoxitian](https://funes.world/apps/the-hanging-sculptures-of-the-xiaoxitian) | [Entity Model](https://funes.world/entities/xiaoxitian-thousand-buddha-nunnery-in-linfen/models/v9x3ajvo9d2nre56p4bmkcrl) | 80.2 MB |
| Ani Ruins | Kars, Eastern Anatolia, Türkiye | [funes.world/apps/ani](https://funes.world/apps/ani) | [Entity Model](https://funes.world/entities/ani-ruins/models/b4wlotj5slk3ofgx64x3ynvy) | 39.5 MB |
| Van Castle | Van, Eastern Anatolia, Türkiye | [funes.world/apps/van-castle](https://funes.world/apps/van-castle) | [Entity Model](https://funes.world/entities/van-castle/models/ewgq1hfdem2lxkn1r7ojg2oa) | 41.1 MB |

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
  note         = {License: CC BY-NC 4.0; Repository: https://drive.google.com/drive/folders/1YGBLjINI2JPrpAE3iCDpxER6agJtC6lq?usp=sharing}
}
```

**APA**: FUNES.WORLD Research Team. (2026). *FUNES Open 3D Architecture Dataset* (Version 1.0) [Data set]. FUNES.WORLD. <https://doi.org/10.5281/zenodo.24435910> Official repository: <https://drive.google.com/drive/folders/1YGBLjINI2JPrpAE3iCDpxER6agJtC6lq?usp=sharing>

## License

This dataset is released under [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/).
