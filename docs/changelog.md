# 配布物の変更履歴

取り込み側は上書きマージで追従するため、**削除・改名**を伴う変更はここに明記し、
取り込み側で手動追従が必要なものを分かるようにする。

## 2027-01-01 — 保留のラベル `on-hold`

2026-12-30 の変更で `needs-human` を保留の印に使わないと決めたが、待つ相手を Issue にできない保留(「この
リファクタリングが終わるまで拾わせない」等)を表す手段が無かった。専用のラベルを足す。

- **`linear.labels.on_hold`**(既定 `on-hold`。SKILL.md §3 に新しい節「保留(`on-hold`)」): 人間が「今は
  進めない」と決めた Issue の印。ワーカーは新規選定・放棄 claim の回収・§1-A の巡回・§1-B の再開のどれでも
  対象から外し、問いも出さない。`needs-human` と違って人間の行動を求めないので、通知されず、報告の
  「人間の対応待ち」にも数えない(報告には「保留」として識別子だけ載せる)
- 付けるか外すかは人間が決める。ワーカーは自分の判断で付けない・外さない(人間から保留を指示されたときは
  付けてよい)。`needs-human` と両方は付けない
- 親の Issue に付けた `on-hold` はサブ Issue にも及ぶ。`on-hold` の Issue に残った claim は、並行度ガードにも
  領域の重なりにも数えない
- 作業中・PR 駐機中の Issue に付けた場合: 着手中のワーカーは PR を作る前と自動マージを予約する前にラベルを
  取り直して止まる。予約済みの自動マージは §1-A の巡回が解除する(巡回より先に条件がそろえばマージされるので、
  すぐ止めたいときは人間が PR の自動マージを解除する)
- 「判断の欄」の `hold`(保留の答え)は変えていない。問いへの答えを先送りするだけで、`needs-human` は付いたまま
- **起票の規則**(`git-workflow.md` §1-1): 待つ相手が Issue なら blocked-by、Issue にできない保留なら `on-hold`
- **Onboard Repository**: `on-hold` のラベルも作る(`LINEAR_API_KEY` がある場合)
- **取り込み側で必要な作業**: Linear のチームに `on-hold` のラベルが無ければ作る(導入済みのチームには自動では
  作られない)。config の変更は要らない(キーが無ければ既定の名前 `on-hold` を使う。別名にするなら
  `linear.labels.on_hold` を足す)。**この版が届く前のワーカーは `on-hold` を読まずに着手する**ので、
  `needs-human` から `on-hold` への付け替えは、そのリポジトリに同期 PR がマージされてから行う。
  ワーカーの起動を Issue のラベルで絞っている外部の仕組み(定期実行のランチャー等)があれば、`on-hold` も
  保留のラベルに足す

## 2026-12-30 — `needs-human` を付ける条件

`needs-human` が、先行 Issue の完了待ち・機械で確かめられる検証・選ぶものが無い作業依頼にも付いていて、
人間の判断が要る Issue が通知の中で埋もれていた。付ける条件を決める。

- **付ける条件**(SKILL.md §3 に新しい節): 「いま人間が動けば進む」Issue にだけ付ける。付ける前に順に確かめる:
  (1) ほかの Issue の完了・結果待ちなら blocked-by を張り、付けない (2) どこかの環境で機械が実行できるなら
  `needs-local` / `needs-unity` にする (3) 人間にしかできないことが残るときだけ、今日できる 1 つの行動を
  `question` に書いて付ける。起票の時点で付ける場合も同じ
- **ローカル実行の `needs-local` の判定**(SKILL.md「ローカル実行」): 本文の書き方(「実機で確認」「目視」)では
  なく、確かめたい事実を機械で観測できるかで決める。ウィンドウを出さない起動でのアプリの操作、画像の保存、
  数値の比較、合成入力での再現は「できる」に入る(置き換えた検証は証跡を PR に残す)。一部だけできる Issue は、
  できる部分を進めて人間の部分を別の Issue に切り出す。このマシンに無いソフトや GPU が要るだけの Issue には
  `needs-human` を付けず、実機待ちキューに足りないものを書いて飛ばす
- **人間に返すだけの候補**(SKILL.md §1「新規選定」): 人間の判断・作業だけを求める候補(先行が完了した「決定」の
  Issue 等)は、優先順を待たずにその起動で問いを出す。答えが付いて戻ってきたものは、読んで Done にするか、
  要る作業を Issue に起こす
- ワーカーは、すでに付いている `needs-human` を自分の判断では外さない(付け替えの候補として報告に載せる)
- **起票の規則**(`git-workflow.md` §1-1、新規): 順序の制約は blocked-by で書く。`needs-human` と
  `needs-local` / `needs-unity` の使い分けを、ワーカー以外のセッションが起票するときにも当てる
- **取り込み側で必要な作業: なし**(config の変更もない)。すでに付いている `needs-human` はそのまま残るので、
  付け替えるなら手で行う

## 2026-12-29 — 判断の欄(`needs-human` ブロック)と、回答済みの駐機の再開

`needs-human` の通知を Slack で受け、ボタンか返信で答えられるようにする(通知する側は別のリポジトリ)。
そのために、ワーカーが書く判断依頼の形を決め、答えたあとに止まったままになる駐機を拾う手順を足す。

- **判断の欄**(SKILL.md §3 に新しい節): `needs-human` を付けるときのコメントに、```needs-human のコード
  ブロックで `question`(必須)・選択肢 `A`〜`E`(2〜5 個、任意)・`recommend`(任意)・`hold`(任意)を書く。
  通知する側はこれを規則で読み、選択肢をボタンにする。ブロックが無いコメントには「再開する」のボタンしか出ない
- **答えの形**: Slack から返した答えは `## ユーザー判断` の見出しのコメントになり、`needs-human` が外れる。
  `hold` の選択肢は `## ユーザー判断・保留` の見出しで、`needs-human` は付いたまま
