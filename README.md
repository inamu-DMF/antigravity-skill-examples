# Antigravity スキル 3つの型（報告資料作成シリーズ）

Google Antigravity で使える「スキル」の参考例です。  
**「報告資料作成」** という 1 つのテーマで、3 つの型（① `SKILL.md` だけ → ② 見本つき → ③ プログラムつき）が段階的に繋がって使えるように構成しています。

## 3つの型と繋がり

| 型 | スキル名 | フォルダ構成 | 役割（報告資料作成での使い分け） |
|---|---|---|---|
| ① `SKILL.md` だけ | [`report-slide-style`](.agents/skills/report-slide-style/) | `SKILL.md` | **デザイン統一**：報告資料の配色・フォント・1スライド1メッセージの基本ルールを定義 |
| ② 見本つき | [`report-slide-draft`](.agents/skills/report-slide-draft/) | `SKILL.md` + `examples/` | **構成・原稿作成**：過去の良質な報告資料の見本に沿って、説得力のあるスライド構成案を作成 |
| ③ プログラムつき | [`report-pptx-builder`](.agents/skills/report-pptx-builder/) | `SKILL.md` + `scripts/` | **`.pptx` 生成・編集**：①のデザインと②の構成案をもとに、Python スクリプトで `.pptx` を自動生成・読み取り・置換 |

### 繋げて使う流れ

1. **① `report-slide-style`** で社内の報告資料デザインの基準（色・文字サイズ・余白）を押さえる
2. **② `report-slide-draft`** にメモや数値を渡し、`examples/` の見本に沿ったスライド構成（タイトル・結論・各スライド本文）を作る
3. **③ `report-pptx-builder`** のスクリプトで、②の構成を ①のデザインルールが適用された `.pptx` ファイルとして書き出す（既存 `.pptx` の読み取り・文字置換も可能）

> それぞれ単体でも動作し、続けて依頼すると ①→②→③ が連携します。

## 使い方

1. このリポジトリをクローンまたはダウンロード（`Code` → `Download ZIP`）して、Antigravity で作業フォルダとして開きます。
2. `.agents/skills/` 配下に 3 つのスキルが配置されているため、そのままチャットで依頼できます。
3. 自分のプロジェクトや PC 全体で使いたい場合は、`.agents/skills/` の**中にある各スキルフォルダ**を以下の場所へコピーしてください。
   - 特定フォルダのみ：`<作業フォルダ>/.agents/skills/`
   - PC 全体：Mac `~/.gemini/config/skills/` ／ Windows `C:\Users\<ユーザー名>\.gemini\config\skills\`

## テストの実行（③のプログラム確認）

Python 3.9 以上があれば追加ライブラリなしで動作・テストできます。

```bash
python3 -m unittest discover -s tests
```
