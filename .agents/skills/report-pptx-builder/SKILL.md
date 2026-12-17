---
name: report-pptx-builder
description: 報告資料の構成案（JSON）や既存PowerPoint（.pptx）をもとに、自社デザインルール（report-slide-style）を適用した.pptxファイルを生成・読み取り・テキスト置換する。「報告資料をpptxで出力して」「pptxの中身を読んで」「先月のpptxの数値を差し替えて」といった依頼で使う。
---

# 報告資料 `.pptx` 生成・編集スキル（③ SKILL.md + scripts の型）

**① `report-slide-style`** のデザインルール（配色 `#1B365D` / `#0077C8`・レイアウト）と **② `report-slide-draft`** で作成した構成案をもとに、同梱の Python スクリプト（`scripts/build_report_pptx.py`）で実際の `.pptx` ファイルを生成・編集するスキルです。  
追加の外部ライブラリは不要で、Python 3.9 以上の標準ライブラリのみで動作します。

## 使えるコマンド

### 1. 構成 JSON から報告資料 `.pptx` を生成する（`build`）

```bash
python3 .agents/skills/report-pptx-builder/scripts/build_report_pptx.py build <spec.json> <output.pptx>
```

`spec.json` の形式（`report-slide-draft` の出力をそのまま JSON にした形）：

```json
{
  "title": "2026年11月度 営業実績報告",
  "subtitle": "第一営業部 定例報告会｜2026年12月5日",
  "slides": [
    {
      "heading": "結論：売上は目標比108%で達成",
      "bullets": [
        "月間売上：5,400万円（目標 5,000万円）",
        "新規契約件数：18件（目標 15件）"
      ]
    }
  ]
}
```

### 2. 既存 `.pptx` の中身を読み取る（`read`）

```bash
python3 .agents/skills/report-pptx-builder/scripts/build_report_pptx.py read <input.pptx>
```

### 3. 既存 `.pptx` 内のテキストを置換して保存する（`replace`）

```bash
python3 .agents/skills/report-pptx-builder/scripts/build_report_pptx.py replace <input.pptx> <output.pptx> --old "11月度" --new "12月度"
```

## 手順

1. 新規作成の場合：`report-slide-draft` で作った構成を JSON ファイル（または一時ファイル）にまとめ、`build` コマンドで `.pptx` を生成する。
2. 既存資料の流用・更新の場合：`read` で中身を確認し、`replace` で必要な箇所を差し替える。
3. 生成・更新した `.pptx` のファイルパスとスライド枚数をユーザーに報告する。