- **回答済みの駐機の再開**(SKILL.md §1-B、新規): In Progress のまま駐機した Issue(駐機理由が `requirements` /
  `no-go` / `escalation` / `scope`)で `needs-human` が外れたものを、新規選定の前に再 claim して再開する。
  これまでは、PR が付いた駐機は答えたあとも誰も拾わず、PR の無い駐機は `worker.claim_stale_hours` 時間後の
  放棄 claim の回収まで待っていた。`needs-human` が付いたままの Issue は従来どおり再開しない
- §1 の選定条件の前に見出し「新規選定」を足した(中身は変えていない)
- **取り込み側で必要な作業: なし**(config の変更もない)。すでに付いている `needs-human` の Issue には
  ブロックが無いが、そのまま答えられる(ボタンは「再開する」だけになる)

## 2026-12-21 — ローカル実行・外部ハーネス・Issue ID を出さない設定

linear-worker を、クラウドの Routine 以外(ユーザーの PC での定期実行)と、ハーネスを入れていないリポジトリでも
動かせるようにする。既定の挙動(宣言なし・`linear.show_issue_id` なし)は変わらない。

- **実行環境の宣言**(SKILL.md に新しい節): 起動プロンプトの `実行環境: local` / `利用できるもの: unity` /
  `ハーネス: <ディレクトリ>` + `config: <ファイル>` でワーカーの前提を変える。宣言が無ければ従来どおりクラウドとして動く。
  ワーカーは環境を推測しない
- **ローカル実行**: `needs-unity` を、`unity` の宣言があれば `checks.unity_ci` が null のリポジトリでも候補に含め、
  手元の Unity(batchmode)で検証する。`needs-local` は本文を読み、そのマシンで人手なしに検証できるものだけ着手する。
  人の目や無い機材が要るものには理由をコメントして `needs-human` を付ける
- **外部ハーネス**: ハーネスの checkout と config をリポジトリの外に置いて起動できる。対象リポジトリには何も
  持ち込まない。GitHub 側のゲートが無いので、config の値にかかわらず自動マージ・巡回マージをせず、
  `merge-approval` で駐機して人間がマージする。リポジトリ内に config があればそちらが優先
- **`linear.show_issue_id`**(config の新しいキー。既定 true): false のリポジトリでは Issue ID・Issue の URL を
  ブランチ名・コミット・PR に書かず、`Fixes` も書かない。紐付けは Linear MCP での PR の添付だけで行い、
  マージ後の Done は巡回が行う。雛形に `"show_issue_id": true` を足した
- **検査**: 配布物に `.claude/skills/linear-worker/scripts/check_issue_refs.py`(新規)。`linear.show_issue_id` が false の
  とき、ブランチ名・コミットメッセージ・変更したファイル名と追加行・PR のタイトルと本文に、作業中の Issue ID と
  Linear の URL が無いことを確かめる(一次ゲート手順 1)。false でなければ何もしない
- 起動する側の決まり(専用の clone、宣言の書き方、外部 config の例)は `docs/local-runner.md`(新規。配布されない)
- **取り込み側で必要な作業: なし**(config の移行もない。キーが無ければ従来どおり Issue ID を出す)

## 2026-11-26 — config の置き場所を `.claude/orchestration.json` へ移す

Kiro(SDD)を使わないリポジトリから `.kiro/` を丸ごと消せるよう、取り込み側の config を
`.kiro/orchestration/config.json` から `.claude/orchestration.json` へ移す。**旧パスも引き続き読む**
(新パスが無ければ旧パス)。両方あるときの扱いは下記(ゲートは厳しい側、同期は失敗)。

- **解決を 1 か所に**: 配布物に `.claude/skills/linear-worker/scripts/harness_config.py`(新規)。
  `CONFIG_REL` / `LEGACY_CONFIG_REL` / `CONFIG_CANDIDATES`、`choose_config_rel(exists, warn)`・
  `resolve_config_path(root)`・`strictest_config(new, old, default_protected)`(CLI `harness_config.py strictest`)。
  `check_docs_policy.py` `classify_change.py` `migrate_config.py` `release_notes.py`
  `review_plan.py` `post_review.py` `review_status.py`(`codex_review_common.py` 経由)と `scripts/sync/` `scripts/onboard/`
  がこれを使う。単独で取り出して実行される `policy_gate.py` `resolve_conflicts.py` は写しを持つ
  (`tests/test_harness_config.py` が一致を検査する)。`--config` を省いたときの既定が「新パス、無ければ旧パス」になる
- **両方あるとき**: 片方だけを正とすると、保護されていない側のファイルを置く・書き換えるだけで制約を外せるため、
  ゲートは厳しい側に倒す。`policy_gate.py` は保護パスを両方の和集合にし、`github` が食い違えば Release PR として
  扱わない。`codex-review.yml` は `strictest_config` でまとめた config でレビューし(`auto_merge.enabled` は両方 true の
  ときだけ、`review.fail_open` はどちらかが false なら false 等)、`conflict-sweeper.yml` と `resolve_conflicts.py` は
  自動解消しない(設定が食い違うとき)。新パスが JSON として読めない・ファイルでないときは旧パスを使う(policy_gate)。
  その他のスクリプトは新パスを使い warning を出す
- **ワークフロー**: `codex-review.yml` `conflict-sweeper.yml` `promote.yml` も新パス → 旧パスの順で読む
  (Harness Sync で更新される)
