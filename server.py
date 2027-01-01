#!/usr/bin/env python3
"""イメージクリエイター ローカルサーバー v1.1.14。

Python標準ライブラリのみ。127.0.0.1:8765 にbindする。
Windows側で直接起動する形を本命とし（ComfyUIへはlocalhost直接接続、
anima-cpu生成は wsl.exe 経由でWSL内のsd-cliを実行）、従来の
WSL2 Ubuntu内起動（sd-server常駐）もそのまま動く。
ブラウザから http://localhost:8765/ で開く。

v1.1.14の変更点:
- 起動時にポート8765が既に使われていたら、それがイメージ
  クリエイターの古いサーバーかどうかを確認し、古いサーバーなら
  自動で終了させてから新しいサーバーを起動するようにした
  （更新のたびに古いターミナルが残り、新しいタブが古い版に
  繋がってしまう問題への対策）。関係ないプログラムがポートを
  使っている場合は勝手に終了させず、理由を表示して起動を止める。
  新しい版同士ではサーバーだけを終了し、ComfyUI・翻訳モデルは
  そのまま使い続ける（再起動・二重起動しない）。古い版
  （v1.1.13以前）は従来の終了処理を使うためComfyUI・翻訳モデルも
  一緒に終了するが、新しいサーバーが自動起動し直す。
  MOKOAPP_NO_REPLACE_OLD=1 でこの自動置き換えを無効化できる。

v1.1.13の変更点:
- 翻訳モデルのシステムプロンプトを改善。人物は原則 1girl, solo とし、
  入力に複数人が明記されていない限り children や複数形の人物タグ
  （swimmers, girls等）を出さない。画風タグ（watercolor等）は
  入力に無い限り足さない。同義の形容詞の重複も避ける。
- 再々翻訳の辞書に誤訳しやすい語を追加（swimmers→泳ぐ人たち、
  poolside→プールサイド、sun→太陽、watercolor→水彩、waves→波等）。
- 辞書変換側にも「遊ぶ」「泳ぐ」「太陽」「波」「水彩」等を追加。

v1.1.12の変更点:
- 参照画像のサムネイル（1枚目・2枚目以降どちらも）をクリックすると
  参照モーダルが開き、選んだ画像がその参照と差し替わるようにした
  （役割・強さ等の設定は維持）。モーダルのタイトルで差し替えで
  あることが分かる。ファイル選択・ドラッグ＆ドロップ・Ctrl+V・
  描いた絵から・参照履歴からの全経路で差し替えになる。
  「＋参照画像を追加」からの追加は従来通り。

v1.1.11の変更点:
- 「形と大きさ」右上のフリー欄を、詳細設定にあった「幅 × 高さ」
  （入れ替えボタン付き）で置換した。片方を入力すると選択中の
  アスペクト比でもう片方が自動計算される挙動は維持。詳細設定側の
  幅×高さは重複するため削除した。

v1.1.10の変更点:
- 生成中は中止ボタンの横幅を小さくし、その分「生成を予約する」
  ボタンを大きくした。両ボタンの高さは同じ。目安時間の表示は
  2行表示をやめ、従来の1行表示（ボタン名の右側）に戻した。
- seedとランダムチェックボックスの行の高さと文字サイズを、
  仕上がり等のラベル・ボタンにそろえた。

v1.1.9の変更点:
- 生成中に表示される「生成を予約する」ボタンを、仕上がりボタンと
  同じく2行表示にした（1行目にボタン名、2行目に目安時間）。

v1.1.8の変更点:
- 「VRAMを解放」ボタンを詳細設定の枠の下から、画面上部の
  Ver表示とモデル接続ステータスの間へ移動した。解放時等の
  状態の説明文は、モデル接続ステータスの右側（接続エラーの
  説明が出るところ）に表示する。

v1.1.7の変更点:
- 「タグ変換（手動／自動）」と「変換方式（辞書／翻訳モデル）」を
  1行にまとめた（左に手動／自動、区切り線を挟んで右に辞書／
  翻訳モデル）。エンジン行と同じラベル幅・高さ・角丸・選択色
  （薄ピンク）にそろえた。手動の時は変換方式を薄く表示する。
  マウスオン説明は従来通り。

v1.1.6の変更点:
- 参照の役割ボタン（キャラと画風／キャラだけ／画風だけ／
  シチュエーションだけ）は、選択中の同じボタンをもう一度押すと
  選択解除できるようにした（1枚目・2枚目以降どちらも）。解除した
  参照は生成に使われず、統合表示・上限判定・生成リクエストにも
  反映される。再度押せば選択できる。
- 「ComfyUIでは約1MPで描いてから拡大仕上げします（大きいサイズの
  ノイズ対策）」の常時表示をやめ、エンジンがComfyUIでサイズ
  「特大」の時だけ、anima-cpuの二段階バッジと同じ位置に説明の
  ？ボタンを出すようにした（押す／マウスオンで説明表示）。

v1.1.5の変更点:
- 「画風だけ」がComfyUIでもグレーアウトしたままになる場合がある
  問題を修正（エンジン表示の更新時に参照モードのボタン状態も
  必ず再判定する。anima-cpuの時だけグレーアウト）。
- 参照3枚（例：シチュエーション＋キャラと画風×2）のように役割の
  上限が埋まっている時でも、シチュエーションとキャラ・画風を
  ボタンで切り替えられるようにした（上限が埋まっている役割を
  選んだら、その役割を持っている画像と役割を入れ替える）。
- 仕上がりボタン（はやい／ていねい／じっくり）を、1行目に
  仕上がり名・2行目に秒数の2行表示にした。

v1.1.4の変更点:
- 「描き方」と「仕上がり」を同じ行に並べ、ラベル行も含めて
  高さをそろえた（描き方は通常／高速の縦2段）。
- 参照の統合表示の役割名を短くし（キャラ＋画風／キャラ／画風／
  シチュ）、スクロールバーが出ても2行以内に収まるようにした。
- 複数参照時に1枚目の役割ボタンを切り替えても統合表示の
  「:」以降が変わらなかった不具合を修正（1枚目の役割を更新し、
  上限時は空いている役割へ自動で割り当てる）。

v1.1.3の変更点:
- 履歴の◀▶の向きを、サムネイルの並び（左→右→下の行の左→…）と
  一致させた（▶で視覚的に次＝一つ古い履歴へ、◀で一つ新しい履歴へ）。
- 生成中の進捗と目安時間を、生成ファイル名・アイコンと同じ行に出す。
- 複数参照時の案内を「参照○枚: 役割（2枚目以降はマウスオンで
  表示）」の1行に統合した。
- 参照の役割が上限に達していても、全体の上限（5枚）を超えていない
  場合はエラーにせず、空いている役割へ自動で割り当てる
  （追加時・役割変更時・生成リクエスト受付時）。
- フリー入力欄を「形と大きさ」の右上へ移し、右上のサイズ表示と
  まとめた（表示の重複を解消）。
- 仕上がりボタンは名前を左寄せ・時間を右寄せにして同じ高さの行に
  そろえた。生成ボタンの目安時間も右寄せで同じ行に出す。
- 参照枠下の説明文（シチュエーションだけは下絵方式で…）を消し、
  参照モーダル内の説明にまとめた。

v1.1.2の変更点:
- 参照モードボタンを2×2に並べ、文字が途中で折れないようにした。
- 複数参照時、1枚目は上の「この子を描く」カードと重複するので
  下の一覧には出さない（×は「この子を描く」のところで1枚目を
  外せる）。2枚目以降の役割選択もボタン式にし、選べないものは
  グレーアウト。2枚目以降がある時は参照枠を通常コンパクトにし、
  マウスオンで展開して一覧が見える。
- ランダムチェックをseedラベルの行へ上げた。
- 詳細設定の枠の下に「VRAMを解放」ボタンを追加。ComfyUI公式の
  POST /free（unload_models＋free_memory）でモデルを降ろす。
  生成中・先読み中は解放できない。解放後に操作を再開すると、
  最小のダミー実行（256×256・1ステップ・PreviewImage）で
  モデルを先読みし、生成速度の低下を避ける（公式に生成なしの
  先読みAPIが無いため。ダミーは履歴から消すが、ComfyUIの
  tempフォルダにプレビュー画像が残る）。

v1.1.1の変更点:
- 複数参照でも「キャラと画風（cs）」を選べるようにした（グレー
  アウトと、2枚目追加時に1枚目のcsをcharへ変える挙動を取り消し）。
  ComfyUIのSnapRef (Mix) は character_mode がキャラ側全体で1つの
  ため、csが1枚でもあれば「Character & Style」で読み取る
  （csとcharが混ざる場合、char側も画風込みで読まれる）。
  anima-cpuも --snapref-mode が全体で1つのため、csがあればcsで
  生成する（同じく混在時は全キャラ参照が画風込みになる）。

v1.1.0の変更点:
- ComfyUIで参照画像＋サイズ「小」（416×624等、約0.26MP）が崩れる
  問題へ対策。Animaの推奨範囲（512²〜1536²、約1MP推奨）を下回る
  生成サイズに参照1MPが相対的に大きすぎたため、参照ありで
  約0.5MP未満の場合は約0.5MPで描いてから指定サイズへ縮小する。
  anima-cpu側も同じ下限＋縮小を適用（参照読み取りは既定0.25MP）。
- 参照モードに「画風だけ（style）」「シチュエーションだけ」を追加。
  styleはSnapRef公式モード。シチュエーションは公式に無いため、
  下絵（img2img、denoise/strength 0.75）で構図・場面を残す方式。
- 参照画像を複数選べるようにし、画像ごとにキャラ／画風／
  シチュエーションの役割を指定できる（複数時はキャラと画風は
  グレーアウト）。ComfyUIはSnapRef (Mix) ノード、anima-cpuは
  -r複数指定（キャラ系のみ。画風だけはsd-cli未対応でグレーアウト）。
- 生成中の「生成する」は次の生成の予約（キュー）になる。予約の
  取り消しも可能。進捗と目安時間は生成結果の下中央に表示。
- 日本語入力欄・英語タグ欄は初期2行、マウスオン／フォーカスで
  全文展開、ドラッグで高さ変更可。再々翻訳は2行枠＋マウスオン展開。
- 履歴の◀▶移動、再実行は現在の連続回数で生成、連続ボタンに1追加、
  低負荷チェック（animaはスレッド制限、ComfyUIはタイルVAEデコード）、
  seedランダムチェックを追加。

v1.0.0の変更点:
- タブを閉じた時に「終了を取り消しました」と表示されるのに実際は
  終了する、紛らわしい表示を直した。閉じたタブ自身から遅れて
  届く生存信号では終了を取り消さず、取り消し表示も出さない。
  終了を取り消すのは、リロード／再表示で新しいページの登録が
  来た時だけにし、その時だけ取り消しを表示する。

v0.9.9の変更点:
- タブ上の×で閉じても終了しない問題をさらに直した。リロードの
  たびに新しいタブIDが登録され、古いIDが「生きているタブ」と
  して残るため、最後のタブを閉じても他のタブが開いていると
  判定されていたと考えられる。タブIDをsessionStorageに保持して
  リロードしても同じIDを使い、生存信号が12秒途絶えた古い
  タブ記録は非表示猶予に関係なく掃除するようにした。閉鎖信号を
  受けた時と終了判定の結果はサーバーコンソールにも表示する。

v0.9.8の変更点:
- タブ上の×で閉じても終了しない問題を直した。閉じる直前に
  visibilitychangeで「非表示」信号が送られ、非表示タブ用の
  長い猶予（75秒）が適用されていたのが原因と考えられる。
  pagehide時に閉鎖信号を送り、約5秒の猶予後に終了する形にした。
  リロード時は新しいページの信号で終了をキャンセルする。
  ハートビート途絶方式は保険として残す。

v0.9.7の変更点:
- 中止ボタンを生成ボタンと同じ大きさにし、黄色系統の色にした。
- 中止した生成の途中画像は履歴に出さず削除する（ComfyUI側で
  保存されたファイルと履歴記録、こちら側の中間ファイルを含む。
  連続生成で既に完成した分は残る）。
- outputs/.trash の保存期限を30日にした。削除から30日を過ぎた
  ファイルとアンドゥ記録は、サーバー起動時・削除時等に自動で
  完全削除する。
- ブラウザのタブ上の×で閉じても終了するようにした。画面が
  ハートビート（生存信号）を送り続け、15秒途絶えたらタブが
  閉じられたと判断してComfyUI・翻訳モデル・Webアプリサーバーを
  終了する。リロードや複数タブでは終了しない。

v0.9.6の変更点:
- フリー入力で大きいサイズ（例：1008×1520）をComfyUIで生成すると
  横縞ノイズになる問題へ対策。Animaの推奨は約1MP（832×1216等）で、
  ComfyUIは今まで指定サイズで一段階生成していたため、約1.15MPを
  超える場合は約1MPで描いてからLatent拡大＋仕上げ生成する
  二段階ワークフローに自動で切り替える。辺1536px・総画素約2MPを
  超える指定はアスペクト比を保って縮小し、その旨を表示する。
  幅高さの正規化は16の倍数への丸めに統一した。
- 生成中の中止ボタンを追加（単発・連続どちらでも）。ComfyUIは
  /interrupt、anima-cpuはsd-cliプロセス終了（WSL内含む）／
  sd-serverジョブのキャンセルで止める。

v0.9.5の変更点:
- タイトルを「イメージクリエイター」に変えた。
- 形と大きさに幅・高さのフリー入力欄を追加。片方を入力すると
  選択中のアスペクト比で他方が自動計算される（詳細設定とも連動）。
- 履歴を削除したとき、最新ではなく削除した履歴より一つ古い履歴を
  選択して真ん中に表示する（無ければ一つ新しいもの）。
- 右上に閉じるボタンを追加。押すと、このアプリが自動起動した
  ComfyUI／翻訳モデルとWebアプリサーバー自体を終了し、
  ブラウザタブを閉じようとする。手動起動分も、Windowsでは
  待ち受けポートからプロセスを特定できる範囲で終了する。

v0.9.4の変更点:
- エンジン／タグ変換／変換方式のセグメントボタンで、押した後も
  マウスオン説明が残り続ける問題を直し、選択中を薄いピンクで
  分かりやすくした。
- 参照画像UIをanima WebUI風にした。未選択時は破線枠ボタン、
  選択後はサムネイル＋「この子を描く」＋強さスライダー＋
  「キャラと画風／キャラだけ」切替＋解除×。ボタンを押すと
  選択モーダルが開き、ファイル選択／ドラッグ＆ドロップ／
  Ctrl+V貼り付け／描いた絵（生成履歴）／以前の参照履歴から選べる。
  参照履歴はrefsフォルダに残り、解除しても消えない。
- 生成ボタンに、直近の実測（エンジン別）から出した1枚あたりと
  連続生成全体の目安時間を表示する。実測が無い間は概算と分かる。

v0.9.3の変更点:
- LoRA／下絵ボタンを消し、参照画像（SnapRef）の展開を再々翻訳の
  下へ移動した。
- 削除時の確認ダイアログを消し、削除アイコンの左に取り消し
  （アンドゥ）アイコンを追加。削除した画像と設定JSONは
  outputs/.trash へ移動し、アンドゥで元へ戻せる（履歴には出ない）。
- 品質タグの入力枠を広げた。
- エンジン／タグ変換／変換方式をトグルスイッチから
  セグメントボタンに変えて省スペース化。マウスオンで
  その下に説明を即時表示する。

v0.9.2の変更点:
- 連続生成の2/4/8/16ボタンを生成ボタンの上に移動。日本語入力欄を
  複数行に拡大。参照画像（強さ・モード含む）をマウスオンで自動展開
  する折りたたみにした。
- 再々翻訳の下に LoRA／参照画像／下絵 ボタン（LoRA・下絵は未実装表示）、
  形と大きさ（アスペクト比×小/中/大/特大）、描き方（通常／高速）、
  仕上がり（はやい／ていねい／じっくり＝stepsプリセット）を追加。
- 詳細設定をanima WebUI風の項目にした（ステップ数・サンプラー・
  スケジューラー・CFG・幅×高さ・二段階・仕上げ・品質タグ・Eta・
  Flow shift・シグマ直接指定・計算の省略・追加の引数、比較表、
  すべて標準に戻す）。エンジンで使えない項目は無効化して理由を表示。
  anima-cpuはsd-cli/sd-serverの引数、ComfyUIはKSampler等へ反映する。

v0.9.1の変更点:
- 拡大縮小時に縦線が出る問題へ対策（画像を専用レイヤー化し
  translate3d＋整数丸めで描画）
- 連続生成の規定値ボタン（2/4/8/16）を追加
- アイコンの説明をカスタムツールチップで即時表示に変更
- seed・steps・CFG等に説明アイコン（クリックで吹き出し）を追加
- 詳細設定を展開式にした（モデル・steps・CFG・SnapRef強さ／
  モード。開閉状態はlocalStorageで保持）

v0.9の変更点:
- 一画面で収まる3カラムレイアウトにした。左：操作パネル
  （余白・文字を詰め、生成ボタンは下に固定）、真ん中：生成結果を
  大きく表示（マウスホイールで拡大縮小、拡大時はドラッグで移動、
  ダブルクリックでリセット）、右：履歴サムネイル（クリックで
  真ん中に再表示）。状態表示は1行にまとめ、エラー時だけ
  該当ファイル名・理由を出す。
- 連続生成を追加。回数を数字入力でき（規定値1）、seedを回ごとに
  変えて連続生成する。進捗（何枚目／全何枚）表示と停止ボタン付き。
- 生成設定を画像と一緒にサイドカーJSON（<画像名>.json）へ保存する
  ようにした。生成結果の下のアイコンから、削除（確認あり）・
  同じ設定で再実行・保存先フォルダを開く（Windows）・
  プロンプトコピーができる（マウスオンで説明表示）。
  設定の無い既存履歴画像は再実行／コピー不可の旨を表示する。

v0.8.2の変更点:
- 状態表示を自動更新にした。ページ読み込み後、/api/status を定期的に
  取得して状態表示をその場で書き換える。ComfyUI／翻訳モデルが
  未接続・起動中の間は2.5秒間隔（開いた直後の3分間）、両方接続済みに
  なったら30秒間隔。ComfyUIが接続に変わった時点でモデル一覧も
  自動取得する。入力欄・選択状態は上書きしない。

v0.8.1の変更点:
- ターミナルを最小化で開くようにした。start_moko_app.bat は
  サーバーを最小化ウィンドウで起動し（バッチ自体の窓は残らない）、
  WindowsモードでComfyUI（run_amd_gpu.bat）と翻訳モデル
  （llama-server.exe）を自動起動する際も、新しいコンソールを
  最小化（SW_SHOWMINNOACTIVE）で開く。Linuxモードは従来通り。

v0.8の変更点:
- 再々翻訳表示を追加。英語タグ欄の下に、各タグの日本語の意味を
  タグの順番で小さく表示する（例: 銀髪／長髪／立っている／桜並木）。
  自動変換・手動編集のどちらでも、タグが変わるたびに更新する
  （600msデバウンス、古い結果は捨てる）。英語欄が空なら非表示。
- 意味はまず内蔵辞書の逆引き（＋よく出るタグの補完辞書）で出し、
  辞書に無いタグだけ翻訳モデル（llama-server）にまとめて1回
  問い合わせて日本語訳を取得する（結果はキャッシュ）。
  モデル未接続・失敗時はそのタグを英語のまま表示する。

v0.7.2の変更点:
- 翻訳モデルのシステムプロンプトを改善。タグ内はスペース区切りで
  ハイフン連結禁止、具体要素（人数・髪・服装・動作・場所）優先、
  雰囲気の形容詞は最大2〜3個・同じ語根の繰り返し禁止、タグ総数
  15〜25個程度、良い変換例を1つ提示。出力整形でもハイフン連結
  タグをスペースに展開する（close-up等の正規タグは除く）。

v0.7の変更点:
- 翻訳モデルを実装。変換方式トグル「翻訳モデル」側で、llama.cpp の
  llama-server（http://127.0.0.1:8766、OpenAI互換API）に日本語→
  英語タグ変換を問い合わせる。モデルは Qwen/Qwen3-1.7B-GGUF の
  Q8_0（初回起動時に自動ダウンロード約1.8GB、以後オフライン動作）。
  システムプロンプトでDanbooru風タグ列だけを出力させ、出力の前置き・
  改行・引用符等は除去してタグ欄に入れる。同じ入力の結果はキャッシュし、
  自動変換のデバウンスは翻訳モデル側だけ800msに延ばす。
- Windowsモードでサーバー起動時、llama-serverに接続できず
  llama-server.exe が見つかれば新しいコンソールで自動起動する
  （winget install llama.cpp で導入。MOKOAPP_NO_LLAMA_AUTOSTART=1 で
  無効化、MOKOAPP_LLAMA_EXE で場所指定可、MOKOAPP_LLAMA_URL で
  接続先変更可）。見つからなければ状態表示に導入案内を出す。
- 翻訳モデルの接続状態（接続中／起動中／未導入）を状態表示に追加。
  変換失敗時（未接続・タイムアウト・空出力）は辞書変換に
  フォールバックし、その旨を小さく表示する。
- Linuxモードではllama-serverの自動起動はしない（接続先があれば使う）。

v0.6の変更点:
- SnapRef（参照画像）対応。画面で参照画像を選ぶと、両エンジン共通で
  キャラ固定が効く。強さスライダー（0.5〜1.5、初期1.2）とモード選択
  「キャラ＆画風(cs)／キャラのみ(char)」付き。参照画像は refs フォルダ
  （outputsと並ぶ場所）に保存する。
  - ComfyUI側：生成前に POST /upload/image で参照画像をComfyUI/inputへ
    アップロードし、LoadImage→SnapRefノード（adapter=
    snapref_v3.safetensors、weight_1=強さ、mode、ref_in_uncond=false、
    ref_megapixels=1.0、fidelity=1.0）をModelSamplingAuraFlowと
    KSamplerの間に入れる。SnapRefノードと重みの導入が前提。
  - anima-cpu側：sd-cli に -r <参照> --snapref snapref_v3.safetensors
    --snapref-strength <強さ> --snapref-mode <cs|char> を付ける
    （参照読み取りキャッシュ SD_SNAPREF_CACHE=refs/cache も使う）。
    Linuxモードで参照指定時はsd-server常駐を使わずsd-cli直接実行。
- ワンクリック起動。Windowsモードでサーバー起動時、ComfyUIに接続
  できなければ run_amd_gpu.bat を新しいコンソールで自動起動する
  （MOKOAPP_NO_AUTOSTART=1 で無効化）。起動後にブラウザで
  http://localhost:8765/ を自動で開く（MOKOAPP_NO_BROWSER=1 で
  無効化、ドライラン時は開かない）。
  起動用 start_moko_app.bat を同梱。

v0.5.1の変更点:
- WindowsモードのWSLファイル存在確認を修正。forループ＋二重引用符＋
  $f変数の形だと、Windowsのsubprocess引数変換→wsl.exe→bash の
  受け渡しで変数が空になり、全ファイルNGになっていた。
  変数・二重引用符・ループなしの明示形（test -f ... && echo OK0 ||
  echo NG0; ...）に変え、番号でファイルに対応付ける。

v0.5の変更点:
- Windows（os.name == "nt"）とLinux/WSLの両対応。Windowsモードでは
  ComfyUI接続先は http://127.0.0.1:8188（COMFYUI_URL優先は維持）、
  anima-cpu生成は wsl.exe -d Ubuntu-24.04 -- bash -lc ... で
  ~/anima の bin-lowmem/sd-cli を直接実行する（常駐なし）。
  プロンプト等は shlex.quote で安全に渡す。
- Windowsモードの出力先はサーバーと同じフォルダの outputsフォルダ。
  sd-cliの -o にはWindowsパスを /mnt/<drive>/... 形式に変換して渡す。
  ComfyUI生成画像も同じ outputsフォルダに保存し、履歴はそこから表示する。
  （WSLからComfyUIへはmirrored/NATどちらでも届かなかったため、
  ファイアウォールルールや --listen 0.0.0.0 は不要になった）
- Windowsモードの状態表示は wsl.exe 経由でsd-cliとモデルファイルの
  存在を確認する（結果は30秒キャッシュ）。確認失敗時は
  「WSL/anima-cpu未確認」と表示する。

v0.4.1の変更点:
- ComfyUI接続先候補にデフォルトゲートウェイIP:8188を追加した。
  WSLは通常NAT方式、ComfyUIはWindows側で --listen 0.0.0.0 起動が前提
  （mirrored networkingのloopback不具合を避けるため）。候補順は
  COMFYUI_URL → 127.0.0.1:8188 → デフォルトゲートウェイ:8188 →
  /etc/resolv.conf の nameserver:8188。

v0.4の変更点:
- ComfyUI接続を追加。エンジン切替トグル「anima-cpu／ComfyUI」（初期値
  anima-cpu、localStorageに保存）。ComfyUI選択時はモデル選択と
  steps（初期30）・CFG（初期4.5）を表示する。
- ComfyUI接続先は環境変数 COMFYUI_URL 最優先、なければ
  http://127.0.0.1:8188 と /etc/resolv.conf の nameserver（WSLの
  WindowsホストIP）:8188 を順に /system_stats で探す。
- 生成はAPI形式ワークフロー（UNETLoader / CLIPLoader / VAELoader /
  CLIPTextEncode×2 / EmptyLatentImage / ModelSamplingAuraFlow /
  KSampler / VAEDecode / SaveImage）を POST /prompt へ送り、
  /history をポーリングして /view で画像を取得し
  ~/anima/outputs/ に保存する。ComfyUI未起動時は分かりやすい
  エラーを返す（落ちない）。

v0.3の変更点:
- 変換方式トグルスイッチ「辞書／翻訳モデル」を先行追加（初期値：辞書、
  localStorageに保存）。翻訳モデルは未導入のため、選んでも案内を表示して
  実際の変換は辞書で行う。変換の入口は translate(text, engine) と
  /api/translate の engine パラメータに分けてあり、将来モデルを入れたら
  中身だけ差し替えられる。

v0.2の変更点:
- タグ変換の自動／手動トグルスイッチ（初期値：自動、localStorageに保存）。
  自動モードは日本語入力から内蔵辞書の言葉を最長一致で拾って英語タグ化する。
- 生成の高速化：anima-cpu同梱の sd-server を子プロセスとして常駐させ、
  モデルを読み込んだまま生成する（2枚目から読み込み待ちなし）。
  sd-serverで失敗したら sd-cli 直接実行へフォールバックする。
  サーバー終了時（Ctrl+C）に sd-server も止める。

sd-server のAPIは anima-cpu WebUI のコード
（~/anima-cpu/webui/app/engine.py, jobs.py）で確認した形式を使う:
- 起動: bin-lowmem/sd-server --listen-ip <unixソケット> --output-dir <tmp>
  --dgl-dir <tmp> --no-media-view --completed-ttl-seconds 60
  --diffusion-model anima-q4.gguf --llm qwen3-q4.gguf --vae vae.safetensors
  --lora-model-dir loras --mmap --attn-type flash --taesd taew.safetensors
  （cwd=~/anima）
- 起動確認: GET /sdcpp/v1/models/status が200
- 生成: POST /sdcpp/v1/img_gen (JSON) -> 202 {id}、
  GET /sdcpp/v1/jobs/{id} をポーリングし status=completed で
  result.images[0].b64_json が画像

SnapRefはv0.6で対応（参照画像を選んだ時だけ適用）。

テスト用ドライラン: 環境変数 MOKOAPP_DRY_RUN=1 で sd-server / sd-cli を
実行せず、組み立てた起動コマンドと生成リクエストを返して成功扱いにする。
"""

import base64
import hashlib
import json
import os
import re
import shlex
import shutil
import secrets
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import zlib
import uuid
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote, urlencode

HOST = "127.0.0.1"
PORT = 8765
APP_VERSION = "1.1.14"
IS_WINDOWS = os.name == "nt"
HOME = Path.home()
ANIMA_DIR = HOME / "anima"
SERVER_DIR = Path(__file__).resolve().parent
# Windowsモードはサーバーと同じフォルダの outputs\、Linux/WSLは従来通り
OUTPUTS_DIR = (SERVER_DIR / "outputs") if IS_WINDOWS else (ANIMA_DIR / "outputs")
# 参照画像（SnapRef）の置き場所。outputsと並ぶ refs フォルダ
REFS_DIR = (SERVER_DIR / "refs") if IS_WINDOWS else (ANIMA_DIR / "refs")
SNAPREF_ADAPTER = "snapref_v3.safetensors"
REF_MAX_BYTES = 20 * 1024 * 1024
REF_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
def _default_comfy_bat():
    # AMD用が無ければNVIDIA用を探す（Intel+NVIDIA環境でも自動起動できるように）
    amd = r"C:\ComfyUI_windows_portable\run_amd_gpu.bat"
    nvidia_nb = r"C:\ComfyUI_windows_portable\run_nvidia_gpu_no_browser.bat"
    nvidia = r"C:\ComfyUI_windows_portable\run_nvidia_gpu.bat"
    if os.path.exists(amd):
        return amd
    if os.path.exists(nvidia_nb):
        return nvidia_nb
    if os.path.exists(nvidia):
        return nvidia
    return amd


COMFY_BAT = os.environ.get("MOKOAPP_COMFY_BAT") or _default_comfy_bat()
WSL_DISTRO = os.environ.get("MOKOAPP_WSL_DISTRO", "Ubuntu-24.04")
DRY_RUN = os.environ.get("MOKOAPP_DRY_RUN") == "1"
# 翻訳モデル（llama.cpp llama-server、OpenAI互換API）
LLAMA_URL = os.environ.get(
    "MOKOAPP_LLAMA_URL", "http://127.0.0.1:8766").rstrip("/")
LLAMA_MODEL_HF = "Qwen/Qwen3-1.7B-GGUF:Q8_0"
LLAMA_SYSTEM_PROMPT = (
    "あなたは画像生成プロンプトの変換器です。"
    "日本語の指示を、画像生成用の英語タグ列（カンマ区切り、Danbooru風）に"
    "変換し、タグだけを1行で出力してください。"
    "説明・前置き・引用符・改行はなし。\n"
    "ルール:\n"
    "- タグ内の単語はスペースで区切る（例: silver hair, long hair, "
    "cherry blossom trees, holding hair）。"
    "ハイフンでつなげない（silver-haired-girl のような形は禁止）。\n"
    "- 人数・髪・目・服装・動作・場所・背景など、入力にある具体的な"
    "要素を優先する。女の子は 1girl と書く。\n"
    "- 人物は原則1人だけとし、1girl, solo と書く。入力に複数人が"
    "明記されていない限り、children や複数形の人物タグ"
    "（girls, swimmers, people, crowd など）は出さない。"
    "動作は swimming, playing のような動詞形で書き、"
    "人物を表す名詞の複数形にしない。\n"
    "- 画風・塗りのタグ（watercolor, oil painting, sketch, "
    "anime coloring など）は、入力に明記されていない限り足さない。\n"
    "- 雰囲気の形容詞（soft, gentle, elegant, beautiful など）は"
    "最大2〜3個まで。同じ語根の繰り返し"
    "（soft と soft hair の両方など）は禁止。"
    "happy, cheerful, joyful, fun, playful のような同義の形容詞も"
    "並べず、1〜2個に絞る。\n"
    "- タグは合計15〜25個程度。入力に無い要素を勝手に足しすぎない。\n"
    "例:\n"
    "入力: 桜並木に銀髪の女の子がたたずんでいる。"
    "少し風が吹いていて、片手でかみがなびかないように抑えている。\n"
    "出力: 1girl, solo, silver hair, long hair, standing, "
    "cherry blossom trees, sakura, cherry blossoms, outdoors, spring, "
    "wind, gentle breeze, holding hair, hair blowing in wind, serene\n"
    "入力: プールで遊ぶ\n"
    "出力: 1girl, solo, pool, playing, splashing water, poolside, "
    "summer, sunlight, smiling\n"
    "/no_think")

REQUIRED_FILES = [
    "bin-lowmem/sd-cli",
    "bin-lowmem/sd-server",
    "anima-q4.gguf",
    "qwen3-q4.gguf",
    "vae.safetensors",
    "taew.safetensors",
]

# サイズ選択肢: 表示名 -> (W, H, hires幅 or None, hires高さ or None)
SIZES = {
    "512x512": (512, 512, None, None),
    "832x1216": (416, 608, 832, 1216),
    "1216x832": (608, 416, 1216, 832),
}

# ---- 詳細設定（anima WebUI風） ----
SAMPLERS_ANIMA = ("euler", "euler_a", "heun", "dpm2", "dpm++2s_a",
                  "dpm++2m", "dpm++2mv2", "ipndm", "ipndm_v", "lcm",
                  "ddim_trailing", "tcd", "res_multistep", "res_2s",
                  "er_sde", "euler_cfg_pp", "euler_a_cfg_pp", "euler_ge",
                  "dpm++2m_sde", "dpm++2m_sde_bt", "lms")
SCHEDULERS_ANIMA = ("beta", "simple", "sgm_uniform", "discrete", "karras",
                    "exponential", "gits", "smoothstep", "kl_optimal",
                    "lcm", "bong_tangent", "logit_normal", "flux", "flux2")
SAMPLERS_COMFY = ("euler", "euler_ancestral", "heun", "dpm_2",
                  "dpmpp_2s_ancestral", "dpmpp_2m", "dpmpp_2m_sde",
                  "lcm", "ddim", "uni_pc", "er_sde")
SCHEDULERS_COMFY = ("simple", "normal", "karras", "exponential",
                    "sgm_uniform", "ddim_uniform", "beta", "kl_optimal")
UPSCALERS = ("Latent", "Latent (bicubic)", "Latent (nearest-exact)",
             "Latent (antialiased)", "Lanczos", "Nearest")
CACHE_MODES = ("off", "easycache", "dbcache", "taylorseer", "spectrum")
QUALITY_DEFAULT = "masterpiece, best quality, safe"


def default_adv(engine):
    """エンジンごとの詳細設定の標準値。"""
    if engine == "comfyui":
        return {"steps": 30, "cfg": 4.5, "sampler": "er_sde",
                "scheduler": "simple", "width": 832, "height": 1216,
                "hires": "auto", "hires_sigma": 0.8, "hires_steps": 1,
                "hires_ratio": 0.5, "hires_upscaler": "Latent",
                "quality": QUALITY_DEFAULT, "eta": -1.0, "flow_shift": 3.0,
                "sigmas": "", "cache": "off", "extra_args": "",
                "fast": False, "finish": "ていねい", "size_note": ""}
    return {"steps": 4, "cfg": 1.0, "sampler": "euler",
            "scheduler": "beta", "width": 832, "height": 1216,
            "finish": "はやい",
            "hires": "auto", "hires_sigma": 0.8, "hires_steps": 1,
            "hires_ratio": 0.5, "hires_upscaler": "Latent",
            "quality": QUALITY_DEFAULT, "eta": -1.0, "flow_shift": 0.0,
            "sigmas": "", "cache": "off", "extra_args": "",
            "fast": False}


def _clamp_num(value, default, lo, hi, cast=float):
    try:
        v = cast(value)
    except (TypeError, ValueError):
        return default
    if v != v:  # NaN
        return default
    return max(lo, min(hi, v))


