<div align="center">

<img src="docs/assets/equinox.jpg" alt="GeaconEquinox — 太陽と月、二つの相を結ぶ回路の紋章" width="460">

# GeaconEquinox
### ジーコン・エクイノックス

**光と影が、同じ重さになる場所。**

*Where light and shadow find their balance.*

Split keyboard · Dual optical pointing · US / JIS · ZMK

[The Pair](#the-pair--対の存在) · [Anatomy](#anatomy--ふたつの感覚) · [Interface](#interface--境界を渡る) · [Keymap](#keymap--指先の地図) · [Guide](docs/firmware.md)

</div>

---

## The Pair | 対の存在

Solsticeが、光と影の極点を司るなら。<br>
Equinoxは、そのふたつが釣り合う瞬間を司る。

一方は昼と夜の長さが最も離れる「至」。もう一方は、その境界が重なる「分」。<br>
同じ一年を巡りながら、異なる節目を刻むふたつの名。

GeaconEquinoxは、[GeaconSolstice](https://github.com/te9no/zmk-config-GeaconSolstice)と対をなす分割キーボード。<br>
その系譜を受け継ぎながら、左右に異なる光学の感覚を宿す。<br>
同じ形に揃えるのではなく、違うものが、ひとつの操作に落ち着くこと。<br>
この装置における均衡は、対称ではなく、調和である。

## Classification | 分類

| | |
| :-- | :-- |
| **Name / 名称** | GeaconEquinox — ジーコン・エクイノックス |
| **Archetype / 象徴** | 昼夜の均衡・二相の調和 |
| **Counterpart / 対の存在** | GeaconSolstice |
| **Form / 形態** | 左右分割・デュアルポインティング |
| **Nature / 性質** | 異なる感覚を、ひとつの意図へ |

## Emblem | 太陽と月の紋章

ひとつの顔に、太陽と月。<br>
外へ広がる光と、内へ抱く影が、中央の線で出会う。

紋章から伸びる回路は、その均衡を指先へ運ぶ道。<br>
星は方位を示し、ふたつの相は同じ笑みを共有する。<br>
離れていても、対立してはいない。

## Anatomy | ふたつの感覚

**Left — 光を読む。**<br>
PAT9125ELによる光学ダイヤル。通常はスクロール、レイヤー1ではダイヤルコントローラとして働き、
Centralとして両手の信号をPCへ届ける。

**Right — 軌道を描く。**<br>
PMW3610のトラックボール。指先が描く軌跡を受け取り、
Peripheralとして左手とBLEでつながる。

左右で異なるセンサーを用いながら、操作する先はひとつ。<br>
手を置く場所を大きく変えずに、文字と座標のあいだを行き来するための構成。

## Interface | 境界を渡る

**ふたつの配列。**<br>
右手はUS/JISの物理配列に対応。組み立てた配列に合わせて、
左右一組のファームウェアを選ぶ。

**受け継がれる操作。**<br>
Solsticeを参照した、通常・Fn・Mouse・Scroll・Bluetoothの5レイヤーに、専用のDialレイヤーを加えた構成。
Spaceを長押しすればFnへ。ポインティングはスクロールへ姿を変える。
↑キーは短押しで上矢印、長押しでトラックボールのカーソル移動を優先します（US/JIS共通）。

**もうひとつの読み方。**<br>
Fn＋TabでLayout Shiftを切り替える。US/JISどちらの構成にも備え、
切り替えた状態は再起動後も引き継ぐ。

**WindowsからMacへ。**<br>
Fn＋TでMacレイヤーをON/OFF。Mac時はCtrl/Escキーが「長押しCommand・短押しEsc」、
WinキーがControlになる。他のキーとFn＋TabのJIS/US切り替えはそのまま。
OSを自動検出するものではなく、再起動後はWindows配置に戻る。
固定のCtrl付きショートカットやStudioのマクロ内部は自動変換しない。
既存の0〜5番レイヤーを保持し、Macは6番、Dial終了操作を守る自動補助は7番。
Studioでキーマップを保存済みの場合は新しいFn＋Tが適用されないことがあるため、
FncのT位置に「レイヤー6のトグル」があるか確認する。設定リセットは不要な限り行わない。

[USキーマップ](config/GeaconEquinox_US.keymap) · [JISキーマップ](config/GeaconEquinox_JIS.keymap)

## Keymap | 指先の地図

ふたつの配列、ひとつの操作感。実際のキー位置とキーマップから生成した図です。
キー中央はタップ、下段は長押し。`LT n`は長押しでレイヤーn、`TRANS`は下のレイヤーに委ねるキーです。
図はリポジトリの初期設定を示し、Studioで変更した内容は含みません。

### US

![US — 通常レイヤー](keymap-svg/GeaconEquinox_US-base.svg)

<details>
<summary>USの全8レイヤー（Mac・自動補助を含む）を見る</summary>

![US — Def / Fnc / Mouse / Scr / BT / Dial](keymap-svg/GeaconEquinox_US.svg)

</details>

### JIS

![JIS — 通常レイヤー](keymap-svg/GeaconEquinox_JIS-base.svg)

<details>
<summary>JISの全8レイヤー（Mac・自動補助を含む）を見る</summary>

![JIS — Def / Fnc / Mouse / Scr / BT / Dial](keymap-svg/GeaconEquinox_JIS.svg)

</details>

`DIAL / MENU`はダイヤルメニュー、`SELECT / EXIT`はタップで選択・長押しで終了。
`US/JIS / SHIFT`はLayout Shiftの切り替えを表します。
図の[生成・更新方法](docs/keymap-diagrams.md)。

## Field Guide | 手に取るために

[ファームウェアと導入・ビルド](docs/firmware.md) · [配線とハードウェア](docs/hardware.md)

ファームウェアは左右×US/JISの4構成。日次ビルドチェックと、
ソース更新時に生成物を同じブランチへ保存するワークフローを備える。

> **実機検証は未完了です。** ビルド確認と実機確認は区別しています。
> 導入前に[検証状況](docs/firmware.md#検証状況)をご確認ください。Solstice用ファームウェアとは互換ではありません。

## Lineage | 系譜

[GeaconSolstice](https://github.com/te9no/zmk-config-GeaconSolstice) — 対となる存在、配列と操作の系譜。<br>
[MeKaBu / TBENC](https://github.com/te9no/zmk-config-MKB2/tree/TBENC) — 左手の光学入力の実装参照。

## Acknowledgements | この回路に流れるもの

この装置は、ひとりの手だけでは生まれなかった。<br>
光を読むコード、配列を翻訳する仕組み、離れた両手を結ぶ基盤。<br>
そのひとつひとつを作り、公開し、育ててきた方々に感謝します。

### 指先に届く仕組み

- **[cormoran](https://github.com/cormoran)** — [ZMKフォーク](https://github.com/cormoran/zmk)、[Custom Studio RPC対応PMW3610ドライバ](https://github.com/cormoran/zmk-driver-pmw3610-with-custom-studio-rpc)、[LED Animation](https://github.com/cormoran/zmk-driver-animation)、[Ext Power Transient](https://github.com/cormoran/zmk-driver-ext-power-transient)。光学入力とその内部を観測する仕組みから、光で状態を伝え、必要なときに電源を届ける仕組みまで、Equinoxを広く支えてくださったことに。LED構成は[SparAkashaAnanta](https://github.com/te9no/zmk-config-SparAkashaAnanta)を参照しています。
- **[caksoylar](https://github.com/caksoylar)** — [RGB LED Widget](https://github.com/caksoylar/zmk-rgbled-widget)。XIAO内蔵の小さな光に、電池・接続・レイヤーの状態を託す仕組みに。
- **[kot149](https://github.com/kot149)** — [Layout Shift](https://github.com/kot149/zmk-layout-shift)。OS配列とキーコードの違いを橋渡しし、使い慣れた操作を保つ仕組みに。
- **[sekigon-gonnoc](https://github.com/sekigon-gonnoc)** — [CDC ACM Bootloader Triggerの原流](https://github.com/sekigon-gonnoc/zmk-feature-cdc-acm-bootloader-trigger)。USBシリアルから書き込みモードへ移る仕組みに。Equinoxでは[cormoran版](https://github.com/cormoran/zmk-feature-cdc-acm-bootloader-trigger)を経た[te9no版](https://github.com/te9no/zmk-feature-cdc-acm-bootloader-trigger)を使用しています。

### 光学入力の系譜

採用したPMW3610モジュールの先にも、受け継がれてきた仕事があります。

- **[badjeff](https://github.com/badjeff)** — [PMW3610ドライバ](https://github.com/badjeff/zmk-pmw3610-driver)。[cormoranの従来ドライバ](https://github.com/cormoran/zmk-pmw3610-driver)のフォーク元として、現在の実装を支える基礎に。
- **[ufan](https://github.com/ufan)** — [ZMK PixArtセンサードライバ](https://github.com/ufan/zmk/tree/support-trackpad)。PMW3610ドライバのREADMEで先行実装として挙げられている仕事に。
- **[inorichi](https://github.com/inorichi)** — [PMW3610ドライバ](https://github.com/inorichi/zmk-pmw3610-driver)。同じく、その実装の土台となった仕事に。
- **[sekigon-gonnoc](https://github.com/sekigon-gonnoc)** — [高分解能ダイヤルドライバ](https://github.com/sekigon-gonnoc/zmk-driver-hires-dial)。PAT9125ELによるスクロールとRadial Controllerの実装に。
- **[taichan1113](https://github.com/taichan1113)** — TBENCと同じ系譜の[PAT9125ドライバ](https://github.com/taichan1113/zmk-driver-pat9125)。初期立ち上げで使用した光学入力の実装に。
- **Zephyrの入力ドライバ開発者の皆さん** — PMW3610実装の参考となった[Zephyrドライバ](https://github.com/zephyrproject-rtos/zephyr/blob/main/drivers/input/input_pmw3610.c)、そして採用PAT9125ドライバの基礎となる[PAT912xドライバ](https://github.com/zephyrproject-rtos/zephyr/blob/main/drivers/input/input_pat912x.c)に。PAT912xソースにはGoogle LLCの著作権表記があります。

### 両手を支える基盤

- **[ZMKのコントリビューターの皆さん](https://github.com/zmkfirmware/zmk)** — キー入力、レイヤー、分割接続、Studioを支えるファームウェアに。
- **[Zephyr Projectの皆さん](https://github.com/zephyrproject-rtos/zephyr)** — 無線・USB・デバイスドライバと、それらが動く土台に。採用ZMKを通して[ZMK向けZephyrフォーク](https://github.com/zmkfirmware/zephyr)を利用しています。

このリポジトリでは、さらにte9noの[3-wire SPIモジュール](https://github.com/te9no/zmk-driver-spi-three-wire)と[共通ビルド基盤](https://github.com/te9no/zmk-workspace)を組み合わせています。

ここで紹介したのは、直接採用したモジュールと、README・フォーク情報から確認できた主な系譜です。<br>
名前を挙げきれない依存ライブラリ、修正、レビュー、文書化にも敬意を込めて。各プロジェクトのライセンスと著作権表記は、それぞれのリポジトリを参照してください。

---

<div align="center">

*Solstice marks the extremes. Equinox holds the balance.*

**極点に、Solstice。均衡に、Equinox。**

</div>

## US・JISの物理配列を選ぶ

通常の左親機には `geacon_equinox_left.uf2`、右子機には `geacon_equinox_right.uf2` を書き込みます。どちらも初期配列はUSで、JISも同じUF2で選べます。旧JIS初期版でStudioのキー割り当てを編集している場合は、更新前にバックアップし、更新後にキー位置を確認してください。

`settings_reset.uf2` は設定消去用です。通常更新や配列切り替えには不要です。使用すると書き込んだ側の保存設定とペアリング情報が消去されるため、必要な設定をバックアップし、初期化後はその側の通常UF2を書き戻してください。

1. 左手をUSB接続し、[ZeroShift設定画面](https://te9no.github.io/zmk-feature-zeroshift/)を開きます。
2. 「物理配列（両側共通）」で US（63キー）または JIS（64キー）を選んで保存します。左右どちらのタブも同じ設定を編集します。
3. 左手を再起動します。右手は左手と接続した時点で配列が同期されます。「ファームの初期配列」を保存して再起動すると初期配列に戻ります。

Studioの物理レイアウト選択からも試せます。こちらは選択時にプレビューし、保存すると次回起動に引き継ぎます。共通キーの編集は両配列に反映され、配列固有のキーには個別の割り当てが残ります。Fnレイヤーの `&tog_ls` はOS向けの記号変換に使います。トラボの向き補正は両配列共通です。
