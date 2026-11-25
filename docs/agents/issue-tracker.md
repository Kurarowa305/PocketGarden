# Issue tracker

Issue と公開する仕様は `Kurarowa305/Slumber-Garden` の GitHub Issues で管理する。
リポジトリのクローン内で `gh` を使う。

## Issue 操作

- 作成・公開は `gh issue create --title "..." --body-file <file>`。
- チケットの取得は `gh issue view <number> --comments`。ラベルも確認する。
- 一覧は `gh issue list --json number,title,body,labels,comments`。必要に応じて `--state` と `--label` で絞る。
- コメントは `gh issue comment <number> --body "..."`。
- ラベルの変更は `gh issue edit <number>` に `--add-label` または `--remove-label` を指定する。
- クローズは `gh issue close <number> --comment "..."`。
- `#<number>` が PR を指す可能性がある場合は `gh pr view <number>` で確認する。

## Pull requests as a triage surface

**PRs as a request surface: no.**

## Wayfinding operations

- マップは `wayfinder:map` を付けた Issue とし、Notes、Decisions so far、Not yet specified を本文に記録する。
- チケットはマップのサブ Issue とし、`wayfinder:research`、`wayfinder:prototype`、`wayfinder:grilling`、`wayfinder:task` の該当ラベルを付ける。サブ Issue が使えない場合はマップのタスクリストに追加し、チケットの先頭に `Part of #<map>` を記載する。
- ブロッカーは GitHub の Issue 依存関係で登録する。`gh api --method POST repos/<owner>/<repo>/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>` を使い、データベース ID は `gh api repos/<owner>/<repo>/issues/<blocker> --jq .id` で取得する。依存関係が使えない場合は、チケットの先頭に `Blocked by: #<number>` を記載する。
- マップ順に、未割り当てで未解決のブロッカーがない最初のオープンチケットを選ぶ。`gh issue edit <number> --add-assignee @me` で担当する。
- 解決内容をコメントしてチケットを閉じ、マップの Decisions so far に要約とリンクを追記する。
