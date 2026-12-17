---
name: pptx-toolkit
description: PowerPoint（.pptx）ファイルの中身の読み取り、テキストの一括置換、新規作成をPythonスクリプトで確実に実行する。「pptxの中身を読んで」「PowerPointの文字を置換して」「pptxファイルを新規作成して」といった依頼で使う。
---

# PowerPoint 操作スキル（SKILL.md + scripts の型）

定型処理やファイル操作を AI の手作業に頼らず、同梱のプログラム（`scripts/pptx_helper.py`）で毎回正確に実行するスキルです。  
追加の外部ライブラリは不要で、Python 3.9 以上の標準ライブラリのみで動作します。

## 使えるコマンド

### 1. `.pptx` の中身を読み取る（`read`）

```bash
python3 .agents/skills/pptx-toolkit/scripts/pptx_helper.py read <input.pptx>
```

スライド番号ごとのテキストを JSON または標準出力で取り出せます（`--json` オプションで JSON 出力）。

### 2. `.pptx` 内のテキストを置換して保存する（`replace`）

```bash
python3 .agents/skills/pptx-toolkit/scripts/pptx_helper.py replace <input.pptx> <output.pptx> --old "置換前" --new "置換後"
```

### 3. `.pptx` を新規作成する（`create`）

```bash
python3 .agents/skills/pptx-toolkit/scripts/pptx_helper.py create <output.pptx> --title "スライドタイトル" --body "本文1行目\n本文2行目"
```

## 手順

1. ユーザーから対象の `.pptx` パスとやりたいこと（読み取り／置換／新規作成）を確認する。
2. 該当するサブコマンドを `scripts/pptx_helper.py` で実行する。
3. 実行結果（抽出したテキストや保存先パス）をユーザーに報告する。
