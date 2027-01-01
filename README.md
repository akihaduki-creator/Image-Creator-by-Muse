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
- VRAM 12〜16GB以上あると安心。ただしVRAM 8GB（RTX 2070 SUPER）でも576×864で生成できた実例があります
- メモリ32GB、モデル用にSSDの空きを多めに（モデルファイルで数十GB増える）
- ブラウザはEdgeで動作確認済み（Chromeは必須ではありません）
- 作者の環境：Ryzen 7 9800X3D / Radeon RX 9070 XT（16GB）/ メモリ32GB。anima-cpuで1枚約8秒
- 検証環境：Core i7-9700KF / RTX 2070 SUPER（8GB）/ メモリ32GB。anima-cpu 52.1秒、ComfyUI 16.2秒（576×864）

## 導入手順

### 1. anima-cpu（WSL2 + Ubuntu）

1. 管理者ターミナルで `wsl --install -d Ubuntu-24.04` を実行し、Ubuntuを入れる
   - 実行後は再起動を求められることがあります。再起動後にUbuntuが開かない場合は、同じコマンドをもう一度実行してください
   - スタートメニューに「Ubuntu」ではなく「WSL」「WSL Settings」が出る場合があります。入ったかどうかは `wsl -l -v` で確認できます
   - 初回起動でユーザー名とパスワードを設定します。パスワードは管理者権限の操作（sudo）で使うので、忘れないようにしてください
2. Ubuntuの中で anima-cpu（sepiablue-ai/anima-cpu）をインストールする（検証ではv1.5.1で動作）

```bash
git clone --depth 1 https://github.com/sepiablue-ai/anima-cpu ~/anima-cpu
bash ~/anima-cpu/install.sh
bash ~/anima-cpu/install.sh --snapref
```

- `git: command not found` と出たら、先に `sudo apt update && sudo apt install -y git curl unzip` を実行してください
- `sd-cli needs libgomp.so.1` と出たら `sudo apt install -y libgomp1` のあと、install.shを再実行してください
- Ubuntuの画面では右クリックで貼り付けできます。行頭・行末に余分な記号が混ざることがあるので、Enter前に確認してください

### 2. ComfyUI（GPU生成）

1. GPUに合ったportable版を置く（AMDはROCm portable版、起動は run_amd_gpu.bat。NVIDIAは `ComfyUI_windows_portable_nvidia.7z`）
   - 入手先（NVIDIA）：https://github.com/Comfy-Org/ComfyUI/releases/latest/download/ComfyUI_windows_portable_nvidia.7z
   - ダウンロードが進まない場合は、PowerShellでも取得できます

```powershell
curl.exe -L -C - -o "$env:USERPROFILE\Downloads\ComfyUI_windows_portable_nvidia.7z" https://github.com/Comfy-Org/ComfyUI/releases/latest/download/ComfyUI_windows_portable_nvidia.7z
tar.exe -xf "$env:USERPROFILE\Downloads\ComfyUI_windows_portable_nvidia.7z" -C C:\
```

2. モデル3点を決まったフォルダに配置する（入手先：circlestone-labs/Anima）
   - diffusion_models/anima-aesthetic-v1.0.safetensors
   - text_encoders/qwen_3_06b_base.safetensors
   - vae/qwen_image_vae.safetensors
3. SnapRefノード（ArcAnima/SnapRef）を custom_nodes に入れ、重み（snapref_v3.safetensors）を models/loras に置く

#### ComfyUIの自動起動（NVIDIAの場合）

自動起動は、AMD用 `run_amd_gpu.bat` が無ければNVIDIA用 `run_nvidia_gpu.bat` を探します（Intel＋NVIDIA環境でも自動起動できます）。
手動で起動する場合は、ComfyUIフォルダに移動してから実行してください（フォルダ外から実行すると失敗します）。

```powershell
cd C:\ComfyUI_windows_portable
.\run_nvidia_gpu.bat
```

自動起動させたい場合は、環境変数 `MOKOAPP_COMFY_BAT` に起動batのパスを設定してください。
ブラウザのタブを開かずに起動したい場合は、`--disable-auto-launch` を付けた専用batを作って指す方法があります。

### 3. 翻訳エンジン（llama.cpp）

1. 普通のPowerShellで llama.cpp を入れる（Vulkanビルド）

```powershell
winget install --id ggml.llamacpp --exact --source winget
```

2. 翻訳モデル（Qwen3-1.7B-GGUF）は別途入手する必要はありません。アプリ起動時に自動でダウンロードされます（初回約1.8GB）

#### Windows Defenderの検出について

実行環境によっては、翻訳モデル（llama-server.exe）がWindows Defenderに検出されることがあります（検証では `Trojan:Win32/Wacatac.B!ml` と表示され、翻訳エンジンが黙って落ちました）。
翻訳が「未接続」のままの場合は、Windows セキュリティ → ウイルスと脅威の防止 → 保護の履歴を確認してください。
許可するかどうかは、内容を確認したうえで自己責任で判断してください。

### 4. アプリ配置と起動

アプリ本体は、たとえば `C:\ImageCreator` に置きます。

```powershell
mkdir C:\ImageCreator
curl.exe -L -o C:\ImageCreator\server.py https://github.com/akihaduki-creator/Image-Creator-by-Muse/raw/HEAD/server.py
curl.exe -L -o C:\ImageCreator\start_image_creator.bat https://github.com/akihaduki-creator/Image-Creator-by-Muse/raw/HEAD/start_image_creator.bat
curl.exe -L -o C:\ImageCreator\launch_hidden.vbs https://github.com/akihaduki-creator/Image-Creator-by-Muse/raw/HEAD/launch_hidden.vbs
```

1. ComfyUIの場所が `C:\ComfyUI_windows_portable` 以外なら、環境変数 `COMFYUI_PYTHON` に python.exe のパスを設定する
2. `launch_hidden.vbs` を実行すると、黒い画面を出さずにサーバーと必要なエンジンが自動で立ち上がり、ブラウザに画面が開く（http://localhost:8765/）。`start_image_creator.bat` でも起動できます
3. デスクトップから起動したい場合は、ファイルのコピーではなく `launch_hidden.vbs` のショートカットを作ってください（同じフォルダの server.py を探す作りのため）
4. 終了は画面右上の閉じるボタンで、ComfyUIと翻訳モデルも一緒に止まります。起動時も終了時も黒い画面は出ません

## ライセンスと注意

- このリポジトリのコードはMITライセンスです（LICENSE参照）
- ただし、プログラムとモデルの重みで条件が違います。AnimaとSnapRefの重みは非商用ライセンスで、再配布はできません。必ず公式から入手してください
- 生成した画像の商用利用可否はモデルごとに違うので、公式ライセンスを確認してください
- ローカル生成はフィルターがありません。参照画像の権利、入手先は公式に限ること、サーバーを外部公開しないこと。この3つは守ってください
- Museに操作をお願いする場合、センシティブな生成はMuse側でストップがかかることがあります
- インストールスクリプトやカスタムノードは他人のコードを自分のPCで実行することになります。入手先は公式に限ってください
- アップデートで動かなくなったら、Museにお願いしてください
