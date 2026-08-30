# KH2FM Battle Timer

Steam版 KINGDOM HEARTS HD 1.5+2.5 ReMIX（KH2FM）の強制戦闘162件
（ボス戦・イベント雑魚戦）に、ゲーム内純正UIの**経過時間カウントアップタイマー**を
追加するmodです。
英語版・日本語版の両対応。

An OpenKH mod that adds an **in-game count-up battle timer** to 162 forced
battles (bosses and forced mob fights) in KH2FM on Steam, for RTA practice.
Works with both the English and Japanese game versions.

## プレビュー / Preview

| | | |
|---|---|---|
| ![Lingering Will](images/preview-lingering-will.jpg) | ![Roxas](images/preview-roxas.jpg) | ![Data Vexen](images/preview-data-vexen.jpg) |
| 留まりし思念戦 / Lingering Will | ロクサス編 / Roxas prologue | データ・ヴィクセン戦 / Data Vexen |

## ダウンロード / Download

`kh2-battle-timer.zip` は **[Releases](https://github.com/Moon-Lx/SpeedrunTools/releases)** から入手してください。
Get `kh2-battle-timer.zip` from the **[Releases](https://github.com/Moon-Lx/SpeedrunTools/releases)** page.

## ドキュメント / Documentation

- [導入手順（日本語）](./導入手順.md)
- [Installation Guide (English)](./Installation_Guide_EN.md)
- [対象外戦闘一覧 / Excluded Battles（日英）](./対象外戦闘一覧_Excluded_Battles.md)

## 特徴 / Features

- 戦闘開始で自動スタート、ポーズ・ムービーで停止（IGT）、勝敗で停止、
  リトライで0から再計測 / Starts with the battle, pauses during menus and
  cutscenes (IGT), stops on victory/defeat, resets on retry
- エンジン純正のミッション機構のみで動作（常駐ツール・スクリプト不要）/
  Runs purely on the game's mission system — no resident tools or scripts
- panacea方式のためゲームファイル無改変 / Loads via panacea; no game files
  are modified

## tools/

mod生成用スクリプト（開発者向け・参考）。ゲームデータの抽出環境が別途必要です。
Build scripts for the mod (for reference; require a separate game-data
extraction setup).

## 注意 / Notice

無断での再配布は禁止します。
Redistribution without the author's permission is prohibited.
