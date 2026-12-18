# Antigravity 参考スキル：報告資料作成（`report-slide-creator`）

Google Antigravity で使える「スキル」の参考例です。  
**「報告資料作成」** をテーマに、1 つのスキルの中に **①手順・ルール（`SKILL.md`）＋ ②見本（`examples/`）＋ ③プログラム（`scripts/`）** をすべてまとめた構成になっています。

## フォルダ構成（1スキル統合版）

```text
.agents/skills/report-slide-creator/
├── SKILL.md                             ← ① ルール・手順書（デザイン基準＋進め方）
├── examples/                            ← ② 見本（良い構成の例 2本）
│   ├── monthly-sales-report.md
│   └── project-progress-report.md
└── scripts/                             ← ③ プログラム（.pptx 生成・読み取り・置換）
    └── build_report_pptx.py
```

## 使い方

1. このリポジトリをクローンまたはダウンロード（`Code` → `Download ZIP`）して、Antigravity で作業フォルダとして開きます。
2. `.agents/skills/report-slide-creator/` が自動認識されるため、そのままチャットで「メモから報告資料の `.pptx` を作って」などと依頼できます。
3. 自分のプロジェクトや PC 全体で使いたい場合は、`report-slide-creator/` フォルダを以下の場所へコピーしてください。
   - 特定フォルダのみ：`<作業フォルダ>/.agents/skills/`
   - PC 全体：Mac `~/.gemini/config/skills/` ／ Windows `C:\Users\<ユーザー名>\.gemini\config\skills\`

## テストの実行

Python 3.9 以上があれば追加ライブラリなしで動作・テストできます。

```bash
python3 -m unittest discover -s tests
```
