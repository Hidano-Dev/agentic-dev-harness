# クラウドの Routine 以外で linear-worker を起動する

linear-worker は、claude.ai/code の Routine(クラウドのセッション)が、ハーネスを入れたリポジトリで動く形を
既定にしている(`docs/onboarding.md`)。この文書は、それ以外の 2 つの形を起動する側(定期実行のランチャーや、
手で起動する人)に向けて書く。ワーカーの側の規定は `.claude/skills/linear-worker/SKILL.md` の
「実行環境の宣言」にあり、ここに書くのは起動する側の決まりだけである。

| 形 | 使う場面 | 宣言 |
|---|---|---|
| ローカル実行 | ユーザーの PC から定期的に起動する。Unity Editor など、クラウドに無いものを検証に使う | `実行環境: local`、必要なら `利用できるもの: unity` |
| 外部ハーネス | 配布物やワークフローをコミットできないリポジトリで動かす | `ハーネス: <ディレクトリ>` と `config: <ファイル>` |

2 つは組み合わせてよい(ユーザーの PC から、ハーネスを入れていないリポジトリで起動する)。

## 起動する側が守ること

ワーカーは環境を推測しない。次は起動する側の責任である。

- **専用の作業ツリーで起動する**。ワーカーは起動時に作業ツリーが clean でなければ止まり、作業中はブランチを
  切り替える。人が作業している clone では起動しない。
- **既定ブランチ(作業ブランチ)の最新を checkout してから起動する**。前回の起動が未コミットの変更を残して
  いたら、破棄せずに人が確かめる。
- **同じ作業ツリーで同時に 2 つ起動しない**。別の作業ツリーでの同時起動は、ワーカーの並行度ガード
  (`worker.max_parallel`)と claim が調停する。
- **Linear の MCP と `gh` の認証を、起動するセッションから使える状態にする**。Linear の MCP が使えなければ
  ワーカーは何もせずに終わる。
- **claim に書くセッション ID を渡す**。他のセッションと重ならない値(UUID など)にする。
- **対話の相手がいないことを伝える**(ヘッドレスで起動する場合)。ワーカーは確認を求めず、判断が要る箇所は
  駐機の手順で人間へ返す。
- **宣言は事実だけを書く**。Unity が入っていないマシンで `利用できるもの: unity` と書かない。

## プロンプトの例

Routine 用の雛形(`.claude/skills/linear-worker/templates/routine-prompt.md`)と同じく、手順は書かない。
手順は SKILL.md にある。

```
あなたはこのリポジトリ(owner/name)の Linear 駆動自律ワーカーです。

実行環境: local
利用できるもの: unity
セッション: local-runner:8d0e3f0c-…

1. `git fetch origin` し、既定ブランチ(develop)の最新を checkout したうえで、
   `.claude/rules/git-workflow.md` と `.claude/skills/linear-worker/SKILL.md` を読む。
2. SKILL.md のポリシーに厳密に従い、§0 から §5 まで進める。このプロンプトと SKILL.md が食い違う場合は
   SKILL.md を優先する。
3. 人間の判断は代行せず、SKILL.md の駐機手順で人間へ返す。対話の相手はいない。
```

外部ハーネスでは、宣言に次の 2 行を足し、手順 1 で読むファイルを `<ハーネス>` の下のものに変える。

```
ハーネス: D:\harness\agentic-dev-harness
config: D:\harness\config\owner.name.json
```

## 外部ハーネスの用意

- **ハーネスの checkout**: 本リポジトリを clone したディレクトリ。リリースブランチ(`main`)を使い、起動の前に
  更新する。ワーカーはこの中の SKILL.md・`git-workflow.md`・スクリプトを読む。
- **config**: `.claude/skills/linear-worker/templates/orchestration-config.json` と同じ形の JSON を、対象リポジトリの
  外に置く。最小の例:

  ```json
  {
    "linear": {"team": "<Linear チーム名>", "project": "<プロジェクト名>", "show_issue_id": false},
    "github": {"repo": "<owner>/<repo>", "default_branch": "main", "release_branch": null},
    "checks": {"fast": [], "unity_ci": null},
    "review": {"provider": null},
    "docs": {"aggregate_paths": []},
    "auto_merge": {"enabled": false, "merge_parked": false}
  }
  ```

  `auto_merge` は何を書いても false として扱われる(対象リポジトリに GitHub 側のゲートが無いため)。
  `docs.aggregate_paths` を空にしないと、README などの変更が「リリース用 PR でだけ行うもの」として
  止められる。
- 対象リポジトリの作業ブランチに config(`.claude/orchestration.json`)がある場合、ワーカーは宣言を使わず
  リポジトリ内のハーネスで動く。ハーネスを入れたリポジトリには外部ハーネスを使わない。

## `linear.show_issue_id` を false にするリポジトリ

Linear のワークスペースと GitHub リポジトリの持ち主が別のとき(個人のチームで管理している作業を、別の組織の
リポジトリで行う等)に使う。ワーカーは Issue ID と Linear の URL を GitHub 側に書かず、push の前に
`check_issue_refs.py` で確かめる。Linear の GitHub 連携(ブランチ名からの自動の紐付け、`Fixes` による Done)は
使えないので、紐付けと Done はワーカーが Linear 側で行う。人が手で PR を作るときも同じ決まりに従う。
