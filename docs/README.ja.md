# stack-diagram-local

[English](../README.md) | **日本語**

Azure・AWS・Google Cloud の構成図を、各社の公式アイコンで描くエージェント用スキルです。**完全にオフラインで動きます。** ネットワークに一切接続しないので、Microsoft 365 Copilot のエージェントのコード実行環境のように、ネットにつながらないサンドボックスでも使えます。

[caru-ini/stack-diagram](https://github.com/caru-ini/stack-diagram)（MIT）から派生したプロジェクトです。描画の仕組みは同じで、次の4点が違います。

- **ネットワークを使わない。** スキルのスクリプトはどこにも接続しません。push のたびに CI のガードで確認しています。
- **対象は Azure・AWS・Google Cloud だけ。** アイコンは、利用者が自分で公式ページからダウンロードした zip から、最初に一度だけパックを作って使います。それ以外の製品は、同梱のピクトグラムと製品名で描きます。
- **共有機能はない。** ギャラリーへの投稿や公開の機能はありません。
- 完成した図に**フッターはない。**

## 仕組み

| もの | 出どころ | このリポジトリに含むか |
| --- | --- | --- |
| 描画の仕組み（テンプレート、`build.py`、`render_png.py`、`to_drawio.py`） | このリポジトリ | 含む |
| フォント（Geist、JetBrains Mono） | 同梱、SIL OFL 1.1 | 含む |
| 汎用アイコン（利用者、ブラウザ、サーバーなど） | 同梱、MIT | 含む |
| Lucide アイコン（よく使うもの約100個） | 同梱、ISC | 含む |
| Azure のアイコン | 利用者が Microsoft からダウンロード | **含まない** |
| AWS のアイコン | 利用者が AWS からダウンロード | **含まない** |
| Google Cloud のアイコン | 利用者が Google からダウンロード | **含まない** |

各社はアイコンを構成図やドキュメントのために提供していて、それ以外の権利は留保しています。そのため、このリポジトリにはアイコンを一切入れていません。利用者が各社の公式ページからダウンロードし、`setup_icons.py` で手元のスキルの中にパックを作ります。パックは git の対象外にしてあり、誤ってコミットすると CI のガードが失敗します。

## 準備

1. スキルを入手します。このリポジトリを clone するか、[Releases](https://github.com/lunardial/stack-diagram-local/releases/latest) から `stack-diagram.zip` をダウンロードします。
2. 必要なアイコンを各社の公式ページからダウンロードします。利用条件も同じページで確認してください。

   | ベンダー | 公式ページ | ダウンロードするファイル |
   | --- | --- | --- |
   | Azure | [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/) | `Azure_Public_Service_Icons_V*.zip` |
   | AWS | [AWS architecture icons](https://aws.amazon.com/architecture/icons/) | アイコンパッケージ `Icon-package_*.zip` |
   | Google Cloud | [Google Cloud icons](https://cloud.google.com/icons) | `core-products-icons.zip` と `category-icons.zip` |

3. パックを作ります。ダウンロードした zip をすべて渡してください。どのベンダーのものかは中身から自動で判定します。

   ```bash
   python3 skills/stack-diagram/scripts/setup_icons.py ~/Downloads/Azure_Public_Service_Icons_V*.zip
   ```

   `skills/stack-diagram/assets/packs/azure.json`（他社なら `aws.json`、`gcp.json`）ができます。パックに入るのはサービス・製品の SVG だけで、中身はそのままです。zip に入っている PDF やスライドは入りません。各社がアイコンを更新したら、もう一度実行してください。

<details>
<summary>Azure をコマンドでダウンロードする</summary>

公式ページではダウンロードの前に利用条件への同意を求められますが、コマンドだとその画面を通りません。先に[公式ページ](https://learn.microsoft.com/azure/architecture/icons/)で条件を読んでから実行してください。要点は、用途が構成図・研修資料・ドキュメントであること、切り抜き・反転・回転をしないこと、自分の製品を表すために使わないことです。

```powershell
# Windows（PowerShell）
$zip = "$HOME\Downloads\Azure_Public_Service_Icons_V25.zip"
curl.exe -fL -o $zip https://arch-center.azureedge.net/icons/Azure_Public_Service_Icons_V25.zip
python skills/stack-diagram/scripts/setup_icons.py $zip
```

```bash
# macOS / Linux
curl -fL -o ~/Downloads/Azure_Public_Service_Icons_V25.zip https://arch-center.azureedge.net/icons/Azure_Public_Service_Icons_V25.zip
python3 skills/stack-diagram/scripts/setup_icons.py ~/Downloads/Azure_Public_Service_Icons_V25.zip
```

V25 は2026年12月時点の最新版です。アドレスが使えなくなっていたら、公式ページで新しい版の番号を確認してください。

</details>

使わないベンダーのパックは作らなくてかまいません。図に必要なパックがない場合、スキルはそのことを伝え、その箱はピクトグラムで描きます。

## コーディングエージェントで使う

`skills/stack-diagram` を（パックを作った状態で）エージェントのスキルフォルダにコピーするか、リンクします（Claude Code なら `~/.claude/skills/`）。あとは図を頼むだけです。

> Azure の構成を描いて：Japan East の App Service の前段に Front Door。App Service は VNet 内のプライベートエンドポイント経由で Azure SQL Database と Key Vault につなぐ。

結果はひとつの自己完結した HTML ファイルです（フォントとアイコンを埋め込み済みで、オフラインで開けます）。頼めばライト・ダークの PNG も作り、React コンポーネントにもできます。手で直したいときは draw.io ファイルも作れます。draw.io のデスクトップ版か VS Code の draw.io 拡張で開いてください（フォントとアイコンは埋め込み済みなので、これもオフラインで開けます）。

リポジトリの構成図も描けます。インフラ設定（Bicep、CloudFormation、Terraform など）、依存関係、CI、環境変数の名前を読み取り、図に入れなかったサービスは一覧で伝えます。

> このリポジトリの構成図を描いて。

### PNG と draw.io を使うとき

HTML だけなら Python があれば作れます。PNG と draw.io ファイルには Playwright も必要です。グローバルの Python を汚さないよう、仮想環境（venv）に入れます。1台につき1回だけ実行してください。

```bash
# macOS / Linux
python3 -m venv ~/.venvs/stack-diagram
~/.venvs/stack-diagram/bin/python -m pip install playwright
```

```powershell
# Windows（PowerShell）
python -m venv $HOME\.venvs\stack-diagram
& $HOME\.venvs\stack-diagram\Scripts\python.exe -m pip install playwright
```

スキルは作業フォルダの `.venv` を先に探し、なければこの venv を使います。ブラウザは PC の Chrome か Edge を使います。どちらもない場合は、同じ Python で `-m playwright install chromium` を実行してください。ネット接続が必要なのはこの準備だけで、作図には不要です。やめるときは `.venvs` の中の `stack-diagram` フォルダを消すだけです。

### GitHub Copilot

VS Code のエージェントモード、Copilot CLI、Copilot cloud agent で使えます。パックを作った状態のフォルダを、次のどちらかにコピーします。

| 使う範囲 | 置き場所 |
| --- | --- |
| 自分のすべてのプロジェクト（自分のマシンだけ） | `~/.copilot/skills/stack-diagram/` |
| ひとつのリポジトリ | `.github/skills/stack-diagram/` |

```bash
mkdir -p ~/.copilot/skills
cp -r skills/stack-diagram ~/.copilot/skills/
```

あとはエージェントモードで図を頼むか、`/stack-diagram` と入力します。プロンプトと Copilot が読んだファイルは Copilot のモデルに送られます。オフラインで動くのはスキルのスクリプトだけです。リポジトリに置く場合、公開リポジトリにはベンダーのパックをコミットしないでください。

## Microsoft 365 Copilot で使う

Microsoft 365 Copilot のエージェントのスキルは、ネットにつながらないサンドボックスでスクリプトを実行します。スキルのパッケージに入れられるファイルの種類（`.svg` や `.woff2` は不可）と大きさにも制限があります。このスキルがアイコンもフォントも JSON で持っているのはそのためです。パッケージは次のコマンドで作ります。

```bash
python3 tools/pack_skill.py                 # dist/stack-diagram-skill.zip ができる
```

`pack_skill.py` は、ファイルの種類、ファイル数（350以下）、フォルダの深さ（3以下）、1ファイル25 MB・全体50 MB、`SKILL.md` が20,000文字未満、という制限を満たしているかを確認し、含めたパックを一覧で表示します。できた zip は、次のどちらかにアップロードします。

- **エージェント**：Agent Builder の **Configure** > **Skills** > **Add**
- **自分の Copilot Chat**：**Plugins** > **Add** > **Upload**（Microsoft Copilot (Premium) が必要）

Releases の `stack-diagram.zip` ではなく、この zip を使ってください。Copilot では `SKILL.md` が zip の直下にある必要があります。サンドボックスでブラウザを起動できない場合、できるのは HTML だけで、PNG と draw.io ファイルは作れません。

**この zip には、パックにしたベンダーのアイコンが入っています。** 自分の組織の中だけで使い、公開しないでください。アップロード先が各社の利用条件に合っているかは、利用者自身で判断してください。

## ライセンスと商標

- コードとドキュメント：MIT（[`LICENSE`](../LICENSE)）。caru-ini/stack-diagram から派生し、その著作権表示を残しています。
- フォント：SIL Open Font License 1.1（`skills/stack-diagram/assets/fonts/`）。
- Lucide アイコン：ISC（一部は Feather 由来の MIT）。`skills/stack-diagram/assets/packs/LICENSE-lucide.txt` を参照。
- Azure・AWS・Google Cloud のアイコンはこのリポジトリに含まれません。権利は Microsoft、Amazon Web Services、Google にあり、利用者が各社の条件のもとで入手します。Microsoft は構成図・研修資料・ドキュメントでの利用を認めており、切り取り・反転・回転・変形をしないよう求めています。このスキルはアイコンを一切加工しません。
- 製品名とロゴは各所有者の商標です。図に使うことは推奨や提携を意味せず、このプロジェクトは Microsoft、Amazon Web Services、Google とは関係ありません。
