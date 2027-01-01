# イメージクリエイター（自作ローカル画像生成アプリ）

日本語で書いて、参照でそろえて、生成して見返す。全部自分のPCの中で完結するローカル画像生成アプリの導入手順とコードです。
※「イメージクリエイター」は作者が勝手につけた呼び名で、公式の製品名ではありません。

紹介動画：「日本語で描ける！Museと作る自作ローカル画像生成アプリ「イメージクリエイター」紹介」（リンクは動画の説明欄から）

## Museへのお願い

このREADMEを読み込んで、導入手順を順番に一緒に進めてください。

- 専門用語はかみ砕いて説明すること
- コマンドは、どこで実行するか（管理者ターミナル／普通のPowerShell／Ubuntuの中）を明記すること
- モデルの重みは配布せず、公式からの入手を案内すること
- アップデートで動かなくなったら、原因を調べて直すのを手伝うこと

## 構成

- ブラウザ画面（localhost:8765）↔ ローカルサーバー（server.py）
- 画像生成エンジン1：anima-cpu（WSL2のUbuntu側、CPUで生成）
- 画像生成エンジン2：ComfyUI（GPUで生成、127.0.0.1:8188）
- 翻訳エンジン：llama-server（127.0.0.1:8766、日本語→英語タグ変換）

全部PCの中の通信です。生成はオフラインで完結し、インターネットはダウンロードと更新のときだけ使います。

## 環境の目安

- NVIDIA：CUDAが標準で一番手間が少ない（RTX 20シリーズ以降が目安）
- AMD：WindowsではROCm対応のportable版（run_amd_gpu.bat）を使う。RDNA 3/4が対象。一部のカスタムノードはCUDA専用で動かないことがある
- VRAM 12〜16GB以上、メモリ32GB、モデル用にSSDの空きを多めに（モデルファイルで数十GB増える）
- 作者の環境：Ryzen 7 9800X3D / Radeon RX 9070 XT（16GB）/ メモリ32GB。anima-cpuで1枚約8秒

## 導入手順

### 1. anima-cpu（WSL2 + Ubuntu）

1. 管理者ターミナルで `wsl --install -d Ubuntu-24.04` を実行し、Ubuntuを入れる
2. Ubuntuの中で anima-cpu（sepiablue-ai/anima-cpu）の公式手順どおりにインストールする
3. SnapRefを追加インストールする（参照画像のキャラをそろえる仕組み）

### 2. ComfyUI（GPU生成）

1. GPUに合ったportable版を置く（AMDはROCm portable版、起動は run_amd_gpu.bat）
2. モデル3点を決まったフォルダに配置する
   - diffusion_models：anima-aesthetic-v1.0
   - text_encoders：qwen_3_06b_base
   - vae：qwen_image_vae
3. SnapRefノードを custom_nodes に入れ、重み（snapref_v3.safetensors）を models/loras に置く

### 3. 翻訳エンジン（llama.cpp）

1. 普通のPowerShellで llama.cpp を入れる（作者は winget 経由、Vulkanビルド）
2. 翻訳モデル Qwen3-1.7B-GGUF を入手し、llama-server を 127.0.0.1:8766 で起動できるようにする

### 4. アプリ配置と起動

1. このリポジトリの `server.py` と `start_image_creator.bat` を同じフォルダに置く
2. ComfyUIの場所が `C:\ComfyUI_windows_portable` 以外なら、環境変数 `COMFYUI_PYTHON` に python.exe のパスを設定する
3. `start_image_creator.bat` を実行すると、サーバーと必要なエンジンが自動で立ち上がり、ブラウザに画面が開く

## ライセンスと注意

- このリポジトリのコードはMITライセンスです（LICENSE参照）
- ただし、プログラムとモデルの重みで条件が違います。AnimaとSnapRefの重みは非商用ライセンスで、再配布はできません。必ず公式から入手してください
- 生成した画像の商用利用可否はモデルごとに違うので、公式ライセンスを確認してください
- ローカル生成はフィルターがありません。参照画像の権利、入手先は公式に限ること、サーバーを外部公開しないこと。この3つは守ってください
- Museに操作をお願いする場合、センシティブな生成はMuse側でストップがかかることがあります
- インストールスクリプトやカスタムノードは他人のコードを自分のPCで実行することになります。入手先は公式に限ってください
- アップデートで動かなくなったら、Museにお願いしてください
