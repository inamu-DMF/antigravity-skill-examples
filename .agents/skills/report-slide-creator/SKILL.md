---
name: report-slide-creator
description: 報告資料の作成を一気通貫で行うスキル。自社デザインルール（配色・フォント・1スライド1メッセージ）の適用、examplesフォルダ内の見本に沿った構成案・原稿の作成、scripts/build_report_pptx.pyを使ったPowerPoint（.pptx）の生成・読み取り・置換まで対応する。「報告資料を作って」「月次報告のpptxを作成して」「既存のpptxの中身を読んで差し替えて」といった依頼で使う。
---

# 報告資料作成スキル（`SKILL.md` ＋ `examples/` ＋ `scripts/` 統合型）

報告資料の作成に必要な **①デザインルール（`SKILL.md`）**・**②構成の見本（`examples/`）**・**③`.pptx` 生成／編集プログラム（`scripts/`）** を 1 つのスキルフォルダにまとめた完成形サンプルです。

---

## 1. 自社デザイン基準（ルール）

### カラーパレット（4色以内）

| 役割 | カラーコード | 用途 |
|---|---|---|
| プライマリ | `#1B365D`（ディープネイビー） | 表紙背景・ヘッダー帯・主要見出し |
| アクセント | `#0077C8`（コーポレートブルー） | 強調ポイント・カード枠線・数値強調 |
| ベース背景 | `#FFFFFF` / `#F5F7FA` | スライド背景・カード面 |
| 本文テキスト | `#222222` / `#555555` | 本文・補足注記 |

### フォント・レイアウト

- 日本語：`Noto Sans JP`（代替：`Hiragino Sans`, `Yu Gothic UI`, sans-serif）
- 英数字：`Inter`（代替：`Arial`, sans-serif）
- **結論ファースト（1スライド1メッセージ）**：各スライド上部に「伝えたい結論」を 1 行で置き、その下に根拠となる数値・箇条書き（最大 4〜5 項目）を並べる。

---

## 2. 報告資料から `.pptx` を出力する基本手順

1. **見本の確認**：依頼内容に最も近い見本を `examples/` から少なくとも 1 つ読み込む。
   - 売上・KPI・月次の定例報告 → `examples/monthly-sales-report.md`
   - プロジェクト進捗・課題報告 → `examples/project-progress-report.md`
2. **情報の整理**：ユーザーのメモやデータから「タイトル・サブタイトル」「結論サマリー」「詳細スライド」「ネクストアクション」を整理する。
   - 不足している数値や期限は勝手に創作せず、`【要確認：〇〇】` と明記する。
3. **見本形式で下書きし、`.pptx` に変換出力する（必須）**：
   - 見本と同じ Markdown 形式（または JSON）で構成を書き出し、必ず `scripts/build_report_pptx.py build` を実行して **`.pptx` ファイルとして出力** する。

---

## 3. `.pptx` 生成・編集（`scripts/build_report_pptx.py`）の使い方

Python 3.9 以上の標準ライブラリのみで動作します（追加ライブラリ不要）。

### A. Markdown（見本と同じ形式）または JSON から `.pptx` を生成する（`build`）

```bash
# Markdown から直接 .pptx を生成
python3 .agents/skills/report-slide-creator/scripts/build_report_pptx.py build <draft.md> <output.pptx>

# 例：見本をそのまま .pptx にしてみる
python3 .agents/skills/report-slide-creator/scripts/build_report_pptx.py build \
  .agents/skills/report-slide-creator/examples/monthly-sales-report.md \
  report.pptx
```

### B. 既存 `.pptx` の中身を読み取る（`read`）

```bash
python3 .agents/skills/report-slide-creator/scripts/build_report_pptx.py read <input.pptx>
```

### C. 既存 `.pptx` 内のテキストを置換して保存する（`replace`）

```bash
python3 .agents/skills/report-slide-creator/scripts/build_report_pptx.py replace <input.pptx> <output.pptx> --old "11月度" --new "12月度"
```
