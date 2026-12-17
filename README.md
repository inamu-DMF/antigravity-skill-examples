# Antigravity スキル 3つの型（参考サンプル集）

Google Antigravity で使える「スキル」の参考例です。  
研修資料 **P3-6「スキルの3つの型」** に対応した3種類のサンプルを収録しています。

## 収録している3つの型

| 型 | フォルダ構成 | スキル名 | 内容 |
|---|---|---|---|
| ① `SKILL.md` だけ | `SKILL.md` | [`company-slide-style`](.agents/skills/company-slide-style/) | 資料作成時に自社指定の色・フォント・レイアウトを適用し、デザインを統一する |
| ② 見本つき | `SKILL.md` + `examples/` | [`internal-announcement`](.agents/skills/internal-announcement/) | 過去の社内連絡文を見本として同梱し、同じ形式・トーンで案内文を作成する |
| ③ プログラムつき | `SKILL.md` + `scripts/` | [`pptx-toolkit`](.agents/skills/pptx-toolkit/) | `.pptx` ファイルの中身の読み取り・テキスト置換・新規作成を Python スクリプトで確実に実行する |

## 使い方

1. このリポジトリをクローンまたはダウンロード（`Code` → `Download ZIP`）して、Antigravity で作業フォルダとして開きます。
2. `.agents/skills/` 配下にスキルが配置されているため、そのままチャットで依頼できます。
3. 自分のプロジェクトや PC 全体で使いたい場合は、`.agents/skills/` の**中にある各スキルフォルダ**（例：`internal-announcement/`）を以下の場所へコピーしてください。
   - 特定フォルダのみ：`<作業フォルダ>/.agents/skills/`
   - PC 全体：Mac `~/.gemini/config/skills/` ／ Windows `C:\Users\<ユーザー名>\.gemini\config\skills\`

## テストの実行（③のプログラム確認）

Python 3.9 以上があれば追加ライブラリなしで動作・テストできます。

```bash
python3 -m unittest discover -s tests
```