- **移動**: `apply_sync.py`(Harness Sync)が、旧パスだけに config があるリポジトリの config を新パスへ移す
  (空になった `.kiro/orchestration/`・`.kiro/` を消す。`.kiro/specs/` などの他の中身には触れない)。次のときは移さない:
  - 配布物・配布ワークフロー以外の追跡中のテキストファイル(SDD の dev-orchestrator、リポジトリ独自のスクリプト・
    CI・CLAUDE.md などの文書)が旧パスを参照している。notice で該当ファイルを列挙する。参照を直せば次の同期で移る
  - 新パスが取り込み側の `.gitignore` で除外されている
  - 同期前の `policy_gate.py` が新パスを知らない(移動を含む同期 PR が base 側のゲートで「同期の範囲外」になり、
    人間の承認待ちになるため)。この版を取り込む最初の同期では移さず、**次の同期で移す**
- **同期の失敗**: 新旧両方の config があると、`apply_sync.py` は何も書かずに失敗する(どちらかを消してから再実行する)
- **保護**: config 移行 `2026-11-26-protect-claude-orchestration-config` が `auto_merge.protected_paths` に
  `.claude/orchestration.json` を足す(`.claude/` などで覆われていれば何もしない)。`.kiro/orchestration/` は
  旧パスで動くリポジトリのために残す。`policy_gate.py` の既定のコア・常にコアとするパス・同期 PR の範囲にも新旧両方を入れた
- **オンボーディング**: `bootstrap_target.py` は新パスに config を作る(旧パスに既存の config があればそれを使う)
- 本リポジトリ自身の config も `.claude/orchestration.json` へ移した
- **取り込み側で必要な作業: なし**(同期で自動的に移る。待たずに移すなら `git mv .kiro/orchestration/config.json
  .claude/orchestration.json` だけでよい。その PR はコアの変更なので人間の承認が要る)。旧パスを参照する独自のファイルが
  あるリポジトリ(SDD の dev-orchestrator を含む)は、参照を直すまで旧パスのまま動く

## 2026-11-01 — 待機・判定・マージを GitHub 側へ移し、develop / main の 2 段構成にする

PR 提出後に止まる原因(Codex App のレビューが五月雨式に届く、指摘ゼロのときの 👍 をワーカーが拾えない、
並列 PR のドキュメント衝突でマージが止まる、指示文の変更のたびに人間の承認待ちになる、配布物の更新を
リポジトリごとに手で回す)を、LLM の待機・解釈ではなくスクリプトと Actions と GitHub の auto-merge で解消する。

- **レビュー**: `templates/consumer/codex-review.yml`(新規)が PR の push ごとに Codex を Actions で 1 回だけ実行し、
  指摘の有無にかかわらず 1 件の PR review を投稿する(`review_plan.py` / `post_review.py` / `review_status.py`、
  プロンプトとスキーマは配布物)。2 回目以降は差分のみ・`max_rounds` で打ち止め・base の取り込みだけの push は
  再レビューしない。レビュー用のスクリプトと config は PR の base から取る。要 `OPENAI_API_KEY`。
  上限(`capped`)に達した後のヘッドは、人間が Approve するまで `codex-review` が失敗する(Approve で
  `policy-gate-relabel.yml` が再実行。ハーネス用 App に **Actions: Read and write** が要る)。スレッドにできなかった
  P0 / P1 があるときもチェックを失敗させる。「base の取り込みだけ」の判定は空白を無視しない指紋(変更ファイルの
  両側の blob ID)で行う。
  **取り込み側で必要な作業: Codex GitHub App の自動レビューを無効にする**
- **ゲート**: `templates/consumer/policy-gate.yml`(新規、`pull_request_target`)+ `policy-gate-recheck.yml` /
  `policy-gate-relabel.yml`(Approve 後の再評価。secret は `workflow_run` 側だけが使う)。
  不変条件(`.harness/invariants.json`)・コアの変更への人間の承認・配布物の直接編集の禁止・同期 PR の完全一致検証
- **保護の段階化**: config 移行 `2026-11-01-protected-core-tiering` が `auto_merge.protected_paths` から
  `.claude/` `CLAUDE.md` `AGENTS.md` `.agents/` を外し、`.harness/` `.claude/settings.json` 等のコアを足す
  (独自に足したパスは残る)。指示文の変更は人間の承認なしに作業ブランチへ入る
- **コンフリクト**: `templates/consumer/conflict-sweeper.yml`(新規)+ `resolve_conflicts.py`。文書の
  「同じ位置への追記同士」の衝突を自動で解消し、解消できないものに `needs-conflict-resolution` を付ける
- **2 段構成**: `templates/consumer/promote.yml`(新規)+ `release_notes.py` が develop → main の Release PR を維持する。
  config に `github.release_branch` を追加(移行 `2026-11-01-branch-model-keys` は既存リポジトリに null を入れるだけ。
  develop への切り替えは Rollout の `configure_settings`)
- **配布**: `sync-manifest.json` / `scripts/sync/`(新規)。`harness-sync.yml` v2 は既定ブランチへの push・毎日・
  手動で配布元 main の更新を検知して同期 PR を作り、自動マージを予約する(ハーネス用 GitHub App が必要)。
  `.harness/version` に適用した配布元のコミットを記録する。初回は本リポジトリの **Harness Rollout** で配る
- **並列**: config に `worker.max_parallel`(キーが無ければ 1)。claim に `領域:` を書き、重なる Issue を後回しにする
- `.claude/rules/git-workflow.md` / `.claude/skills/linear-worker/SKILL.md` を上記に合わせて改定(§4 を全面改定)。
  `review.provider` の移行 `2026-11-01-review-provider-action` で既存リポジトリも Actions レビューへ切り替わる