def snap_dim(value):
    """幅・高さを256〜2048の範囲で16の倍数に丸める。"""
    return max(256, min(2048, round(value / 16) * 16))


# ComfyUI（Anima）で一段階生成してよい目安。公式の推奨は約1MP
# （832×1216、1024×1024等）で、1008×1520（約1.53MP）の一段階生成では
# 横縞ノイズだけの結果が実機で確認された。超えたら二段階で描く。
COMFY_SINGLE_PASS_MAX_PX = 1_150_000
COMFY_MAX_SIDE = 1536
COMFY_MAX_PX = 2_000_000


def comfy_safe_size(width, height):
    """ComfyUIへ送る幅高さを安全な範囲に正規化する。

    辺1536px・総画素約2MPを超える指定はアスペクト比を保って縮小する。
    戻り値: (幅, 高さ, 調整した旨のメモ or "")
    """
    w, h = snap_dim(width), snap_dim(height)
    scale = min(1.0, COMFY_MAX_SIDE / w, COMFY_MAX_SIDE / h,
                (COMFY_MAX_PX / (w * h)) ** 0.5)
    if scale >= 1.0:
        return w, h, ""
    nw, nh = snap_dim(w * scale), snap_dim(h * scale)
    return nw, nh, (f"ComfyUIの上限に合わせて {w}×{h} から "
                    f"{nw}×{nh} に調整しました")


def comfy_first_pass_size(width, height):
    """二段階生成の1段目の大きさ（約1MP）。一段階でよい場合はNone。"""
    if width * height <= COMFY_SINGLE_PASS_MAX_PX:
        return None
    scale = (1_000_000 / (width * height)) ** 0.5
    return snap_dim(width * scale), snap_dim(height * scale)


def normalize_adv(raw, engine, size_key=None):
    """画面から来た詳細設定を検証・補完する。旧 size_key も受け付ける。"""
    adv = default_adv(engine)
    if size_key in SIZES:
        w, h, hw, hh = SIZES[size_key]
        adv["width"], adv["height"] = (hw or w), (hh or h)
    if not isinstance(raw, dict):
        raw = {}
    adv["steps"] = _clamp_num(raw.get("steps"), adv["steps"], 1, 100, int)
    adv["cfg"] = _clamp_num(raw.get("cfg"), adv["cfg"], 0.0, 20.0)
    samplers = SAMPLERS_COMFY if engine == "comfyui" else SAMPLERS_ANIMA
    schedulers = SCHEDULERS_COMFY if engine == "comfyui" else SCHEDULERS_ANIMA
    if raw.get("sampler") in samplers:
        adv["sampler"] = raw["sampler"]
    if raw.get("scheduler") in schedulers:
        adv["scheduler"] = raw["scheduler"]
    adv["width"] = snap_dim(_clamp_num(raw.get("width"), adv["width"],
                                       256, 2048, int))
    adv["height"] = snap_dim(_clamp_num(raw.get("height"), adv["height"],
                                        256, 2048, int))
    if engine == "comfyui":
        adv["width"], adv["height"], adv["size_note"] = \
            comfy_safe_size(adv["width"], adv["height"])
    if raw.get("hires") in ("auto", "on", "off"):
        adv["hires"] = raw["hires"]
    adv["hires_sigma"] = _clamp_num(raw.get("hires_sigma"), 0.8, 0.1, 1.0)
    adv["hires_steps"] = _clamp_num(raw.get("hires_steps"), 1, 1, 20, int)
    adv["hires_ratio"] = _clamp_num(raw.get("hires_ratio"), 0.5, 0.35, 0.9)
    if raw.get("hires_upscaler") in UPSCALERS:
        adv["hires_upscaler"] = raw["hires_upscaler"]
    if isinstance(raw.get("quality"), str):
        adv["quality"] = raw["quality"].strip()[:300]
    adv["eta"] = _clamp_num(raw.get("eta"), -1.0, -1.0, 2.0)
    adv["flow_shift"] = _clamp_num(
        raw.get("flow_shift"), adv["flow_shift"], 0.0, 12.0)
    sigmas = str(raw.get("sigmas") or "").strip()[:400]
    if sigmas:
        try:
            vals = [float(x) for x in sigmas.replace(" ", "").split(",") if x]
            if 2 <= len(vals) <= 100 and all(0 <= v <= 1 for v in vals):
                adv["sigmas"] = ",".join(str(v) for v in vals)
        except ValueError:
            pass  # 不正なシグマは無視（標準動作）
    if raw.get("cache") in CACHE_MODES:
        adv["cache"] = raw["cache"]
    extra = str(raw.get("extra_args") or "").strip()[:400]
    # key=value の並びだけ受け付ける（シェルへは引数として渡すので安全側）
    if extra and re.fullmatch(r"[A-Za-z0-9_]+=[^,\s]+"
                              r"(,[A-Za-z0-9_]+=[^,\s]+)*", extra):
        adv["extra_args"] = extra
    adv["fast"] = bool(raw.get("fast")) and engine == "anima"
    if raw.get("finish") in ("はやい", "ていねい", "じっくり"):
        adv["finish"] = raw["finish"]
    if isinstance(raw.get("aspect"), str):
        adv["aspect"] = raw["aspect"][:10]
    if isinstance(raw.get("size_label"), str):
        adv["size_label"] = raw["size_label"][:10]
    return adv


def effective_prompt(prompt, adv):
    """品質タグを前置した実際に生成へ渡すプロンプト。"""
    quality = (adv.get("quality") or "").strip(" ,")
    if not quality:
        return prompt
    if prompt.lower().startswith(quality.lower()):
        return prompt
    return quality + ", " + prompt


def hires_first_pass(adv):
    """二段階の1段目の大きさ。使わない場合はNone（WebUI first_pass相当）。"""
    w, h = adv["width"], adv["height"]
    if adv.get("fast") or adv["hires"] == "off":
        return None
    if adv["hires"] == "auto" and w * h < 500_000:
        return None
    ratio = max(adv["hires_ratio"], (250_000 / (w * h)) ** 0.5)
    if ratio > 0.95:
        return None
    return round(w * ratio / 16) * 16, round(h * ratio / 16) * 16


# 参照画像の役割。cs=キャラと画風、char=キャラだけ、style=画風だけ
# （SnapRef公式モード）、scene=シチュエーションだけ（公式に無いため
# 下絵 img2img で構図・場面を残す）。none=選択解除（生成に使わない）
REF_ROLES = ("cs", "char", "style", "scene", "none")
# 参照あり生成の下限。416×624（約0.26MP）はAnima推奨範囲
# （512²〜1536²、約1MP推奨）を下回り、参照1MPに対して生成側が
# 小さすぎて髪色・構図が崩れた実例がある。約0.5MP（576×864相当、
# 実例で正常）で描いてから指定サイズへ縮小する
REF_GEN_MIN_PX = 500_000


def ref_gen_size(width, height, has_ref):
    """参照ありで小さい指定のとき、実際に描く大きさ（下限約0.5MP）。

    戻り値: (描く幅, 描く高さ, 縮小が必要か)
    """
    if not has_ref or width * height >= REF_GEN_MIN_PX:
        return width, height, False
    scale = (REF_GEN_MIN_PX / (width * height)) ** 0.5
    return snap_dim(width * scale), snap_dim(height * scale), True


def parse_refs(data):
    """生成リクエストの参照指定を [{name, role}] に正規化する。

    新形式 refs: [{name, role}, ...]。旧形式 ref + snap_mode も受ける。
    役割の上限: キャラ系（cs/char）2枚、画風2枚、シチュエーション1枚
    （ComfyUI SnapRef (Mix) のソケット数と下絵1枚に合わせる）。
    上限を超える役割が指定されても、全体の上限（5枚）以内なら
    エラーにせず、空いている役割へ自動で割り当て直す。
    全体の上限を超える場合は ValueError（日本語メッセージ）。
    """
    raw = data.get("refs")
    items = []
    if isinstance(raw, list):
        for it in raw:
            if isinstance(it, dict) and str(it.get("name", "")).strip():
                role = str(it.get("role", "cs"))
                items.append({"name": str(it["name"]).strip(),
                              "role": role if role in REF_ROLES else "cs"})
    elif str(data.get("ref", "")).strip():
        role = str(data.get("snap_mode", "cs"))
        items.append({"name": str(data["ref"]).strip(),
                      "role": role if role in REF_ROLES else "cs"})
    if len(items) > 5:
        raise ValueError("参照画像は5枚までです")
    limits = {"char": 2, "style": 2, "scene": 1}
    counts = {"char": 0, "style": 0, "scene": 0}

    def bucket(role):
        return "char" if role in ("cs", "char") else role

    for i in items:
        if i["role"] == "none":
            continue  # 選択解除した参照は上限判定・生成の対象外
        if counts[bucket(i["role"])] >= limits[bucket(i["role"])]:
            # 上限に達した役割は、空いている役割へ自動で回避する
            for alt in ("cs", "char", "style", "scene"):
                if alt != i["role"] and counts[bucket(alt)] < limits[bucket(alt)]:
                    i["role"] = alt
                    break
        counts[bucket(i["role"])] += 1
    return items


def resize_png_file(src, dst, width, height):
    """PNGを指定サイズへ縮小して書き出す（標準ライブラリのみ）。

    8bitのグレースケール／RGB／RGBAに対応。双線形補間。
    対応外の形式は ValueError。
    """
    data = Path(src).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("PNGではありません")
    pos, idat, ihdr = 8, b"", None
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", chunk[:13])
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
        pos += 12 + length
    if ihdr is None:
        raise ValueError("PNGヘッダが読めません")
    sw, sh, depth, color = ihdr[0], ihdr[1], ihdr[2], ihdr[3]
    channels = {0: 1, 2: 3, 6: 4}.get(color)
    if depth != 8 or channels is None or ihdr[4] or ihdr[5] or ihdr[6]:
        raise ValueError("対応していないPNG形式です")
    raw = zlib.decompress(idat)
    stride = sw * channels
    rows, prev, p = [], bytearray(stride), 0
    for _y in range(sh):
        f = raw[p]
        line = bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        if f == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif f == 3:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + (a + prev[i]) // 2) & 0xFF
        elif f == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        elif f != 0:
            raise ValueError("対応していないPNGフィルタです")
        rows.append(bytes(line))
        prev = line
    out_rows = []
    for dy in range(height):
        sy = (dy + 0.5) * sh / height - 0.5
        y0 = max(0, min(sh - 1, int(sy)))
        y1 = min(sh - 1, y0 + 1)
        fy = max(0.0, min(1.0, sy - y0))
        row = bytearray()
        for dx in range(width):
            sx = (dx + 0.5) * sw / width - 0.5
            x0 = max(0, min(sw - 1, int(sx)))
            x1 = min(sw - 1, x0 + 1)
            fx = max(0.0, min(1.0, sx - x0))
            for ch in range(channels):
                v = (rows[y0][x0 * channels + ch] * (1 - fx) * (1 - fy)
                     + rows[y0][x1 * channels + ch] * fx * (1 - fy)
                     + rows[y1][x0 * channels + ch] * (1 - fx) * fy
                     + rows[y1][x1 * channels + ch] * fx * fy)
                row.append(max(0, min(255, round(v))))
        out_rows.append(b"\x00" + bytes(row))
    def chunk(ctype, payload):
        c = ctype + payload
        return (struct.pack(">I", len(payload)) + c
                + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height,
                                         8, color, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(b"".join(out_rows), 6))
           + chunk(b"IEND", b""))
    Path(dst).write_bytes(png)


def hires_sigmas(adv):
    n, s = adv["hires_steps"], adv["hires_sigma"]
    return [round(s * (n - i) / n, 4) for i in range(n + 1)]


# 日本語 -> 英語タグ辞書（オフライン内蔵、約110語）
# (日本語, 英語タグ, カテゴリ)
TAGS = [
    # 人物・構図
    ("女の子", "1girl", "人物"), ("一人", "solo", "人物"),
    ("全身", "full body", "構図"), ("上半身", "upper body", "構図"),
    ("顔アップ", "close-up", "構図"), ("横顔", "profile", "構図"),
    ("後ろ姿", "from behind", "構図"), ("見上げる", "looking up", "構図"),
    ("こちらを見る", "looking at viewer", "構図"), ("立っている", "standing", "構図"),
    ("座っている", "sitting", "構図"), ("歩いている", "walking", "構図"),
    ("走っている", "running", "構図"), ("振り向く", "looking back", "構図"),
    ("遊んでいる", "playing", "動作"), ("遊ぶ", "playing", "動作"),
    ("泳いでいる", "swimming", "動作"), ("泳ぐ", "swimming", "動作"),
    # 髪
    ("銀髪", "silver hair", "髪"), ("金髪", "blonde hair", "髪"),
    ("黒髪", "black hair", "髪"), ("茶髪", "brown hair", "髪"),
    ("ピンク髪", "pink hair", "髪"), ("青髪", "blue hair", "髪"),
    ("白髪", "white hair", "髪"), ("ロングヘア", "long hair", "髪"),
    ("長い髪", "long hair", "髪"), ("ショートヘア", "short hair", "髪"),
    ("短い髪", "short hair", "髪"), ("ツインテール", "twintails", "髪"),
    ("ポニーテール", "ponytail", "髪"), ("三つ編み", "braid", "髪"),
    ("お団子", "hair bun", "髪"), ("前髪", "bangs", "髪"),
    # 目・表情
    ("青い目", "blue eyes", "目"), ("ピンクの目", "pink eyes", "目"),
    ("緑の目", "green eyes", "目"), ("茶色い目", "brown eyes", "目"),
    ("赤い目", "red eyes", "目"), ("笑顔", "smile", "表情"),
    ("微笑み", "gentle smile", "表情"), ("笑っている", "laughing", "表情"),
    ("照れている", "blush", "表情"), ("眠そう", "sleepy", "表情"),
    ("目を閉じている", "closed eyes", "表情"), ("ウインク", "wink", "表情"),
    ("驚いている", "surprised", "表情"), ("無表情", "expressionless", "表情"),
    # 服
    ("ワンピース", "dress", "服"), ("ドレス", "dress", "服"),
    ("ピンクのドレス", "pink dress", "服"),
    ("白いドレス", "white dress", "服"), ("制服", "school uniform", "服"),
    ("セーラー服", "serafuku", "服"), ("パジャマ", "pajamas", "服"),
    ("着物", "kimono", "服"), ("振袖", "furisode", "服"),
    ("袴", "hakama", "服"), ("水着", "swimsuit", "服"),
    ("帽子", "hat", "服"), ("ベレー帽", "beret", "服"),
    ("赤いベレー帽", "red beret", "服"), ("リボン", "ribbon", "服"),
    ("フリル", "frills", "服"), ("ケープ", "cape", "服"),
    ("スカート", "skirt", "服"), ("靴下", "socks", "服"),
    ("白い靴下", "white socks", "服"), ("靴", "shoes", "服"),
    # 場所・背景
    ("白背景", "white background", "背景"), ("公園", "park", "場所"),
    ("海辺", "beach", "場所"), ("海", "beach", "場所"),
    ("プールサイド", "poolside", "場所"), ("プール", "pool", "場所"),
    ("カフェ", "cafe", "場所"), ("部屋", "room", "場所"),
    ("図書館", "library", "場所"), ("学校", "school", "場所"),
    ("駅", "station", "場所"), ("街", "city street", "場所"),
    ("森", "forest", "場所"), ("花畑", "flower field", "場所"),
    ("桜", "cherry blossoms", "背景"), ("雪", "snow", "背景"),
    ("雨", "rain", "背景"), ("夕焼け", "sunset", "背景"),
    ("太陽", "sun", "背景"), ("波", "waves", "背景"),
    ("水", "water", "背景"), ("夏", "summer", "背景"),
    ("夜空", "night sky", "背景"), ("星空", "starry sky", "背景"),
    ("青空", "blue sky", "背景"), ("雲", "clouds", "背景"),
    # 雰囲気・塗り
    ("かわいい", "cute", "雰囲気"), ("きれい", "beautiful", "雰囲気"),
    ("ふわふわ", "fluffy", "雰囲気"), ("水彩", "watercolor", "塗り"),
    ("アニメ塗り", "anime coloring", "塗り"),
    ("セル塗り", "cel shading", "塗り"), ("平坦な塗り", "flat color", "塗り"),
    ("きれいな線画", "clean lineart", "塗り"), ("公式絵風", "official art", "塗り"),
    ("アニメのワンシーン風", "anime screencap", "塗り"),
    ("高画質", "best quality", "品質"), ("名作", "masterpiece", "品質"),
]

# 自動変換で読み飛ばす区切り・助詞（未変換として数えない）
_SKIP_CHARS = set("、。,.・ 　\t\n\rのをはがにでとへもやねよ")
_TAG_BY_JA = {ja: en for ja, en, _cat in TAGS}
_TAG_JA_SORTED = sorted(_TAG_BY_JA, key=len, reverse=True)  # 最長一致用

# 再々翻訳（英語タグ→日本語の意味）用に辞書を逆引きする。
# 同じ英語タグに複数の日本語がある場合は最初のものを採用し、
# 読みにくいもの・翻訳モデルがよく出すタグは補完辞書で上書き／追加する。
_TAG_BY_EN = {}
for _ja, _en, _cat in TAGS:
    _TAG_BY_EN.setdefault(_en.lower(), _ja)
_TAG_BY_EN.update({
    "girl": "女の子", "1girl": "女の子", "solo": "一人",
    "long hair": "長髪", "short hair": "短髪", "dress": "ドレス",
    "blush": "頬の赤み", "beach": "海辺",
    "cherry blossom trees": "桜並木", "sakura": "桜",
    "holding hair": "髪を抑えている",
    "hair blowing in wind": "風になびく髪",
    "gentle breeze": "そよ風", "wind": "風", "serene": "穏やか",
    "outdoors": "屋外", "indoors": "室内", "spring": "春",
    "summer": "夏", "autumn": "秋", "winter": "冬",
    "window": "窓", "curtain": "カーテン", "curtains": "カーテン",
    "garden": "庭", "tree": "木", "trees": "木々",
    "petals": "花びら", "falling petals": "舞う花びら",
    "rose": "バラ", "roses": "バラ", "flowers": "花",
    "sunlight": "日差し", "backlight": "逆光",
    "cowboy shot": "膝上", "portrait": "上半身アップ",
    "from side": "横から", "off-shoulder": "オフショルダー",
    "frilled dress": "フリルドレス", "lace": "レース",
    "bow": "リボン", "hair ornament": "髪飾り",
    "earrings": "イヤリング", "necklace": "ネックレス",
    "bag": "バッグ", "school bag": "スクールバッグ",
    "holding bag": "バッグを持つ", "looking away": "目をそらす",
    "closed mouth": "口を閉じている", "parted lips": "唇を少し開けている",
    "purple eyes": "紫の目", "amber eyes": "琥珀色の目",
    "grey eyes": "灰色の目", "gray eyes": "灰色の目",
    "white shirt": "白いシャツ", "black skirt": "黒いスカート",
    "long skirt": "ロングスカート", "pleated skirt": "プリーツスカート",
    "sleeves past wrists": "袖が手首を覆う",
    "puffy sleeves": "パフスリーブ", "long sleeves": "長袖",
    "short sleeves": "半袖", "bare shoulders": "肩出し",
    "collared shirt": "襟付きシャツ", "neck ribbon": "首元リボン",
    # 誤訳しやすい語（翻訳モデルがよく出すもの）
    "pool": "プール", "playing": "遊んでいる",
    "children": "子どもたち", "child": "子ども",
    "swimmers": "泳ぐ人たち", "swimmer": "泳ぐ人",
    "girls": "女の子たち", "people": "人々", "crowd": "人混み",
    "water": "水", "poolside": "プールサイド", "sun": "太陽",
    "cheerful": "明るい", "happy": "うれしそう", "fun": "楽しい",
    "watercolor": "水彩", "bright": "明るい", "colorful": "カラフル",
    "playful": "遊び心のある", "smiling": "微笑んでいる",
    "laughing": "笑っている", "waves": "波", "wave": "波",
    "swimming": "泳いでいる", "joyful": "楽しそう",
    "splashing water": "水しぶき", "splashing": "水しぶき",
})


def translate_ja(text):
    """日本語文から辞書の言葉を最長一致で拾って英語タグ化する。

    戻り値: {"tags": [{"ja","en"}...], "prompt": "en, en, ...",
             "unconverted": ["変換できなかった日本語", ...]}
    同じ英語タグは重複させない。区切りと助詞は読み飛ばす。
    """
    tags = []
    seen_en = set()
    unconverted = []
    buf = ""

    def flush_buf():
        nonlocal buf
        chunk = buf.strip()
        buf = ""
        if chunk:
            unconverted.append(chunk)

    i = 0
    n = len(text)
    while i < n:
        matched = None
        for ja in _TAG_JA_SORTED:
            if text.startswith(ja, i):
                matched = ja
                break
        if matched:
            flush_buf()
            en = _TAG_BY_JA[matched]
            if en not in seen_en:
                seen_en.add(en)
                tags.append({"ja": matched, "en": en})
            i += len(matched)
            continue
        ch = text[i]
        if ch in _SKIP_CHARS:
            flush_buf()
        else:
            buf += ch
        i += 1
    flush_buf()
    return {
        "tags": tags,
        "prompt": ", ".join(t["en"] for t in tags),
        "unconverted": unconverted,
    }



# ---- 翻訳モデル（llama-server） ----

_llama_cache = {}
_llama_cache_lock = threading.Lock()
_llama_autostarted_at = None   # 自動起動した時刻（time.monotonic）
_llama_exe_cache = {"searched": False, "path": None}
# このアプリが自動起動した子プロセス（閉じるボタンで終了するため保持）
_autostarted_procs = {"comfy": None, "llama": None}
_http_server = None   # main() で実体を入れる（終了API用）


def llama_health(timeout=1.5):
    """llama-serverの状態を返す: "connected" / "loading" / "down"。

    /health はモデル読み込み中503、準備完了200。/health が無い版では
    /v1/models で代替確認する。
    """
    for path in ("/health", "/v1/models"):
        try:
            req = urllib.request.Request(LLAMA_URL + path)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if r.status == 200:
                    return "connected"
        except urllib.error.HTTPError as e:
            if e.code == 503:
                return "loading"
        except Exception:
            continue
    return "down"


def find_llama_exe():
    """llama-server.exe の場所を探す（結果はキャッシュ）。なければNone。"""
    env = os.environ.get("MOKOAPP_LLAMA_EXE")
    if env:
        return env if Path(env).is_file() else None
    if _llama_exe_cache["searched"]:
        return _llama_exe_cache["path"]
    found = shutil.which("llama-server") or shutil.which("llama-server.exe")
    if not found and IS_WINDOWS:
        candidates = []
        local = os.environ.get("LOCALAPPDATA")
        if local:
            candidates.append(
                Path(local) / "Microsoft" / "WinGet" / "Links"
                / "llama-server.exe")
            packages = Path(local) / "Microsoft" / "WinGet" / "Packages"
            if packages.is_dir():
                candidates.extend(
                    sorted(packages.glob("*llama*/**/llama-server.exe")))
        for base in (os.environ.get("ProgramFiles"),
                     os.environ.get("ProgramFiles(x86)")):
            if base:
                candidates.append(Path(base) / "llama.cpp" / "llama-server.exe")
        for c in candidates:
            try:
                if c.is_file():
                    found = str(c)
                    break
            except OSError:
                continue
    _llama_exe_cache.update(searched=True, path=found)
    return found


def llama_status():
    """状態表示用の翻訳モデル状態。"""
    state = llama_health()
    exe = find_llama_exe() if IS_WINDOWS else None
    if state == "down" and _llama_autostarted_at is not None \
            and time.monotonic() - _llama_autostarted_at < 600:
        state = "loading"
    if state == "connected":
        message = f"○ 翻訳モデル接続中（{LLAMA_URL}）"
    elif state == "loading":
        message = "… 翻訳モデル起動中（モデル読み込み・初回ダウンロード待ち）"
    elif IS_WINDOWS and not exe:
        message = ("× 翻訳モデル未導入：winget install llama.cpp "
                   "で導入してください")
    else:
        message = "× 翻訳モデル未接続（llama-serverが起動していません）"
    return {"connected": state == "connected", "state": state,
            "url": LLAMA_URL, "exe_found": bool(exe), "message": message}


def clean_model_tags(raw):
    """モデル出力から英語タグ列だけを取り出す。

    <think>ブロック・前置き（Tags:等）・引用符・箇条書き・改行・
    日本語を含む断片・文らしい長い断片を除去し、重複も消す。
    ハイフン連結タグ（silver-haired-girl等）はスペースに展開するが、
    close-up のような正規のハイフンタグはそのまま残す。
    """
    if not raw:
        return ""
    text = re.sub(r"<think>.*?</think>", "", raw, flags=re.S)
    text = text.replace("```", " ")
    parts = []
    for line in text.splitlines():
        line = line.strip().strip("`\"'「」")
        line = re.sub(r"^[-*・\d]+[.)、]?\s*", "", line)
        line = re.sub(
            r"^(tags?|prompt|output|result|タグ|プロンプト|出力|変換結果)"
            r"\s*[:：]\s*", "", line, flags=re.I)
        if line:
            parts.append(line)
    keep_hyphen = {"close-up", "wind-blown", "off-shoulder",
                   "see-through", "half-updo"}
    tags = []
    seen = set()
    for frag in ", ".join(parts).split(","):
        tag = frag.strip().strip("`\"'「」").rstrip(".。").strip()
        tag = re.sub(r"\s+", " ", tag)
        if "-" in tag and tag.lower() not in keep_hyphen:
            tag = re.sub(r"(?<=[A-Za-z])-(?=[A-Za-z])", " ", tag)
        if not tag or len(tag) > 60 or len(tag.split()) > 6:
            continue
        if re.search(r"[぀-ヿ一-鿿]", tag):
            continue
        key = tag.lower()
        if key in seen:
            continue
        seen.add(key)
        tags.append(tag)
    # 「flowing hair」等があるときの単独「hair」は冗長なので落とす
    if any(t.lower().endswith(" hair") for t in tags):
        tags = [t for t in tags if t.lower() != "hair"]
    return ", ".join(tags[:25])


def translate_model(text, timeout=60):
    """llama-serverで日本語→英語タグ変換。成功時はタグ列、失敗時は例外。"""
    key = text.strip()
    with _llama_cache_lock:
        if key in _llama_cache:
            return _llama_cache[key]
    payload = json.dumps({
        "model": "qwen3-1.7b",
        "messages": [
            {"role": "system", "content": LLAMA_SYSTEM_PROMPT},
            {"role": "user", "content": key},
        ],
        "temperature": 0.3,
        "max_tokens": 200,
    }).encode("utf-8")
    req = urllib.request.Request(
        LLAMA_URL + "/v1/chat/completions", data=payload,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode("utf-8"))
    content = data["choices"][0]["message"]["content"]
    prompt = clean_model_tags(content)
    if not prompt:
        raise ValueError("翻訳モデルの出力が空でした")
    with _llama_cache_lock:
        if len(_llama_cache) >= 200:
            _llama_cache.clear()
        _llama_cache[key] = prompt
    return prompt


def translate(text, engine="dict"):
    """変換の入口。

    engine="dict": 内蔵辞書で変換。
    engine="model": llama-serverの翻訳モデルで変換。失敗時は辞書に
    フォールバックし、その旨を notice に入れる。
    """
    if engine == "model" and text.strip():
        try:
            prompt = translate_model(text)
            return {
                "tags": [{"ja": "", "en": t.strip()}
                         for t in prompt.split(",") if t.strip()],
                "prompt": prompt,
                "unconverted": [],
                "engine": "model",
                "engine_used": "model",
                "model_available": True,
                "notice": "",
            }
        except Exception:
            result = translate_ja(text)
            result.update({
                "engine": "model",
                "engine_used": "dict",
                "model_available": False,
                "notice": "翻訳モデルに接続できないため辞書で変換しました",
            })
            return result
    result = translate_ja(text)
    result.update({
        "engine": engine if engine in ("dict", "model") else "dict",
        "engine_used": "dict",
        "model_available": llama_health() == "connected"
        if engine == "model" else False,
        "notice": "",
    })
    return result


# ---- 再々翻訳（英語タグ→日本語の意味） ----

_gloss_cache = {}
_gloss_cache_lock = threading.Lock()

GLOSS_SYSTEM_PROMPT = (
    "あなたは画像生成タグの翻訳器です。"
    "番号付きの英語タグのリストを、同じ番号・同じ順番で、"
    "日本語の短い意味に訳してください。"
    "出力は「番号. 日本語」の行だけ。説明・前置き・英語の繰り返しはなし。\n"
    "例:\n"
    "入力:\n1. silver hair\n2. holding hair\n3. cherry blossom trees\n"
    "出力:\n1. 銀髪\n2. 髪を抑えている\n3. 桜並木\n"
    "/no_think")


def _clean_gloss_ja(raw):
    """モデルが返した日本語訳1件を整える。使えなければ空文字。"""
    ja = (raw or "").strip().strip("`\"'「」").rstrip("。.,").strip()
    ja = re.sub(r"\s+", " ", ja)
    if not ja or len(ja) > 30:
        return ""
    if not re.search(r"[぀-ヿ一-鿿]", ja):
        return ""
    return ja


