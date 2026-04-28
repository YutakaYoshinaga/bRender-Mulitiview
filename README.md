# BlenderProc Rotation Dataset Generator

BlenderProc を使って、`object_path` を指定するだけで球面視点の回転データセットを生成する研究向け基盤です。

## Sample Outputs
<p align="center">
  <img src="README_image/rotation_rgb.gif" alt="RGB Sample" width="30%" />
  <img src="README_image/rotation_depth.gif" alt="Depth Sample" width="30%" />
  <img src="README_image/rotation_normal.gif" alt="Normal Sample" width="30%" />
</p>

## 1. 特徴
- BBOX 基準のカメラ距離決定で、異なるサイズの物体でも画角をそろえやすい
- `raw RGB` と `preview overlay` を分離して保存
- 実験再現のため `config snapshot` と `metadata (JSON/JSONL/CSV)` を保存
- サンプラー、半径ポリシー、レンダーパスを拡張しやすい責務分離設計

## 2. ディレクトリ
```text
rotation_dataset_blenderproc/
├─ README.md
├─ requirements.txt
├─ run.py
├─ configs/
├─ src/
├─ assets/
├─ data/
├─ outputs/
└─ tests/
```

## 3. 環境構築
1. BlenderProc 環境を用意
2. Python 依存をインストール

```bash
pip install -r requirements.txt
```

BlenderProc 経由で実行するため、実行は必ずプロジェクトルートで行ってください。

## 4. 実行方法
### 4.1 object path 指定で実行
```bash
blenderproc run run.py --config configs/experiments/demo.yaml --object-path data/objects/sample.obj
```

### 4.2 run 名上書き
```bash
blenderproc run run.py --config configs/experiments/full_rotation_01.yaml --object-path data/objects/sample.obj --run-name trial_20260416
```

### 4.3 出力先パスを変更
出力先のルートは `run.output_root` で変更します（`configs/base.yaml` または実験yamlで上書き）。

```yaml
run:
  run_name: demo_spherical
  output_root: D:/render_outputs/
```

この場合の出力先は `D:/render_outputs/demo_spherical/` になります。  
`--run-name` は最終ディレクトリ名（`{run_name}` 部分）だけを変更します。

### 4.4 レンダー角度を変更
カメラ角度は `camera.sampler` を変更します（`configs/base.yaml` または実験yaml）。

角度の見え方イメージ（カメラ配置例）:
<p align="center">
  <img src="README_image/camera_positions.png" alt="Camera Positions" width="55%" />
</p>

```yaml
camera:
  sampler:
    mode: spherical_grid
    azimuth_deg:
      start: 0.0
      end: 360.0
      num: 12
      endpoint: false
    elevation_deg:
      start: -30.0
      end: 60.0
      num: 4
      endpoint: true
```

- `azimuth_deg`: 水平方向の角度範囲（theta）
- `elevation_deg`: 仰角の範囲（phi）
- `num`: 分割数（増やすとフレーム数が増える）
- `mode` を `fixed_elevation` にすると、`fixed_elevation_deg` の固定仰角リングになります
- `mode` を `random_sphere` にすると、`random_count` と `random_seed` でランダム視点を生成します

## 5. 保存先
```text
outputs/{run_name}/
├─ rgb/               # 生画像
├─ depth/             # depth 有効時
├─ normal/            # normal 有効時
├─ mask/              # 物体領域マスク (mask 有効時)
├─ preview/           # overlay 付きプレビュー
├─ plots/             # カメラ配置可視化 (camera_plot 有効時)
├─ gif/               # 回転GIF (rotation_rgb/depth/normal.gif)
├─ metadata/
│  ├─ frame_0000.json
│  ├─ frames.jsonl
│  └─ summary.csv
├─ logs/
│  └─ run.log
└─ config_snapshot/
   └─ resolved_config.yaml
```

## 6. BBOX 基準の画角統一
- `src/camera/radius_policy.py` で代表サイズ（`max_edge` / `height` / `diagonal`）を選択
- `fov_deg` と `frame_fill_ratio` からカメラ半径を算出
- `safety_margin` / `distance_scale` で追加調整
- `object.normalization.scale_factor` は物体スケール正規化側で反映

## 7. raw / preview / metadata
- `rgb/`: 学習・解析用の生画像
- `preview/`: 条件文字を描いた確認用画像
- `mask/`: 物体領域の2値マスク
- `gif/`: 回転確認用のアニメーションGIF
- `metadata/`: 各フレームの撮影条件と再現情報

## 8. よくあるエラー
- `object.object_path is required`: config または `--object-path` 未指定
- `Unsupported file extension`: loader 対応外拡張子
- `No camera samples generated`: sampler 設定不正
- `BlenderProc loader does not support ...`: BlenderProc バージョン差異

## 9. 拡張候補
- 複数物体一括バッチ実行
- visibility の厳密判定（投影面積・クリップ判定）
- 背景/HDRI/material ランダマイズ
- COCO/YOLO 形式など外部学習基盤向け writer
- sampler の blue-noise / Fibonacci sphere 実装

## 10. テスト
BlenderProc 非依存の純粋関数を対象に pytest 実行:

```bash
pytest -q
```