- `templates/routine-prompt.md` を「SKILL.md を読んで従う」だけの薄いプロンプトに変えた。
  **取り込み側で必要な作業: 各 Routine のプロンプトを新しい本文に差し替える**(旧本文は `@codex review` の投稿など
  旧方式の手順を含むため。以後はスキルを改定してもプロンプトの差し替えは不要)

## 2026-10-15 — 軽微な変更はレビューなしでマージし、レビューは開発エージェントが自分で依頼する

テキストだけ・コメントだけの PR まで外部レビューを待っていたため、マージまでに数十分〜数時間かかっていた。
軽微な変更(fast track)はレビューを依頼・待機せず、コンフリクトが無いことを確認できたらマージ判定へ進める。
逆にレビューが必要な PR は、ボットの自動レビューに頼らず開発エージェントが push のたびに自分で依頼し、
届くまで監視する(これで外部レビューボット側の自動レビューを切れる)。

- `.claude/skills/linear-worker/scripts/classify_change.py`(配布物、新規)— PR の差分が fast track
  (テキストのみ・コメントのみ)かを判定する。コメントのみの判定は、変更前後とも変わった行がコードを含まない行
  (コメントだけの行・空行)であることと、言語ごとの字句解析でコメントを除いたコードが等しいことの両方を見る
  (対応: C# / C 系・シェーダ / Java / JS・TS / Go / Rust / Swift / Kotlin / Scala / Dart / CSS / Python)。
  `auto_merge.protected_paths`・未対応の言語・テキスト以外のファイルの追加/削除、`requirements*.txt` `CMakeLists.txt`
  などの依存・ビルド定義、任意の階層の `CLAUDE.md` `AGENTS.md` `SKILL.md` 等は常にレビュー要。ビルド・lint・静的解析の
  挙動を変えるコメント(`//go:build` `// ignore:` `# noqa` 等)と、ファイル先頭でコードより前にあるコメントはコードとして扱う
- `.claude/rules/git-workflow.md`(配布物)— §4 を「リモートレビュー(依頼と待機)」に改め、fast track
  (§4-1)と、レビュー要の PR への能動的な依頼と自動監視(§4-2)を追加。§6 に fast track の即時マージ条件を追加
  (`auto_merge.enabled` が false・config なしのリポジトリでは、レビュー待ちを省いてすぐユーザーにマージ判断を仰ぐ)
- `.claude/skills/linear-worker/SKILL.md`(配布物)— §4 に「軽微な変更の高速マージ」を追加(fast track の PR は
  `/code-review` と外部レビューを省き、`checks.fast`・コンフリクトなし・CI green でマージ)。§4 手順5 の
  「即時再トリガー」を「レビュー依頼」と「自動監視」に改めた。§1-A の巡回でも fast track の PR には
  レビュー依頼・外部レビューの条件を課さない。fast track の PR は `checks.unity_ci.workflow`(オンプレの
  セルフホストランナーで走る Unity CI)を実行中・待機中でも待たない(1 台のランナーで直列に走り、オンプレ機が
  止まっているとジョブが Queued のまま終わらないため。失敗していればマージしない)
- 取り込み側で確認すること: Unity CI のジョブをブランチ保護の必須チェックにしているリポジトリでは、fast track の
  PR もその完了までマージできない(ワーカーは保護を回避せず完了待ちとして駐機する)。即マージしたいなら必須チェックから外す
- `templates/orchestration-config.json`(配布物)— `fast_track`(`enabled` / `text_extensions` /
  `text_exclude_paths` / `require_ci`)を追加し、`review.bot.retrigger_comment` を `review.bot.request_comment` に
  改名。既存 config への移行は無い(`fast_track` が無ければ既定値で動き、**同期した時点で fast track が有効になる**。
  無効にするなら `"fast_track": {"enabled": false}` を手で入れる。`retrigger_comment` は旧キーとしてそのまま読まれる)
- `templates/routine-prompt.md`(配布物)— fast track とレビュー依頼の 1 段落を追加(既存の Routine のプロンプトは
  スキル本文を読むので差し替えなくても動く)
- 取り込み側で手で行うこと: 新しい規則で回り始めたのを確認してから、外部レビューボット側の自動レビュー
  (Codex なら push・PR 作成時の自動レビュー)を無効にする
- 削除・改名したファイルは無い

## 2026-10-14 — 開発途中のドキュメントを Linear に置き、集約型ドキュメントはリリース時に更新する

並列に動く PR が `README.md` などの同じファイルへ追記してマージコンフリクトが連鎖し、自動進行が
止まっていた。開発途中の記録はリポジトリに書かずに Linear に置き、集約型ドキュメントは
リリース用 PR だけがまとめて更新するルールにした(Linear 連携ありのリポジトリのみ)。

- `.claude/rules/git-workflow.md`(配布物)— §7「ドキュメントの置き場所」を追加。集約型ドキュメント
  (`docs.aggregate_paths`)はリリース用 PR(ブランチ接頭辞 `release/` またはラベル `release-docs`)以外では
  変更しない。反映すべき内容は Issue の「ドキュメント反映メモ」と `docs-pending` ラベルで Linear に溜め、
  `release-docs` ラベルの Issue でまとめて反映する
- `.claude/skills/linear-worker/SKILL.md`(配布物)— 上記に従う手順(§3 のドキュメント反映メモと
  「リリース用ドキュメント整理」、§4 手順 1 の検査)を追加。マージ後に届いた軽微な指摘は
  `docs/backlog.md` ではなく優先度 Low の Issue として起票する
- `.claude/skills/linear-worker/scripts/check_docs_policy.py`(配布物、新規)— 集約型ドキュメントの変更を検査する
- `templates/orchestration-config.json`(配布物)— `docs`(`aggregate_paths` / `release_branch_prefix` /
  `release_label`)と `linear.labels.docs_pending` を追加し、`worker.backlog_doc` を削除。既存 config への
  移行は無い(キーが無ければ既定値で動くので、**同期した時点で既定の集約型ドキュメントが制限対象になる**。
  対象を変えたいリポジトリは `docs.aggregate_paths` を手で入れ、制限しないなら `[]` にする)。
  既存 config に残った `worker.backlog_doc` は読まれない
- `templates/consumer/docs-policy.yml`(配布されない、新規)— 上の検査を PR で回すワークフロー。
  Onboard Repository が配置する。**導入済みのリポジトリは `.github/workflows/docs-policy.yml` として手で置く**
  (Harness Sync は `.github/workflows/` を更新できない。無ければ同期時に警告する)
- 取り込み側で手で行うこと: 既存の `docs/backlog.md` の項目を Linear の Issue へ移す
- 削除・改名したファイルは無い

## 2026-10-03 — needs-unity ラベルとオンプレ Unity CI ランナー

Unity Editor での検証が必要なために止まっていた Issue を自律ワーカーの対象にする。
オンプレの Ubuntu 機を GitHub Actions のセルフホストランナーにし(`docs/onprem-unity-runner.md`)、
ワーカーは Unity を起動せずに実装・push し、PR の CI の Unity ジョブを検証証跡にする。

- `.claude/skills/linear-worker/SKILL.md`(配布物)— 設定に `linear.labels.needs_unity`(既定 `needs-unity`)と
  `checks.unity_ci`(既定 null)を追加。`checks.unity_ci` があるリポジトリでは `needs-unity` の Issue を選定対象に
  含め(§1)、CI の Unity ジョブで検証する手順(§3)と一次ゲートでの証跡記録(§4 手順 1)を追加。null のリポジトリでは
  `needs-local` と同じ扱いなので既存の挙動は変わらない(unity-renderer の `needs_local` = `needs-unity` もそのまま)
- `templates/orchestration-config.json`(配布物)— 上記 2 キーを追加。既存 config への移行は無い
  (キーが無ければ既定値で動く。Unity CI を使うリポジトリは `checks.unity_ci` を手で入れる)
- `scripts/unity-runner/` `docs/onprem-unity-runner.md`(配布されない)— ランナーの構築・登録手順を追加
- 削除・改名したファイルは無い

## 2026-10-02 — linear-worker の巡回マージ条件の修正と保護パスの追加

- `.claude/skills/linear-worker/SKILL.md` — 「人間の保留が無い」の条件が逆転していたのを修正(未解除・未回答の
  保留が 1 件でも残っていればマージしない)。レビューボットを再トリガーした巡回ではその PR をマージせず、
  フェイルオープンの待機期限は最後の push と最後の再トリガーの遅い方から数える
- `auto_merge.protected_paths` の既定にルートの `CLAUDE.md` `AGENTS.md` と `.agents/` `.codex/` を追加(ワーカーの行動制約を書いた
  ファイルを変える PR を自動マージしない)。既存の config には移行 `2026-10-02-protect-root-instructions` で
  Harness Sync 実行時に追加される
- `templates/consumer/harness-sync.yml` — 同期先の途中のディレクトリが submodule(gitlink)の場合も中止する
- 削除・改名したファイルは無い

## 2026-10-02 — SDD ワークフロー一式を unity-sdd-kit へ移管

本リポジトリの配布物を linear-worker と Git 運用ルールだけにし、SDD ワークフロー一式を
[unity-sdd-kit](https://github.com/Hidano-Dev/unity-sdd-kit)(旧 unity-sdd-template)へ移管した。
SDD を使わないリポジトリでも linear-worker が動くよう、SDD への参照は「SDD 導入時のみ」の条件付きにした。

**本リポジトリから削除したもの(unity-sdd-kit が配布する)**

- `.claude/commands/kiro/` `.claude/agents/kiro/` `.claude/rules/sdd-workflow.md`
  `.claude/skills/dev-orchestrator/` `.agents/skills/kiro-*/` `.codex/agents/spec-reviewer.toml`
  `.kiro/settings/` `AGENTS.md`

**変更したもの**

- `.claude/rules/git-workflow.md`(配布物)— 本リポジトリの入口になった(`CLAUDE.md` から直接 import する)。
  冒頭に linear-worker への入口(旧 `sdd-workflow.md` の Development Rules にあった 1 行)を移し、
  dev-orchestrator / `/kiro:*` / spec に関する規定を「SDD 導入時のみ」と明記
- `.claude/skills/linear-worker/SKILL.md` `templates/routine-prompt.md` `templates/orchestration-config.json`
  (配布物)— 同上の条件付き表現に調整(ポリシーの中身は変えていない)
- `templates/consumer/harness-sync.yml` — `SYNC_PATHS` を `.claude/skills/linear-worker .claude/rules/git-workflow.md`
  に絞った。ディレクトリは配布元に無いファイルを削除して揃える(上書きマージをやめた)。`AGENTS.md` の処理を削除。
  ルート `CLAUDE.md` に `@.claude/rules/git-workflow.md` が無ければ追記する
- Onboard Repository(`onboard-repo.yml` / `scripts/onboard/`)— 配布物・import 行を上記に合わせた。
  `sdd_only` 入力を削除(SDD のみの導入は unity-sdd-kit で行う)。既存の旧 `harness-sync.yml` は配布版に差し替える。
  unity-sdd-template 生成先の `orchestration-sync.yml` には触れない
- 本リポジトリの `CLAUDE.md` は `@.claude/rules/git-workflow.md` を import する

**取り込み側で必要な手動追従**

既存の `harness-sync.yml`(旧版)や `orchestration-sync.yml` は削除していないので、すぐに壊れることは無い
(旧版の同期は残っているファイルを上書きするだけで、SDD 一式は取り込み側に残る)。ただし SDD 一式の更新は
今後 unity-sdd-kit からしか届かないので、次の手順で移行する:

1. `.github/workflows/harness-sync.yml` を新しい `templates/consumer/harness-sync.yml` に差し替える
   (unity-sdd-template 生成先で `orchestration-sync.yml` しか無いリポジトリは、harness-sync.yml を新規に置く)
2. ルート `CLAUDE.md` に `@.claude/rules/git-workflow.md` の行を足す(新しい Harness Sync を実行すれば自動で追記される)。
   これまで `sdd-workflow.md` が git-workflow.md を import していたが、unity-sdd-kit 版はしないため、
   この行が無いと Git 運用ルールと linear-worker の入口が読み込まれなくなる
3. SDD を引き続き使う場合は unity-sdd-kit の同期ワークフロー(SDD Sync)を導入する(手順は unity-sdd-kit の README)。
   `orchestration-sync.yml` は unity-sdd-kit の同期ワークフローに置き換えて削除してよい。
   SDD を使わない場合は、SDD 一式(上記の削除パス)を手で削除してよい
4. `AGENTS.md` は今後 unity-sdd-kit が管理する(旧マーカー `managed-by: agentic-dev-harness` も
   unity-sdd-kit の同期対象とみなされる)。独自の `AGENTS.md`(マーカー無し)はこれまでどおり上書きされない

## 2026-10-01 — Harness Sync が config の auto_merge 移行を適用する

- `.claude/skills/linear-worker/scripts/migrate_config.py`(配布物・新設)— 既存の
  `.kiro/orchestration/config.json` に配布元の設定変更を移行として 1 度ずつ適用する。対象は `auto_merge` のみ。
  適用済みの ID は config の `applied_migrations` に記録し、その後に人間が値を戻しても再適用しない
  - `2026-10-01-protect-orchestration-config`: `auto_merge.protected_paths` に `.kiro/orchestration/` を追加
    (キーが無ければ既定の 3 パスごと書く)
  - `2026-10-01-auto-merge-enabled`: `auto_merge.enabled` を true にする。`protected_paths` に既定の保護パス
    (`.claude/` `.github/` `.kiro/settings/` `.kiro/orchestration/`)がすべて入っているときだけ適用する
    (保護が欠けたまま自動マージが始まらないように。独自に保護を外した config は有効化を見送り、警告する)
  - config の形が想定外で適用できない移行は記録せずに警告し、修正後の同期で再試行する
- `templates/orchestration-config.json` — `applied_migrations` に全移行の ID を入れる(新規生成した config は
  移行済み扱いになり、導入 PR で人間が決めた値を同期が上書きしない)
- `templates/consumer/harness-sync.yml` — コピー後に上記スクリプトを実行するステップを追加。
  取り込み側の `harness-sync.yml` が配布版と異なる場合に警告を出す(ワークフロー自体は `GITHUB_TOKEN` では
  更新できないため同期されない)
- `.claude/skills/linear-worker/SKILL.md`(配布物)— 設定表に `applied_migrations` を追加

**取り込み側で必要な手動追従**

- `.github/workflows/harness-sync.yml` を新しい `templates/consumer/harness-sync.yml` に差し替えてから
  Harness Sync を実行する。実行時に移行が適用され、変更は `chore: sync harness assets` として
  デフォルトブランチへ直接コミットされる(適用内容は Actions の notice に出る)。
  **`auto_merge.enabled` を意図して false にしていたリポジトリも 1 度 true になる**ので、
  false のままにしたい場合は同期後に false へ戻す(以降の同期では上書きされない)
- unity-sdd-template 生成先(`orchestration-sync.yml` で追従)はこのステップを持たないため、
  `config.json` を手で更新する(上記 2 項目)

## 2026-10-01 — `protected_paths` の既定に `.kiro/orchestration/` を追加

- `templates/orchestration-config.json` — `auto_merge.protected_paths` の既定に `.kiro/orchestration/` を追加。
  `auto_merge` 等を書き換える PR(config 自体の変更)がパス判定で自動マージ・巡回マージされないようにする
- `.claude/skills/linear-worker/SKILL.md` / `.claude/rules/git-workflow.md`(配布物)、`docs/onboarding.md` — 既定値の記述を更新

**取り込み側で必要な手動追従**

- 上記「Harness Sync が config の auto_merge 移行を適用する」を参照(既存 config へは移行として届く)

## 2026-10-01 — 雛形の `auto_merge.enabled` を true に変更

- `templates/orchestration-config.json` — `auto_merge.enabled` の既定を false → true に変更
  (キーが無い config は従来どおり false として扱う)
- `.claude/skills/linear-worker/SKILL.md`(配布物)— 設定表の既定値を更新
- `docs/onboarding.md` / `.github/workflows/onboard-repo.yml` / `scripts/onboard/routine_sheet.py` —
  「最初は false のまま」の案内を、true で生成されることと、先にゲートを観察したい場合は false にする手順へ変更

**取り込み側で必要な手動追従**

- 上記「Harness Sync が config の auto_merge 移行を適用する」を参照(既存 config へは移行として届く)

## 2026-10-01 — 駐機 PR の巡回で CI 失敗・マージコンフリクトも修正し、条件を満たせばマージする

- `.claude/skills/linear-worker/SKILL.md`(配布物)
  - §1-A: 巡回の判定に「マージ可否(`mergeable` / `mergeStateStatus`)」と「現在ヘッドの CI」を追加。
    P1 以上の指摘・PR 起因の CI 失敗・マージコンフリクトのいずれかがあれば再 claim し、
    コンフリクト解消 → CI 修正 → 指摘対応の順に 1 回の作業でまとめて直して push・再駐機する
  - コンフリクトはデフォルトブランチを `git merge` して解消する(rebase・force-push はしない)。
    方針判断が要る衝突、原因不明・PR の範囲で直せない CI 失敗は直さず `駐機理由: escalation` で人間へ返す
  - CI の一過性失敗は失敗ジョブを 1 ヘッドあたり 1 回だけ再実行(成果物に数えない)。
    デフォルトブランチでも落ちている既存の失敗はスコープ外として報告のみ
  - 安全弁の回数を `P1 修正連続` から `巡回修正連続` に改名し、CI・コンフリクトの修正 push も通算
    (旧形式の記録は同じ値として読む)
  - §5 スナップショットに駐機 PR の CI 状態・コンフリクト有無を併記。§6 に push 済みブランチの rebase 禁止を明記
  - §1-A 巡回マージ(新設): 要修正が無く、P0/P1 未対応なし・未解決スレッドなし・現在ヘッドの CI green・
    コンフリクトなし・外部レビュー Completed(または待機期限超過)・人間の保留なしを満たす `merge-approval`
    駐機 PR は、人間の承認を待たずにマージしてブランチを削除する。`protected_paths` 該当 PR と、
    同じ起動で修正 push した PR は対象外
  - §4: 自動マージ後にヘッドブランチを削除する(`--delete-branch`)
- `templates/orchestration-config.json` — `auto_merge.merge_parked`(既定 true。キーが無い場合も true)を追加
- `templates/routine-prompt.md` — 上記をプロンプトに明記。**Routine のプロンプトを貼り直すこと**
- `.claude/rules/git-workflow.md`(配布物)— §6 の駐機 PR 巡回の記述に CI 失敗・コンフリクト・巡回マージを追記
- `docs/onboarding.md` — 初回観察中も駐機 PR が巡回マージされ得ることを追記

**取り込み側で必要な手動追従**

- 各 Routine のプロンプトを新しい `routine-prompt.md` の `---` 以下に差し替える
- Routine の許可ツールの Bash で `gh run view` / `gh run rerun` / `gh pr checks` / `gh pr merge` が使えること
- **既存の駐機 PR も巡回マージの対象になる**(config にキーが無ければ true 扱い)。駐機 PR を必ず人間が
  マージしたいリポジトリは `.kiro/orchestration/config.json` の `auto_merge.merge_parked` を false にする

## 2026-09-30 — 駐機 PR のレビュー巡回と状態スナップショット

- `.claude/skills/linear-worker/SKILL.md`(配布物)
  - §1-A(新設): 新規選定の前に、マージ承認待ちで駐機している PR を巡回する。駐機後に届いた
    P1 以上の指摘(人間の具体的な修正指示を含む)は再 claim して修正・push・返信し、再び駐機して
    マージ判断を人間へ返す。P2 以下は一括棄却。修正 push は 1 起動 1 Issue の実作業に数える
  - §3 駐機手順: claim 解放の追記に `駐機理由: <merge-approval|requirements|no-go|escalation|scope>`
    を併記する(巡回対象は `merge-approval` のみ)
  - §5: 終了時に最新状態のスナップショット(人間の対応待ち・進行中・実機待ち・次の候補・この起動の
    結果)を Linear のプロジェクトのステータス更新として投稿する。Linear プロジェクトの Overview に
    リンクされた Notion ページは、この起動で古くなった箇所だけを元と同程度以下の文字数で書き換える
    (記述を足さない。詳細は Linear 側に書く)
- `templates/orchestration-config.json` — `reporting.linear_status` / `reporting.notion`(既定とも true)を追加
- `templates/routine-prompt.md` — 上記 2 点をプロンプトに明記。**Routine のプロンプトを貼り直すこと**
- `.claude/rules/git-workflow.md`(配布物)— §6 に駐機 PR の巡回を追記

**取り込み側で必要な手動追従**

- 各 Routine のプロンプトを新しい `routine-prompt.md` の `---` 以下に差し替える
- Notion を更新させる場合は、Linear プロジェクトの Overview に Notion ページのリンクを 1 つ置き、
  Routine の MCP コネクタに Notion を入れる(config の変更は不要。`reporting` キーが無くても既定値で動く)
- この変更以前に駐機した PR は `駐機理由` を持たない。判断依頼コメントがマージ承認のみなら
  `merge-approval` とみなして巡回する

## 2026-09-27 — Onboard Repository の入力を規約化して削減

- `.github/workflows/onboard-repo.yml` — フォーム入力を `target_repo` / `linear_team` / `sdd_only` /
  `review_bot` / `direct_push` の 5 つに削減。`linear_team` 空欄は variable `LINEAR_DEFAULT_TEAM` に
  フォールバック(SDD のみ導入は `sdd_only` で明示)。`linear_project` は廃止してリポジトリ名に固定、
  `needs_local_label` は `needs-local` 固定、`checks_fast` は空固定、`sync_agents_md` はマーカー判定に置換
- `scripts/onboard/linear_setup.py` — リポジトリ名のプロジェクトが無ければ作成する(同名が別チームに
  だけある場合は失敗)
- `AGENTS.md`(配布物)— 先頭にマーカー行 `managed-by: agentic-dev-harness` を追加。取り込み側の
  `AGENTS.md` にマーカーが無ければ独自ファイルとみなし上書きしない
- `templates/consumer/harness-sync.yml` — 上記マーカー判定を追加(`SYNC_PATHS` から `AGENTS.md` を
  外す運用は不要になった)
- `.claude/skills/linear-worker/SKILL.md`(配布物)— §4 手順 1: `checks.fast` が空なら CI 定義・
  `package.json` 等から lint / typecheck / test 相当を推定して実行し、実行したコマンドを記録する
  (従来は「該当なし」で素通り)

**取り込み側で必要な手動追従**

- 独自の `AGENTS.md` を持つリポジトリ(unity-renderer)は、`harness-sync.yml` を新版に差し替えれば
  `SYNC_PATHS` から `AGENTS.md` を外す運用をやめてよい(旧版のままでも除外設定が効くので安全。
  旧版で `AGENTS.md` を含めたまま独自化していた場合は、Onboard Repository の再実行が除外へ書き換える)。
  配布版をそのまま使っているリポジトリは、旧版の `harness-sync.yml` を残すと次回の同期で
  マーカー付きの新版 `AGENTS.md` に置き換わる(内容は同じ)
- unity-sdd-template 生成先の `orchestration-sync.yml` は同じマーカー判定を持たない。独自の
  `AGENTS.md` を持つ生成先はループから外す運用を続ける(テンプレート側の追従は別途)

## 2026-09-27 — 導入(オンボーディング)を GitHub Actions 化

配布物の変更はない(本リポジトリ側の運用ツールのみ)。

- `.github/workflows/onboard-repo.yml`(**Onboard Repository**)— フォーム入力 1 回で、対象リポジトリへの
  配布物コピー・`harness-sync.yml` 配置・`CLAUDE.md` の import 行・`config.json` 生成を PR にし、
  Linear のチーム / プロジェクト確認とラベル作成(`LINEAR_API_KEY` がある場合)、`registry/repos.yaml` への
  登録、Routine 設定シートの出力までを行う。`linear_team` 空欄で SDD ワークフローのみの導入
- `.github/workflows/registry-update.yml`(**Registry Update**)— Routine ID・config・status を台帳へ直接反映
- `scripts/onboard/` — 上記が使うスクリプト(標準ライブラリのみの Python。ローカルでも実行可)
- `templates/consumer/harness-sync.yml` — 同期先にシンボリックリンクがあればコピー前に失敗するステップ
  (リンク先の無関係なファイルを上書きしない)と、同期後に `config.json` の JSON 妥当性・プレースホルダ残り・
  `CLAUDE.md` の import 行を検査して警告するステップを追加
- `docs/onboarding.md` — 手順をワークフロー前提に書き換え(手動手順は末尾に残置)

**取り込み側で必要な手動追従**

- 既存の実行リポジトリは `harness-sync.yml` を新版に差し替えると検査ステップが有効になる(任意)

## 2026-09-25 — Routine プロンプト雛形からプレースホルダを廃止

- `.claude/skills/linear-worker/templates/routine-prompt.md` — `{{GITHUB_REPO}}` / `{{LINEAR_TEAM}}` を
  無くし、`---` 以下をそのまま貼れる同文にした。対象リポジトリは Routine のソース設定、Linear の
  チーム / プロジェクトは `.kiro/orchestration/config.json` から決まるため、プロンプトに書く必要がない。
  推奨許可ツールに Skill / SlashCommand / Task を追加(§4 一次ゲートの `/code-review` 等を起動するため)
- `docs/onboarding.md` — 手順 5 のプロンプト・許可ツールの説明を上記に合わせた

**取り込み側で必要な手動追従**

- 既存の Routine のプロンプトを新しい本文に貼り替える(旧プロンプトのままでも動作は同じ。
  `linear.team` の有無を前提ガードに含めた点だけが差分)

## 2026-09-25 — agentic-dev-harness として再編

orchestration-development-template を履歴ごと引き継ぎ、以下を追加・変更した。

**追加**

- `.claude/skills/linear-worker/` — Linear 駆動の自律ワーカー(unity-renderer で試験運用した版を汎用化)。
  チーム・ラベル・チェックコマンド・自動マージ可否を `.kiro/orchestration/config.json` から読む
- `.claude/skills/linear-worker/templates/orchestration-config.json` — 上記 config の雛形
- `.claude/skills/linear-worker/templates/routine-prompt.md` — Routine プロンプトの雛形
- `registry/` `templates/consumer/` `docs/` — 台帳・同期ワークフロー・導入手順(配布対象外)

**変更**

- `.claude/rules/git-workflow.md` — ブランチ命名に Linear Issue ID を組み込む規約(Linear 連携ありの場合)、
  レビュー待機期限と再トリガー、linear-worker のフェイルオープン例外、自動マージ条件(config で有効化した
  場合のみ)を追加。config が無いリポジトリでは従来どおり(`<type>/<topic>`、マージはユーザー承認)
- `.claude/rules/sdd-workflow.md` — Development Rules に codex-first validate と linear-worker の参照を追記
- `.claude/skills/dev-orchestrator/SKILL.md` — Phase 5 のブランチ作成を git-workflow の規約に委ね、
  Linear 連携ありなら Issue ID 付きブランチ + In Progress 更新を行う

**取り込み側で必要な手動追従**

- なし(削除・改名したファイルは無い)。unity-renderer の独自改修版 kiro commands との差分は
  `registry/repos.yaml` の notes を参照