def gloss_model(tags, timeout=30):
    """辞書に無い英語タグをまとめて翻訳モデルで日本語訳する。

    tags: 英語タグのリスト。戻り値: {英語タグ(小文字): 日本語}。
    接続できない・形式が崩れた場合は空dict（呼び出し側で英語のまま表示）。
    成功した訳はキャッシュする。
    """
    if not tags:
        return {}
    numbered = "\n".join(f"{i + 1}. {t}" for i, t in enumerate(tags))
    payload = json.dumps({
        "model": "qwen3-1.7b",
        "messages": [
            {"role": "system", "content": GLOSS_SYSTEM_PROMPT},
            {"role": "user", "content": numbered},
        ],
        "temperature": 0.1,
        "max_tokens": 300,
    }).encode("utf-8")
    try:
        req = urllib.request.Request(
            LLAMA_URL + "/v1/chat/completions", data=payload,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"]
    except Exception:
        return {}
    content = re.sub(r"<think>.*?</think>", "", content, flags=re.S)
    found = {}
    for line in content.splitlines():
        m = re.match(r"\s*(\d+)[.)、]\s*(.+)$", line)
        if m:
            idx = int(m.group(1)) - 1
            if 0 <= idx < len(tags):
                ja = _clean_gloss_ja(m.group(2))
                if ja:
                    found[tags[idx].lower()] = ja
    if not found:
        # 番号形式でなければ区切り文字で割って順番に対応付ける
        parts = [p for p in re.split(r"[／/|]", content.replace("\n", "／"))
                 if p.strip()]
        if len(parts) == len(tags):
            for tag, part in zip(tags, parts):
                ja = _clean_gloss_ja(
                    re.sub(r"^\s*\d+[.)、]\s*", "", part))
                if ja:
                    found[tag.lower()] = ja
    if found:
        with _gloss_cache_lock:
            if len(_gloss_cache) >= 500:
                _gloss_cache.clear()
            _gloss_cache.update(found)
    return found


def gloss_tags(prompt):
    """英語タグ列の各タグに日本語の意味を付ける（再々翻訳）。

    辞書逆引き→キャッシュ→翻訳モデルの順に引き、どれでも分からなければ
    英語のまま。戻り値: {"items": [{"en","ja","source"}...],
    "gloss": "銀髪／長髪／...", "model_used": bool}
    """
    tags = [t.strip() for t in (prompt or "").split(",")]
    tags = [t for t in tags if t][:40]
    items = []
    unknown = []
    for tag in tags:
        key = re.sub(r"\s+", " ", tag.lower())
        ja = _TAG_BY_EN.get(key)
        source = "dict"
        if ja is None:
            with _gloss_cache_lock:
                ja = _gloss_cache.get(key)
            source = "model"
        if ja is None:
            ja = tag
            source = "raw"
            if key not in [u.lower() for u in unknown]:
                unknown.append(tag)
        items.append({"en": tag, "ja": ja, "source": source})
    model_used = False
    if unknown:
        translated = gloss_model(unknown)
        if translated:
            model_used = True
            for item in items:
                if item["source"] == "raw":
                    ja = translated.get(
                        re.sub(r"\s+", " ", item["en"].lower()))
                    if ja:
                        item["ja"] = ja
                        item["source"] = "model"
    return {
        "items": items,
        "gloss": "／".join(i["ja"] for i in items),
        "model_used": model_used,
    }


_gen_lock = threading.Lock()

# 生成中の中止用状態。生成ハンドラが登録し、中止APIが参照する。
_gen_state = {"engine": None, "comfy_url": None, "comfy_prompt_id": None,
              "proc": None, "out_path": None,
              "cancelled": threading.Event()}


class GenCancelled(Exception):
    """ユーザーが生成を中止した。"""


def _register_gen(engine):
    _gen_state["engine"] = engine
    _gen_state["comfy_url"] = None
    _gen_state["comfy_prompt_id"] = None
    _gen_state["proc"] = None
    _gen_state["out_path"] = None
    _gen_state["cancelled"].clear()


def _clear_gen():
    _gen_state["engine"] = None
    _gen_state["comfy_url"] = None
    _gen_state["comfy_prompt_id"] = None
    _gen_state["proc"] = None
    _gen_state["out_path"] = None


def purge_output_file(out_path):
    """生成途中の画像と設定JSONを完全削除する（履歴・ゴミ箱に残さない）。"""
    if not out_path:
        return
    out_path = Path(out_path)
    for p in (out_path, out_path.with_suffix(".json")):
        try:
            p.unlink(missing_ok=True)
        except OSError:
            pass


def cancel_generation():
    """実行中の生成を止める。止める対象があったらTrue。"""
    if not _gen_lock.locked():
        return False
    _gen_state["cancelled"].set()
    engine = _gen_state.get("engine")
    if engine == "comfyui":
        url = _gen_state.get("comfy_url") or comfy_find()
        if url:
            # 実行中は /interrupt、キュー待ちは /queue の削除で止める
            for path, payload in (
                    ("/interrupt", {}),
                    ("/queue", {"delete": [_gen_state["comfy_prompt_id"]]}
                     if _gen_state.get("comfy_prompt_id") else None)):
                if payload is None:
                    continue
                try:
                    req = urllib.request.Request(
                        url + path,
                        data=json.dumps(payload).encode("utf-8"),
                        method="POST",
                        headers={"Content-Type": "application/json"})
                    urllib.request.urlopen(req, timeout=10).read()
                except Exception:
                    pass
    elif engine == "anima":
        _engine.cancel_current()
        proc = _gen_state.get("proc")
        if proc is not None and proc.poll() is None:
            if IS_WINDOWS:
                # wsl.exeを止めてもWSL内のsd-cliは残ることがあるので先に止める
                try:
                    subprocess.run(
                        ["wsl.exe", "-d", WSL_DISTRO, "--", "bash", "-lc",
                         "pkill -f 'bin-lowmem/sd-cli'"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                        timeout=15)
                except (OSError, subprocess.TimeoutExpired):
                    pass
            try:
                proc.terminate()
            except OSError:
                pass
    return True


def build_sd_cli_args(prompt, size_key, seed, out_arg, ref_arg=None,
                      snap_strength=1.2, snap_mode="cs", adv=None,
                      refs=None, low_power=False):
    """sd-cliの引数リストを組み立てる。out_argは -o に渡す出力パス。

    adv（詳細設定）があればステップ数・サンプラー等を反映する。
    refs は [{arg: パス, role}] の参照リスト（旧 ref_arg も受ける）。
    sd-cliの --snapref-mode は cs|char のみで画風だけ（style）は
    未対応。シチュエーション（scene）は -i 下絵＋--strength 0.75。
    引数は sd-cli --help と anima-cpu WebUI jobs.py で確認したものだけ使う。
    """
    if refs is None:
        refs = ([{"arg": ref_arg, "role": snap_mode}] if ref_arg else [])
    if adv is None:
        adv = normalize_adv(None, "anima", size_key)
    first = hires_first_pass(adv)
    w, h = first if first else (adv["width"], adv["height"])
    cmd = [
        "bin-lowmem/sd-cli",
        "--diffusion-model", "anima-q4.gguf",
        "--llm", "qwen3-q4.gguf",
        "--vae", "vae.safetensors",
        "--taesd", "taew.safetensors",
        "--lora-model-dir", "loras",
        "--mmap", "--attn-type", "flash",
        "-p", effective_prompt(prompt, adv),
        "-W", str(w), "-H", str(h),
        "--steps", str(adv["steps"]),
    ]
    if adv.get("fast"):
        cmd += ["--fast"]
    elif first:
        cmd += ["--hires", "--hires-width", str(adv["width"]),
                "--hires-height", str(adv["height"]),
                "--hires-upscaler", adv["hires_upscaler"],
                "--hires-sigmas",
                ",".join(str(v) for v in hires_sigmas(adv))]
    char_refs = [r for r in refs if r["role"] in ("cs", "char")]
    scene_refs = [r for r in refs if r["role"] == "scene"]
    if char_refs:
        for r in char_refs:
            cmd += ["-r", r["arg"]]
        # --snapref-modeは全体で1つ。csが1枚でもあればcsで読む
        mode = "cs" if any(r["role"] == "cs" for r in char_refs) else "char"
        cmd += ["--snapref", SNAPREF_ADAPTER,
                "--snapref-strength", str(snap_strength),
                "--snapref-mode", mode]
    if scene_refs:
        cmd += ["-i", scene_refs[0]["arg"], "--strength", "0.75"]
    if low_power:
        # スレッド数を絞ってCPU負荷を下げる（時間は延びる）
        cmd += ["-t", "4"]
    cmd += [
        "--cfg-scale", str(adv["cfg"]),
        "--sampling-method", adv["sampler"],
        "--scheduler", adv["scheduler"],
    ]
    if adv["eta"] >= 0:
        cmd += ["--eta", str(adv["eta"])]
    if adv["flow_shift"]:
        cmd += ["--flow-shift", str(adv["flow_shift"])]
    if adv["sigmas"]:
        cmd += ["--sigmas", adv["sigmas"]]
    if adv["cache"] != "off":
        cmd += ["--cache-mode", adv["cache"]]
        if adv["cache"] != "spectrum":
            cmd += ["--cache-option", "threshold=0.2"]
    if adv["extra_args"]:
        cmd += ["--extra-sample-args", adv["extra_args"]]
    cmd += ["-s", str(seed), "-o", out_arg]
    return cmd


def build_command(prompt, size_key, seed, out_name, ref_name=None,
                  snap_strength=1.2, snap_mode="cs", adv=None,
                  refs=None, low_power=False):
    """sd-cli直接実行（Linux用）のコマンドを組み立てる。

    参照は refs フォルダ内のファイル名（~/anima基準で refs/<名前>）。
    """
    if refs is None and ref_name:
        refs = [{"name": ref_name, "role": snap_mode}]
    ref_args = [{"arg": f"refs/{r['name']}", "role": r["role"]}
                for r in (refs or [])]
    return build_sd_cli_args(prompt, size_key, seed, f"outputs/{out_name}",
                             snap_strength=snap_strength,
                             snap_mode=snap_mode, adv=adv,
                             refs=ref_args, low_power=low_power)


def windows_to_wsl_path(win_path):
    """WindowsパスをWSLの /mnt/<drive>/... 形式に変換する。

    例: C:\\Users\\<username>\\moko_image_app\\outputs\\x.png
        -> /mnt/c/Users/<username>/moko_image_app/outputs/x.png
    すでにPOSIX形式（/始まり）ならそのまま返す。
    """
    text = str(win_path).strip()
    if text.startswith("/"):
        return text
    m = re.match(r"^([A-Za-z]):[\\/]*(.*)$", text)
    if not m:
        raise ValueError(f"Windowsパスとして読めません: {win_path}")
    drive, rest = m.group(1).lower(), m.group(2).replace("\\", "/")
    return f"/mnt/{drive}/{rest}" if rest else f"/mnt/{drive}"


def build_wsl_sd_cli_command(prompt, size_key, seed, out_path,
                             ref_path=None, snap_strength=1.2,
                             snap_mode="cs", adv=None,
                             refs=None, low_power=False):
    """Windowsモード用: wsl.exe経由でWSL内sd-cliを実行するコマンド。

    out_pathはWindows側の出力パス（Pathか文字列）。-o には
    /mnt/<drive>/... 形式に変換して渡す。プロンプト等の文字列は
    shlex.quote でクォートし、シェル文字列へ生埋め込みしない。
    """
    out_wsl = windows_to_wsl_path(str(Path(out_path).resolve())
                                   if not isinstance(out_path, str)
                                   else out_path)
    if refs is None and ref_path:
        refs = [{"path": ref_path, "role": snap_mode}]
    ref_args = []
    for r in refs or []:
        rp = r["path"]
        ref_args.append({
            "arg": windows_to_wsl_path(
                str(Path(rp).resolve()) if not isinstance(rp, str) else rp),
            "role": r["role"]})
    args = build_sd_cli_args(prompt, size_key, seed, out_wsl,
                             snap_strength=snap_strength,
                             snap_mode=snap_mode, adv=adv,
                             refs=ref_args, low_power=low_power)
    if any(r["role"] in ("cs", "char") for r in ref_args):
        # 参照読み取りキャッシュ（~/anima/refs/cache、約220MB/枚）を使う
        inner = ("cd ~/anima && mkdir -p refs/cache && "
                 "exec env SD_SNAPREF_CACHE=refs/cache "
                 + " ".join(shlex.quote(a) for a in args))
    else:
        inner = "cd ~/anima && exec " + " ".join(shlex.quote(a) for a in args)
    return ["wsl.exe", "-d", WSL_DISTRO, "--", "bash", "-lc", inner]


# Windowsモードで存在確認するファイル（sd-serverは常駐しないので不要）
WSL_REQUIRED_FILES = [f for f in REQUIRED_FILES
                      if f != "bin-lowmem/sd-server"]
_wsl_status_cache = {"at": 0.0, "result": None}


def build_wsl_check_inner():
    """WSL内ファイル存在確認のbash文字列を組み立てる。

    forループ＋二重引用符＋$f変数の形は、Windowsのsubprocess引数変換
    →wsl.exe→bash の受け渡しで変数が空になり全NGになったため、
    変数・二重引用符・ループなしの明示形にする。出力は
    WSL_REQUIRED_FILES の順に OK0/NG0, OK1/NG1, ... と番号付き。
    ファイル名は固定リスト（英数字と -._/ のみ）なのでそのまま埋める。
    """
    parts = []
    for i, f in enumerate(WSL_REQUIRED_FILES):
        parts.append(f"test -f $HOME/anima/{f} && echo OK{i} || echo NG{i}")
    return "; ".join(parts)


def check_wsl_anima(timeout=20):
    """wsl.exe経由でWSL内 ~/anima のsd-cliとモデル存在を確認する。

    戻り値: {"checked": bool, "files": {相対パス: bool}, "error": str}
    結果は30秒キャッシュする（状態表示のたびにWSLを起こさないため）。
    """
    now = time.monotonic()
    if (_wsl_status_cache["result"] is not None
            and now - _wsl_status_cache["at"] < 30):
        return _wsl_status_cache["result"]
    files = {f: False for f in WSL_REQUIRED_FILES}
    result = {"checked": False, "files": files, "error": ""}
    inner = build_wsl_check_inner()
    try:
        proc = subprocess.run(
            ["wsl.exe", "-d", WSL_DISTRO, "--", "bash", "-lc", inner],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            text=True, encoding="utf-8", errors="replace",
            timeout=timeout)
        for token in (proc.stdout or "").split():
            m = re.fullmatch(r"(OK|NG)(\d+)", token)
            if m and int(m.group(2)) < len(WSL_REQUIRED_FILES):
                files[WSL_REQUIRED_FILES[int(m.group(2))]] = \
                    m.group(1) == "OK"
                result["checked"] = True
        if not result["checked"]:
            tail = "\n".join((proc.stdout or "").splitlines()[-5:])
            result["error"] = (f"WSL（{WSL_DISTRO}）の応答が読めませんでした"
                               + (f": {tail}" if tail else ""))
    except FileNotFoundError:
        result["error"] = "wsl.exe が見つかりません（WSL未導入の可能性）"
    except subprocess.TimeoutExpired:
        result["error"] = f"WSL（{WSL_DISTRO}）の確認がタイムアウトしました"
    except OSError as e:
        result["error"] = f"WSLの確認に失敗しました: {e}"
    _wsl_status_cache.update(at=now, result=result)
    return result


def build_server_command(sock_path, tmp_dir):
    """sd-server常駐の起動コマンド（anima-cpu WebUI engine.py と同じ形）。"""
    return [
        str(ANIMA_DIR / "bin-lowmem" / "sd-server"),
        "--listen-ip", str(sock_path),
        "--output-dir", str(tmp_dir),
        "--dgl-dir", str(tmp_dir),
        "--no-media-view",
        "--completed-ttl-seconds", "60",
        "--diffusion-model", "anima-q4.gguf",
        "--llm", "qwen3-q4.gguf",
        "--vae", "vae.safetensors",
        "--lora-model-dir", "loras",
        "--mmap", "--attn-type", "flash",
        "--taesd", "taew.safetensors",
    ]


def build_server_request(prompt, size_key, seed, adv=None):
    """sd-server /sdcpp/v1/img_gen のリクエストJSON（jobs.py request() と同じ形）。"""
    if adv is None:
        adv = normalize_adv(None, "anima", size_key)
    first = hires_first_pass(adv)
    w, h = first if first else (adv["width"], adv["height"])
    sample = {
        "sample_steps": adv["steps"],
        "sample_method": adv["sampler"],
        "scheduler": adv["scheduler"],
        "guidance": {"txt_cfg": adv["cfg"]},
    }
    if adv["eta"] >= 0:
        sample["eta"] = adv["eta"]
    if adv["flow_shift"]:
        sample["flow_shift"] = adv["flow_shift"]
    if adv["extra_args"]:
        sample["extra_sample_args"] = adv["extra_args"]
    if adv["sigmas"]:
        sample["custom_sigmas"] = [float(x) for x in adv["sigmas"].split(",")]
    req = {
        "prompt": effective_prompt(prompt, adv),
        "negative_prompt": "",
        "seed": seed,
        "batch_count": 1,
        "width": w,
        "height": h,
        "sample_params": sample,
        "preview": "none",
        "output_format": "png",
        "output_compression": 92,
        "embed_image_metadata": False,
        "lora": [],
    }
    if adv["cache"] != "off":
        req["cache_mode"] = adv["cache"]
        req["cache_option"] = ("threshold=0.2"
                               if adv["cache"] != "spectrum" else "")
    if adv.get("fast"):
        req["fast"] = True
        req["face_fix"] = True
    elif first:
        req["hires"] = {
            "enabled": True,
            "target_width": adv["width"],
            "target_height": adv["height"],
            "upscaler": adv["hires_upscaler"],
            "custom_sigmas": hires_sigmas(adv),
        }
    return req


class EngineError(Exception):
    pass


class SdServer:
    """sd-serverを子プロセスとして常駐管理する（初回生成時に起動）。"""

    def __init__(self):
        self.proc = None
        self._dir = None
        self._log_lines = []
        self.current_job_id = None

    @property
    def tmp_dir(self):
        if self._dir is None:
            self._dir = Path(tempfile.mkdtemp(prefix="mokoapp-"))
            os.chmod(self._dir, 0o700)
        return self._dir

    @property
    def sock_path(self):
        return self.tmp_dir / "engine.sock"

    @property
    def running(self):
        return self.proc is not None and self.proc.poll() is None

    def _drain_log(self):
        # ログでパイプが詰まらないよう読み捨てつつ最後の行だけ保持
        try:
            for raw in self.proc.stdout:
                line = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", raw).strip()
                if line and not line.startswith("|"):
                    self._log_lines.append(line)
                    del self._log_lines[:-50]
        except Exception:
            pass

    def reason(self, fallback):
        errors = [ln for ln in self._log_lines if ln.startswith("[E]")]
        return errors[-1] if errors else fallback

    def ensure(self):
        """sd-serverが動いていなければ起動し、応答するまで待つ。"""
        if self.running:
            return
        self.stop()
        cmd = build_server_command(self.sock_path, self.tmp_dir)
        self._log_lines = []
        self.proc = subprocess.Popen(
            cmd, cwd=str(ANIMA_DIR),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            text=True)
        threading.Thread(target=self._drain_log, daemon=True).start()
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                break
            if self.sock_path.exists():
                try:
                    status, _ = self.call("GET", "/sdcpp/v1/models/status")
                    if status == 200:
                        return
                except EngineError:
                    pass
            time.sleep(0.05)
        reason = self.reason("sd-serverを起動できませんでした")
        self.stop()
        raise EngineError(reason)

    def call(self, method, path, body=None):
        """Unixソケット越しのHTTP（engine.py call() と同じ形）。"""
        data = b"" if body is None else json.dumps(body).encode()
        try:
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
                s.settimeout(120)
                s.connect(str(self.sock_path))
                s.sendall(
                    (f"{method} {path} HTTP/1.1\r\nHost: localhost\r\n"
                     f"Connection: close\r\nContent-Type: application/json\r\n"
                     f"Content-Length: {len(data)}\r\n\r\n").encode() + data)
                chunks = []
                while True:
                    chunk = s.recv(65536)
                    if not chunk:
                        break
                    chunks.append(chunk)
        except OSError as e:
            raise EngineError(self.reason("sd-serverに接続できませんでした")) from e
        raw = b"".join(chunks)
        head, _, payload = raw.partition(b"\r\n\r\n")
        try:
            status = int(head.split(b" ", 2)[1])
        except (IndexError, ValueError) as e:
            raise EngineError(self.reason("sd-serverの応答が読めませんでした")) from e
        m = re.search(rb"content-length: *(\d+)", head, re.I)
        if m:
            payload = payload[: int(m.group(1))]
        return status, payload

    def draw(self, request, out_path):
        """1枚生成してPNGを out_path に書く。"""
        self.ensure()
        status, raw = self.call("POST", "/sdcpp/v1/img_gen", request)
        try:
            answer = json.loads(raw)
        except ValueError as e:
            raise EngineError(self.reason("sd-serverの応答が読めませんでした")) from e
        if status != 202 or "id" not in answer:
            raise EngineError(self.reason(
                str(answer.get("error") or answer.get("message") or status)))
        url = f"/sdcpp/v1/jobs/{answer['id']}"
        self.current_job_id = answer["id"]
        cancel_asked_at = None
        deadline = time.monotonic() + 1800
        while time.monotonic() < deadline:
            if not self.running:
                raise EngineError(self.reason(
                    "エンジンが途中で終了しました（メモリ不足の可能性があります）"))
            _status, raw = self.call("GET", url)
            try:
                job = json.loads(raw)
            except ValueError as e:
                raise EngineError(self.reason("sd-serverの応答が読めませんでした")) from e
            state = job.get("status")
            if _gen_state["cancelled"].is_set():
                if cancel_asked_at is None:
                    cancel_asked_at = time.monotonic()
                    self.cancel_current()
                elif time.monotonic() - cancel_asked_at > 2.0:
                    # キャンセルが効かない場合は常駐ごと止める
                    # （anima-cpu WebUI engine.py と同じ考え方）
                    self.stop()
                    raise GenCancelled("生成を中止しました")
            if state == "completed" and not _gen_state["cancelled"].is_set():
                b64 = job["result"]["images"][0]["b64_json"]
                out_path.write_bytes(base64.b64decode(b64))
                return
            if state == "failed":
                raise EngineError(
                    (job.get("error") or {}).get("message")
                    or self.reason("生成に失敗しました"))
            if state == "cancelled":
                raise GenCancelled("生成を中止しました")
            time.sleep(0.12)
        raise EngineError("生成がタイムアウトしました（30分）")

    def cancel_current(self):
        """実行中のsd-serverジョブへキャンセルを送る。"""
        job_id = self.current_job_id
        if job_id is None or not self.running:
            return
        try:
            self.call("POST", f"/sdcpp/v1/jobs/{job_id}/cancel", {})
        except EngineError:
            pass

    def stop(self):
        self.current_job_id = None
        proc, self.proc = self.proc, None
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=1.5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        if self._dir is not None:
            try:
                self.sock_path.unlink(missing_ok=True)
            except OSError:
                pass

    def close(self):
        self.stop()
        if self._dir is not None:
            shutil.rmtree(self._dir, ignore_errors=True)
            self._dir = None


_engine = SdServer()


def unique_out_name(seed, prefix="mokoapp"):
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base = f"{prefix}_{stamp}_{seed}"
    name = base + ".png"
    i = 2
    while (OUTPUTS_DIR / name).exists():
        name = f"{base}_{i}.png"
        i += 1
    return name


# ---- ComfyUI接続 ----
COMFY_DEFAULT_MODEL = "anima-aesthetic-v1.0.safetensors"
COMFY_CLIP = "qwen_3_06b_base.safetensors"
COMFY_VAE = "qwen_image_vae.safetensors"
COMFY_NEGATIVE = "worst quality, low quality, blurry, text, watermark"
_comfy_url_cache = None


class ComfyError(Exception):
    pass


def parse_default_gateway(route_text):
    """/proc/net/route の内容からデフォルトゲートウェイのIPを返す。

    Destination が 00000000 の行がデフォルトルート。Gateway は
    リトルエンディアンの16進表記（例: 0101A8C0 → 192.168.1.1）。
    複数ある場合は Metric が最小のものを選ぶ。なければNone。
    """
    best = None  # (metric, ip)
    for line in route_text.splitlines()[1:]:  # 1行目はヘッダ
        parts = line.split()
        if len(parts) < 8 or parts[1] != "00000000":
            continue
        gw_hex = parts[2]
        if len(gw_hex) != 8 or gw_hex == "00000000":
            continue
        try:
            octets = [int(gw_hex[i:i + 2], 16) for i in (6, 4, 2, 0)]
            metric = int(parts[6])
        except ValueError:
            continue
        ip = ".".join(str(o) for o in octets)
        if best is None or metric < best[0]:
            best = (metric, ip)
    return best[1] if best else None


def default_gateway_ip():
    """WSLのデフォルトゲートウェイIP（NAT方式ではWindowsホスト）。"""
    try:
        return parse_default_gateway(Path("/proc/net/route").read_text())
    except OSError:
        return None


def comfy_candidates():
    """接続先候補を優先順に返す。

    環境変数最優先、次にlocalhost、デフォルトゲートウェイ
    （NAT方式のWSLから見たWindowsホスト）、nameserverの順。
    """
    cands = []
    env_url = os.environ.get("COMFYUI_URL", "").strip().rstrip("/")
    if env_url:
        cands.append(env_url)
    cands.append("http://127.0.0.1:8188")
    if IS_WINDOWS:
        # Windowsモードはlocalhost直接接続のみ（ゲートウェイ探索は不要）
        seen, out = set(), []
        for c in cands:
            if c not in seen:
                seen.add(c)
                out.append(c)
        return out
    gateway = default_gateway_ip()
    if gateway:
        cands.append(f"http://{gateway}:8188")
    try:
        for line in Path("/etc/resolv.conf").read_text().splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[0] == "nameserver":
                cands.append(f"http://{parts[1]}:8188")
                break
    except OSError:
        pass
    # 重複を除いて順序維持
    seen, out = set(), []
    for c in cands:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


def comfy_probe(url, timeout=0.6):
    try:
        with urllib.request.urlopen(url + "/system_stats", timeout=timeout) as r:
            return r.status == 200
    except Exception:
        return False


def comfy_find():
    """応答するComfyUIのURLを返す。なければNone。見つかったURLはキャッシュ。"""
    global _comfy_url_cache
    if _comfy_url_cache and comfy_probe(_comfy_url_cache):
        return _comfy_url_cache
    _comfy_url_cache = None
    for url in comfy_candidates():
        if comfy_probe(url):
            _comfy_url_cache = url
            return url
    return None


def comfy_get_json(url, path, timeout=10):
    with urllib.request.urlopen(url + path, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def comfy_models():
    """UNETLoaderのモデル選択肢。取得失敗時は既定モデルのみ。"""
    url = comfy_find()
    if not url:
        return [COMFY_DEFAULT_MODEL], None
    try:
        info = comfy_get_json(url, "/object_info/UNETLoader")
        choices = info["UNETLoader"]["input"]["required"]["unet_name"][0]
        models = [str(c) for c in choices] or [COMFY_DEFAULT_MODEL]
        return models, url
    except Exception:
        return [COMFY_DEFAULT_MODEL], url



# ---- ComfyUI VRAM解放と先読み ----
# 解放は公式の POST /free（unload_models）。生成なしでモデルだけ
# 先読みする公式APIは無いため、先読みは最小のダミー実行
# （256×256・1ステップ・PreviewImage）で行い、履歴記録は消す。
# PreviewImageの画像はComfyUIのtempフォルダに残る。
_vram_state = {"freed": False, "preloading": False, "model": None,
               "error": ""}
_vram_lock = threading.Lock()


def comfy_post_json(url, path, payload, timeout=30):
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url + path, data=body,
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        text = r.read().decode("utf-8", "replace")
    return json.loads(text) if text.strip() else {}


def vram_status():
    with _vram_lock:
        state = dict(_vram_state)
    state["generating"] = _gen_lock.locked()
    return state


def comfy_free_vram(model=None):
    """ComfyUIのモデルを降ろしてVRAMを空ける。生成中は拒否する。"""
    if _gen_lock.locked():
        raise ComfyError("生成中はVRAMを解放できません。"
                         "生成が終わってから押してください")
    with _vram_lock:
        if _vram_state["preloading"]:
            raise ComfyError("モデルの先読み中です。"
                             "終わってから押してください")
    url = comfy_find()
    if not url:
        raise ComfyError("ComfyUIに接続できません。"
                         "起動してからもう一度押してください")
    try:
        comfy_post_json(url, "/free",
                        {"unload_models": True, "free_memory": True})
    except Exception as e:
        raise ComfyError(f"VRAM解放に失敗しました: {e}") from e
    with _vram_lock:
        _vram_state["freed"] = True
        _vram_state["error"] = ""
        if model:
            _vram_state["model"] = model
    print("ComfyUIのVRAMを解放しました（/free）")
    return url


def build_comfy_preload_workflow(model, seed):
    """モデル先読み用の最小ワークフロー（画像は保存しない）。"""
    return {
        "1": {"class_type": "UNETLoader",
              "inputs": {"unet_name": model, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader",
              "inputs": {"clip_name": COMFY_CLIP,
                         "type": "stable_diffusion", "device": "default"}},
        "3": {"class_type": "VAELoader",
              "inputs": {"vae_name": COMFY_VAE}},
        "4": {"class_type": "CLIPTextEncode",
              "inputs": {"text": "1girl", "clip": ["2", 0]}},
        "5": {"class_type": "CLIPTextEncode",
              "inputs": {"text": COMFY_NEGATIVE, "clip": ["2", 0]}},
        "6": {"class_type": "EmptyLatentImage",
              "inputs": {"width": 256, "height": 256, "batch_size": 1}},
        "7": {"class_type": "ModelSamplingAuraFlow",
              "inputs": {"model": ["1", 0], "shift": 3.0}},
        "8": {"class_type": "KSampler",
              "inputs": {"model": ["7", 0], "positive": ["4", 0],
                         "negative": ["5", 0], "latent_image": ["6", 0],
                         "seed": seed, "steps": 1, "cfg": 1.0,
                         "sampler_name": "euler", "scheduler": "simple",
                         "denoise": 1.0}},
        "9": {"class_type": "VAEDecode",
              "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
        "10": {"class_type": "PreviewImage",
               "inputs": {"images": ["9", 0]}},
    }


def _comfy_preload_worker(url, model):
    try:
        workflow = build_comfy_preload_workflow(
            model, seed=int(time.time()) % 1_000_000_000)
        answer = comfy_post_json(
            url, "/prompt",
            {"prompt": workflow, "client_id": str(uuid.uuid4())})
        prompt_id = answer.get("prompt_id")
        if not prompt_id:
            raise ComfyError(f"先読みの応答にprompt_idがありません: {answer}")
        deadline = time.monotonic() + 300
        while time.monotonic() < deadline:
            time.sleep(1.0)
            try:
                hist = comfy_get_json(url, f"/history/{prompt_id}",
                                      timeout=10)
            except Exception:
                continue
            entry = hist.get(prompt_id)
            if not entry:
                continue
            status = entry.get("status") or {}
            if status.get("status_str") == "error":
                raise ComfyError(
                    f"先読みでエラー: {status.get('messages') or []}")
            if status.get("completed") or entry.get("outputs"):
                try:
                    comfy_post_json(url, "/history",
                                    {"delete": [prompt_id]})
                except Exception:
                    pass
                with _vram_lock:
                    _vram_state["freed"] = False
                    _vram_state["error"] = ""
                print("ComfyUIモデルの先読みが終わりました")
                return
        raise ComfyError("先読みがタイムアウトしました（5分）")
    except Exception as e:
        with _vram_lock:
            _vram_state["error"] = str(e)
        print(f"ComfyUIモデルの先読みに失敗しました: {e}")
    finally:
        with _vram_lock:
            _vram_state["preloading"] = False


def comfy_start_preload(model=None):
    """解放済みならモデル先読みを背景で始める。"""
    with _vram_lock:
        if not _vram_state["freed"]:
            return {"started": False, "reason": "not_freed"}
        if _vram_state["preloading"]:
            return {"started": False, "reason": "preloading"}
        model = model or _vram_state["model"] or COMFY_DEFAULT_MODEL
    if _gen_lock.locked():
        # 生成自体がモデルを読み込むので先読みは不要
        with _vram_lock:
            _vram_state["freed"] = False
        return {"started": False, "reason": "generating"}
    if ".." in model or model.startswith(("/", "\\")):
        raise ComfyError("モデル名が不正です")
    url = comfy_find()
    if not url:
        raise ComfyError("ComfyUIに接続できません")
    with _vram_lock:
        if _vram_state["preloading"]:
            return {"started": False, "reason": "preloading"}
        _vram_state["preloading"] = True
        _vram_state["model"] = model
        _vram_state["error"] = ""
    threading.Thread(target=_comfy_preload_worker, args=(url, model),
                     daemon=True).start()
    print("ComfyUIモデルの先読みを開始しました")
    return {"started": True}


def build_comfy_workflow(prompt, size_key, seed, model, steps, cfg,
                         snap_ref=None, adv=None, snap_refs=None,
                         low_power=False):
    """Anima構成のAPI形式ワークフローJSONを組み立てる。

    adv（詳細設定）があれば幅×高さ・サンプラー・スケジューラー・
    Flow shift（ModelSamplingAuraFlowのshift）・品質タグを反映する。
    snap_refs は [{image: ComfyUI/input名, role, strength}]。
    役割: cs/char/style はSnapRef（1枚はAdvancedノード、複数は
    SnapRef (Mix) ノード SnapRefMixSockets）、scene は下絵
    （VAEEncodeした参照をlatentにし denoise 0.75）。
    参照ありで約0.5MP未満の指定は約0.5MPで描いて最後に縮小する
    （小サイズで参照に引っ張られて崩れる対策）。
    low_power ではVAEデコードをタイル方式にしてピーク負荷を下げる。
    """
    if adv is None:
        adv = normalize_adv({"steps": steps, "cfg": cfg}, "comfyui", size_key)
    if snap_refs is None:
        snap_refs = ([{"image": snap_ref["image"], "role": snap_ref.get("mode", "cs"),
                       "strength": snap_ref.get("strength", 1.2)}]
                     if snap_ref else [])
    snap = [r for r in snap_refs if r["role"] in ("cs", "char", "style")]
    scene = [r for r in snap_refs if r["role"] == "scene"]
    target_w, target_h = adv["width"], adv["height"]
    gen_w, gen_h, downscale = ref_gen_size(target_w, target_h,
                                           bool(snap or scene))
    # 約1.15MP超は一段階生成でノイズ化した実例があるため、
    # 約1MPで描いてLatent拡大＋仕上げ生成の二段階にする
    first = comfy_first_pass_size(gen_w, gen_h)
    latent_w, latent_h = first if first else (gen_w, gen_h)
    sampler_model = ["12", 0] if snap else ["7", 0]
    latent_in = ["6", 0]
    denoise = 1.0
    workflow = {
        "1": {"class_type": "UNETLoader",
              "inputs": {"unet_name": model, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader",
              "inputs": {"clip_name": COMFY_CLIP, "type": "stable_diffusion",
                         "device": "default"}},
        "3": {"class_type": "VAELoader",
              "inputs": {"vae_name": COMFY_VAE}},
        "4": {"class_type": "CLIPTextEncode",
              "inputs": {"text": effective_prompt(prompt, adv),
                         "clip": ["2", 0]}},
        "5": {"class_type": "CLIPTextEncode",
              "inputs": {"text": COMFY_NEGATIVE, "clip": ["2", 0]}},
        "6": {"class_type": "EmptyLatentImage",
              "inputs": {"width": latent_w, "height": latent_h,
                         "batch_size": 1}},
        "7": {"class_type": "ModelSamplingAuraFlow",
              "inputs": {"model": ["1", 0],
                         "shift": adv["flow_shift"] or 3.0}},
    }
    nid = 20
    def next_id():
        nonlocal nid
        nid += 1
        return str(nid)
    if scene:
        load_id, scale_id, enc_id = next_id(), next_id(), next_id()
        workflow[load_id] = {"class_type": "LoadImage",
                             "inputs": {"image": scene[0]["image"]}}
        workflow[scale_id] = {
            "class_type": "ImageScale",
            "inputs": {"image": [load_id, 0], "upscale_method": "lanczos",
                       "width": latent_w, "height": latent_h,
                       "crop": "center"}}
        workflow[enc_id] = {"class_type": "VAEEncode",
                            "inputs": {"pixels": [scale_id, 0],
                                       "vae": ["3", 0]}}
        latent_in = [enc_id, 0]
        denoise = 0.75
    workflow["8"] = {
        "class_type": "KSampler",
        "inputs": {"model": sampler_model, "positive": ["4", 0],
                   "negative": ["5", 0], "latent_image": latent_in,
                   "seed": seed, "steps": adv["steps"],
                   "cfg": adv["cfg"],
                   "sampler_name": adv["sampler"],
                   "scheduler": adv["scheduler"],
                   "denoise": denoise}}
    decode_in = ["13", 0] if first else ["8", 0]
    if low_power:
        workflow["9"] = {"class_type": "VAEDecodeTiled",
                         "inputs": {"samples": decode_in, "vae": ["3", 0],
                                    "tile_size": 512, "overlap": 64,
                                    "temporal_size": 64,
                                    "temporal_overlap": 8}}
    else:
        workflow["9"] = {"class_type": "VAEDecode",
                         "inputs": {"samples": decode_in, "vae": ["3", 0]}}
    save_in = ["9", 0]
    if downscale:
        ds_id = next_id()
        workflow[ds_id] = {
            "class_type": "ImageScale",
            "inputs": {"image": ["9", 0], "upscale_method": "lanczos",
                       "width": target_w, "height": target_h,
                       "crop": "disabled"}}
        save_in = [ds_id, 0]
    workflow["10"] = {"class_type": "SaveImage",
                      "inputs": {"images": save_in,
                                 "filename_prefix": "mokoapp/comfyui"}}
    if first:
        workflow["14"] = {
            "class_type": "LatentUpscale",
            "inputs": {"samples": ["8", 0], "upscale_method": "bilinear",
                       "width": gen_w, "height": gen_h,
                       "crop": "disabled"}}
        workflow["13"] = {
            "class_type": "KSampler",
            "inputs": {"model": sampler_model, "positive": ["4", 0],
                       "negative": ["5", 0], "latent_image": ["14", 0],
                       "seed": seed, "steps": max(10, adv["steps"] // 2),
                       "cfg": adv["cfg"],
                       "sampler_name": adv["sampler"],
                       "scheduler": adv["scheduler"],
                       "denoise": 0.45}}
    if len(snap) == 1:
        r = snap[0]
        workflow["11"] = {"class_type": "LoadImage",
                          "inputs": {"image": r["image"]}}
        # 参照の読み取り量は生成サイズに合わせる（小さい生成に
        # 1MP参照が相対的に大きすぎると崩れるため）。上限1.0
        ref_mp = min(1.0, max(0.25, gen_w * gen_h / 1_000_000))
        workflow["12"] = {
            "class_type": "SnapRef",
            "inputs": {
                "model": ["7", 0], "clip": ["2", 0], "vae": ["3", 0],
                "image": ["11", 0], "adapter": SNAPREF_ADAPTER,
                "mode": r["role"],
                "ref_in_uncond": False, "ref_megapixels": round(ref_mp, 3),
                "weight_1": float(r.get("strength", 1.2)),
                "fidelity": 1.0,
            }}
    elif snap:
        # 複数参照は SnapRef (Mix)。character_mode は公式の表示名
        chars = [r for r in snap if r["role"] in ("cs", "char")]
        styles = [r for r in snap if r["role"] == "style"]
        inputs = {"model": ["7", 0], "clip": ["2", 0], "vae": ["3", 0],
                  "adapter": SNAPREF_ADAPTER,
                  # character_modeはキャラ側全体で1つ。csがあれば
                  # Character & Style で読み取る（公式Mixの仕様）
                  "character_mode": ("Character & Style"
                                     if any(r["role"] == "cs" for r in chars)
                                     else "Character"),
                  "character_strength": float(
                      chars[0].get("strength", 1.2)) if chars else 1.0,
                  "style_strength": float(
                      styles[0].get("strength", 1.2)) if styles else 1.0,
                  "fidelity": 1.0, "two_characters": False}
        for key, group in (("character", chars), ("style", styles)):
            for i, r in enumerate(group[:2]):
                load_id = next_id()
                workflow[load_id] = {"class_type": "LoadImage",
                                     "inputs": {"image": r["image"]}}
                inputs[key if i == 0 else f"{key}_2"] = [load_id, 0]
        workflow["12"] = {"class_type": "SnapRefMixSockets",
                          "inputs": inputs}
    return workflow

def comfy_upload_image(url, path):
    """参照画像をComfyUI/inputへアップロードし、LoadImage用の名前を返す。

    POST /upload/image（multipart、field名 image、type=input）。
    戻り値は "ファイル名" または "サブフォルダ/ファイル名"。
    """
    boundary = "----mokoapp" + uuid.uuid4().hex
    ctype = {".png": "image/png", ".jpg": "image/jpeg",
             ".jpeg": "image/jpeg", ".webp": "image/webp"}.get(
                 path.suffix.lower(), "application/octet-stream")
    head = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image"; '
        f'filename="{path.name}"\r\n'
        f"Content-Type: {ctype}\r\n\r\n").encode("utf-8")
    tail = (
        f"\r\n--{boundary}\r\n"
        'Content-Disposition: form-data; name="type"\r\n\r\n'
        "input"
        f"\r\n--{boundary}\r\n"
        'Content-Disposition: form-data; name="overwrite"\r\n\r\n'
        "true"
        f"\r\n--{boundary}--\r\n").encode("utf-8")
    body = head + path.read_bytes() + tail
    req = urllib.request.Request(
        url + "/upload/image", data=body, method="POST",
        headers={"Content-Type":
                 f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            answer = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        raise ComfyError(
            f"参照画像のアップロードに失敗しました: {detail}") from e
    except Exception as e:
        raise ComfyError(f"参照画像のアップロードに失敗しました: {e}") from e
    name = answer.get("name") or path.name
    subfolder = answer.get("subfolder") or ""
    return f"{subfolder}/{name}" if subfolder else name


def _comfy_delete_saved_files(images):
    """ComfyUI側に保存された生成ファイルを、場所が分かる範囲で消す。

    ComfyUIのAPIにはファイル削除が無いため、Windowsで起動用batの
    場所から出力フォルダ（<ComfyUI>\\output）を推定できる場合だけ
    直接削除する。MOKOAPP_COMFY_OUTPUT_DIR で明示指定もできる。
    """
    roots = []
    env_dir = os.environ.get("MOKOAPP_COMFY_OUTPUT_DIR", "").strip()
    if env_dir:
        roots.append(Path(env_dir))
    if IS_WINDOWS:
        roots.append(Path(COMFY_BAT).parent / "ComfyUI" / "output")
    for img in images or []:
        filename = Path(str(img.get("filename", ""))).name
        subfolder = str(img.get("subfolder", "") or "")
        if not filename or img.get("type", "output") != "output":
            continue
        for root in roots:
            try:
                target = (root / subfolder / filename).resolve()
                if target.parent == (root / subfolder).resolve() \
                        or (root.resolve() in target.parents):
                    target.unlink(missing_ok=True)
            except OSError:
                pass


def comfy_cleanup_cancelled(url, prompt_id, out_path):
    """中止したComfyUI生成の残りを片付ける。

    中止と同時にSaveImageまで進んでいた場合に備え、履歴を少しだけ
    見て、保存されたファイルと履歴記録を消す。こちら側の中間
    ファイル（out_pathと設定JSON）も完全削除し、履歴に出さない。
    """
    purge_output_file(out_path)
    if not url or not prompt_id:
        return
    # 中止APIより後に送信されていた場合に備え、ここでも止める
    for path, payload in (("/interrupt", {}),
                          ("/queue", {"delete": [prompt_id]})):
        try:
            req = urllib.request.Request(
                url + path, data=json.dumps(payload).encode("utf-8"),
                method="POST",
                headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=10).read()
        except Exception:
            pass
    deadline = time.monotonic() + 3.0
    while True:
        try:
            hist = comfy_get_json(url, f"/history/{prompt_id}", timeout=5)
        except Exception:
            hist = {}
        entry = hist.get(prompt_id) or {}
        images = []
        for node_out in (entry.get("outputs") or {}).values():
            images += node_out.get("images") or []
        if images:
            _comfy_delete_saved_files(images)
            break
        status = entry.get("status") or {}
        if status.get("completed") or status.get("status_str") == "error":
            break
        if time.monotonic() >= deadline:
            break
        time.sleep(0.3)
    # ComfyUI側の履歴記録も消す（ファイル削除APIは無いので記録のみ）
    try:
        req = urllib.request.Request(
            url + "/history",
            data=json.dumps({"delete": [prompt_id]}).encode("utf-8"),
            method="POST",
            headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10).read()
    except Exception:
        pass
    purge_output_file(out_path)


def comfy_generate(prompt, size_key, seed, model, steps, cfg, out_path,
                   snap_ref_path=None, snap_strength=1.2, snap_mode="cs",
                   adv=None, snap_refs=None, low_power=False):
    """ComfyUIで1枚生成してPNGを out_path に保存する。"""
    url = comfy_find()
    if not url:
        raise ComfyError(
            "ComfyUIに接続できません。Windows側で run_amd_gpu.bat を"
            "起動してから、もう一度生成してください"
            "（接続先候補: " + ", ".join(comfy_candidates()) + "）")
    _gen_state["comfy_url"] = url
    if snap_refs is None and snap_ref_path:
        snap_refs = [{"path": snap_ref_path, "role": snap_mode}]
    uploaded = [{"image": comfy_upload_image(url, r["path"]),
                 "role": r["role"], "strength": snap_strength}
                for r in (snap_refs or [])]
    workflow = build_comfy_workflow(prompt, size_key, seed, model, steps,
                                    cfg, snap_refs=uploaded, adv=adv,
                                    low_power=low_power)
    body = json.dumps({"prompt": workflow,
                       "client_id": str(uuid.uuid4())}).encode("utf-8")
    req = urllib.request.Request(
        url + "/prompt", data=body,
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            answer = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        raise ComfyError(f"ComfyUIが生成を受け付けませんでした: {detail}") from e
    except Exception as e:
        raise ComfyError(f"ComfyUIへの送信に失敗しました: {e}") from e
    prompt_id = answer.get("prompt_id")
    if not prompt_id:
        raise ComfyError(f"ComfyUIの応答にprompt_idがありません: {answer}")
    _gen_state["comfy_url"] = url
    _gen_state["comfy_prompt_id"] = prompt_id
    deadline = time.monotonic() + 600
    while time.monotonic() < deadline:
        if _gen_state["cancelled"].is_set():
            comfy_cleanup_cancelled(url, prompt_id, out_path)
            raise GenCancelled("生成を中止しました")
        time.sleep(1.0)
        try:
            hist = comfy_get_json(url, f"/history/{prompt_id}", timeout=10)
        except Exception:
            continue
        entry = hist.get(prompt_id)
        if not entry:
            continue
        status = entry.get("status") or {}
        if _gen_state["cancelled"].is_set():
            comfy_cleanup_cancelled(url, prompt_id, out_path)
            raise GenCancelled("生成を中止しました")
        if status.get("status_str") == "error":
            msgs = status.get("messages") or []
            raise ComfyError(f"ComfyUIで生成エラー: {msgs}")
        images = []
        for node_out in (entry.get("outputs") or {}).values():
            images += node_out.get("images") or []
        if images:
            img = images[0]
            q = urlencode({"filename": img.get("filename", ""),
                           "subfolder": img.get("subfolder", ""),
                           "type": img.get("type", "output")})
            try:
                with urllib.request.urlopen(url + "/view?" + q, timeout=60) as r:
                    out_path.write_bytes(r.read())
            except Exception as e:
                raise ComfyError(f"生成画像の取得に失敗しました: {e}") from e
            if _gen_state["cancelled"].is_set():
                # 取得と同時に中止されていたら、履歴に残さず消す
                comfy_cleanup_cancelled(url, prompt_id, out_path)
                raise GenCancelled("生成を中止しました")
            return url
        if status.get("completed"):
            raise ComfyError("ComfyUIの生成は完了しましたが、画像出力がありません")
    raise ComfyError("ComfyUI生成がタイムアウトしました（10分）")


def parse_multipart(body, content_type):
    """multipart/form-data を標準ライブラリだけで読む。

    戻り値: {field名: {"filename": str|None, "data": bytes}}
    """
    m = re.search(r"boundary=([^;]+)", content_type or "")
    if not m:
        return {}
    boundary = m.group(1).strip().strip('"').encode("utf-8")
    fields = {}
    for part in body.split(b"--" + boundary):
        if part in (b"", b"--", b"--\r\n", b"\r\n"):
            continue
        if part.startswith(b"\r\n"):
            part = part[2:]
        if part.endswith(b"\r\n"):
            part = part[:-2]
        head, sep, data = part.partition(b"\r\n\r\n")
        if not sep:
            continue
        head_text = head.decode("utf-8", "replace")
        name_m = re.search(r'name="([^"]+)"', head_text)
        if not name_m:
            continue
        file_m = re.search(r'filename="([^"]*)"', head_text)
        fields[name_m.group(1)] = {
            "filename": file_m.group(1) if file_m else None,
            "data": data,
        }
    return fields


def save_ref_image(filename, data):
    """参照画像を refs フォルダへ保存してファイル名を返す。

    拡張子チェックとサイズ上限あり。保存名は日時ベースで新規生成する
    （元のファイル名は使わない＝パストラバーサル防止）。
    """
    ext = Path(filename or "").suffix.lower()
    if ext not in REF_EXTS:
        raise ValueError("参照画像は png / jpg / jpeg / webp だけ使えます")
    if not data:
        raise ValueError("参照画像が空です")
    if len(data) > REF_MAX_BYTES:
        raise ValueError("参照画像が大きすぎます（上限20MB）")
    REFS_DIR.mkdir(parents=True, exist_ok=True)
    # 同じ画像を何度選んでも参照履歴が増殖しないよう、内容で重複排除する
    digest = hashlib.sha256(data).hexdigest()
    for existing in REFS_DIR.iterdir():
        if (existing.is_file() and existing.suffix.lower() == ext
                and existing.stat().st_size == len(data)
                and hashlib.sha256(existing.read_bytes()).hexdigest() == digest):
            existing.touch()
            return existing.name
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"ref_{stamp}{ext}"
    i = 2
    while (REFS_DIR / name).exists():
        name = f"ref_{stamp}_{i}{ext}"
        i += 1
    (REFS_DIR / name).write_bytes(data)
    return name


def resolve_ref(name):
    """refs フォルダ内の参照画像パスを返す。なければNone。"""
    if not name or "/" in name or "\\" in name or name in (".", ".."):
        return None
    if Path(name).suffix.lower() not in REF_EXTS:
        return None
    p = (REFS_DIR / name).resolve()
    if p.parent != REFS_DIR.resolve() or not p.is_file():
        return None
    return p


def list_ref_history(limit=60):
    """以前使った参照画像（refsフォルダ内）を新しい順に返す。"""
    if not REFS_DIR.is_dir():
        return []
    files = sorted(
        (p for p in REFS_DIR.iterdir()
         if p.is_file() and p.suffix.lower() in REF_EXTS),
        key=lambda p: p.stat().st_mtime, reverse=True)[:limit]
    return [{"name": p.name, "url": f"/refs/{p.name}",
             "mtime": p.stat().st_mtime} for p in files]


def ref_from_output(name):
    """生成履歴（outputs）の画像を参照画像としてrefsへ取り込む。"""
    if not name or "/" in name or "\\" in name or name in (".", ".."):
        raise ValueError("bad path")
    src = (OUTPUTS_DIR / name).resolve()
    if src.parent != OUTPUTS_DIR.resolve() or not src.is_file():
        raise ValueError("描いた絵が見つかりません")
    if src.suffix.lower() not in REF_EXTS:
        raise ValueError("参照画像は png / jpg / jpeg / webp だけ使えます")
    return save_ref_image(src.name, src.read_bytes())


def minimized_startupinfo():
    """Windowsで新しいコンソールを最小化で開くためのSTARTUPINFO。

    Windows以外ではNoneを返す（Popenのstartupinfo=Noneは無指定と同じ）。
    SW_SHOWMINNOACTIVE (7) は、最小化したままアクティブ化しない。
    """
    if not IS_WINDOWS:
        return None
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= getattr(subprocess, "STARTF_USESHOWWINDOW", 1)
    startupinfo.wShowWindow = 7  # SW_SHOWMINNOACTIVE
    return startupinfo


def maybe_autostart_comfy():
    """WindowsモードでComfyUI未起動なら run_amd_gpu.bat を自動起動する。"""
    if not IS_WINDOWS or DRY_RUN:
        return
    if os.environ.get("MOKOAPP_NO_AUTOSTART") == "1":
        return
    if comfy_find():
        print("ComfyUIは起動済みです")
        return
    bat = Path(COMFY_BAT)
    if not bat.is_file():
        print(f"ComfyUIの起動ファイルが見つかりません: {bat}"
              "（手動で起動してください）")
        return
    try:
        _comfy_log = open(Path(__file__).resolve().parent / "comfy_autostart.log", "ab")
        _autostarted_procs["comfy"] = subprocess.Popen(
            [str(bat)], cwd=str(bat.parent),
            stdout=_comfy_log, stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        print(f"ComfyUIを自動起動しました: {bat}"
              "（最小化した黒い画面は開いたままにしてください）")
    except OSError as e:
        print(f"ComfyUIの自動起動に失敗しました: {e}"
              "（手動で起動してください）")


def maybe_autostart_llama():
    """Windowsモードでllama-server未起動なら自動起動する。"""
    global _llama_autostarted_at
    if not IS_WINDOWS or DRY_RUN:
        return
    if os.environ.get("MOKOAPP_NO_LLAMA_AUTOSTART") == "1":
        return
    if llama_health() in ("connected", "loading"):
        print("翻訳モデル（llama-server）は起動済みです")
        return
    exe = find_llama_exe()
    if not exe:
        print("翻訳モデル未導入：winget install llama.cpp で導入すると"
              "自動起動します")
        return
    port = urlparse(LLAMA_URL).port or 8766
    try:
        _llama_log = open(Path(__file__).resolve().parent / "llama_autostart.log", "ab")
        _autostarted_procs["llama"] = subprocess.Popen(
            [exe, "-hf", LLAMA_MODEL_HF,
             "--host", "127.0.0.1", "--port", str(port),
             "-ngl", "99", "-c", "2048"],
            stdout=_llama_log, stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        _llama_autostarted_at = time.monotonic()
        print(f"翻訳モデル（llama-server）を自動起動しました: {exe}"
              "（初回はモデル約1.8GBのダウンロードがあります。"
              "最小化した黒い画面は開いたままにしてください）")
    except OSError as e:
        print(f"翻訳モデルの自動起動に失敗しました: {e}")


# ---- 閉じるボタン（タブとターミナル類を閉じる） ----

def _kill_pid_tree(pid):
    """PIDのプロセスツリーを終了する。成功したらTrue。"""
    if not pid or pid == os.getpid():
        return False
    if IS_WINDOWS:
        try:
            proc = subprocess.run(
                ["taskkill", "/PID", str(pid), "/T", "/F"],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                text=True, encoding="utf-8", errors="replace", timeout=15)
            return proc.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            return False
    try:
        os.kill(pid, signal.SIGTERM)
        return True
    except OSError:
        return False


def _listener_pids_windows(port):
    """Windowsで指定ポートを待ち受けているプロセスのPID一覧。

    手動起動されたComfyUI／llama-serverを特定するために使う。
    特定できない場合は空リスト。
    """
    if not IS_WINDOWS or not port:
        return []
    script = ("(Get-NetTCPConnection -LocalPort %d -State Listen "
              "-ErrorAction SilentlyContinue | "
              "Select-Object -ExpandProperty OwningProcess) -join ','"
              % int(port))
    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive",
             "-Command", script],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            text=True, encoding="utf-8", errors="replace", timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return []
    pids = []
    for token in re.split(r"[^0-9]+", proc.stdout or ""):
        if token:
            pid = int(token)
            if pid > 0 and pid != os.getpid() and pid not in pids:
                pids.append(pid)
    return pids


def _terminate_service(name, label, port, connected):
    """ComfyUI／翻訳モデルのプロセスを終了し、結果を辞書で返す。

    このアプリが自動起動したものはその子プロセスを確実に終了する。
    手動起動分は、Windowsで待ち受けポートから特定できる範囲で終了し、
    特定できない場合はその旨を返す。
    """
    proc = _autostarted_procs.get(name)
    if proc is not None and proc.poll() is None:
        ok = _kill_pid_tree(proc.pid)
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            ok = False
        _autostarted_procs[name] = None
        return {"name": name, "label": label,
                "action": "autostarted_killed" if ok else "failed",
                "detail": ("自動起動したプロセスを終了しました" if ok
                           else "自動起動したプロセスを終了できませんでした")}
    _autostarted_procs[name] = None
    if not connected:
        return {"name": name, "label": label, "action": "not_running",
                "detail": "起動していませんでした"}
    if IS_WINDOWS and port:
        pids = _listener_pids_windows(port)
        if pids:
            killed = [pid for pid in pids if _kill_pid_tree(pid)]
            if killed:
                return {"name": name, "label": label,
                        "action": "manual_killed",
                        "detail": ("手動起動分をポート%dから特定して"
                                   "終了しました" % port)}
            return {"name": name, "label": label, "action": "failed",
                    "detail": "手動起動分を特定しましたが終了できませんでした"}
    return {"name": name, "label": label, "action": "could_not_identify",
            "detail": ("起動していますが、この環境ではプロセスを特定"
                       "できないため終了できませんでした。"
                       "ターミナルを手動で閉じてください")}


def shutdown_services():
    """ComfyUI／翻訳モデル／常駐sd-serverを終了し、結果一覧を返す。"""
    comfy_url = comfy_find()
    comfy_port = urlparse(comfy_url).port if comfy_url else 8188
    llama_port = urlparse(LLAMA_URL).port or 8766
    results = [
        _terminate_service("comfy", "ComfyUI", comfy_port,
                           comfy_url is not None),
        _terminate_service("llama", "翻訳モデル", llama_port,
                           llama_health() in ("connected", "loading")),
    ]
    try:
        _engine.close()   # Linux/WSLモードの常駐sd-server
    except Exception as e:
        print(f"常駐sd-serverの終了に失敗しました: {e!r}")
    for r in results:
        if r.get("action") in ("failed", "could_not_identify"):
            print(f"終了できませんでした: {r.get('label')}: "
                  f"{r.get('detail')}")
    return results


def schedule_self_shutdown():
    """応答を返した後にWebアプリサーバー自体を終了する。"""
    def _run():
        time.sleep(0.4)
        server = _http_server
        if server is not None:
            try:
                server.shutdown()
            except Exception as e:
                print(f"Webアプリサーバーの終了に失敗しました: {e!r}")
            try:
                server.server_close()
            except Exception as e:
                print(f"Webアプリサーバーの後始末に失敗しました: {e!r}")
        # main側の終了処理が何かで止まっても、窓を残さない
        time.sleep(1.5)
        os._exit(0)
    threading.Thread(target=_run, daemon=True).start()


# ---- ハートビート（タブを閉じたら終了する） ----
# 主方式：pagehide時に閉鎖信号（/api/tab-close）を受け、短い猶予
# （既定5秒）後に全終了する。タブIDはsessionStorageに保持するので
# リロードしても同じIDになる。終了を取り消すのは、リロード／
# 再表示で新しいページの登録が猶予内に来た時だけ。閉じたページ
# 自身から遅れて届く通常の生存信号では取り消さず、取り消し表示も
# 出さない（v0.9.9では表示だけ出て実際は終了していた）。
# 複数タブでは全タブが閉じた時だけ終了する。
# 保険：ハートビート（生存信号）が一定時間途絶えた場合も終了する。
# 生存信号はページ側タイマーとWeb Workerの両方から3秒ごとに送る。
# 12秒（4回分）途絶えたタブ記録は、非表示タブ用の長い猶予を
# 適用せず「閉じられた」として掃除する。リロードのたびに新しい
# タブIDが増えて古いIDが残ると、最後のタブを閉じても「他のタブが
# 開いている」と判定されて終了しなかったため（v0.9.8までの問題。
# 約1分で消えたのは古いIDの期限切れと一致する）。
# MOKOAPP_NO_HEARTBEAT_SHUTDOWN=1 で無効化、
# MOKOAPP_HEARTBEAT_TIMEOUT_SEC でスリープ復帰時の猶予、
# MOKOAPP_HEARTBEAT_STALE_SEC で古いタブ記録の掃除までの時間、
# MOKOAPP_TAB_CLOSE_GRACE_SEC で閉鎖猶予を変更できる。
try:
    HEARTBEAT_TIMEOUT_SEC = max(
        2.0, float(os.environ.get("MOKOAPP_HEARTBEAT_TIMEOUT_SEC", "15")))
except ValueError:
    HEARTBEAT_TIMEOUT_SEC = 15.0
try:
    HEARTBEAT_STALE_SEC = max(
        6.0, float(os.environ.get("MOKOAPP_HEARTBEAT_STALE_SEC", "12")))
except ValueError:
    HEARTBEAT_STALE_SEC = 12.0
try:
    TAB_CLOSE_GRACE_SEC = max(
        0.5, float(os.environ.get("MOKOAPP_TAB_CLOSE_GRACE_SEC", "5")))
except ValueError:
    TAB_CLOSE_GRACE_SEC = 5.0
# sendBeaconはカスタムヘッダを付けられないため、ページに埋め込んだ
# トークンで閉鎖信号の正当性を確認する（他サイトからの誤爆防止）。
TAB_CLOSE_TOKEN = secrets.token_hex(16)
_heartbeat_lock = threading.Lock()
# tab_id -> [最終信号時刻 monotonic, 非表示タブか, 閉鎖信号時刻 or None,
#            ページID（ページ読み込みごとに変わる）]
_heartbeat_tabs = {}
_heartbeat_seen = False       # 一度でも信号を受けたら監視開始
_heartbeat_shutdown_started = False


def _prune_stale_tabs_locked(now, keep_tab_id=None):
    """古いタブ記録を掃除する（_heartbeat_lock保持中に呼ぶ）。

    生存信号が HEARTBEAT_STALE_SEC（既定12秒）途絶えたタブは、
    非表示かどうかに関係なく閉じられたものとして数えない。
    閉鎖猶予を過ぎたタブも消す。掃除した件数を返す。
    """
    stale = [
        tab_id
        for tab_id, (at, _hidden, closed_at, _page) in _heartbeat_tabs.items()
        if tab_id != keep_tab_id and (
            (closed_at is not None
             and now - closed_at >= TAB_CLOSE_GRACE_SEC)
            or (closed_at is None and now - at > HEARTBEAT_STALE_SEC))
    ]
    for tab_id in stale:
        del _heartbeat_tabs[tab_id]
    return len(stale)


def record_heartbeat(tab_id, hidden=False, page_id=None,
                     register=False, register_kind=None):
    """画面からの生存信号／ページ登録を記録する。

    終了予定を取り消すのは、新しいページが開かれた時だけ：
    リロード／再表示のページ登録（register=True）が来た場合と、
    同じタブで閉じたページとは別のページIDの信号が来た場合。
    閉じたページ自身から遅れて届く通常の生存信号では取り消さず、
    取り消し表示も出さない。「終了を取り消しました」は、実際に
    終了予定があった（全タブ閉鎖済みだった）時だけ表示する。
    終了を取り消したら True を返す。
    """
    global _heartbeat_seen
    tab_id = str(tab_id or "")[:64] or "default"
    page_id = str(page_id or "")[:64] or None
    now = time.monotonic()
    cancelled = False
    with _heartbeat_lock:
        removed = _prune_stale_tabs_locked(now, keep_tab_id=tab_id)
        # 全タブが閉鎖済みなら終了予定が立っている
        pending = bool(_heartbeat_tabs) and all(
            entry[2] is not None for entry in _heartbeat_tabs.values())
        entry = _heartbeat_tabs.get(tab_id)
        if entry is not None and entry[2] is not None:
            same_page = bool(page_id and entry[3]
                             and page_id == entry[3])
            new_page = bool(page_id and entry[3]
                            and page_id != entry[3])
            # 再表示（bfcache復帰）は同じページでも取り消す。
            # 読み込み時の登録が閉じたページ自身のものなら、
            # 遅れて届いた登録として無視する。
            can_cancel = new_page or (
                register and (not same_page
                              or register_kind == "pageshow"))
            if not can_cancel:
                # 閉じたページの遅延信号。記録はそのままにして、
                # 猶予後に予定通り終了させる
                if removed:
                    print(f"古いタブ記録{removed}件を掃除しました",
                          flush=True)
                return False
            cancelled = pending
        elif entry is None and pending and not register:
            # 終了予定中に、登録なしで知らないタブの生存信号が
            # 遅れて届いても取り消さない（新しいページなら
            # 登録信号が来る）
            if removed:
                print(f"古いタブ記録{removed}件を掃除しました",
                      flush=True)
            return False
        elif entry is None and pending and register:
            cancelled = True
        _heartbeat_tabs[tab_id] = [
            now, bool(hidden), None,
            page_id or (entry[3] if entry is not None else None)]
        _heartbeat_seen = True
    if removed:
        print(f"古いタブ記録{removed}件を掃除しました", flush=True)
    if cancelled:
        print("新しいページが開かれたため終了を取り消しました",
              flush=True)
    return cancelled


def record_tab_close(tab_id, page_id=None):
    """pagehide時の閉鎖信号を記録する。猶予後に全終了する。

    残っている（閉鎖信号を受けていない）タブ数を返す。判定結果は
    コンソールにも出し、終了しない場合に理由が分かるようにする。
    """
    global _heartbeat_seen
    tab_id = str(tab_id or "")[:64] or "default"
    page_id = str(page_id or "")[:64] or None
    now = time.monotonic()
    with _heartbeat_lock:
        removed = _prune_stale_tabs_locked(now, keep_tab_id=tab_id)
        entry = _heartbeat_tabs.get(tab_id)
        if entry is None:
            _heartbeat_tabs[tab_id] = [now, False, now, page_id]
        elif entry[2] is None:
            entry[2] = now
            if page_id:
                entry[3] = page_id
        _heartbeat_seen = True
        remaining = sum(
            1 for other_id, (_at, _hidden, closed_at, _page)
            in _heartbeat_tabs.items()
            if other_id != tab_id and closed_at is None)
    if removed:
        print(f"古いタブ記録{removed}件を掃除しました", flush=True)
    if remaining:
        print(f"タブが閉じられました（残りタブ数 {remaining}）。"
              "他のタブが開いているため終了しません", flush=True)
    else:
        print(f"タブが閉じられました（残りタブ数 0）。"
              f"約{TAB_CLOSE_GRACE_SEC:g}秒後に終了します", flush=True)
    return remaining


def _heartbeat_expired(now=None):
    """全タブが閉じた／信号が途絶えたと判断できるか。

    閉鎖信号を受けたタブは TAB_CLOSE_GRACE_SEC 経過で閉じた扱い。
    生存信号が HEARTBEAT_STALE_SEC（既定12秒）途絶えたタブも、
    非表示かどうかに関係なく閉じられた扱いで掃除する。
    生きているタブが1つでもあれば終了しない。
    """
    now = time.monotonic() if now is None else now
    with _heartbeat_lock:
        if not _heartbeat_seen or _heartbeat_shutdown_started:
            return False
        _prune_stale_tabs_locked(now)
        return not _heartbeat_tabs


def start_heartbeat_monitor():
    """タブ閉鎖を監視し、全タブが閉じたら全終了するスレッドを始める。"""
    if os.environ.get("MOKOAPP_NO_HEARTBEAT_SHUTDOWN") == "1":
        return None

    def _run():
        global _heartbeat_shutdown_started
        last_tick = time.monotonic()
        grace_until = 0.0
        while True:
            time.sleep(0.5)
            now = time.monotonic()
            if now - last_tick > HEARTBEAT_TIMEOUT_SEC:
                # PCスリープ等で監視自体が止まっていた場合は、
                # 復帰直後に誤って終了しないよう猶予を置く
                grace_until = now + HEARTBEAT_TIMEOUT_SEC
            last_tick = now
            if now < grace_until:
                continue
            if _heartbeat_expired(now):
                with _heartbeat_lock:
                    if _heartbeat_shutdown_started:
                        return
                    _heartbeat_shutdown_started = True
                print("タブが閉じられたため終了します"
                      "（ComfyUI・翻訳モデルも終了）", flush=True)
                try:
                    shutdown_services()
                except Exception as e:
                    print(f"サービス終了処理に失敗しました: {e!r}",
                          flush=True)
                schedule_self_shutdown()
                return

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
    return thread


# ---- 生成設定サイドカー（画像と一緒に保存） ----
OUTPUT_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def resolve_output(name):
    """outputs内の画像ファイルだけを返す（path traversal対策）。"""
    if not name or "/" in name or "\\" in name or name in (".", ".."):
        return None
    if Path(name).suffix.lower() not in OUTPUT_EXTS:
        return None
    p = (OUTPUTS_DIR / name).resolve()
    if p.parent != OUTPUTS_DIR.resolve():
        return None
    return p


def sidecar_path(image_name):
    return OUTPUTS_DIR / (Path(image_name).stem + ".json")


def save_sidecar(image_name, settings):
    try:
        OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
        sidecar_path(image_name).write_text(
            json.dumps(settings, ensure_ascii=False, indent=1),
            encoding="utf-8")
    except OSError:
        pass  # 設定保存に失敗しても生成自体は成功扱いにする


def load_sidecar(image_name):
    p = sidecar_path(image_name)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


# ---- 削除のアンドゥ（outputs/.trash へ移動して復元できるようにする） ----
TRASH_DIR = OUTPUTS_DIR / ".trash"
TRASH_RETENTION_DAYS = 30
_trash_lock = threading.Lock()


def _trash_manifest_path():
    return TRASH_DIR / "undo.json"


def _load_trash_entries():
    """削除記録（古い→新しい）。各要素は {"name", "deleted_at"}。

    旧形式（名前だけのリスト）も読める。その場合の削除日時は
    ゴミ箱内ファイルの更新日時で代用する。実在しないものは除く。
    """
    try:
        data = json.loads(_trash_manifest_path().read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else []
    except (OSError, ValueError):
        items = []
    entries = []
    for item in items:
        if isinstance(item, dict):
            name = item.get("name")
            deleted_at = item.get("deleted_at")
        else:
            name, deleted_at = item, None
        if not isinstance(name, str) or resolve_output(name) is None:
            continue
        p = TRASH_DIR / name
        if not p.is_file():
            continue
        try:
            deleted_at = float(deleted_at)
        except (TypeError, ValueError):
            deleted_at = p.stat().st_mtime
        entries.append({"name": name, "deleted_at": deleted_at})
    return entries


def _save_trash_entries(entries):
    try:
        TRASH_DIR.mkdir(parents=True, exist_ok=True)
        _trash_manifest_path().write_text(
            json.dumps(entries, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def _load_trash_stack():
    """削除順（古い→新しい）の名前リスト。実在しないものは除く。"""
    return [e["name"] for e in _load_trash_entries()]


def _save_trash_stack(names):
    # 既存の削除日時は保ち、新しく入った名前には今の時刻を付ける
    old = {e["name"]: e["deleted_at"] for e in _load_trash_entries()}
    now = time.time()
    _save_trash_entries(
        [{"name": n, "deleted_at": old.get(n, now)} for n in names])


def _cleanup_trash_locked(now=None):
    """保存期限（30日）を過ぎたゴミ箱内ファイルを完全削除する。

    _trash_lock 保持中に呼ぶこと。戻り値は削除した画像名のリスト。
    """
    now = time.time() if now is None else now
    cutoff = now - TRASH_RETENTION_DAYS * 24 * 60 * 60
    entries = _load_trash_entries()
    kept, removed = [], []
    for entry in entries:
        if entry["deleted_at"] < cutoff:
            removed.append(entry["name"])
        else:
            kept.append(entry)
    for name in removed:
        for p in (TRASH_DIR / name,
                  TRASH_DIR / (Path(name).stem + ".json")):
            try:
                p.unlink(missing_ok=True)
            except OSError:
                pass
    # 記録に無い孤児ファイルも、更新日時が期限を過ぎていれば消す
    known = {e["name"] for e in kept}
    known |= {Path(n).stem + ".json" for n in known}
    if TRASH_DIR.is_dir():
        for p in TRASH_DIR.iterdir():
            if not p.is_file() or p.name == "undo.json" \
                    or p.name in known:
                continue
            try:
                if p.stat().st_mtime < cutoff:
                    p.unlink(missing_ok=True)
            except OSError:
                pass
    if removed or len(kept) != len(entries):
        _save_trash_entries(kept)
    return removed


def cleanup_trash(now=None):
    """ゴミ箱の期限切れ（30日）を掃除する。起動時・削除時に呼ぶ。"""
    with _trash_lock:
        return _cleanup_trash_locked(now=now)


def trash_output(name):
    """画像と設定JSONをゴミ箱へ移動する。移動できたらTrue。"""
    p = resolve_output(name)
    if p is None:
        return False
    with _trash_lock:
        _cleanup_trash_locked()   # 削除のついでに期限切れを掃除
        moved = False
        try:
            TRASH_DIR.mkdir(parents=True, exist_ok=True)
        except OSError:
            return False
        for src in (p, sidecar_path(name)):
            if not src.is_file():
                continue
            dst = TRASH_DIR / src.name
            try:
                if dst.exists():
                    dst.unlink()
                shutil.move(str(src), str(dst))
                moved = True
            except OSError:
                pass
        if moved and (TRASH_DIR / name).is_file():
            entries = [e for e in _load_trash_entries()
                       if e["name"] != name]
            entries.append({"name": name, "deleted_at": time.time()})
            _save_trash_entries(entries)
        return moved


def undo_trash():
    """直近の削除を復元する。成功時は画像名、失敗時はNone。"""
    with _trash_lock:
        _cleanup_trash_locked()
        stack = _load_trash_stack()
        while stack:
            name = stack[-1]
            src = TRASH_DIR / name
            dst = OUTPUTS_DIR / name
            if dst.exists():
                return None  # 同名が既にある時は上書きしない
            try:
                OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
            except OSError:
                return None
            side_src = TRASH_DIR / (Path(name).stem + ".json")
            if side_src.is_file() and not sidecar_path(name).exists():
                try:
                    shutil.move(str(side_src), str(sidecar_path(name)))
                except OSError:
                    pass
            stack.pop()
            _save_trash_stack(stack)
            return name
        return None


def trash_status():
    with _trash_lock:
        _cleanup_trash_locked()
        stack = _load_trash_stack()
        _save_trash_stack(stack)
        return {"available": bool(stack),
                "name": stack[-1] if stack else None}


HTML = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>イメージクリエイター v1.1.14</title>
<style>
*{box-sizing:border-box}
html,body{height:100%}
body{font-family:sans-serif;margin:0;background:#fdf7fa;color:#333;
 display:flex;flex-direction:column;height:100vh;overflow:hidden;font-size:13px}
header{display:flex;align-items:center;gap:14px;padding:6px 14px 2px}
h1{font-size:16px;margin:0;white-space:nowrap}
#statusline{font-size:12px;color:#555;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#statuserr{font-size:12px;white-space:nowrap}
main{flex:1;display:grid;grid-template-columns:380px 1fr 216px;gap:10px;
 padding:6px 12px 12px;min-height:0}
.card{background:#fff;border:1px solid #e5d5de;border-radius:12px;padding:10px 12px;
 min-height:0;display:flex;flex-direction:column}
#leftpanel{overflow:hidden}
#leftscroll{overflow-y:auto;flex:1;min-height:0;padding-right:2px}
#genbar{flex:none;display:flex;align-items:center;gap:8px;
 border-top:1px solid #f0dde6;padding-top:8px;margin-top:8px}
#genbar input[type=number]{width:56px;padding:6px;border:1px solid #ccc;border-radius:8px}
label{display:block;font-weight:bold;margin:7px 0 3px;font-size:12px}
input[type=text],textarea,select{width:100%;padding:6px;border:1px solid #ccc;border-radius:8px;font-size:13px}
textarea{height:56px;resize:vertical}
button{background:#e88bb0;color:#fff;border:none;border-radius:8px;padding:8px 20px;font-size:15px;cursor:pointer}
button:disabled{background:#ccc;cursor:default}
button.small{padding:3px 10px;font-size:12px;background:#fff;color:#c25e88;border:1px solid #e88bb0}
button.iconbtn{padding:6px 8px;background:#fff;color:#c25e88;border:1px solid #e88bb0;
 border-radius:8px;line-height:0}
button.iconbtn:disabled{color:#bbb;border-color:#ddd;background:#f7f7f7}
button.iconbtn svg{width:18px;height:18px}
.tag{display:inline-block;background:#fdeef4;border:1px solid #e88bb0;border-radius:999px;
 padding:2px 9px;margin:2px;cursor:pointer;font-size:13px}
.tag:hover{background:#fbd9e7}
.ok{color:#2a7d2a}.ng{color:#c0392b}
#viewer{flex:1;min-height:0;position:relative;overflow:hidden;background:#fbf3f7;
 border-radius:8px;display:flex;align-items:center;justify-content:center;
 isolation:isolate;transform:translateZ(0)}
#resultimg{max-width:100%;max-height:100%;display:none;background:#fbf3f7;
 transform-origin:center center;user-select:none;-webkit-user-drag:none;
 will-change:transform;backface-visibility:hidden;
 -webkit-backface-visibility:hidden;image-rendering:auto;
 outline:1px solid transparent}
#viewer.zoomed #resultimg{cursor:grab}
#viewer.dragging #resultimg{cursor:grabbing}
#resultempty{color:#b08a9c;font-size:13px}
#resultbar{flex:none;display:flex;align-items:center;gap:6px;padding-top:8px}
#resultcap{flex:1 1 auto;min-width:0;font-size:12px;color:#777;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#resultbar .iconbtn{flex:none}
#refpreview{max-width:150px;max-height:120px;border-radius:8px;display:none;margin:4px 0}
input[type=range]{width:170px;vertical-align:middle}
#hist{flex:1;overflow-y:auto;min-height:0;display:grid;
 grid-template-columns:1fr 1fr;gap:6px;align-content:start}
#hist img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:8px;cursor:pointer;
 border:2px solid transparent}
#hist img.current{border-color:#e88bb0}
.row{display:flex;gap:10px}.row>div{flex:1;min-width:0}
small{color:#777}
.switch{position:relative;display:inline-block;width:46px;height:25px;vertical-align:middle;flex:none}
.switch input{opacity:0;width:0;height:0}
.slider{position:absolute;inset:0;background:#ccc;border-radius:999px;cursor:pointer;transition:.2s}
.slider:before{content:"";position:absolute;width:19px;height:19px;left:3px;top:3px;
 background:#fff;border-radius:50%;transition:.2s}
.switch input:checked + .slider{background:#e88bb0}
.switch input:checked + .slider:before{transform:translateX(21px)}
.toggleline{display:flex;align-items:center;gap:8px;margin:3px 0;flex-wrap:wrap}
#gloss{font-size:11px;color:#a08a96;margin:3px 2px 0;line-height:1.5;display:none}
.paneltitle{font-weight:bold;font-size:12px;margin-bottom:6px}
button.countbtn{padding:4px 8px;font-size:12px;background:#fff;color:#c25e88;
 border:1px solid #e88bb0;border-radius:8px}
button.countbtn.active{background:#e88bb0;color:#fff}
button.iconbtn{position:relative}
button.iconbtn::after{content:attr(data-tip);position:absolute;right:0;
 bottom:calc(100% + 6px);background:#333;color:#fff;padding:4px 9px;
 border-radius:6px;font-size:11px;line-height:1.4;white-space:nowrap;
 opacity:0;pointer-events:none;transition:opacity .05s linear;z-index:60}
button.iconbtn:hover::after,button.iconbtn:focus-visible::after{opacity:1}
button.helpbtn{display:inline-flex;align-items:center;justify-content:center;
 width:15px;height:15px;padding:0;margin-left:4px;border-radius:50%;
 background:#fff;color:#c25e88;border:1px solid #e88bb0;font-size:10px;
 line-height:1;vertical-align:middle;cursor:pointer}
button.helpbtn:hover{background:#fdeef4}
#helppop{position:fixed;z-index:70;max-width:240px;background:#333;color:#fff;
 padding:7px 10px;border-radius:8px;font-size:12px;line-height:1.6;
 display:none;box-shadow:0 4px 14px rgba(0,0,0,.25)}
details#detailsettings{margin-top:10px;border:1px solid #f0dde6;
 border-radius:10px;padding:6px 10px 10px;background:#fffafc}
details#detailsettings>summary{cursor:pointer;font-weight:bold;font-size:12px;
 color:#c25e88;padding:3px 0;list-style:none}
details#detailsettings>summary::-webkit-details-marker{display:none}
details#detailsettings>summary::before{content:"▶ ";font-size:10px}
details#detailsettings[open]>summary::before{content:"▼ "}
pre{white-space:pre-wrap;word-break:break-all;font-size:11px}
@media (max-width:900px){
 body{overflow:auto;height:auto}
 main{grid-template-columns:1fr}
 #viewer{min-height:50vh}
 #hist{grid-template-columns:repeat(4,1fr)}
}

#ja{width:100%;height:84px;resize:vertical;padding:6px;border:1px solid #ccc;border-radius:8px;font-size:13px;line-height:1.5}
#genbar{flex-direction:column;align-items:stretch;gap:6px}
#countrow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
#genrow{display:flex;align-items:center;gap:8px}
#gen{flex:1}
.btnrow{display:flex;gap:6px;margin:8px 0 2px}
button.chipbtn{flex:1;padding:6px 4px;font-size:12px;background:#fff;color:#555;
 border:1px solid #ddd;border-radius:8px}
button.chipbtn:hover{border-color:#e88bb0;color:#c25e88}
.sectlabel{font-weight:bold;font-size:12px;margin:9px 0 4px}
.sectlabel .dim{float:right;font-weight:normal;color:#888;font-size:11px}
.badge{background:#fdeef4;color:#c25e88;border-radius:6px;padding:1px 6px;font-size:10px;margin-left:4px}
.seg{display:flex;background:#f3eef1;border-radius:10px;padding:3px;gap:3px}
.seg button{flex:1;background:transparent;color:#666;border:none;border-radius:8px;
 padding:6px 2px;font-size:12px;cursor:pointer;line-height:1.35}
.seg button.active{background:#fff;color:#333;font-weight:bold;box-shadow:0 1px 4px rgba(0,0,0,.12)}
.miniseg button.active{background:#f3b8d0;color:#7a2d4d;box-shadow:0 1px 4px rgba(194,94,136,.28)}
.seg button:disabled{color:#bbb;cursor:default}
.seg button small{display:block;font-size:10px;color:#999;font-weight:normal}
.aspectseg button{padding:5px 0;font-size:11px}
.aspectseg .shape{display:block;margin:0 auto 2px;border:1.5px solid #bbb;border-radius:2px}
.aspectseg button.active .shape{border-color:#e88bb0;background:#fdeef4}
details.fold{margin-top:10px;border:1px solid #f0dde6;border-radius:10px;
 padding:6px 10px 10px;background:#fffafc}
details.fold>summary{cursor:pointer;font-weight:bold;font-size:12px;color:#c25e88;
 padding:3px 0;list-style:none}
details.fold>summary::-webkit-details-marker{display:none}
details.fold>summary::before{content:"▶ ";font-size:10px}
details.fold[open]>summary::before{content:"▼ "}
.advgroup{font-weight:bold;font-size:12px;color:#888;margin:12px 0 2px}
.advrow{display:flex;align-items:center;gap:8px;margin:5px 0}
.advrow>label{flex:0 0 118px;margin:0;font-weight:normal}
.advrow input[type=range]{flex:1;width:auto;min-width:40px}
.advrow input[type=number],.advrow input[type=text]{width:74px;flex:none;padding:5px}
.advrow select{flex:1;padding:5px}
.advrow .wide{flex:1;width:auto}
.advrow.disabled{opacity:.45}
#advnote{font-size:11px;color:#a08a96;margin-top:6px;line-height:1.5}
#compareresult{font-size:11px;margin-top:6px;line-height:1.6}
#compareresult table{border-collapse:collapse;width:100%}
#compareresult td,#compareresult th{border:1px solid #f0dde6;padding:2px 6px;text-align:left}
#compareresult tr.diff td{background:#fdeef4}
#notimpl{font-size:11px;color:#c25e88;margin-top:4px;display:none}
.advrow input[type=text].wide{flex:1;width:auto;min-width:0;height:38px;padding:7px 8px;font-size:13px}
.segline{position:relative;display:grid;grid-template-columns:62px 1fr;align-items:center;gap:7px;margin:4px 0}
.seglabel{font-size:12px;font-weight:bold;white-space:nowrap}
.miniseg{padding:2px}
.miniseg button{padding:5px 4px;font-size:12px}
.segdesc{position:absolute;left:69px;right:0;top:calc(100% + 3px);z-index:65;
 background:#333;color:#fff;border-radius:7px;padding:5px 8px;font-size:11px;
 line-height:1.5;opacity:0;pointer-events:none;transition:opacity .05s linear;
 box-shadow:0 4px 14px rgba(0,0,0,.22)}
.segline:hover .segdesc,.segline:focus-within .segdesc{opacity:1}
.segline.desc-suppressed:hover .segdesc,.segline.desc-suppressed:focus-within .segdesc{opacity:0}
/* タグ変換＋変換方式を1行に。エンジン行と同じラベル幅・高さ・角丸・選択色 */
.tagconvseg{display:grid;grid-template-columns:1fr 1.18fr;gap:3px;min-width:0}
.tagconvseg .seggroup{display:grid;grid-template-columns:1fr 1fr;gap:3px;min-width:0}
.tagconvseg .seggroup+.seggroup{border-left:1px solid #e3d3dc;padding-left:3px}
.tagconvseg button{min-width:0;white-space:nowrap;padding:5px 2px}
#engineseg.manual{opacity:.45}
#refbox{margin:9px 0 2px}
#refopen{width:100%;display:flex;align-items:center;justify-content:center;gap:8px;
 padding:11px;background:#fff;color:#555;border:1.5px dashed #d8b7c6;border-radius:10px;
 font-size:14px;cursor:pointer}
#refopen:hover{border-color:#e88bb0;color:#c25e88;background:#fffafc}
#refopen svg{width:19px;height:19px}
#refselected{display:none;position:relative;border:1px solid #e5d5de;border-radius:12px;
 padding:10px;background:#fff}
#refselected .refmain{display:grid;grid-template-columns:64px 1fr;gap:11px;align-items:center}
#refpreview{width:64px;height:76px;object-fit:cover;border-radius:8px;display:block;margin:0;cursor:pointer}
#reftitle{font-weight:bold;font-size:14px;cursor:pointer}
#refstatus{font-size:10.5px;color:#999;margin-top:2px;line-height:1.45}
#refclear{position:absolute;right:7px;top:5px;padding:2px 7px;background:transparent;color:#888;
 border:none;font-size:18px;line-height:1;cursor:pointer}
#refclear:hover{color:#c25e88}
#refstrengthrow{display:grid;grid-template-columns:1fr 62px;gap:9px;align-items:center;margin-top:9px}
#snapstrength{width:100%}
#snapstrengthnum{width:62px;padding:5px;border:1px solid #ccc;border-radius:8px;text-align:right}
#snapmodeseg{margin-top:8px;display:grid;grid-template-columns:1fr 1fr}
#snapmodeseg button{white-space:nowrap;padding:6px 4px}
#snapmodeseg button:disabled,.refcard .seg button:disabled{opacity:.45}
#refmodal{position:fixed;inset:0;z-index:90;background:rgba(70,45,58,.38);
 display:none;align-items:center;justify-content:center;padding:22px}
#refmodal.open{display:flex}
.refdialog{background:#fff;border-radius:16px;box-shadow:0 18px 55px rgba(0,0,0,.28);
 width:min(760px,96vw);max-height:92vh;overflow-y:auto;padding:20px 22px}
.refdialoghead{display:flex;align-items:center;justify-content:space-between;margin-bottom:14px}
.refdialoghead h2{font-size:18px;margin:0}
#refmodalclose{padding:2px 8px;background:transparent;color:#777;border:none;font-size:24px;cursor:pointer}
#refdrop{border:1.5px dashed #d8b7c6;border-radius:14px;padding:30px 16px;text-align:center;
 cursor:pointer;background:#fffafc;color:#555}
#refdrop:hover,#refdrop.dragover{border-color:#e88bb0;background:#fdeef4;color:#c25e88}
#refdrop svg{width:34px;height:34px;margin-bottom:7px}
#refdrop .big{font-weight:bold;font-size:15px;color:#333}
#refdrop small{display:block;margin-top:5px}
.refpicklabel{font-weight:bold;margin:18px 0 8px}
.refpickgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(82px,1fr));gap:8px}
.refpickgrid button{padding:0;background:#fbf3f7;border:2px solid transparent;border-radius:10px;
 overflow:hidden;cursor:pointer}
.refpickgrid button:hover{border-color:#e88bb0}
.refpickgrid img{width:100%;aspect-ratio:3/4;object-fit:cover;display:block}
.refnote{color:#777;font-size:12px;line-height:1.7;margin-top:16px}
#refmodalmsg{font-size:12px;margin-top:8px;min-height:17px}
#gen{line-height:1.35;display:flex;align-items:center;justify-content:space-between;gap:8px;text-align:left}
#gen .gentime{font-size:11px;font-weight:normal;opacity:.92;text-align:right;white-space:nowrap}
/* 生成中は中止を細くし、その分「生成を予約する」を大きく。高さは同じ */
#genrow{align-items:stretch}
#gen{flex:3 1 0;padding:8px 20px;font-size:15px;border-radius:8px}
#genstop{flex:1 1 0;padding:8px 6px;font-size:15px;border-radius:8px;white-space:nowrap}
#genstop{background:#f2c94c;color:#6b4e00}
#genstop:hover:not(:disabled){background:#eebd35}
#genstop:disabled{background:#e8d9a8;color:#a08c5a;cursor:default}
#closenote{margin-left:auto;font-size:11px;color:#b39aa6;white-space:nowrap}
#closeapp{flex:none;padding:4px 12px;font-size:12px;
 background:#fff;color:#999;border:1px solid #e5d5de;border-radius:8px;cursor:pointer}
#closeapp:hover{color:#c0392b;border-color:#e8a0a0;background:#fdf3f3}
.sectlabel.dimrow{display:flex;align-items:center;justify-content:space-between;gap:8px}
#freedim{display:inline-flex;align-items:center;gap:4px;font-size:11px;color:#777;font-weight:normal}
#freedim input{width:56px;padding:3px 4px;border:1px solid #ccc;border-radius:7px;text-align:right;font-size:12px}
#freedim .freelabel{font-weight:bold;color:#555}
#freedim #swapwh{padding:2px 7px;font-size:12px;line-height:1.2}
/* 仕上がり：1行目に仕上がり名、2行目に秒数の2行表示 */
#finishseg button{display:flex;flex-direction:column;align-items:center;
 justify-content:center;gap:1px;padding:6px 4px;min-height:34px;text-align:center}
#finishseg button small{display:block;text-align:center;white-space:nowrap}
/* 描き方と仕上がりを同じ行・同じ高さに並べる */
#drawfinishrow{display:grid;grid-template-columns:92px 1fr;gap:8px;align-items:stretch}
#drawfinishrow .dfcol{display:flex;flex-direction:column;min-width:0}
#drawfinishrow .sectlabel{white-space:nowrap}
#fastseg{flex:1;display:grid;grid-template-rows:1fr 1fr}
#finishseg{flex:1}
#finishseg button{height:100%}
/* 入力欄：初期2行、マウスオン／フォーカスで展開、ドラッグで高さ変更 */
#ja,#en{height:46px;min-height:46px;max-height:260px;resize:vertical;
 overflow-y:auto;transition:height .15s ease;line-height:1.5}
#gloss{border:1px solid #f0dde6;border-radius:8px;padding:4px 8px;
 max-height:36px;overflow:hidden;transition:max-height .15s ease;
 background:#fffafc}
#gloss:hover{max-height:220px;overflow-y:auto}
#genprog{flex:0 1 auto;min-width:0;white-space:nowrap;overflow:hidden;
 text-overflow:ellipsis;text-align:center;font-size:12px;color:#a06a84}
#queuerow{display:none;align-items:center;gap:8px;font-size:12px;color:#a06a84}
#refextra{transition:max-height .18s ease}
#refselected.multi #refextra{max-height:0;overflow:hidden}
#refselected.multi:hover #refextra,#refselected.multi:focus-within #refextra{
 max-height:680px;overflow-y:auto}
#refcards{display:flex;flex-direction:column;gap:6px;margin-top:8px}
.refcard{display:flex;align-items:center;gap:8px;border:1px solid #e5d5de;
 border-radius:10px;padding:6px 8px;background:#fff}
.refcard img{width:40px;height:48px;object-fit:cover;border-radius:6px;flex:none;cursor:pointer}
.refcard .seg{flex:1;display:grid;grid-template-columns:1fr 1fr;min-width:0}
.refcard .seg button{white-space:nowrap;padding:5px 2px;font-size:11px}
.refcard .refdel{padding:2px 8px;background:transparent;color:#888;
 border:none;font-size:16px;cursor:pointer}
.refcard .refdel:hover{color:#c0392b}
#refadd{width:100%;margin-top:8px;padding:7px;background:#fff;color:#c25e88;
 border:1.5px dashed #d8b7c6;border-radius:10px;font-size:13px;cursor:pointer}
#refadd:hover{border-color:#e88bb0;background:#fffafc}
#refnote{font-size:11px;color:#a08a96;margin-top:6px;line-height:1.5}
.checkline{display:inline-flex;align-items:center;gap:4px;font-size:12px;
 color:#555;cursor:pointer;white-space:nowrap}
.checkline input{accent-color:#e88bb0}
.seedlabelrow{display:flex;align-items:center;justify-content:space-between;gap:8px;
 min-height:22px;margin:9px 0 4px;font-size:12px}
.seedlabelrow label{margin:0;font-size:12px}
.seedlabelrow .checkline{font-size:12px}
.seedlabelrow .checkline input{width:16px;height:16px;margin:0}
#seed{width:100%;box-sizing:border-box;min-height:34px;padding:6px 8px;font-size:12px}
#vramfree{flex:none;padding:4px 12px;font-size:12px;background:#fff;color:#555;
 border:1px solid #ddd;border-radius:8px;cursor:pointer}
#vramfree:hover:not(:disabled){border-color:#e88bb0;color:#c25e88}
#vramfree:disabled{color:#bbb;cursor:default}
#vramstatus{min-width:0;font-size:12px;color:#a08a96;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
</style>
</head>
<body>
<header>
  <h1>イメージクリエイター <small>v1.1.14</small></h1>
  <button type="button" id="vramfree" title="ComfyUIのモデルを降ろしてVRAMを空けます。操作を再開すると自動で先読みします">VRAMを解放</button>
  <div id="statusline">状態を確認中…</div>
  <div id="statuserr"></div>
  <span id="vramstatus"></span>
  <span id="closenote">タブを閉じると約5秒で終了します</span>
  <button type="button" id="closeapp" title="タブとターミナル類を閉じて終了（タブ上の×でも終了します）">閉じる</button>
</header>
<main>
<div class="card" id="leftpanel">
 <div id="leftscroll">
  <div class="segline" id="line-gen">
    <span class="seglabel">エンジン</span>
    <div class="seg miniseg" id="genseg">
      <button type="button" data-val="anima">anima-cpu</button>
      <button type="button" data-val="comfyui">ComfyUI</button>
    </div>
    <div class="segdesc" id="genhint"></div>
  </div>
  <div class="segline" id="line-tagconv">
    <span class="seglabel">タグ変換</span>
    <div class="seg miniseg tagconvseg">
      <div class="seggroup" id="modeseg">
        <button type="button" data-val="manual">手動</button>
        <button type="button" data-val="auto">自動</button>
      </div>
      <div class="seggroup" id="engineseg">
        <button type="button" data-val="dict">辞書</button>
        <button type="button" data-val="model">翻訳モデル</button>
      </div>
    </div>
    <div class="segdesc" id="tagconvhint"></div>
  </div>
  <label id="jalabel">日本語で入力（自動で英語タグ欄に変換）</label>
  <textarea id="ja" rows="2" placeholder="例：桜並木に銀髪の女の子がたたずんでいる。少し風が吹いていて、片手で髪を抑えている。"></textarea>
  <div id="cands"></div>
  <div id="unconv"></div>
  <label>英語タグ（プロンプト）</label>
  <textarea id="en" rows="2">1girl, solo, silver hair, long hair, pink dress, beret, standing, full body, white background, gentle smile</textarea>
  <div id="gloss"></div>
  <div id="editednote" style="display:none">
    <small>英語欄を手で編集したので、自動変換の反映を止めています。</small>
    <button class="small" id="reapply">自動変換を再適用</button>
  </div>
  <div id="refbox">
    <button type="button" id="refopen" aria-haspopup="dialog">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>
      参照画像
    </button>
    <div id="refselected">
      <button type="button" id="refclear" aria-label="1枚目の参照を外す" title="1枚目の参照を外す">×</button>
      <div class="refmain">
        <img id="refpreview" alt="参照画像プレビュー" title="この参照画像を差し替える">
        <div>
          <div id="reftitle" title="この参照画像を差し替える">この子を描く</div>
          <div id="refstatus">SnapRefでキャラ固定中</div>
        </div>
      </div>
      <div id="refstrengthrow">
        <input type="range" id="snapstrength" min="0.5" max="1.5" step="0.01" value="1.2" aria-label="SnapRef強さ">
        <input type="number" id="snapstrengthnum" min="0.5" max="1.5" step="0.01" value="1.20" aria-label="SnapRef強さの数値">
      </div>
      <div class="seg miniseg" id="snapmodeseg">
        <button type="button" data-snapmode="cs">キャラと画風</button>
        <button type="button" data-snapmode="char">キャラだけ</button>
        <button type="button" data-snapmode="style">画風だけ</button>
        <button type="button" data-snapmode="scene">シチュエーションだけ</button>
      </div>
      <select id="snapmode" style="display:none" aria-hidden="true" tabindex="-1">
        <option value="cs" selected>キャラ＆画風（cs）</option>
        <option value="char">キャラのみ（char）</option>
        <option value="style">画風のみ（style）</option>
        <option value="scene">シチュエーションのみ（下絵）</option>
      </select>
      <div id="refextra">
        <div id="refcards"></div>
        <button type="button" id="refadd">＋ 参照画像を追加</button>
        <div id="refnote"></div>
      </div>
    </div>
    <input type="file" id="reffile" accept=".png,.jpg,.jpeg,.webp,image/*" multiple style="display:none">
  </div>
  <div class="sectlabel dimrow"><span>形と大きさ<span class="badge" id="hiresbadge">二段階</span><button type="button" class="helpbtn" id="bighelp" style="display:none" aria-label="大きいサイズの生成方法の説明" data-help="ComfyUIでは約1MPで描いてから拡大仕上げします（大きいサイズのノイズ対策）">?</button></span>
    <span id="freedim">
      <span class="freelabel">幅 × 高さ</span>
      <input type="number" id="freewidth" min="256" max="2048" step="16" aria-label="幅">
      <button type="button" class="small" id="swapwh" title="幅と高さを入れ替え">⇄</button>
      <input type="number" id="freeheight" min="256" max="2048" step="16" aria-label="高さ">
      <span>px</span>
      <button type="button" class="helpbtn" aria-label="幅と高さの説明" data-help="生成する画像の大きさ（ピクセル）。幅か高さの片方を入力すると、選択中のアスペクト比でもう片方が自動計算されます。⇄で幅と高さを入れ替えられます。形と大きさのボタンとも連動します。">?</button>
    </span></div>
  <div class="seg aspectseg" id="aspectseg"></div>
  <div class="seg" id="sizeseg" style="margin-top:5px"></div>
  <div id="drawfinishrow">
   <div class="dfcol">
    <div class="sectlabel">描き方<button type="button" class="helpbtn" aria-label="描き方の説明" data-help="高速はanima-cpuのfastモード（半分の大きさで描いて拡大）で速くなります。ComfyUIでは使えません。">?</button></div>
    <div class="seg" id="fastseg">
      <button type="button" data-fast="0" class="active">通常</button>
      <button type="button" data-fast="1">高速</button>
    </div>
   </div>
   <div class="dfcol">
    <div class="sectlabel">仕上がり<button type="button" class="helpbtn" aria-label="仕上がりの説明" data-help="ステップ数のプリセットです。じっくりほど丁寧ですが時間がかかります。時間は目安です。">?</button></div>
    <div class="seg" id="finishseg"></div>
   </div>
  </div>
  <div class="row">
    <div><div class="seedlabelrow">
        <label>seed<button type="button" class="helpbtn" aria-label="seedの説明" data-help="画像の「くじ番号」。同じseed＋同じ設定なら同じ絵になります。変えると絵が変わります。ランダムにすると毎回違うseedで生成し、使ったseedがここに表示・保存されます。">?</button></label>
        <label class="checkline"><input type="checkbox" id="seedrandom">ランダム</label>
      </div>
      <input type="text" id="seed" value="42"></div>
  </div>
  <details class="fold" id="detailsettings">
    <summary>詳細設定</summary>
    <div id="comfymodelrow">
      <label>ComfyUIモデル</label>
      <select id="comfymodel"><option>anima-aesthetic-v1.0.safetensors</option></select>
    </div>
    <div class="advgroup">描き方</div>
    <div class="advrow"><label>ステップ数<button type="button" class="helpbtn" aria-label="ステップ数の説明" data-help="描き込む回数。多いほど丁寧になりますが、生成に時間がかかります。">?</button></label>
      <input type="range" id="advsteps-r" min="1" max="60" step="1"><input type="number" id="advsteps" min="1" max="100"></div>
    <div class="advrow"><label>サンプラー<button type="button" class="helpbtn" aria-label="サンプラーの説明" data-help="ノイズを取り除く計算の方式。絵の雰囲気が少し変わります。標準がおすすめです。">?</button></label>
      <select id="advsampler"></select></div>
    <div class="advrow"><label>スケジューラー<button type="button" class="helpbtn" aria-label="スケジューラーの説明" data-help="ステップごとのノイズの減らし方の配分。標準がおすすめです。">?</button></label>
      <select id="advscheduler"></select></div>
    <div class="advrow"><label>CFG<button type="button" class="helpbtn" aria-label="CFGの説明" data-help="プロンプトへの従い具合。高いほど指示に忠実になりますが、上げすぎると不自然になります。">?</button></label>
      <input type="range" id="advcfg-r" min="0" max="10" step="0.1"><input type="number" id="advcfg" min="0" max="20" step="0.1"></div>
    <div class="advgroup">大きさと二段階</div>
    <div class="advrow" data-only="anima"><label>二段階で描く<button type="button" class="helpbtn" aria-label="二段階で描くの説明" data-help="小さい絵を先に描いてから大きく仕上げる方式。大きい画像で速くきれいになります。anima-cpuのみ。">?</button></label>
      <div class="seg" id="hiresseg" style="flex:1">
        <button type="button" data-hires="auto">自動</button>
        <button type="button" data-hires="on">常に</button>
        <button type="button" data-hires="off">しない</button>
      </div></div>
    <div class="advrow" data-only="anima"><label>仕上げの描き直し<button type="button" class="helpbtn" aria-label="仕上げの描き直しの説明" data-help="二段階目の描き直しの強さ。大きいほど仕上げで絵が変わります。anima-cpuのみ。">?</button></label>
      <input type="range" id="advhiresigma-r" min="0.1" max="1" step="0.01"><input type="number" id="advhiresigma" min="0.1" max="1" step="0.01"></div>
    <div class="advrow" data-only="anima"><label>仕上げのステップ<button type="button" class="helpbtn" aria-label="仕上げのステップの説明" data-help="二段階目で描き込む回数。anima-cpuのみ。">?</button></label>
      <input type="range" id="advhiresteps-r" min="1" max="20" step="1"><input type="number" id="advhiresteps" min="1" max="20"></div>
    <div class="advrow" data-only="anima"><label>1段目の大きさ<button type="button" class="helpbtn" aria-label="1段目の大きさの説明" data-help="二段階の1段目を最終サイズの何倍で描くか。小さいほど速くなります。anima-cpuのみ。">?</button></label>
      <input type="range" id="advhireratio-r" min="0.35" max="0.9" step="0.01"><input type="number" id="advhireratio" min="0.35" max="0.9" step="0.01"></div>
    <div class="advrow" data-only="anima"><label>拡大の方法<button type="button" class="helpbtn" aria-label="拡大の方法の説明" data-help="二段階目へ拡大するときの方式。Latentが標準です。anima-cpuのみ。">?</button></label>
      <select id="advupscaler"></select></div>
    <div class="advgroup">上級</div>
    <div class="advrow"><label>品質タグの中身<button type="button" class="helpbtn" aria-label="品質タグの説明" data-help="プロンプトの先頭に自動で付ける品質指定タグ。空にすると付けません。">?</button></label>
      <input type="text" id="advquality" class="wide"></div>
    <div class="advrow" data-only="anima"><label>Eta<button type="button" class="helpbtn" aria-label="Etaの説明" data-help="サンプラーのノイズの量の調整。-1で標準（自動）です。anima-cpuのみ。">?</button></label>
      <input type="range" id="adveta-r" min="-1" max="2" step="0.05"><input type="number" id="adveta" min="-1" max="2" step="0.05"></div>
    <div class="advrow"><label>Flow shift<button type="button" class="helpbtn" aria-label="Flow shiftの説明" data-help="描き始めと仕上げの配分をずらす値。anima-cpuは0で自動、ComfyUIは3.0が標準です。">?</button></label>
      <input type="range" id="advflow-r" min="0" max="12" step="0.1"><input type="number" id="advflow" min="0" max="12" step="0.1"></div>
    <div class="advrow" data-only="anima"><label>シグマを直接指定<button type="button" class="helpbtn" aria-label="シグマ直接指定の説明" data-help="ノイズ量の並びを直接指定します（例: 1.0, 0.8, 0.5, 0）。空なら自動です。anima-cpuのみ。">?</button></label>
      <input type="text" id="advsigmas" class="wide" placeholder="空なら自動"></div>
    <div class="advrow" data-only="anima"><label>計算の省略<button type="button" class="helpbtn" aria-label="計算の省略の説明" data-help="似た計算を省略して速くする方式。絵が少し変わることがあります。anima-cpuのみ。">?</button></label>
      <select id="advcache">
        <option value="off">しない</option>
        <option value="easycache">easycache</option>
        <option value="dbcache">dbcache</option>
        <option value="taylorseer">taylorseer</option>
        <option value="spectrum">spectrum</option>
      </select></div>
    <div class="advrow" data-only="anima"><label>追加の引数<button type="button" class="helpbtn" aria-label="追加の引数の説明" data-help="サンプラーの追加指定（例: alpha=0.6,beta=0.6）。空なら付けません。anima-cpuのみ。">?</button></label>
      <input type="text" id="advextra" class="wide" placeholder="空ならなし"></div>
    <div id="advnote"></div>
    <div class="btnrow">
      <button type="button" class="chipbtn" id="btn-compare">比較表をつくる</button>
      <button type="button" class="chipbtn" id="btn-advreset">すべて標準に戻す</button>
    </div>
    <div id="compareresult"></div>
  </details>
 </div>
 <div id="genbar">
  <div id="countrow">
    <label style="margin:0" for="gencount">連続</label>
    <input type="number" id="gencount" value="1" min="1" max="100">
    <span>枚</span>
    <button type="button" class="countbtn" data-count="1">1</button>
    <button type="button" class="countbtn" data-count="2">2</button>
    <button type="button" class="countbtn" data-count="4">4</button>
    <button type="button" class="countbtn" data-count="8">8</button>
    <button type="button" class="countbtn" data-count="16">16</button>
    <label class="checkline" title="生成時間を延ばしてCPU・GPUの処理を下げます。anima-cpuはスレッド数を絞り、ComfyUIはVAEデコードをタイル方式にします">
      <input type="checkbox" id="lowpower">低負荷</label>
  </div>
  <div id="queuerow"><span id="queuetext"></span>
    <button type="button" class="small" id="queuecancel">予約を取り消す</button></div>
  <div id="genrow">
    <button id="gen">生成する</button>
    <button id="genstop" style="display:none">中止</button>
  </div>
 </div>
</div>
<div class="card" id="centerpanel">
  <div id="viewer">
    <div id="resultempty">生成結果がここに出ます<br>
      <small>マウスホイールで拡大縮小／拡大時はドラッグで移動／ダブルクリックでリセット</small></div>
    <img id="resultimg" alt="生成結果">
  </div>
  <div id="resultbar">
    <span id="resultcap"></span>
    <div id="genprog"></div>
    <button class="iconbtn" id="icon-undo" data-tip="削除を取り消す" aria-label="削除を取り消す" disabled>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 14 4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 0 12h-3"/></svg></button>
    <button class="iconbtn" id="icon-delete" data-tip="削除" aria-label="削除" disabled>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18M8 6V4h8v2m1 0-1 14H8L7 6m4 4v6m4-6v6"/></svg></button>
    <button class="iconbtn" id="icon-prev" data-tip="一つ新しい履歴へ" aria-label="一つ新しい履歴へ" disabled>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M15 5l-7 7 7 7"/></svg></button>
    <button class="iconbtn" id="icon-next" data-tip="一つ古い履歴へ" aria-label="一つ古い履歴へ" disabled>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 5l7 7-7 7"/></svg></button>
    <button class="iconbtn" id="icon-rerun" data-tip="同じ設定で再実行" aria-label="同じ設定で再実行" disabled>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-2.6-6.4M21 4v5h-5"/></svg></button>
    <button class="iconbtn" id="icon-folder" data-tip="保存先フォルダを開く" aria-label="保存先フォルダを開く">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg></button>
    <button class="iconbtn" id="icon-copy" data-tip="プロンプトをコピー" aria-label="プロンプトをコピー" disabled>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg></button>
  </div>
  <div id="resultbody"></div>
</div>
<div class="card" id="rightpanel">
  <div class="paneltitle">履歴（直近）</div>
  <div id="hist"></div>
</div>
</main>
<div id="refmodal" role="dialog" aria-modal="true" aria-labelledby="refmodaltitle">
  <div class="refdialog">
    <div class="refdialoghead">
      <h2 id="refmodaltitle">参照画像を選ぶ</h2>
      <button type="button" id="refmodalclose" aria-label="閉じる">×</button>
    </div>
    <div id="refdrop" tabindex="0">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m5 19 5-5 3 3 2-2 4 4"/></svg>
      <div class="big" id="refdropbig">画像を選ぶ</div>
      <small>ここに落としても、Ctrl+Vで貼り付けても使えます</small>
    </div>
    <div id="refmodalmsg"></div>
    <div class="refpicklabel">描いた絵から</div>
    <div class="refpickgrid" id="refhistgrid"><small>読み込み中…</small></div>
    <div class="refpicklabel">以前の参照履歴から</div>
    <div class="refpickgrid" id="refprevgrid"><small>読み込み中…</small></div>
    <div class="refnote">1人のキャラクターがはっきり写った画像が向いています。プロンプトには髪や服を書かず、場面だけを書いてください。同じ画像の2枚目からは速くなります。「シチュエーションだけ」は下絵方式で、構図・場面を残して描き直します。複数参照では画像ごとに役割（キャラと画風／キャラだけ／画風だけ／シチュエーションだけ）を選べます。</div>
  </div>
</div>
<div id="helppop" role="tooltip"></div>
<script>
const $=id=>document.getElementById(id);
let autoMode = localStorage.getItem('mokoapp_tag_mode') !== 'manual';
let translateEngine = localStorage.getItem('mokoapp_translate_engine') === 'model' ? 'model' : 'dict';
let genEngine = localStorage.getItem('mokoapp_gen_engine') === 'comfyui' ? 'comfyui' : 'anima';
let platform = 'linux';
let enEdited = false;   // 英語欄を手編集したら自動反映を止める
let refName = '';       // 先頭の参照画像名（互換用）
let refList = [];       // [{name, role}] role: cs/char/style/scene/none（none=選択解除）
let refReplaceIndex = null; // 差し替え対象の参照index。null=追加、-2=差し替え済み（複数ファイルの残りを無視）
let applyingAuto = false;

// ハートビート：タブ上の×で閉じても終了できるよう、生存信号を送り続ける。
// pagehide時に閉鎖信号を送り、サーバーは約5秒の猶予後に全終了する。
// タブIDはsessionStorageに保持するのでリロードしても同じIDになるが、
// ページIDは読み込みごとに変わる。終了を取り消すのは、リロード／
// 再表示で新しいページの登録信号が来た時だけ。閉じたページ自身から
// 遅れて届く通常の生存信号では取り消されない。生存信号が12秒
// 途絶えたタブ記録はサーバー側で掃除される。背景タブでタイマーが
// 止まらないようWeb Workerからも送る。
const tabCloseToken = '__TAB_CLOSE_TOKEN__';
let heartbeatTabId = '';
try{
  heartbeatTabId = sessionStorage.getItem('mokoapp_tab_id') || '';
  if(!heartbeatTabId){
    heartbeatTabId = Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,10);
    sessionStorage.setItem('mokoapp_tab_id', heartbeatTabId);
  }
}catch(e){
  heartbeatTabId = Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,10);
}
const heartbeatPageId =
  Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,10);
let heartbeatStopped = false;
let heartbeatWorker = null;
function sendHeartbeat(registerKind){
  if(heartbeatStopped) return;
  fetch('/api/heartbeat',{method:'POST',
    headers:{'Content-Type':'application/json','X-Image-Creator':'1'},
    body:JSON.stringify({tab:heartbeatTabId,page:heartbeatPageId,
      hidden:document.hidden,register:!!registerKind,
      register_kind:registerKind||null}),
    keepalive:true}).catch(()=>{});
}
sendHeartbeat('load');  // ページ登録。終了予定があれば取り消す
setInterval(()=>sendHeartbeat(),3000);
document.addEventListener('visibilitychange',()=>{
  sendHeartbeat();
  if(heartbeatWorker) heartbeatWorker.postMessage(
    [heartbeatTabId,heartbeatPageId,location.origin,document.hidden]);
});
window.addEventListener('pagehide',()=>{
  // タブを閉じた／リロードした時に閉鎖信号を送る。リロードなら
  // 新しいページの登録信号が猶予内に届いて終了がキャンセルされる。
  const body = JSON.stringify(
    {tab:heartbeatTabId,page:heartbeatPageId,token:tabCloseToken});
  try{
    if(navigator.sendBeacon &&
       navigator.sendBeacon('/api/tab-close',
         new Blob([body],{type:'text/plain'}))) return;
  }catch(e){}
  fetch('/api/tab-close',{method:'POST',
    headers:{'Content-Type':'text/plain'},body:body,
    keepalive:true}).catch(()=>{});
});
window.addEventListener('pageshow',e=>{
  // bfcache復帰は再表示として登録し、閉鎖予定を取り消す
  if(e.persisted) sendHeartbeat('pageshow');
});
try{
  const workerCode = "let tab='',page='',origin='',hidden=false;"
    +"onmessage=e=>{tab=e.data[0];page=e.data[1];"
    +"origin=e.data[2];hidden=!!e.data[3];};"
    +"setInterval(()=>{if(!tab)return;"
    +"fetch(origin+'/api/heartbeat',{method:'POST',"
    +"headers:{'Content-Type':'application/json','X-Image-Creator':'1'},"
    +"body:JSON.stringify({tab:tab,page:page,hidden:hidden})})"
    +".catch(()=>{});},3000);";
  heartbeatWorker = new Worker(
    URL.createObjectURL(new Blob([workerCode],{type:'text/javascript'})));
  heartbeatWorker.postMessage(
    [heartbeatTabId,heartbeatPageId,location.origin,document.hidden]);
}catch(e){/* Workerが使えなくても通常タイマーで送る */}

function setSeg(id,val){
  document.querySelectorAll('#'+id+' button').forEach(b=>
    b.classList.toggle('active', b.dataset.val===val));
}
function segDesc(){
  // マウスオン時はその選択肢の説明、離れたら選択中の説明を下に出す
  const lines=[
    ['line-gen','genseg','genhint',()=>genEngine,
      {anima:()=>platform==='windows'?'anima-cpu：CPU生成・WSL経由（常駐なし）':'anima-cpu：CPU生成・sd-server常駐',
       comfyui:()=>'ComfyUI：GPU生成（Windows側でComfyUI起動が必要）'}],
    ['line-tagconv','modeseg','tagconvhint',()=>autoMode?'auto':'manual',
      {auto:()=>'自動：日本語入力から自動で英語タグに変換します',
       manual:()=>'手動：候補をクリックすると英語タグ欄に追加します'}],
    ['line-tagconv','engineseg','tagconvhint',()=>translateEngine,
      {dict:()=>'変換方式・辞書：内蔵辞書で変換します（自動の時）',
       model:()=>'変換方式・翻訳モデル：llama.cppで変換します。使えない時は辞書にフォールバック（自動の時）'}],
  ];
  for(const [lineId,groupId,hintId,current,descs] of lines){
    const line=$(lineId), hint=$(hintId);
    const show=val=>{ hint.textContent=descs[val](); };
    const boundKey='descBound_'+groupId;
    if(!line.dataset[boundKey]){
      line.dataset[boundKey]='1';
      $(groupId).querySelectorAll('button').forEach(b=>{
        b.addEventListener('mouseenter',()=>{
          if(line.dataset.suppressedFor && line.dataset.suppressedFor!==b.dataset.val){
            line.classList.remove('desc-suppressed');
            delete line.dataset.suppressedFor;
          }
          show(b.dataset.val);
        });
        b.addEventListener('focus',()=>show(b.dataset.val));
        b.addEventListener('click',()=>{
          // 押した直後に説明が残り続けないよう、離れるまで隠してフォーカスも外す
          line.dataset.suppressedFor=b.dataset.val;
          line.classList.add('desc-suppressed');
          b.blur();
        });
      });
      line.addEventListener('mouseleave',()=>{
        line.classList.remove('desc-suppressed');
        delete line.dataset.suppressedFor;
        show(current());
      });
    }
    show(current());
  }
}
function applyModeUI(){
  setSeg('modeseg', autoMode?'auto':'manual');
  // 手動の時は変換方式が意味を持たないので薄く表示する
  $('engineseg').classList.toggle('manual', !autoMode);
  $('jalabel').textContent = autoMode
    ? '日本語で入力（自動で英語タグ欄に変換）'
    : '日本語で入力（候補をクリックすると英語タグ欄に追加）';
  $('editednote').style.display = (autoMode && enEdited) ? 'block' : 'none';
  if(!autoMode){ $('unconv').innerHTML=''; }
  segDesc();
}
function applyEngineUI(){
  setSeg('engineseg', translateEngine);
  segDesc();
}
function applyGenEngineUI(){
  const isComfy = genEngine === 'comfyui';
  setSeg('genseg', genEngine);
  $('comfymodelrow').style.display = isComfy ? 'block' : 'none';
  segDesc();
  if(typeof renderAdv === 'function') renderAdv();
  // 「画風だけ」のグレーアウトはエンジンで決まるので、エンジン表示の
  // 更新のたびに参照モードのボタン状態も再判定する（初期表示・
  // 再実行でのエンジン復元・切り替えのどれでも追随させる）
  if(typeof applySnapUI === 'function') applySnapUI();
}


// ---- 詳細設定・形と大きさ・仕上がり ----
const SAMPLERS={anima:["euler","euler_a","heun","dpm2","dpm++2s_a","dpm++2m","dpm++2mv2","ipndm","ipndm_v","lcm","ddim_trailing","tcd","res_multistep","res_2s","er_sde","euler_cfg_pp","euler_a_cfg_pp","euler_ge","dpm++2m_sde","dpm++2m_sde_bt","lms"],
 comfyui:["euler","euler_ancestral","heun","dpm_2","dpmpp_2s_ancestral","dpmpp_2m","dpmpp_2m_sde","lcm","ddim","uni_pc","er_sde"]};
const SCHEDULERS={anima:["beta","simple","sgm_uniform","discrete","karras","exponential","gits","smoothstep","kl_optimal","lcm","bong_tangent","logit_normal","flux","flux2"],
 comfyui:["simple","normal","karras","exponential","sgm_uniform","ddim_uniform","beta","kl_optimal"]};
const UPSCALERS=["Latent","Latent (bicubic)","Latent (nearest-exact)","Latent (antialiased)","Lanczos","Nearest"];
function advDefaults(engine){
  const base={width:832,height:1216,hires:"auto",hires_sigma:0.8,hires_steps:1,
    hires_ratio:0.5,hires_upscaler:"Latent",quality:"masterpiece, best quality, safe",
    eta:-1,flow_shift:0,sigmas:"",cache:"off",extra_args:"",fast:false,
    finish:"ていねい",aspect:"2:3",size_label:"大"};
  if(engine==="comfyui") return Object.assign(base,{steps:30,cfg:4.5,sampler:"er_sde",scheduler:"simple",flow_shift:3});
  return Object.assign(base,{steps:4,cfg:1,sampler:"euler",scheduler:"beta",finish:"はやい"});
}
let advState={anima:advDefaults("anima"),comfyui:advDefaults("comfyui")};
try{
  const saved=JSON.parse(localStorage.getItem("mokoapp_adv")||"{}");
  for(const e of ["anima","comfyui"]) if(saved[e]) advState[e]=Object.assign(advDefaults(e),saved[e]);
}catch(e){}
function adv(){ return advState[genEngine]; }
function saveAdv(){ localStorage.setItem("mokoapp_adv",JSON.stringify(advState)); }
const ASPECTS=[["9:16",9,16],["2:3",2,3],["3:4",3,4],["1:1",1,1],["4:3",4,3],["3:2",3,2],["16:9",16,9]];
const SIZELABELS=[["小",260000],["中",500000],["大",1000000],["特大",1500000]];
function sizeFor(aspect,label){
  const a=ASPECTS.find(x=>x[0]===aspect)||ASPECTS[1];
  const px=(SIZELABELS.find(x=>x[0]===label)||SIZELABELS[2])[1];
  const r=a[1]/a[2];
  let w=Math.round(Math.sqrt(px*r)/16)*16, h=Math.round(w/r/16)*16;
  return [Math.max(256,w),Math.max(256,h)];
}
function hiresActive(a){
  if(genEngine!=="anima"||a.fast||a.hires==="off") return false;
  if(a.hires==="auto"&&a.width*a.height<500000) return false;
  return Math.max(a.hires_ratio,Math.sqrt(250000/(a.width*a.height)))<=0.95;
}
function estSeconds(a){
  // 実測（anima 832x1216で約9秒、ComfyUI 30stepsで約24秒）からの概算
  const mp=a.width*a.height/1010000;
  if(genEngine==="comfyui") return Math.max(3,Math.round(24*mp*a.steps/30));
  return Math.max(2,Math.round(9*mp*a.steps/4*(a.fast?0.7:1)));
}
let measuredRatios={anima:[],comfyui:[]};
try{
  const savedRatios=JSON.parse(localStorage.getItem("mokoapp_measured_ratios")||"{}");
  for(const e of ["anima","comfyui"])
    if(Array.isArray(savedRatios[e]))
      measuredRatios[e]=savedRatios[e].filter(v=>isFinite(v)&&v>0).slice(-5);
}catch(e){}
function predictedSeconds(engine,a){
  const mp=a.width*a.height/1010000;
  if(engine==="comfyui") return Math.max(3,24*mp*a.steps/30);
  return Math.max(2,9*mp*a.steps/4*(a.fast?0.7:1));
}
function recordMeasured(engine,elapsed,a){
  if(!elapsed || !a) return;
  const ratio=elapsed/predictedSeconds(engine,a);
  if(!isFinite(ratio)||ratio<=0) return;
  measuredRatios[engine].push(ratio);
  measuredRatios[engine]=measuredRatios[engine].slice(-5);
  localStorage.setItem("mokoapp_measured_ratios",JSON.stringify(measuredRatios));
  updateGenEstimate();
}
function updateGenEstimate(){
  const btn=$("gen");
  if(!btn) return;
  const count=Math.max(1,Math.min(100,parseInt($("gencount").value)||1));
  const ratios=measuredRatios[genEngine]||[];
  const measured=ratios.length>0;
  const ratio=measured ? ratios.reduce((x,y)=>x+y,0)/ratios.length : 1;
  const one=Math.max(1,Math.round(predictedSeconds(genEngine,adv())*ratio));
  const total=one*count;
  const label=measured ? `約${one}秒` : `概算 約${one}秒`;
  const reserving=(typeof generating!=='undefined' && generating);
  const verb=reserving ? "生成を予約する" : "生成する";
  btn.innerHTML=`<span class="genlabel">${verb}</span>`+(count>1
    ? `<span class="gentime">${label}／${count}枚で約${total}秒</span>`
    : `<span class="gentime">${label}</span>`);
}
const FINISH_STEPS={anima:{"はやい":4,"ていねい":6,"じっくり":8},
                    comfyui:{"はやい":20,"ていねい":30,"じっくり":40}};
function renderSegs(){
  const a=adv();
  $("aspectseg").innerHTML=ASPECTS.map(([name,aw,ah])=>{
    const w=Math.round(22*Math.sqrt(aw/ah)),h=Math.round(22/Math.sqrt(aw/ah));
    return `<button type="button" data-aspect="${name}" class="${a.aspect===name?"active":""}">`+
      `<span class="shape" style="width:${w}px;height:${h}px"></span>${name}</button>`;
  }).join("");
  document.querySelectorAll("#aspectseg button").forEach(b=>b.onclick=()=>{
    a.aspect=b.dataset.aspect;
    [a.width,a.height]=sizeFor(a.aspect,a.size_label);
    saveAdv(); renderAdv();
  });
  $("sizeseg").innerHTML=SIZELABELS.map(([name])=>
    `<button type="button" data-sizelabel="${name}" class="${a.size_label===name?"active":""}">${name}</button>`).join("");
  document.querySelectorAll("#sizeseg button").forEach(b=>b.onclick=()=>{
    a.size_label=b.dataset.sizelabel;
    [a.width,a.height]=sizeFor(a.aspect,a.size_label);
    saveAdv(); renderAdv();
  });
  document.querySelectorAll("#fastseg button").forEach(b=>{
    b.classList.toggle("active",String(a.fast?1:0)===b.dataset.fast);
    b.disabled = genEngine!=="anima" && b.dataset.fast==="1";
    b.title = b.disabled ? "ComfyUIでは使えません（仕上がりで調整してください）" : "";
  });
  $("finishseg").innerHTML=Object.keys(FINISH_STEPS[genEngine]).map(name=>{
    const probe=Object.assign({},a,{steps:FINISH_STEPS[genEngine][name]});
    return `<button type="button" data-finish="${name}" class="${a.finish===name?"active":""}"><span>${name}</span><small>約${estSeconds(probe)}秒</small></button>`;
  }).join("");
  document.querySelectorAll("#finishseg button").forEach(b=>b.onclick=()=>{
    a.finish=b.dataset.finish;
    a.steps=FINISH_STEPS[genEngine][a.finish];
    saveAdv(); renderAdv();
  });
  // 大きいサイズの説明は常時出さず、ComfyUI＋特大の時だけ
  // 二段階バッジと同じ位置に？ボタンを出す
  const bigHelp=$("bighelp");
  if(bigHelp) bigHelp.style.display=
    (genEngine==="comfyui" && a.size_label==="特大")
      ? "inline-flex" : "none";
  $("hiresbadge").style.display=hiresActive(a)?"inline-block":"none";
  // 幅×高さ欄へも反映（入力中の欄は上書きしない）
  if(document.activeElement!==$("freewidth")) $("freewidth").value=a.width;
  if(document.activeElement!==$("freeheight")) $("freeheight").value=a.height;
  updateGenEstimate();
}
function setPair(id,val){
  $(id).value=val;
  const r=$(id+"-r"); if(r) r.value=val;
}
function renderAdv(){
  const a=adv();
  const fill=(id,list,val)=>{ $(id).innerHTML=list.map(v=>`<option>${v}</option>`).join(""); $(id).value=val; };
  fill("advsampler",SAMPLERS[genEngine],a.sampler);
  fill("advscheduler",SCHEDULERS[genEngine],a.scheduler);
  fill("advupscaler",UPSCALERS,a.hires_upscaler);
  setPair("advsteps",a.steps); setPair("advcfg",a.cfg);
  document.querySelectorAll("#hiresseg button").forEach(b=>
    b.classList.toggle("active",b.dataset.hires===a.hires));
  setPair("advhiresigma",a.hires_sigma); setPair("advhiresteps",a.hires_steps);
  setPair("advhireratio",a.hires_ratio);
  $("advquality").value=a.quality;
  setPair("adveta",a.eta); setPair("advflow",a.flow_shift);
  $("advsigmas").value=a.sigmas; $("advcache").value=a.cache;
  $("advextra").value=a.extra_args;
  // エンジンで使えない項目は無効化して理由を出す
  document.querySelectorAll("[data-only]").forEach(row=>{
    const usable=row.dataset.only===genEngine;
    row.classList.toggle("disabled",!usable);
    row.querySelectorAll("input,select,button").forEach(el=>el.disabled=!usable);
  });
  $("advnote").textContent = genEngine==="comfyui"
    ? "ComfyUIでは二段階・Eta・シグマ直接指定・計算の省略・追加の引数は使えません（グレー表示）。Flow shiftはModelSamplingAuraFlowのshiftに反映されます。"
    : "anima-cpuでは上級項目もsd-cli/sd-serverへ反映されます。高速（fast）は約98万ピクセル以上のときだけ効きます。";
  renderSegs();
}
function bindAdv(){
  const num=(id,key,cast)=>{
    const apply=v=>{ const n=cast(v); if(!isNaN(n)){ adv()[key]=n; saveAdv(); renderSegs(); } };
    $(id).addEventListener("input",e=>{ apply(e.target.value); const r=$(id+"-r"); if(r) r.value=e.target.value; });
    const r=$(id+"-r");
    if(r) r.addEventListener("input",e=>{ apply(e.target.value); $(id).value=e.target.value; });
  };
  num("advsteps","steps",v=>parseInt(v));
  num("advcfg","cfg",v=>parseFloat(v));
  num("advhiresigma","hires_sigma",v=>parseFloat(v));
  num("advhiresteps","hires_steps",v=>parseInt(v));
  num("advhireratio","hires_ratio",v=>parseFloat(v));
  num("adveta","eta",v=>parseFloat(v));
  num("advflow","flow_shift",v=>parseFloat(v));
  // 幅×高さ入力：片方を入力すると選択中のアスペクト比で他方を自動計算
  const snapDim=n=>Math.max(256,Math.min(2048,Math.round(n/16)*16));
  const freeDim=(id,key,otherId,otherKey)=>{
    $(id).addEventListener("input",e=>{
      const n=parseInt(e.target.value);
      if(isNaN(n)||n<256) return;   // 入力途中（小さい数）は計算しない
      const a=adv();
      const asp=ASPECTS.find(x=>x[0]===a.aspect)||ASPECTS[1];
      a[key]=snapDim(n);
      a[otherKey]=snapDim(key==="width" ? a.width*asp[2]/asp[1]
                                        : a.height*asp[1]/asp[2]);
      $(otherId).value=a[otherKey];
      saveAdv(); renderSegs();
    });
    $(id).addEventListener("change",e=>{
      e.target.value=adv()[key];   // 16刻み・範囲内に整えた値を表示
      renderSegs();
    });
  };
  freeDim("freewidth","width","freeheight","height");
  freeDim("freeheight","height","freewidth","width");
  $("swapwh").onclick=()=>{ const a=adv(); [a.width,a.height]=[a.height,a.width];
    const asp=ASPECTS.find(x=>Math.abs(x[1]/x[2]-a.width/a.height)<0.03);
    if(asp) a.aspect=asp[0];
    saveAdv(); renderAdv(); };
  const sel=(id,key)=>$(id).addEventListener("change",e=>{ adv()[key]=e.target.value; saveAdv(); });
  sel("advsampler","sampler"); sel("advscheduler","scheduler");
  sel("advupscaler","hires_upscaler"); sel("advcache","cache");
  const txt=(id,key)=>$(id).addEventListener("input",e=>{ adv()[key]=e.target.value; saveAdv(); });
  txt("advquality","quality"); txt("advsigmas","sigmas"); txt("advextra","extra_args");
  document.querySelectorAll("#hiresseg button").forEach(b=>b.onclick=()=>{
    adv().hires=b.dataset.hires; saveAdv(); renderAdv();
  });
  document.querySelectorAll("#fastseg button").forEach(b=>b.onclick=()=>{
    adv().fast=b.dataset.fast==="1"; saveAdv(); renderAdv();
  });
  $("btn-advreset").onclick=()=>{
    advState[genEngine]=advDefaults(genEngine); saveAdv(); renderAdv();
    $("compareresult").innerHTML="<small>標準に戻しました。</small>";
  };
  $("btn-compare").onclick=()=>{
    const cur=adv(), std=advDefaults(genEngine);
    const labels={steps:"ステップ数",cfg:"CFG",sampler:"サンプラー",scheduler:"スケジューラー",
      width:"幅",height:"高さ",hires:"二段階",hires_sigma:"仕上げの描き直し",
      hires_steps:"仕上げのステップ",hires_ratio:"1段目の大きさ",hires_upscaler:"拡大の方法",
      quality:"品質タグ",eta:"Eta",flow_shift:"Flow shift",sigmas:"シグマ",
      cache:"計算の省略",extra_args:"追加の引数",fast:"高速"};
    const rows=Object.keys(labels).map(k=>{
      const diff=String(cur[k])!==String(std[k]);
      return `<tr class="${diff?"diff":""}"><td>${labels[k]}</td><td>${esc(cur[k]===""?"（空）":cur[k])}</td><td>${esc(std[k]===""?"（空）":std[k])}</td></tr>`;
    }).join("");
    $("compareresult").innerHTML=
      `<table><tr><th>項目</th><th>現在</th><th>標準</th></tr>${rows}</table>`+
      `<small>ピンクの行が標準と違う項目です（${genEngine==="comfyui"?"ComfyUI":"anima-cpu"}の標準と比較）。</small>`;
  };

}

let comfyModelsLoaded=false;
async function loadComfyModels(){
  try{
    const r=await fetch('/api/comfy/models'); const d=await r.json();
    const sel=$('comfymodel');
    const cur=sel.value;
    sel.innerHTML=d.models.map(m=>`<option>${m}</option>`).join('');
    if(d.models.includes(cur)) sel.value=cur;
    if(d.connected) comfyModelsLoaded=true;
  }catch(e){/* 取得失敗時は既定候補のまま */}
}

// 再々翻訳：英語タグ欄の下に日本語の意味を小さく表示する
let glossTimer=null;
let glossSeq=0;
async function updateGloss(){
  const seq=++glossSeq;
  const q=$('en').value.trim();
  if(!q){ $('gloss').style.display='none'; $('gloss').textContent=''; return; }
  try{
    const r=await fetch('/api/gloss?q='+encodeURIComponent(q));
    const d=await r.json();
    // 古い問い合わせの結果で新しい入力を上書きしない
    if(seq!==glossSeq || $('en').value.trim()!==q) return;
    if(d.gloss){
      $('gloss').textContent='意味: '+d.gloss;
      $('gloss').style.display='block';
    }else{
      $('gloss').style.display='none';
    }
  }catch(e){/* 取得失敗時は表示をそのままにする */}
}
function scheduleGloss(){
  clearTimeout(glossTimer);
  glossTimer=setTimeout(updateGloss,600);
}

async function autoTranslate(){
  if(!autoMode) return;
  const q=$('ja').value.trim();
  if(!q){ $('unconv').innerHTML=''; return; }
  const r=await fetch('/api/translate?q='+encodeURIComponent(q)+'&engine='+encodeURIComponent(translateEngine));
  const d=await r.json();
  if(!enEdited && d.prompt){
    applyingAuto=true;
    $('en').value=d.prompt;
    applyingAuto=false;
    scheduleGloss();
  }
  let note = '';
  if(d.notice) note += '<small>'+d.notice+'</small>';
  if(d.unconverted.length)
    note += (note?'<br>':'')+'<small>変換できなかった言葉: '+d.unconverted.join('、')+'</small>';
  $('unconv').innerHTML = note;
}

async function manualCands(){
  if(autoMode) return;
  const q=$('ja').value.trim();
  if(!q){$('cands').innerHTML='';return;}
  const r=await fetch('/api/tags?q='+encodeURIComponent(q));
  const d=await r.json();
  $('cands').innerHTML=d.map(t=>
    `<span class="tag" data-en="${t.en}">${t.ja} → ${t.en}</span>`).join('');
  document.querySelectorAll('.tag').forEach(el=>el.onclick=()=>{
    const cur=$('en').value.trim();
    $('en').value=cur?cur+', '+el.dataset.en:el.dataset.en;
    scheduleGloss();
  });
}

let jaTimer=null;
$('ja').addEventListener('input',()=>{
  clearTimeout(jaTimer);
  const wait = (autoMode && translateEngine === 'model') ? 800 : 150;
  jaTimer=setTimeout(()=>{ autoMode ? autoTranslate() : manualCands(); },wait);
});
$('en').addEventListener('input',()=>{
  scheduleGloss();
  if(applyingAuto) return;
  enEdited=true;
  applyModeUI();
});
$('reapply').onclick=()=>{
  enEdited=false;
  applyModeUI();
  autoTranslate();
};
document.querySelectorAll('#modeseg button').forEach(b=>b.onclick=()=>{
  autoMode=b.dataset.val==='auto';
  localStorage.setItem('mokoapp_tag_mode', autoMode?'auto':'manual');
  $('cands').innerHTML='';
  if(autoMode){ enEdited=false; }
  applyModeUI();
  autoMode ? autoTranslate() : manualCands();
});

const REF_ROLE_LABEL={cs:'キャラと画風',char:'キャラだけ',
  style:'画風だけ',scene:'シチュエーションだけ',none:'未選択'};
// 統合表示用に短くした役割名（3行に折り返さないため）
const REF_ROLE_SHORT={cs:'キャラ＋画風',char:'キャラ',
  style:'画風',scene:'シチュ',none:'未選択'};
function refRoleCounts(){
  const c={char:0,style:0,scene:0};
  for(const r of refList){
    if(r.role==='cs'||r.role==='char') c.char++;
    else if(r.role in c) c[r.role]++;
  }
  return c;
}
function refRoleAllowed(role,exceptIdx){
  const c={char:0,style:0,scene:0};
  refList.forEach((r,i)=>{
    if(i===exceptIdx) return;
    if(r.role==='cs'||r.role==='char') c.char++;
    else if(r.role in c) c[r.role]++;
  });
  if(role==='cs') return c.char<2;
  if(role==='char') return c.char<2;
  if(role==='style') return c.style<2;
  if(role==='scene') return c.scene<1;
  if(role==='none') return true;
  return false;
}
function refFallbackRole(desired,exceptIdx){
  // 上限に達した役割の代わりに、空いている役割を返す（無ければ''）
  for(const role of ['cs','char','style','scene']){
    if(role===desired) continue;
    if(genEngine==='anima' && role==='style') continue;
    if(refRoleAllowed(role,exceptIdx)) return role;
  }
  return '';
}
function refRoleBucket(role){
  return (role==='cs'||role==='char') ? 'char' : role;
}
function assignRefRole(idx,desired){
  // 参照idxの役割をdesiredにする。戻り値: 注記文字列（無ければ''）。
  // 上限が埋まっていてそのままでは切り替えられない場合は、その役割を
  // 持っている別の画像と役割を入れ替える（例：シチュ＋キャラと画風×2
  // で1枚目をキャラと画風にすると、2枚目がシチュエーションになる）。
  // 入れ替えもできない時だけ、空いている役割へ自動で割り当てる。
  const cur=refList[idx].role;
  // 選択中の同じボタンをもう一度押したら選択解除（生成に使わない）
  if(cur===desired){
    refList[idx].role='none';
    return '「'+REF_ROLE_LABEL[desired]+'」の選択を解除しました'
      +'（この参照は生成に使われません）';
  }
  if(genEngine==='anima' && desired==='style')
    return '「画風だけ」はanima-cpuでは使えません。ComfyUIに切り替えてください。';
  if(refRoleAllowed(desired,idx)){ refList[idx].role=desired; return ''; }
  const bucket=refRoleBucket(desired);
  // 入れ替え相手：希望の役割そのものを持つ画像を優先し、次に同じ枠の画像
  let donor=-1;
  for(let pass=0;pass<2 && donor<0;pass++){
    for(let j=0;j<refList.length;j++){
      if(j===idx) continue;
      const r=refList[j].role;
      if(pass===0 ? r===desired : refRoleBucket(r)===bucket){ donor=j; break; }
    }
  }
  if(donor>=0){
    const donorRole=refList[donor].role;
    refList[donor].role=cur;
    refList[idx].role=desired;
    // 入れ替え後の上限チェック（念のため。超えるなら元に戻す）
    const c=refRoleCounts();
    if(c.char<=2 && c.style<=2 && c.scene<=1)
      return '「'+REF_ROLE_LABEL[desired]+'」は上限のため、'
        +(donor+1)+'枚目と役割を入れ替えました';
    refList[donor].role=donorRole;
    refList[idx].role=cur;
  }
  const alt=refFallbackRole(desired,idx);
  if(!alt)
    return 'その役割は上限に達しています'
      +'（キャラ2枚・画風2枚・シチュエーション1枚まで）';
  refList[idx].role=alt;
  return '「'+REF_ROLE_LABEL[desired]+'」は上限のため「'
    +REF_ROLE_LABEL[alt]+'」にしました';
}
function applySnapUI(){
  let v=parseFloat($('snapstrength').value);
  if(!isFinite(v)) v=1.2;
  v=Math.max(0.5,Math.min(1.5,v));
  $('snapstrength').value=String(v);
  $('snapstrengthnum').value=v.toFixed(2);
  const multi=refList.length>1;
  const curRole=refList.length ? refList[0].role : $('snapmode').value;
  document.querySelectorAll('#snapmodeseg button').forEach(b=>{
    const role=b.dataset.snapmode;
    b.classList.toggle('active',role===curRole);
    // 画風だけはanima-cpu未対応。複数参照でもキャラと画風は選べる
    b.disabled=(genEngine==='anima' && role==='style');
    b.title=(genEngine==='anima' && role==='style')
      ? 'anima-cpu（sd-cli）では使えません。ComfyUIで生成してください'
      : (role===curRole ? 'もう一度押すと選択解除（生成に使われません）' : '');
  });
  if(refList.length && refList[0].role!=='none')
    $('snapmode').value=refList[0].role;
  localStorage.setItem('mokoapp_snap_strength', String(v));
  localStorage.setItem('mokoapp_snap_mode', $('snapmode').value);
  renderRefCards();
}
function renderRefCards(){
  const box=$('refcards');
  if(!box) return;
  const multi=refList.length>1;
  $('refselected').classList.toggle('multi',multi);
  // 1枚目は上の「この子を描く」カードに出ているので一覧には出さない
  box.innerHTML=multi ? refList.slice(1).map((r,j)=>{
    const i=j+1;
    const btns=['cs','char','style','scene'].map(role=>{
      const animaNg=(genEngine==='anima' && role==='style');
      const limitNg=(r.role!==role && !refRoleAllowed(role,i));
      // 上限に達した役割も押せる。押したら空いている役割へ自動で割り当てる
      const dis=animaNg;
      const title=animaNg
        ? 'anima-cpu（sd-cli）では使えません。ComfyUIで生成してください'
        : (r.role===role ? 'もう一度押すと選択解除（生成に使われません）'
        : (limitNg ? 'その役割は上限のため、空いている役割に自動で割り当てます' : ''));
      return `<button type="button" data-refidx="${i}" data-refrole="${role}"`+
        ` class="${r.role===role?'active':''}"${dis?' disabled':''}`+
        `${title?` title="${title}"`:''}>${REF_ROLE_LABEL[role]}</button>`;
    }).join('');
    return `<div class="refcard"><img src="/refs/${encodeURIComponent(r.name)}" alt="" data-refreplace="${i}" title="この参照画像を差し替える">`+
      `<div class="seg miniseg">${btns}</div>`+
      `<button type="button" class="refdel" data-refdel="${i}" `+
      `aria-label="この参照を外す" title="この参照を外す">×</button></div>`;
  }).join('') : '';
  box.querySelectorAll('[data-refrole]').forEach(b=>b.onclick=()=>{
    if(b.disabled) return;
    const i=parseInt(b.dataset.refidx);
    const note=assignRefRole(i,b.dataset.refrole);
    saveRefList(); applySnapUI();
    if(note) $('refnote').textContent=note;
  });
  box.querySelectorAll('[data-refreplace]').forEach(img=>img.onclick=()=>{
    openRefModal(parseInt(img.dataset.refreplace));
  });
  box.querySelectorAll('[data-refdel]').forEach(b=>b.onclick=()=>{
    refList.splice(parseInt(b.dataset.refdel),1);
    if(refList.length===1 && refList[0].role!=='none')
      $('snapmode').value=refList[0].role;
    saveRefList(); syncRefUI();
  });
  // 同じ役割は「×2」とまとめて、表示が3行に折り返さないようにする
  const roleCounts=[];
  for(const r of refList){
    const e=roleCounts.find(x=>x.role===r.role);
    if(e) e.n++; else roleCounts.push({role:r.role,n:1});
  }
  const roles=roleCounts.map(e=>REF_ROLE_SHORT[e.role]
    +(e.n>1 ? '×'+e.n : '')).join('＋');
  $('refstatus').textContent=refList.length
    ? `参照${refList.length}枚: ${roles}`
      +(multi ? '（2枚目以降はホバー表示）' : '')
    : 'SnapRefでキャラ固定中';
  let note='';
  if(genEngine==='anima' && refList.some(r=>r.role==='style'))
    note='「画風だけ」はanima-cpuでは使えません。ComfyUIに切り替えてください。';
  $('refnote').textContent=note;
}
function saveRefList(){
  localStorage.setItem('mokoapp_refs',JSON.stringify(refList));
  if(refList.length) localStorage.setItem('mokoapp_ref_name',refList[0].name);
  else localStorage.removeItem('mokoapp_ref_name');
}
function syncRefUI(){
  refName=refList.length ? refList[0].name : '';
  if(refList.length){
    $('refpreview').src='/refs/'+encodeURIComponent(refList[0].name);
    $('refopen').style.display='none';
    $('refselected').style.display='block';
  }else{
    $('refpreview').removeAttribute('src');
    $('refopen').style.display='flex';
    $('refselected').style.display='none';
  }
  applySnapUI();
}
function addRef(name,role){
  if(refList.some(r=>r.name===name)) return '同じ画像が既に参照に入っています';
  if(refList.length>=5) return '参照画像は5枚までです';
  role=role||$('snapmode').value;
  let note='';
  if(!refRoleAllowed(role,-1)){
    const alt=refFallbackRole(role,-1);
    if(!alt)
      return 'その役割は上限に達しています（キャラ2枚・画風2枚・シチュエーション1枚まで）';
    note='「'+REF_ROLE_LABEL[role]+'」は上限のため「'
      +REF_ROLE_LABEL[alt]+'」で追加しました';
    role=alt;
  }
  refList.push({name:name,role:role});
  saveRefList(); syncRefUI();
  if(note) $('refnote').textContent=note;
  return '';
}
function replaceRef(idx,name){
  if(!refList[idx]) return '差し替える参照がありません';
  if(refList.some((r,i)=>i!==idx && r.name===name))
    return '同じ画像が既に参照に入っています';
  // 役割はそのまま、画像だけ差し替える（強さは共通設定なので維持される）
  refList[idx]={name:name,role:refList[idx].role};
  saveRefList(); syncRefUI();
  return '';
}
function applyPickedRef(name){
  // モーダルで選んだ画像の反映。差し替えモードなら対象と入れ替え、
  // 追加モードなら従来通り追加する。全経路（ファイル／D&D／Ctrl+V／
  // 描いた絵／参照履歴）共通。
  const msg=$('refmodalmsg');
  if(refReplaceIndex===-2) return; // 差し替え済み。残りのファイルは無視
  if(refReplaceIndex!==null){
    const err=replaceRef(refReplaceIndex,name);
    if(err){ msg.innerHTML='<small class="ng">'+esc(err)+'</small>'; return; }
    refReplaceIndex=-2;
    closeRefModal();
    return;
  }
  const wasEmpty=!refList.length;
  const err=addRef(name);
  if(err) msg.innerHTML='<small class="ng">'+esc(err)+'</small>';
  else if(wasEmpty) closeRefModal();
  else msg.innerHTML='<small>参照に追加しました（'+refList.length+'枚）。続けて選べます</small>';
}
function setRef(name,url){
  // 互換用：単独参照として設定（空なら全解除）
  refList=name ? [{name:name,role:$('snapmode').value}] : [];
  saveRefList(); syncRefUI();
}
$('snapstrength').addEventListener('input', applySnapUI);
$('snapstrengthnum').addEventListener('input', ()=>{
  const v=parseFloat($('snapstrengthnum').value);
  if(isFinite(v)){ $('snapstrength').value=String(Math.max(0.5,Math.min(1.5,v))); applySnapUI(); }
});
$('snapstrengthnum').addEventListener('change', applySnapUI);
document.querySelectorAll('#snapmodeseg button').forEach(b=>b.onclick=()=>{
  if(b.disabled) return;
  const role=b.dataset.snapmode;
  // 複数参照時も1枚目の役割として更新する（統合表示にも反映される）。
  // 上限が埋まっている場合は assignRefRole が役割の入れ替え等を行う
  let note='';
  if(refList.length) note=assignRefRole(0,role);
  if(!refList.length || refList[0].role!=='none')
    $('snapmode').value=refList.length ? refList[0].role : role;
  saveRefList(); applySnapUI();
  if(note) $('refnote').textContent=note;
  b.blur();
});
(function initSnap(){
  const v=parseFloat(localStorage.getItem('mokoapp_snap_strength'));
  if(v>=0.5 && v<=1.5) $('snapstrength').value=String(v);
  const m=localStorage.getItem('mokoapp_snap_mode');
  if(['cs','char','style','scene'].includes(m)) $('snapmode').value=m;
  applySnapUI();
})();
function closeRefModal(){ $('refmodal').classList.remove('open'); }
async function loadRefChoices(){
  const msg=$('refmodalmsg');
  try{
    const [histRes,refsRes]=await Promise.all([
      fetch('/api/history'),fetch('/api/refs')]);
    const hist=await histRes.json();
    const refs=await refsRes.json();
    $('refhistgrid').innerHTML=hist.length ? hist.map(h=>
      `<button type="button" data-output="${esc(h.name)}" title="${esc(h.name)}"><img src="${h.url}" alt=""></button>`).join('')
      : '<small>描いた絵はまだありません</small>';
    document.querySelectorAll('#refhistgrid button').forEach(b=>b.onclick=async()=>{
      msg.innerHTML='<small>参照画像に取り込んでいます…</small>';
      try{
        const r=await fetch('/api/ref/from-output',{method:'POST',
          headers:{'Content-Type':'application/json'},
          body:JSON.stringify({name:b.dataset.output})});
        const d=await r.json();
        if(d.ok) applyPickedRef(d.name);
        else msg.innerHTML='<small class="ng">失敗: '+esc(d.error||'')+'</small>';
      }catch(e){ msg.innerHTML='<small class="ng">通信エラー: '+esc(e)+'</small>'; }
    });
    $('refprevgrid').innerHTML=refs.length ? refs.map(h=>
      `<button type="button" data-ref="${esc(h.name)}" title="${esc(h.name)}"><img src="${h.url}" alt=""></button>`).join('')
      : '<small>以前の参照履歴はまだありません</small>';
    document.querySelectorAll('#refprevgrid button').forEach(b=>b.onclick=async()=>{
      try{
        const r=await fetch('/api/ref/select',{method:'POST',
          headers:{'Content-Type':'application/json'},
          body:JSON.stringify({name:b.dataset.ref})});
        const d=await r.json();
        if(d.ok) applyPickedRef(d.name);
        else msg.innerHTML='<small class="ng">失敗: '+esc(d.error||'')+'</small>';
      }catch(e){ msg.innerHTML='<small class="ng">通信エラー: '+esc(e)+'</small>'; }
    });
  }catch(e){
    msg.innerHTML='<small class="ng">一覧を取得できませんでした: '+esc(e)+'</small>';
  }
}
function openRefModal(replaceIdx){
  refReplaceIndex=(typeof replaceIdx==='number' && refList[replaceIdx])
    ? replaceIdx : null;
  $('refmodaltitle').textContent=refReplaceIndex!==null
    ? '参照画像を差し替える（'+(refReplaceIndex+1)+'枚目）'
    : '参照画像を選ぶ';
  $('refdropbig').textContent=refReplaceIndex!==null
    ? '差し替える画像を選ぶ' : '画像を選ぶ';
  $('refmodalmsg').innerHTML=refReplaceIndex!==null
    ? '<small>'+(refReplaceIndex+1)+'枚目の参照と差し替えます（役割・強さはそのまま）</small>'
    : '';
  $('refmodal').classList.add('open');
  loadRefChoices();
}
async function uploadRefFile(f){
  if(!f || refReplaceIndex===-2) return;
  if(!f.type || !f.type.startsWith('image/')){
    $('refmodalmsg').innerHTML='<small class="ng">画像ファイルを選んでください</small>';
    return;
  }
  const fd=new FormData();
  fd.append('image', f, f.name||'pasted-image.png');
  $('refmodalmsg').innerHTML='<small>アップロード中…</small>';
  try{
    const r=await fetch('/api/ref',{method:'POST',body:fd});
    const d=await r.json();
    if(d.ok) applyPickedRef(d.name);
    else $('refmodalmsg').innerHTML='<small class="ng">失敗: '+esc(d.error||'')+'</small>';
  }catch(e){
    $('refmodalmsg').innerHTML='<small class="ng">通信エラー: '+esc(e)+'</small>';
  }
}
$('refopen').onclick=()=>openRefModal();
$('refpreview').onclick=()=>openRefModal(0);
$('reftitle').onclick=()=>openRefModal(0);
$('refmodalclose').onclick=closeRefModal;
$('refmodal').addEventListener('click',e=>{
  if(e.target===$('refmodal')) closeRefModal();
});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape') closeRefModal();
});
$('refdrop').onclick=()=>$('reffile').click();
$('refdrop').addEventListener('keydown',e=>{
  if(e.key==='Enter'||e.key===' '){ e.preventDefault(); $('reffile').click(); }
});
for(const ev of ['dragenter','dragover']){
  $('refdrop').addEventListener(ev,e=>{
    e.preventDefault(); $('refdrop').classList.add('dragover');
  });
}
for(const ev of ['dragleave','drop']){
  $('refdrop').addEventListener(ev,e=>{
    e.preventDefault(); $('refdrop').classList.remove('dragover');
  });
}
$('refdrop').addEventListener('drop',e=>{
  const files=e.dataTransfer && e.dataTransfer.files;
  if(files) for(const f of files) uploadRefFile(f);
});
document.addEventListener('paste',e=>{
  if(!$('refmodal').classList.contains('open')) return;
  const items=e.clipboardData && e.clipboardData.items;
  if(!items) return;
  for(const item of items){
    if(item.type && item.type.startsWith('image/')){
      e.preventDefault();
      uploadRefFile(item.getAsFile());
      break;
    }
  }
});
$('reffile').addEventListener('change', async()=>{
  const files=[...$('reffile').files];
  $('reffile').value='';
  for(const f of files) await uploadRefFile(f);
});
$('refadd').onclick=()=>openRefModal();
$('refclear').onclick=()=>{
  // 1枚目だけ外す（2枚目以降は残る）。外しても参照履歴には残す
  if(!refList.length) return;
  refList.splice(0,1);
  if(refList.length===1 && refList[0].role!=='none')
    $('snapmode').value=refList[0].role;
  saveRefList(); syncRefUI();
};
(async function restoreRef(){
  let saved=[];
  try{ saved=JSON.parse(localStorage.getItem('mokoapp_refs')||'[]'); }catch(e){}
  if(!Array.isArray(saved) || !saved.length){
    const one=localStorage.getItem('mokoapp_ref_name');
    if(one) saved=[{name:one,role:$('snapmode').value}];
  }
  if(!saved.length) return;
  try{
    const r=await fetch('/api/refs'); const refs=await r.json();
    refList=saved.filter(x=>x && refs.some(h=>h.name===x.name))
      .map(x=>({name:x.name,
        role:['cs','char','style','scene','none'].includes(x.role)?x.role:'cs'}));
    saveRefList(); syncRefUI();
  }catch(e){/* 取得失敗時は未選択のまま */}
})();

document.querySelectorAll('#genseg button').forEach(b=>b.onclick=()=>{
  genEngine = b.dataset.val;
  localStorage.setItem('mokoapp_gen_engine', genEngine);
  applyGenEngineUI(); applySnapUI();
  if(genEngine==='comfyui'){ loadComfyModels(); loadStatus(); }
});

document.querySelectorAll('#engineseg button').forEach(b=>b.onclick=()=>{
  translateEngine = b.dataset.val;
  localStorage.setItem('mokoapp_translate_engine', translateEngine);
  applyEngineUI();
  if(autoMode) autoTranslate();
});

let statusInFlight=false;
let prevComfyConnected=null;
async function loadStatus(){
  if(statusInFlight) return null;
  statusInFlight=true;
  try{
    const r=await fetch('/api/status'); const d=await r.json();
    if(d.platform && d.platform !== platform){ platform = d.platform; applyGenEngineUI(); }
    const fileEntries = Object.entries(d.files||{});
    const animaOk = fileEntries.length>0 && fileEntries.every(([,v])=>v)
      && d.anima_checked !== false;
    const comfyConnected = !!(d.comfy && d.comfy.connected);
    const llamaConnected = !!(d.llama && d.llama.connected);
    const mark = ok => ok ? '<span class="ok">○</span>' : '<span class="ng">×</span>';
    $('statusline').innerHTML =
      'anima '+mark(animaOk)+'　ComfyUI '+mark(comfyConnected)
      +'　翻訳 '+mark(llamaConnected)
      + (d.dry_run ? '　（ドライラン）' : '');
    // エラー時だけ該当ファイル名・理由を出す
    const errs = [];
    for(const [k,v] of fileEntries) if(!v) errs.push(k+' がありません');
    if(platform === 'windows' && d.anima_checked === false)
      errs.push('WSL/anima-cpu未確認'+(d.anima_error ? '：'+d.anima_error : ''));
    if(!comfyConnected)
      errs.push('ComfyUI未接続：ComfyUIを起動してください');
    if(d.llama && !llamaConnected) errs.push(d.llama.message);
    $('statuserr').innerHTML = errs.length
      ? '<span class="ng">'+errs.join('／')+'</span>' : '';
    // ComfyUIが接続に変わった／モデル一覧が未取得なら自動で取得する
    if(comfyConnected && (prevComfyConnected===false || !comfyModelsLoaded))
      loadComfyModels();
    if(!comfyConnected) comfyModelsLoaded=false;
    prevComfyConnected=comfyConnected;
    return d;
  }catch(e){
    return null; /* 取得失敗時は表示をそのままにして次の更新で再試行 */
  }finally{
    statusInFlight=false;
  }
}
// 状態表示の自動更新：未接続・起動中の間は短い間隔、
// 両方接続済み（または開いてから3分経過）で長い間隔にする
const statusPollStart=Date.now();
async function pollStatus(){
  const d=await loadStatus();
  const allConnected = !!(d && d.comfy && d.comfy.connected
    && d.llama && d.llama.connected);
  const settled = allConnected || (Date.now()-statusPollStart > 180000);
  setTimeout(pollStatus, settled ? 30000 : 2500);
}
let histItems=[];
let currentItem=null;   // 真ん中に表示中の画像 {name,url,settings,...}
function esc(t){ return String(t==null?'':t).replace(/[&<>"]/g,
  c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
async function loadHist(selectLatest){
  try{
    const r=await fetch('/api/history'); const d=await r.json();
    histItems=d;
    // サイドカーの実測時間から、エンジン別の目安補正を補う
    for(const engine of ['anima','comfyui']){
      if(measuredRatios[engine].length) continue;
      const ratios=[];
      for(const h of d){
        const st=h.settings;
        if(!st || st.engine!==engine || !st.elapsed || !st.adv) continue;
        const ratio=st.elapsed/predictedSeconds(engine,st.adv);
        if(isFinite(ratio)&&ratio>0) ratios.push(ratio);
        if(ratios.length>=5) break;
      }
      if(ratios.length) measuredRatios[engine]=ratios.reverse();
    }
    updateGenEstimate();
    $('hist').innerHTML=d.map((h,i)=>
      `<img src="${h.url}" title="${esc(h.name)}" data-i="${i}"`+
      (currentItem && currentItem.name===h.name ? ' class="current"' : '')+'>').join('')
      || '<small>まだありません</small>';
    document.querySelectorAll('#hist img').forEach(el=>el.onclick=()=>{
      showResult(histItems[parseInt(el.dataset.i)]);
    });
    if(selectLatest && d.length && !currentItem) showResult(d[0]);
    updateHistArrows();
  }catch(e){/* 取得失敗時は表示をそのままにする */}
}
// 真ん中の生成結果に画像を表示する（履歴クリックでもここ）
let viewScale=1, viewX=0, viewY=0;
function applyView(){
  // 整数位置＋translate3dで描画し、拡大時の継ぎ目（縦線）を防ぐ
  const x=Math.round(viewX), y=Math.round(viewY);
  const sc=Math.round(viewScale*10000)/10000;
  $('resultimg').style.transform =
    `translate3d(${x}px,${y}px,0) scale(${sc})`;
  $('viewer').classList.toggle('zoomed', viewScale>1);
}
function resetView(){ viewScale=1; viewX=0; viewY=0; applyView(); }
function showResult(item){
  if(!item) return;
  currentItem=item;
  resetView();
  $('resultempty').style.display='none';
  const img=$('resultimg');
  img.src=item.url; img.style.display='block';
  $('resultbody').innerHTML='';
  let cap=item.name;
  if(item.elapsed!=null) cap+=`（生成時間 ${item.elapsed}秒${item.engine?' / '+item.engine:''}）`;
  if(!item.settings) cap+='　※設定が保存されていない画像です（再実行／コピー不可）';
  $('resultcap').textContent=cap;
  $('resultcap').title=cap;
  $('icon-delete').disabled=false;
  updateHistArrows();
  $('icon-rerun').disabled=!item.settings;
  $('icon-copy').disabled=!(item.settings && item.settings.prompt);
  document.querySelectorAll('#hist img').forEach(el=>{
    const h=histItems[parseInt(el.dataset.i)];
    el.classList.toggle('current', !!(h && h.name===item.name));
  });
}
function clearResult(){
  currentItem=null;
  resetView();
  $('resultimg').style.display='none';
  $('resultimg').removeAttribute('src');
  $('resultempty').style.display='block';
  $('resultcap').textContent='';
  $('icon-delete').disabled=true;
  updateHistArrows();
  $('icon-rerun').disabled=true;
  $('icon-copy').disabled=true;
}
function updateHistArrows(){
  const i=currentItem
    ? histItems.findIndex(h=>h.name===currentItem.name) : -1;
  $('icon-prev').disabled=!(i>0);
  $('icon-next').disabled=!(i>=0 && i<histItems.length-1);
}
// 履歴は新しい順で左→右→下の行の左…と並ぶ。▶は見た目の次
// （一つ古い）、◀は見た目の前（一つ新しい）へ移動する
$('icon-prev').onclick=()=>{
  const i=histItems.findIndex(h=>currentItem && h.name===currentItem.name);
  if(i>0 && histItems[i-1]) showResult(histItems[i-1]);
};
$('icon-next').onclick=()=>{
  const i=histItems.findIndex(h=>currentItem && h.name===currentItem.name);
  if(i>=0 && histItems[i+1]) showResult(histItems[i+1]);
};
// 拡大縮小（ホイール）とドラッグ移動、ダブルクリックでリセット
$('viewer').addEventListener('wheel', e=>{
  if(!currentItem) return;
  e.preventDefault();
  const f = e.deltaY<0 ? 1.12 : 1/1.12;
  viewScale=Math.min(8, Math.max(1, viewScale*f));
  if(viewScale===1){ viewX=0; viewY=0; }
  applyView();
},{passive:false});
let dragStart=null;
$('viewer').addEventListener('pointerdown', e=>{
  if(!currentItem || viewScale<=1) return;
  dragStart={x:e.clientX-viewX, y:e.clientY-viewY};
  $('viewer').classList.add('dragging');
  $('viewer').setPointerCapture(e.pointerId);
});
$('viewer').addEventListener('pointermove', e=>{
  if(!dragStart) return;
  viewX=e.clientX-dragStart.x; viewY=e.clientY-dragStart.y;
  applyView();
});
$('viewer').addEventListener('pointerup', ()=>{
  dragStart=null; $('viewer').classList.remove('dragging');
});
$('viewer').addEventListener('dblclick', resetView);
// 生成結果の下のアイコン
// 連続生成の規定値ボタン（2/4/8/16）
function markCountBtns(){
  const v=parseInt($('gencount').value);
  document.querySelectorAll('.countbtn').forEach(b=>
    b.classList.toggle('active', parseInt(b.dataset.count)===v));
}
document.querySelectorAll('.countbtn').forEach(b=>b.onclick=()=>{
  $('gencount').value=b.dataset.count; markCountBtns(); updateGenEstimate();
});
$('gencount').addEventListener('input', ()=>{ markCountBtns(); updateGenEstimate(); });
markCountBtns();
// 専門用語の説明アイコン（クリックで吹き出し）
let helpFor=null, helpPinned=false;
function closeHelp(){ $('helppop').style.display='none'; helpFor=null; helpPinned=false; }
function showHelp(b){
  helpFor=b;
  const pop=$('helppop');
  pop.textContent=b.dataset.help||'';
  pop.style.display='block';
  const r=b.getBoundingClientRect();
  pop.style.left=Math.max(8, Math.min(r.left, innerWidth-252))+'px';
  pop.style.top=(r.bottom+6)+'px';
}
document.querySelectorAll('.helpbtn').forEach(b=>{
  b.onclick=e=>{
    e.stopPropagation();
    if(helpFor===b && helpPinned){ closeHelp(); return; }
    showHelp(b); helpPinned=true;
  };
  // マウスオンでも説明を出す（クリックで固定、外すと閉じる）
  b.addEventListener('mouseenter',()=>{ if(!helpPinned) showHelp(b); });
  b.addEventListener('mouseleave',()=>{ if(!helpPinned && helpFor===b) closeHelp(); });
});
document.addEventListener('click', e=>{
  if(helpFor && !$('helppop').contains(e.target)) closeHelp();
});
// 詳細設定の開閉状態を保持
(function(){
  const d=$('detailsettings');
  if(localStorage.getItem('mokoapp_detail_open')==='1') d.open=true;
  d.addEventListener('toggle', ()=>
    localStorage.setItem('mokoapp_detail_open', d.open?'1':'0'));
})();
async function refreshUndo(){
  try{
    const r=await fetch('/api/output/undo'); const d=await r.json();
    $('icon-undo').disabled=!d.available;
    $('icon-undo').dataset.tip=d.available
      ? '削除を取り消す（'+d.name+'）' : '削除を取り消す';
  }catch(e){ $('icon-undo').disabled=true; }
}
$('icon-undo').onclick=async()=>{
  try{
    const r=await fetch('/api/output/undo',{method:'POST',
      headers:{'Content-Type':'application/json'},body:'{}'});
    const d=await r.json();
    if(d.ok){
      await loadHist();
      const item=histItems.find(h=>h.name===d.name)
        || {name:d.name,url:d.url,settings:d.settings||null};
      showResult(item);
    }else alert(d.error||'取り消せませんでした');
  }catch(e){ alert('通信エラー: '+e); }
  refreshUndo();
};
$('icon-delete').onclick=async()=>{
  if(!currentItem) return;
  // 削除後は最新ではなく、一つ古い履歴を選択する。
  // histItemsは新しい順なので、削除した位置に繰り上がるものが一つ古い。
  const goneIndex=histItems.findIndex(h=>h.name===currentItem.name);
  try{
    const r=await fetch('/api/output/delete',{method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({name:currentItem.name})});
    const d=await r.json();
    if(d.ok){
      clearResult();
      await loadHist();
      let next=null;
      if(goneIndex>=0 && histItems[goneIndex]) next=histItems[goneIndex];
      else if(goneIndex>0 && histItems[goneIndex-1]) next=histItems[goneIndex-1];
      else if(goneIndex<0) next=histItems[0]||null;
      if(next) showResult(next);
    }else alert('削除できませんでした');
  }catch(e){ alert('通信エラー: '+e); }
  refreshUndo();
};
$('icon-folder').onclick=async()=>{
  try{
    const r=await fetch('/api/open-folder',{method:'POST',
      headers:{'Content-Type':'application/json'},body:'{}'});
    const d=await r.json();
    if(!d.ok) alert(d.error||'フォルダを開けませんでした');
  }catch(e){ alert('通信エラー: '+e); }
};
$('icon-copy').onclick=async()=>{
  if(!currentItem || !currentItem.settings) return;
  const text=currentItem.settings.prompt||'';
  try{
    await navigator.clipboard.writeText(text);
    $('resultcap').textContent='プロンプトをコピーしました';
  }catch(e){
    const ta=document.createElement('textarea');
    ta.value=text; document.body.appendChild(ta);
    ta.select(); document.execCommand('copy'); ta.remove();
    $('resultcap').textContent='プロンプトをコピーしました';
  }
};
$('icon-rerun').onclick=()=>{
  if(!currentItem || !currentItem.settings) return;
  const st=currentItem.settings;
  // 設定を画面へ戻して、1枚だけ再生成する
  if(st.ja!=null) $('ja').value=st.ja;
  $('en').value=st.prompt||'';
  enEdited=true; applyModeUI(); scheduleGloss();
  if(st.seed!=null) $('seed').value=st.seed;
  genEngine = st.engine==='comfyui' ? 'comfyui' : 'anima';
  localStorage.setItem('mokoapp_gen_engine', genEngine);
  if(st.adv) advState[genEngine]=Object.assign(advDefaults(genEngine),st.adv);
  else if(st.size && st.size.includes('x')){
    const [w,h]=st.size.split('x').map(Number);
    if(w&&h){ adv().width=w; adv().height=h; }
    if(st.steps!=null) adv().steps=st.steps;
    if(st.cfg!=null) adv().cfg=st.cfg;
    adv().quality='';
  }
  saveAdv();
  applyGenEngineUI();
  if(st.model){
    const sel=$('comfymodel');
    if(![...sel.options].some(o=>o.value===st.model)){
      const o=document.createElement('option'); o.textContent=st.model; sel.appendChild(o);
    }
    sel.value=st.model;
  }
  if(st.snap_strength!=null) $('snapstrength').value=st.snap_strength;
  if(st.snap_mode && st.snap_mode!=='none') $('snapmode').value=st.snap_mode;
  if(Array.isArray(st.refs) && st.refs.length){
    refList=st.refs.map(r=>({name:r.name,role:r.role||'cs'}));
    saveRefList(); syncRefUI();
  }else if(st.ref){
    setRef(st.ref,'/refs/'+encodeURIComponent(st.ref));
  }else{
    refList=[]; saveRefList(); syncRefUI();
  }
  $('lowpower').checked=!!st.low_power;
  $('seedrandom').checked=!!st.seed_random;
  applySnapUI();
  // 再生成の回数は現在の連続生成の回数を参照する
  $('gen').click();
};
// 閉じるボタン：ターミナル類を終了してタブも閉じる（確認なしで即終了）
$('closeapp').onclick=async()=>{
  heartbeatStopped=true;
  if(heartbeatWorker) heartbeatWorker.terminate();
  const btn=$('closeapp');
  btn.disabled=true; btn.textContent='終了中…';
  let notes=[];
  try{
    const r=await fetch('/api/shutdown',{method:'POST',
      headers:{'Content-Type':'application/json','X-Image-Creator':'1'},
      body:'{}'});
    const d=await r.json();
    notes=(d.results||[])
      .filter(x=>x.action==='could_not_identify'||x.action==='failed')
      .map(x=>x.label+'：'+x.detail);
  }catch(e){/* サーバーが先に終了した場合もそのまま閉じにいく */}
  // スクリプトで開かれていないタブは閉じられないことがあるので、
  // 先に案内を出してから window.close() を試みる
  const ov=document.createElement('div');
  ov.style.cssText='position:fixed;inset:0;z-index:200;background:#fdf7fa;'+
    'display:flex;flex-direction:column;align-items:center;justify-content:center;'+
    'gap:10px;font-size:16px;color:#555;text-align:center;padding:20px';
  ov.innerHTML='<div>終了しました。このタブを閉じてください。</div>'+
    (notes.length?'<div style="font-size:13px;color:#c0392b">'+
      notes.map(esc).join('<br>')+'</div>':'');
  document.body.appendChild(ov);
  window.close();
};
let genStopFlag=false;
let generating=false;
let genQueue=[];
function updateQueueUI(){
  const row=$('queuerow');
  if(genQueue.length){
    const total=genQueue.reduce((a,j)=>a+j.count,0);
    $('queuetext').textContent=
      `予約中: ${genQueue.length}件（計${total}枚）`;
    row.style.display='flex';
  }else{
    row.style.display='none';
  }
  updateGenEstimate();
}
$('queuecancel').onclick=()=>{
  genQueue=[];
  updateQueueUI();
  $('genprog').textContent='予約を取り消しました';
};
$('genstop').onclick=async()=>{
  genStopFlag=true;
  $('genstop').disabled=true;
  $('genprog').textContent='中止しています…';
  try{
    await fetch('/api/generate/cancel',{method:'POST',
      headers:{'Content-Type':'application/json','X-Image-Creator':'1'},
      body:'{}'});
  }catch(e){/* 生成側の応答で通常状態に戻る */}
};
function collectJob(){
  const count=Math.max(1, Math.min(100, parseInt($('gencount').value)||1));
  $('gencount').value=count;
  return {
    count:count,
    baseSeed:parseInt($('seed').value)||42,
    seedRandom:$('seedrandom').checked,
    lowPower:$('lowpower').checked,
    prompt:$('en').value, ja:$('ja').value,
    engine:genEngine, model:$('comfymodel').value,
    adv:Object.assign({},adv()),
    refs:refList.map(r=>({name:r.name,role:r.role})),
    snapStrength:parseFloat($('snapstrength').value)||1.2,
  };
}
async function runJob(job){
  genStopFlag=false;
  $('genstop').disabled=false;
  $('genstop').style.display='inline-block';
  const ratios=measuredRatios[job.engine]||[];
  const ratio=ratios.length
    ? ratios.reduce((x,y)=>x+y,0)/ratios.length : 1;
  const oneEst=Math.max(1,Math.round(
    predictedSeconds(job.engine,job.adv)*ratio));
  try{
    for(let i=0;i<job.count;i++){
      if(genStopFlag) break;
      const seed=job.seedRandom
        ? Math.floor(Math.random()*2147483647) : job.baseSeed+i;
      if(job.seedRandom) $('seed').value=seed;
      const t0=Date.now();
      const showProg=()=>{
        const elapsed=Math.round((Date.now()-t0)/1000);
        const remain=Math.max(0,oneEst*(job.count-i)-elapsed);
        $('genprog').textContent='生成中… '+(i+1)+'／'+job.count+'枚目 '
          +'経過'+elapsed+'秒／目安 残り約'+remain+'秒';
      };
      const timer=setInterval(showProg,500);
      showProg();
      let d;
      try{
        const r=await fetch('/api/generate',{method:'POST',
          headers:{'Content-Type':'application/json'},
          body:JSON.stringify({prompt:job.prompt,ja:job.ja,
            size:job.adv.width+'x'+job.adv.height,
            seed:seed,engine:job.engine,model:job.model,
            adv:job.adv,refs:job.refs,
            ref:job.refs.length?job.refs[0].name:'',
            snap_strength:job.snapStrength,
            snap_mode:(job.refs.length && job.refs[0].role!=='none')?job.refs[0].role:'cs',
            low_power:job.lowPower,seed_random:job.seedRandom})});
        d=await r.json();
      }finally{ clearInterval(timer); }
      if(d.ok && d.url && genStopFlag){
        // 中止と同時に完成していた分は、履歴に出さず完全削除する
        try{
          await fetch('/api/output/purge',{method:'POST',
            headers:{'Content-Type':'application/json','X-Image-Creator':'1'},
            body:JSON.stringify({name:d.file})});
        }catch(e){/* サーバー側でも中止時は消す */}
        break;
      }else if(d.ok && d.url){
        recordMeasured(job.engine,d.elapsed,job.adv);
        showResult({name:d.file,url:d.url,settings:d.settings||null,
          elapsed:d.elapsed,engine:d.engine});
        $('genprog').textContent=d.size_note
          || ('生成しました（'+d.elapsed+'秒）');
      }else if(d.ok && d.workflow){
        $('resultbody').innerHTML=
          `<div>ドライラン成功。ComfyUIワークフロー:</div><pre>${esc(JSON.stringify(d.workflow,null,1))}</pre>`;
      }else if(d.ok && d.wsl_command){
        $('resultbody').innerHTML=
          `<div>ドライラン成功。wsl.exeコマンド:</div><pre>${esc(d.wsl_command.join(' '))}</pre>`;
      }else if(d.ok){
        $('resultbody').innerHTML=
          `<div>ドライラン成功。sd-server起動コマンド:</div><pre>${esc(d.server_command.join(' '))}</pre>`+
          `<div>生成リクエスト:</div><pre>${esc(JSON.stringify(d.request,null,1))}</pre>`+
          `<div>フォールバック用sd-cliコマンド:</div><pre>${esc(d.command.join(' '))}</pre>`;
      }else if(d.cancelled){
        break;
      }else{
        $('resultbody').innerHTML=`<div class="ng">失敗: ${esc(d.error||'')}</div><pre>${esc(d.log||'')}</pre>`;
        $('genprog').textContent='';
        break;
      }
      await loadHist();
      loadStatus();
    }
  }catch(e){
    $('resultbody').innerHTML='<div class="ng">通信エラー: '+esc(e)+'</div>';
  }finally{
    if(genStopFlag) $('genprog').textContent='中止しました';
    $('genstop').style.display='none';
    loadHist(); loadStatus();
  }
}
async function processQueue(){
  if(generating) return;
  generating=true;
  updateQueueUI();
  try{
    while(genQueue.length){
      const job=genQueue.shift();
      updateQueueUI();
      await runJob(job);
    }
  }finally{
    generating=false;
    updateQueueUI();
  }
}
$('gen').onclick=()=>{
  // 生成自体がモデルを読み込むので、先読みは不要になる
  if(vramFreed){ vramFreed=false; setVramUI();
    $('vramstatus').textContent='生成でモデルを読み込みます'; }
  // 生成中でもグレーアウトせず、次の生成を予約できる
  genQueue.push(collectJob());
  updateQueueUI();
  if(generating)
    $('genprog').textContent='次の生成を予約しました（予約'+genQueue.length+'件）';
  processQueue();
};
// 入力欄：初期2行、マウスオン／フォーカスで全文展開、
// ドラッグ（右下）で延ばした高さは通常時の高さとして保持
for(const id of ['ja','en']){
  const el=$(id);
  let baseH=46, hovering=false;
  const expand=()=>{
    el.style.height=Math.min(240,Math.max(baseH,el.scrollHeight+4))+'px';
  };
  const shrink=()=>{ el.style.height=baseH+'px'; };
  el.addEventListener('mouseenter',()=>{ hovering=true; expand(); });
  el.addEventListener('mouseleave',()=>{
    hovering=false;
    if(document.activeElement!==el) shrink();
  });
  el.addEventListener('focus',expand);
  el.addEventListener('blur',()=>{ if(!hovering) shrink(); });
  el.addEventListener('input',()=>{ if(hovering||document.activeElement===el) expand(); });
  el.addEventListener('pointerup',()=>{
    // ドラッグで変えた高さを通常時の高さとして覚える
    const h=el.getBoundingClientRect().height;
    if(h>=40 && h<=260) baseH=Math.round(h);
  });
}
// VRAM解放と先読み：解放後に操作を再開したらモデルを先読みする
let vramFreed=false, vramPreloading=false;
function setVramUI(){
  const btn=$('vramfree');
  btn.disabled=vramFreed||vramPreloading;
  btn.textContent=vramFreed ? 'VRAM解放済み'
    : (vramPreloading ? '先読み中…' : 'VRAMを解放');
}
async function pollVramPreload(){
  for(let i=0;i<90;i++){
    await new Promise(r=>setTimeout(r,2000));
    try{
      const r=await fetch('/api/comfy/vram-status');
      const d=await r.json();
      if(!d.preloading){
        vramPreloading=false;
        if(d.freed){
          vramFreed=true;
          $('vramstatus').textContent='先読みに失敗しました'+(d.error?'：'+d.error:'')
            +'。操作すると再試行します';
        }else{
          $('vramstatus').textContent='モデルの先読みが終わりました';
        }
        setVramUI();
        return;
      }
    }catch(e){/* 次回に再確認 */}
  }
  vramPreloading=false; setVramUI();
}
async function startVramPreload(){
  if(!vramFreed||vramPreloading) return;
  vramFreed=false; vramPreloading=true; setVramUI();
  $('vramstatus').textContent='操作を再開したのでモデルを先読みしています…';
  try{
    const r=await fetch('/api/comfy/preload',{method:'POST',
      headers:{'Content-Type':'application/json','X-Image-Creator':'1'},
      body:JSON.stringify({model:$('comfymodel').value})});
    const d=await r.json();
    if(d.ok && d.started){ pollVramPreload(); return; }
    vramPreloading=false;
    if(d.ok && d.reason==='generating'){
      $('vramstatus').textContent='生成でモデルを読み込みます';
    }else if(d.ok){
      $('vramstatus').textContent='';
    }else{
      vramFreed=true;
      $('vramstatus').textContent='先読みに失敗しました：'+(d.error||'');
    }
    setVramUI();
  }catch(e){
    vramPreloading=false; vramFreed=true; setVramUI();
    $('vramstatus').textContent='先読みに失敗しました：'+e;
  }
}
$('vramfree').onclick=async()=>{
  if(vramFreed||vramPreloading) return;
  $('vramfree').disabled=true;
  $('vramstatus').textContent='VRAMを解放しています…';
  try{
    const r=await fetch('/api/comfy/free',{method:'POST',
      headers:{'Content-Type':'application/json','X-Image-Creator':'1'},
      body:JSON.stringify({model:$('comfymodel').value})});
    const d=await r.json();
    if(d.ok){
      vramFreed=true;
      $('vramstatus').textContent='解放しました。操作を再開すると自動で先読みします';
    }else{
      $('vramstatus').textContent='解放できませんでした：'+(d.error||'');
    }
  }catch(e){
    $('vramstatus').textContent='解放できませんでした：'+e;
  }
  setVramUI();
};
for(const ev of ['pointerdown','keydown','input']){
  document.addEventListener(ev,e=>{
    if(!vramFreed) return;
    // 解放ボタン自身と生成ボタン（生成で読み込む）は先読みのきっかけにしない
    if(e.target.closest && e.target.closest('#vramfree,#gen')) return;
    startVramPreload();
  },true);
}
bindAdv();
applyModeUI();
applyEngineUI();
applyGenEngineUI();
renderAdv();
updateGenEstimate();
scheduleGloss();
pollStatus(); loadHist(true); refreshUndo();
if(genEngine==='comfyui') loadComfyModels();
</script>
</body>
</html>
"""


def run_gen_process(cmd, cwd=None, env=None, timeout=1800):
    """生成用子プロセスを実行し、中止ボタンから止められるよう登録する。

    戻り値: (終了コード, 出力テキスト)。中止時はGenCancelled。
    """
    proc = subprocess.Popen(
        cmd, cwd=cwd, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        text=True, encoding="utf-8", errors="replace")
    _gen_state["proc"] = proc
    try:
        out, _ = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        raise
    finally:
        if _gen_state.get("proc") is proc:
            _gen_state["proc"] = None
    if _gen_state["cancelled"].is_set():
        raise GenCancelled("生成を中止しました")
    return proc.returncode, out or ""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/":
            body = HTML.replace("__TAB_CLOSE_TOKEN__", TAB_CLOSE_TOKEN).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif u.path == "/api/identity":
            # 起動時の古いサーバー判定用（軽量・副作用なし）
            self.send_json({"app": "image-creator",
                            "version": APP_VERSION,
                            "pid": os.getpid(),
                            "generating": _gen_lock.locked()})
        elif u.path == "/api/status":
            comfy_url = comfy_find()
            if IS_WINDOWS:
                wsl = check_wsl_anima()
                files, anima_checked = wsl["files"], wsl["checked"]
                anima_error = wsl["error"]
            else:
                files = {f: (ANIMA_DIR / f).exists() for f in REQUIRED_FILES}
                anima_checked, anima_error = True, ""
            self.send_json({
                "platform": "windows" if IS_WINDOWS else "linux",
                "files": files,
                "anima_checked": anima_checked,
                "anima_error": anima_error,
                "dry_run": DRY_RUN,
                "generating": _gen_lock.locked(),
                "engine_running": _engine.running,
                "comfy": {"connected": comfy_url is not None,
                          "url": comfy_url},
                "llama": llama_status(),
            })
        elif u.path == "/api/comfy/vram-status":
            self.send_json({"ok": True, **vram_status()})
        elif u.path == "/api/comfy/models":
            models, url = comfy_models()
            self.send_json({"models": models, "connected": url is not None,
                            "url": url})
        elif u.path == "/api/tags":
            q = parse_qs(u.query).get("q", [""])[0].strip()
            hits = [{"ja": ja, "en": en, "category": cat}
                    for ja, en, cat in TAGS if q and q in ja]
            self.send_json(hits[:30])
        elif u.path == "/api/translate":
            qs = parse_qs(u.query)
            q = qs.get("q", [""])[0]
            engine = qs.get("engine", ["dict"])[0]
            if engine not in ("dict", "model"):
                engine = "dict"
            self.send_json(translate(q, engine))
        elif u.path == "/api/gloss":
            q = parse_qs(u.query).get("q", [""])[0]
            self.send_json(gloss_tags(q))
        elif u.path == "/api/refs":
            self.send_json(list_ref_history())
        elif u.path == "/api/history":
            items = []
            if OUTPUTS_DIR.is_dir():
                files = sorted(
                    (p for p in OUTPUTS_DIR.iterdir()
                     if p.is_file() and p.suffix.lower() in OUTPUT_EXTS),
                    key=lambda p: p.stat().st_mtime, reverse=True)[:60]
                items = [{"name": p.name, "url": f"/outputs/{p.name}",
                          "settings": load_sidecar(p.name)}
                         for p in files]
            self.send_json(items)
        elif u.path == "/api/output/settings":
            name = parse_qs(u.query).get("name", [""])[0]
            if resolve_output(name) is None:
                self.send_json({"ok": False, "error": "bad path"}, 400)
                return
            settings = load_sidecar(name)
            self.send_json({"ok": settings is not None,
                            "name": name, "settings": settings})
        elif u.path == "/api/output/undo":
            self.send_json({"ok": True, **trash_status()})
        elif u.path.startswith("/outputs/"):
            self.serve_output(unquote(u.path[len("/outputs/"):]))
        elif u.path.startswith("/refs/"):
            self.serve_ref(unquote(u.path[len("/refs/"):]))
        else:
            self.send_json({"error": "not found"}, 404)

    def serve_ref(self, name):
        p = resolve_ref(name)
        if p is None:
            self.send_json({"error": "not found"}, 404)
            return
        types = {".png": "image/png", ".jpg": "image/jpeg",
                 ".jpeg": "image/jpeg", ".webp": "image/webp"}
        body = p.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type",
                         types.get(p.suffix.lower(), "image/png"))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def serve_output(self, name):
        # outputs内のみ配信（path traversal対策）
        if "/" in name or "\\" in name or name in ("", ".", ".."):
            self.send_json({"error": "bad path"}, 400)
            return
        p = (OUTPUTS_DIR / name).resolve()
        if p.parent != OUTPUTS_DIR.resolve() or not p.is_file():
            self.send_json({"error": "not found"}, 404)
            return
        types = {".png": "image/png", ".jpg": "image/jpeg",
                 ".jpeg": "image/jpeg", ".webp": "image/webp"}
        ctype = types.get(p.suffix.lower())
        if not ctype:
            self.send_json({"error": "not image"}, 400)
            return
        body = p.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_ref_upload(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            length = 0
        if length <= 0 or length > REF_MAX_BYTES + 1024 * 1024:
            self.send_json({"ok": False,
                            "error": "参照画像が大きすぎます（上限20MB）"}, 400)
            return
        body = self.rfile.read(length)
        fields = parse_multipart(body, self.headers.get("Content-Type", ""))
        image = fields.get("image") or {}
        try:
            name = save_ref_image(image.get("filename") or "",
                                  image.get("data") or b"")
        except ValueError as e:
            self.send_json({"ok": False, "error": str(e)}, 400)
            return
        self.send_json({"ok": True, "name": name, "url": f"/refs/{name}"})

    def handle_ref_delete(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            self.send_json({"ok": False, "error": "bad request"}, 400)
            return
        p = resolve_ref(str(data.get("name", "")))
        if p is not None:
            try:
                p.unlink()
            except OSError:
                pass
        self.send_json({"ok": True})

    def handle_ref_from_output(self):
        data = self.read_json_body()
        if data is None:
            self.send_json({"ok": False, "error": "bad request"}, 400)
            return
        try:
            name = ref_from_output(str(data.get("name", "")))
        except ValueError as e:
            code = 400 if str(e) == "bad path" else 404
            self.send_json({"ok": False, "error": str(e)}, code)
            return
        self.send_json({"ok": True, "name": name, "url": f"/refs/{name}"})

    def handle_ref_select(self):
        data = self.read_json_body()
        if data is None:
            self.send_json({"ok": False, "error": "bad request"}, 400)
            return
        name = str(data.get("name", ""))
        p = resolve_ref(name)
        if p is None:
            self.send_json({"ok": False,
                            "error": "参照履歴にその画像がありません"}, 404)
            return
        p.touch()  # 最近使った参照として履歴の先頭へ
        self.send_json({"ok": True, "name": name, "url": f"/refs/{name}"})

    def read_json_body(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            return json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            return None

    def handle_output_delete(self):
        # 確認なしで即削除。実体は outputs/.trash へ移動し、
        # アンドゥ（/api/output/undo）で復元できる。
        data = self.read_json_body()
        if data is None:
            self.send_json({"ok": False, "error": "bad request"}, 400)
            return
        name = str(data.get("name", ""))
        if resolve_output(name) is None:
            self.send_json({"ok": False, "error": "bad path"}, 400)
            return
        deleted = trash_output(name)
        self.send_json({"ok": deleted, "name": name,
                        "undo_available": trash_status()["available"]})

    def handle_output_undo(self):
        name = undo_trash()
        if name is None:
            self.send_json({"ok": False,
                            "error": "取り消せる削除がありません",
                            **trash_status()})
            return
        status = trash_status()
        self.send_json({"ok": True, "name": name,
                        "url": f"/outputs/{name}",
                        "settings": load_sidecar(name),
                        "available": status["available"],
                        "next_undo": status["name"]})

    def handle_open_folder(self):
        # 保存先フォルダを開く。Windowsではエクスプローラーで開く。
        try:
            OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass
        if IS_WINDOWS:
            try:
                os.startfile(str(OUTPUTS_DIR))  # noqa: S606 (Windows専用)
                self.send_json({"ok": True, "folder": str(OUTPUTS_DIR)})
            except OSError as e:
                self.send_json({"ok": False,
                                "error": f"フォルダを開けませんでした: {e}"})
        else:
            self.send_json({"ok": False,
                            "error": "この環境ではフォルダを開けません"
                                     f"（保存先: {OUTPUTS_DIR}）",
                            "folder": str(OUTPUTS_DIR)})

    def do_POST(self):
        u = urlparse(self.path)
        if u.path == "/api/ref":
            self.handle_ref_upload()
            return
        if u.path == "/api/ref/delete":
            self.handle_ref_delete()
            return
        if u.path == "/api/ref/from-output":
            self.handle_ref_from_output()
            return
        if u.path == "/api/ref/select":
            self.handle_ref_select()
            return
        if u.path == "/api/output/delete":
            self.handle_output_delete()
            return
        if u.path == "/api/output/undo":
            self.handle_output_undo()
            return
        if u.path == "/api/open-folder":
            self.handle_open_folder()
            return
        if u.path == "/api/heartbeat":
            if self.headers.get("X-Image-Creator") != "1":
                self.send_json({"ok": False, "error": "bad request"}, 403)
                return
            data = self.read_json_body() or {}
            record_heartbeat(data.get("tab"), hidden=data.get("hidden"),
                             page_id=data.get("page"),
                             register=bool(data.get("register")),
                             register_kind=data.get("register_kind"))
            self.send_json({"ok": True})
            return
        if u.path == "/api/tab-close":
            # pagehide時の閉鎖信号。sendBeaconはカスタムヘッダを
            # 付けられないため、ページ埋め込みトークンで確認する
            data = self.read_json_body() or {}
            if not secrets.compare_digest(
                    str(data.get("token", "")), TAB_CLOSE_TOKEN):
                self.send_json({"ok": False, "error": "bad request"}, 403)
                return
            remaining = record_tab_close(data.get("tab"),
                                         page_id=data.get("page"))
            self.send_json({"ok": True, "remaining_tabs": remaining})
            return
        if u.path == "/api/output/purge":
            # 中止と同時に完成してしまった画像を、履歴・ゴミ箱に
            # 残さず完全削除する（画面側の中止処理から使う）
            if self.headers.get("X-Image-Creator") != "1":
                self.send_json({"ok": False, "error": "bad request"}, 403)
                return
            data = self.read_json_body() or {}
            name = str(data.get("name", ""))
            p = resolve_output(name)
            if p is None:
                self.send_json({"ok": False, "error": "bad path"}, 400)
                return
            purge_output_file(p)
            self.send_json({"ok": True, "name": name})
            return
        if u.path == "/api/shutdown-server-only":
            # 新しいサーバーへの置き換え用。ComfyUI・翻訳モデルは
            # 閉じず、このWebアプリサーバーだけを終了する
            if self.headers.get("X-Image-Creator") != "1":
                self.send_json({"ok": False, "error": "bad request"}, 403)
                return
            print("新しいサーバーが起動したため、このサーバーを終了します")
            try:
                _engine.close()   # Linux/WSLモードの常駐sd-server
            except Exception:
                pass
            self.send_json({"ok": True})
            schedule_self_shutdown()
            return
        if u.path == "/api/shutdown":
            # 閉じるボタン用。他サイトからの誤爆を避けるため専用ヘッダ必須
            if self.headers.get("X-Image-Creator") != "1":
                self.send_json({"ok": False, "error": "bad request"}, 403)
                return
            results = shutdown_services()
            self.send_json({"ok": True, "results": results})
            schedule_self_shutdown()
            return
        if u.path in ("/api/comfy/free", "/api/comfy/preload"):
            if self.headers.get("X-Image-Creator") != "1":
                self.send_json({"ok": False, "error": "bad request"}, 403)
                return
            data = self.read_json_body() or {}
            model = str(data.get("model") or "") or None
            if model and (".." in model
                          or model.startswith(("/", "\\"))):
                self.send_json({"ok": False, "error": "モデル名が不正です"},
                               400)
                return
            try:
                if u.path == "/api/comfy/free":
                    comfy_free_vram(model)
                    self.send_json({"ok": True, **vram_status()})
                else:
                    result = comfy_start_preload(model)
                    self.send_json({"ok": True, **result,
                                    **vram_status()})
            except ComfyError as e:
                code = 409 if _gen_lock.locked() else 400
                self.send_json({"ok": False, "error": str(e),
                                **vram_status()}, code)
            return
        if u.path == "/api/generate/cancel":
            if self.headers.get("X-Image-Creator") != "1":
                self.send_json({"ok": False, "error": "bad request"}, 403)
                return
            self.send_json({"ok": True, "cancelled": cancel_generation()})
            return
        if u.path != "/api/generate":
            self.send_json({"error": "not found"}, 404)
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            self.send_json({"ok": False, "error": "bad request"}, 400)
            return
        prompt = str(data.get("prompt", "")).strip()
        ja_input = str(data.get("ja", "")).strip()
        size_key = str(data.get("size", "832x1216"))
        gen_engine = str(data.get("engine", "anima"))
        if gen_engine not in ("anima", "comfyui"):
            gen_engine = "anima"
        comfy_model = str(data.get("model") or COMFY_DEFAULT_MODEL)
        if ".." in comfy_model or comfy_model.startswith(("/", "\\")):
            self.send_json({"ok": False, "error": "モデル名が不正です"}, 400)
            return
        try:
            seed = int(data.get("seed", 42))
        except (TypeError, ValueError):
            seed = 42
        try:
            comfy_steps = max(1, min(100, int(data.get("steps", 30))))
        except (TypeError, ValueError):
            comfy_steps = 30
        try:
            comfy_cfg = max(0.0, min(20.0, float(data.get("cfg", 4.5))))
        except (TypeError, ValueError):
            comfy_cfg = 4.5
        try:
            refs = parse_refs(data)
        except ValueError as e:
            self.send_json({"ok": False, "error": str(e)}, 400)
            return
        for r in refs:
            r["path"] = resolve_ref(r["name"])
            if r["path"] is None:
                self.send_json({"ok": False,
                                "error": "参照画像が見つかりません。"
                                         "選び直してください"}, 400)
                return
        # 選択解除（none）の参照は生成に使わない。設定保存には残す
        active_refs = [r for r in refs if r["role"] != "none"]
        ref_name = active_refs[0]["name"] if active_refs else ""
        ref_path = active_refs[0]["path"] if active_refs else None
        low_power = bool(data.get("low_power"))
        seed_random = bool(data.get("seed_random"))
        if gen_engine == "anima" and any(r["role"] == "style"
                                          for r in active_refs):
            self.send_json({"ok": False,
                            "error": "「画風だけ」はanima-cpu（sd-cli）では"
                                     "使えません。ComfyUIで生成してください"}, 400)
            return
        try:
            snap_strength = max(0.5, min(1.5,
                                         float(data.get("snap_strength", 1.2))))
        except (TypeError, ValueError):
            snap_strength = 1.2
        snap_mode = active_refs[0]["role"] if active_refs else "cs"
        if not prompt:
            self.send_json({"ok": False, "error": "プロンプトが空です"}, 400)
            return
        # 詳細設定（旧クライアントの size / steps / cfg も受け付ける）
        raw_adv = data.get("adv") if isinstance(data.get("adv"), dict) else {}
        if "steps" not in raw_adv and "steps" in data:
            raw_adv = dict(raw_adv, steps=comfy_steps)
        if "cfg" not in raw_adv and "cfg" in data:
            raw_adv = dict(raw_adv, cfg=comfy_cfg)
        adv = normalize_adv(raw_adv, gen_engine,
                            size_key if size_key in SIZES else None)
        comfy_steps, comfy_cfg = adv["steps"], adv["cfg"]
        size_key = f"{adv['width']}x{adv['height']}"
        # 生成設定（画像と一緒にサイドカーJSONへ保存する）
        gen_settings = {
            "prompt": prompt,
            "ja": ja_input,
            "engine": gen_engine,
            "size": size_key,
            "seed": seed,
            "model": comfy_model if gen_engine == "comfyui" else None,
            "steps": adv["steps"],
            "cfg": adv["cfg"],
            "adv": adv,
            "ref": ref_name or None,
            "refs": [{"name": r["name"], "role": r["role"]} for r in refs],
            "snap_strength": snap_strength if active_refs else None,
            "snap_mode": snap_mode if active_refs else None,
            "low_power": low_power,
            "seed_random": seed_random,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "size_note": adv.get("size_note") or None,
        }
        _orig_send_json = self.send_json

        def send_generate_json(obj, code=200):
            # 完成と同時に中止されていたら、履歴に残さず消して中止扱い
            if obj.get("ok") and obj.get("file") and obj.get("url") \
                    and _gen_state["cancelled"].is_set():
                purge_output_file(OUTPUTS_DIR / obj["file"])
                obj = {"ok": False, "cancelled": True,
                       "error": "生成を中止しました"}
            # 成功時は設定をサイドカーへ保存し、応答にも含める
            if obj.get("ok") and obj.get("file"):
                settings = dict(gen_settings, file=obj["file"],
                                engine_label=obj.get("engine"),
                                elapsed=obj.get("elapsed"))
                save_sidecar(obj["file"], settings)
                obj = dict(obj, settings=settings)
            _orig_send_json(obj, code)

        self.send_json = send_generate_json
        if not _gen_lock.acquire(blocking=False):
            self.send_json = _orig_send_json
            self.send_json({"ok": False, "error": "生成中です。終わるまで待ってください"}, 409)
            return
        _register_gen(gen_engine)
        out_path = None
        try:
            OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
            if gen_engine == "comfyui":
                out_name = unique_out_name(seed, prefix="mokoapp_comfyui")
                out_path = OUTPUTS_DIR / out_name
                _gen_state["out_path"] = out_path
                snap_refs = [{"image": r["name"], "role": r["role"],
                              "strength": snap_strength}
                             for r in active_refs]
                workflow = build_comfy_workflow(
                    prompt, size_key, seed, comfy_model, comfy_steps,
                    comfy_cfg, snap_refs=snap_refs, adv=adv,
                    low_power=low_power)
                if DRY_RUN:
                    self.send_json({"ok": True, "dry_run": True,
                                    "file": out_name, "url": None,
                                    "comfy_url": comfy_find(),
                                    "workflow": workflow})
                    return
                with _vram_lock:
                    _vram_state["freed"] = False
                t0 = time.time()
                try:
                    comfy_generate(prompt, size_key, seed, comfy_model,
                                   comfy_steps, comfy_cfg, out_path,
                                   snap_strength=snap_strength,
                                   adv=adv, snap_refs=active_refs,
                                   low_power=low_power)
                except ComfyError as e:
                    self.send_json({"ok": False, "error": str(e),
                                    "elapsed": round(time.time() - t0, 1)})
                    return
                if not out_path.is_file():
                    self.send_json({"ok": False,
                                    "error": "ComfyUIの結果ファイルがありません"})
                    return
                self.send_json({"ok": True, "file": out_name,
                                "url": f"/outputs/{out_name}",
                                "elapsed": round(time.time() - t0, 1),
                                "size_note": adv.get("size_note") or None,
                                "engine": "ComfyUI"})
                return
            out_name = unique_out_name(seed)
            out_path = OUTPUTS_DIR / out_name
            _gen_state["out_path"] = out_path
            # 参照ありで小さい指定は約0.5MPで描いてから縮小する
            gen_w, gen_h, need_downscale = ref_gen_size(
                adv["width"], adv["height"], bool(active_refs))
            adv_gen = dict(adv, width=gen_w, height=gen_h)
            gen_out_path = (OUTPUTS_DIR / (out_name + ".tmp.png")
                            if need_downscale else out_path)
            gen_out_name = (out_name + ".tmp.png"
                            if need_downscale else out_name)

            def finish_anima_output():
                if need_downscale and gen_out_path.is_file():
                    resize_png_file(gen_out_path, out_path,
                                    adv["width"], adv["height"])
                    gen_out_path.unlink(missing_ok=True)
                return out_path.is_file()

            if IS_WINDOWS:
                # Windowsモード: wsl.exe経由でWSL内sd-cliを直接実行（常駐なし）
                wsl_cmd = build_wsl_sd_cli_command(
                    prompt, size_key, seed, gen_out_path,
                    snap_strength=snap_strength, adv=adv_gen,
                    refs=active_refs, low_power=low_power)
                if DRY_RUN:
                    self.send_json({
                        "ok": True, "dry_run": True, "file": out_name,
                        "url": None, "wsl_command": wsl_cmd,
                    })
                    return
                t0 = time.time()
                try:
                    returncode, stdout = run_gen_process(wsl_cmd)
                except FileNotFoundError:
                    self.send_json({"ok": False,
                                    "error": "wsl.exe が見つかりません"
                                             "（WSL未導入の可能性）"})
                    return
                elapsed = round(time.time() - t0, 1)
                log_tail = "\n".join(stdout.splitlines()[-20:])
                if returncode == 0 and finish_anima_output():
                    self.send_json({"ok": True, "file": out_name,
                                    "url": f"/outputs/{out_name}",
                                    "elapsed": elapsed,
                                    "engine": "anima-cpu（WSL sd-cli）"})
                else:
                    self.send_json({
                        "ok": False,
                        "error": f"WSL経由のanima-cpu生成に失敗しました"
                                 f"（終了コード {returncode}）。"
                                 f"WSL（{WSL_DISTRO}）と ~/anima を確認してください",
                        "elapsed": elapsed, "log": log_tail})
                return
            cmd = build_command(prompt, size_key, seed, gen_out_name,
                                snap_strength=snap_strength, adv=adv_gen,
                                refs=active_refs, low_power=low_power)
            request = build_server_request(prompt, size_key, seed,
                                           adv=adv_gen)
            if DRY_RUN:
                self.send_json({
                    "ok": True, "dry_run": True, "file": out_name, "url": None,
                    "server_command": build_server_command(
                        "<tmp>/engine.sock", "<tmp>"),
                    "request": request,
                    "command": cmd,
                })
                return
            t0 = time.time()
            if active_refs or low_power:
                # SnapRef／下絵／低負荷（スレッド制限）はsd-server経由では
                # 使えないのでsd-cli直接実行
                (ANIMA_DIR / "refs" / "cache").mkdir(parents=True,
                                                     exist_ok=True)
                env = dict(os.environ,
                           SD_SNAPREF_CACHE="refs/cache")
                returncode, stdout = run_gen_process(
                    cmd, cwd=str(ANIMA_DIR), env=env)
                elapsed = round(time.time() - t0, 1)
                log_tail = "\n".join(stdout.splitlines()[-20:])
                if returncode == 0 and finish_anima_output():
                    self.send_json({"ok": True, "file": out_name,
                                    "url": f"/outputs/{out_name}",
                                    "elapsed": elapsed,
                                    "engine": "sd-cli（参照／低負荷）"})
                else:
                    self.send_json({
                        "ok": False,
                        "error": f"参照生成に失敗しました"
                                 f"（終了コード {returncode}）",
                        "elapsed": elapsed, "log": log_tail})
                return
            # まず常駐sd-serverで生成。失敗したらsd-cli直接実行へフォールバック
            try:
                _engine.draw(request, out_path)
                if not out_path.is_file():
                    raise EngineError("sd-serverの結果ファイルがありません")
                elapsed = round(time.time() - t0, 1)
                self.send_json({"ok": True, "file": out_name,
                                "url": f"/outputs/{out_name}",
                                "elapsed": elapsed,
                                "engine": "sd-server常駐"})
                return
            except EngineError as e:
                server_error = str(e)
                _engine.stop()  # 壊れた常駐を残さない（次回生成で起動し直す）
            returncode, stdout = run_gen_process(cmd, cwd=str(ANIMA_DIR))
            elapsed = round(time.time() - t0, 1)
            log_tail = "\n".join(stdout.splitlines()[-20:])
            if returncode == 0 and out_path.is_file():
                self.send_json({"ok": True, "file": out_name,
                                "url": f"/outputs/{out_name}",
                                "elapsed": elapsed,
                                "engine": "sd-cli（フォールバック）",
                                "log": f"sd-server失敗: {server_error}\n{log_tail}"})
            else:
                self.send_json({"ok": False,
                                "error": f"sd-server失敗（{server_error}）、"
                                         f"sd-cliも終了コード {returncode}",
                                "elapsed": elapsed, "log": log_tail})
        except GenCancelled:
            # 途中画像は履歴に出さず完全削除（完成済みの分は残る）
            purge_output_file(out_path)
            if out_path is not None:
                purge_output_file(
                    out_path.with_name(out_path.name + ".tmp.png"))
            self.send_json({"ok": False, "cancelled": True,
                            "error": "生成を中止しました"})
        except subprocess.TimeoutExpired:
            self.send_json({"ok": False, "error": "生成がタイムアウトしました（30分）"})
        except Exception as e:
            self.send_json({"ok": False, "error": str(e)})
        finally:
            _clear_gen()
            self.send_json = _orig_send_json
            _gen_lock.release()



# ---- 起動時の古いサーバーの置き換え ----
# 更新のたびに再起動すると古いサーバーのターミナルが残り、新しい
# タブが古い版に繋がってしまうことがあった。起動時にポートが
# 使われていたら、相手がイメージクリエイターかどうかを確認し、
# 古いサーバーなら終了させてから起動する。関係ないプログラムの
# 場合は勝手に終了させず、理由を表示して起動を止める。

def _port_connectable(timeout=0.5):
    """ポート8765にTCP接続できるか（何かが待ち受けているか）。"""
    try:
        with socket.create_connection((HOST, PORT), timeout=timeout):
            return True
    except OSError:
        return False


def _probe_old_server():
    """ポート8765の相手がイメージクリエイターか確認する。

    戻り値: (判定, バージョン文字列, 生成中かどうか)
    判定は "ours"（イメージクリエイター）/ "other"（関係ない
    プログラム）/ "none"（何も待ち受けていない）。
    新しい版は /api/identity、古い版はトップページのタイトルで判定。
    """
    base = f"http://{HOST}:{PORT}"
    try:
        req = urllib.request.Request(base + "/api/identity")
        with urllib.request.urlopen(req, timeout=2) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
        if isinstance(data, dict) and data.get("app") == "image-creator":
            return "ours", str(data.get("version") or "?"), \
                bool(data.get("generating"))
    except Exception:
        pass
    try:
        req = urllib.request.Request(base + "/")
        with urllib.request.urlopen(req, timeout=3) as r:
            body = r.read(262144).decode("utf-8", "replace")
    except Exception:
        # HTTPで応答しない＝関係ないプログラムか、応答不能な相手
        return ("other", "", False) if _port_connectable() \
            else ("none", "", False)
    m = re.search(r"<title>イメージクリエイター v([0-9.]+)</title>", body)
    if m and 'id="genstop"' in body:
        return "ours", m.group(1), False
    return "other", "", False


def _post_old_server(path):
    """古いサーバーへ終了リクエストを送る。HTTPステータスを返す。"""
    req = urllib.request.Request(
        f"http://{HOST}:{PORT}{path}", data=b"{}", method="POST",
        headers={"Content-Type": "application/json",
                 "X-Image-Creator": "1"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            r.read()
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None


def _listener_pids_linux(port):
    """Linuxで指定ポートを待ち受けているプロセスのPID一覧（/proc経由）。"""
    inodes = set()
    hexport = "%04X" % int(port)
    for name in ("tcp", "tcp6"):
        try:
            lines = Path(f"/proc/net/{name}").read_text().splitlines()[1:]
        except OSError:
            continue
        for line in lines:
            parts = line.split()
            if len(parts) > 9 and parts[3] == "0A" \
                    and parts[1].rsplit(":", 1)[-1] == hexport:
                inodes.add(parts[9])
    if not inodes:
        return []
    pids = []
    for proc_dir in Path("/proc").iterdir():
        if not proc_dir.name.isdigit():
            continue
        pid = int(proc_dir.name)
        if pid == os.getpid():
            continue
        try:
            fds = list((proc_dir / "fd").iterdir())
        except OSError:
            continue
        for fd in fds:
            try:
                target = os.readlink(fd)
            except OSError:
                continue
            m = re.fullmatch(r"socket:\[(\d+)\]", target)
            if m and m.group(1) in inodes:
                pids.append(pid)
                break
    return pids


def replace_old_server():
    """ポート8765の古いサーバーを終了させる。起動してよければTrue。

    関係ないプログラムが使っている場合や、古いサーバーを終了
    できなかった場合は、理由を表示してFalse（起動を止める）。
    """
    if os.environ.get("MOKOAPP_NO_REPLACE_OLD") == "1":
        return True
    if not _port_connectable():
        return True
    kind, version, generating = _probe_old_server()
    if kind == "none":
        return True
    if kind != "ours":
        print(f"ポート{PORT}は別のプログラムが使用中のため、"
              "起動を中止します。")
        print("そのプログラムを終了するか、"
              "MOKOAPP_NO_REPLACE_OLD=1 でこの確認を無効化してください。")
        return False
    print(f"古いイメージクリエイター（v{version}）が起動中でした。"
          "自動で終了させて、新しい版を起動します。")
    if generating:
        print("古いサーバーで生成中でした。生成は中断されます。")
    # まずサーバーだけ終了（ComfyUI・翻訳モデルはそのまま使う）。
    # 古い版にはこの経路が無い（404）ので、その場合は従来の
    # 終了処理を使う（ComfyUI・翻訳モデルも一緒に終了するが、
    # 新しいサーバーが自動起動し直す）。
    status = _post_old_server("/api/shutdown-server-only")
    if status != 200:
        print("古い版のため、ComfyUI・翻訳モデルも一緒に終了します"
              "（新しい版が自動起動し直します）。")
        _post_old_server("/api/shutdown")
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        if not _port_connectable():
            print("古いサーバーを終了しました。")
            return True
        time.sleep(0.3)
    # 終了リクエストで止まらなかった場合の最終手段。相手が
    # イメージクリエイターだと確認済みの場合だけ、ポートを
    # 掴んでいるプロセスを特定して終了する。
    pids = (_listener_pids_windows(PORT) if IS_WINDOWS
            else _listener_pids_linux(PORT))
    for pid in pids:
        _kill_pid_tree(pid)
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if not _port_connectable():
            print("古いサーバーを終了しました。")
            return True
        time.sleep(0.3)
    print(f"古いサーバーを終了できなかったため、起動を中止します。"
          f"古いターミナルを手動で閉じてから起動し直してください。")
    return False


def main():
    global _http_server
    # Ctrl+C (SIGINT) でも kill (SIGTERM) でも、常駐sd-serverを止めて終わる
    def _interrupt(signum, frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, _interrupt)
    try:
        sys.stdout.reconfigure(line_buffering=True)
    except Exception:
        pass
    if not replace_old_server():
        raise SystemExit(1)
    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError as e:
        print(f"ポート{PORT}で起動できませんでした: {e}")
        print("古いサーバーや別のプログラムがポートを使っていないか"
              "確認してください。")
        raise SystemExit(1)
    server.daemon_threads = True
    _http_server = server
    print(f"イメージクリエイター v{APP_VERSION}: http://localhost:{PORT}/")
    try:
        cleanup_trash()   # ゴミ箱の30日期限切れを起動時に掃除
    except Exception:
        pass
    start_heartbeat_monitor()
    maybe_autostart_comfy()
    maybe_autostart_llama()
    if not DRY_RUN and os.environ.get("MOKOAPP_NO_BROWSER") != "1":
        threading.Timer(
            0.5, lambda: webbrowser.open(f"http://localhost:{PORT}/")
        ).start()
    if DRY_RUN:
        print("ドライランモード（sd-server / sd-cliは実行しません）")
    print("止めるには画面右上の「閉じる」ボタン、ブラウザのタブを閉じる、"
          "または Ctrl+C（常駐sd-serverも一緒に止まります）")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n終了しました")
    finally:
        _engine.close()
        server.server_close()


if __name__ == "__main__":
    main()
