(() => {
  const screens = {
    start: "初回の習慣・テーマ選択", home: "ホーム", habits: "習慣の管理と履歴",
    finish: "庭の完成と保存", undo: "達成の取り消し", library: "過去の庭", other: "ウィジェット"
  };
  const actors = ["利用者", "アプリ", "Workers"];
  const user = "利用者を特定できる情報";
  const habit = "対象の習慣を特定できる情報";
  const garden = "対象の庭を特定できる情報";
  const theme = "選んだテーマを特定できる情報";
  const themes = "選べるテーマごとの名前と各テーマを区別できる情報";
  const waiting = "引き継ぎ待ちの達成の件数";
  const image = "その庭の成長ステップに対応する庭画像を特定できる情報";
  const progress = ["成長ステップ", "庭の状態（育成中・完成・保存済み）", "完成した場合の完成日", image];
  const history = ["テーマ名", "完成日", "完成形の庭画像を特定できる情報"];
  const breakdown = "庭の内訳（習慣と達成記録時の習慣名ごとの貢献回数）";
  const showImage = '庭画像は未取得の場合だけ<a href="#seq-image">取得する</a>。';

  // Each row describes one arrow. Only the data array becomes a list.
  function diagram(section, id, title, type, screen, rows, names) {
    const width = Math.max(1020, 200 + 205 * (names.length - 1));
    const x = i => 100 + i * (width - 200) / (names.length - 1);
    const height = 68 + rows.length * 48;
    const participants = names.map((name, i) => `
      <g class="participant"><path d="M${x(i)} 44 V${height - 12}"/>
      <rect x="${x(i)-72}" y="12" width="144" height="32" rx="5"/>
      <text x="${x(i)}" y="34">${name}</text></g>`).join("");
    const notes = [];
    const arrows = rows.map(([from, to, label, data, context], i) => {
      const key = `${id}-detail-${i+1}`;
      const caption = `${i+1}. ${label}`;
      const route = `${names[from]} → ${names[to]}`;
      const a = x(from), b = x(to), y = 82 + 48*i;
      const tail = b + (a < b ? -9 : 9);
      notes.push(`<div class="message-note" id="${key}"><strong>${caption}</strong><small>${route}</small>
        <div id="${key}-body"><ul>${data.map(item => `<li>${item}</li>`).join("")}</ul>
        ${context ? `<p class="message-context"><strong>補足</strong> ${context}</p>` : ""}</div></div>`);
      return `<g class="message" role="button" tabindex="0" aria-label="${caption}（${route}）"
          aria-controls="${key}" aria-describedby="${key}-body" aria-expanded="false">
        <rect class="message-hit" x="${Math.min(a,b)}" y="${y-31}" width="${Math.abs(b-a)}" height="44"/>
        <text x="${(a+b)/2}" y="${y-9}">${caption}</text><path d="M${a} ${y} H${b}"/>
        <polygon points="${b},${y} ${tail},${y-4} ${tail},${y+4}"/></g>`;
    }).join("");
    document.getElementById(section).insertAdjacentHTML("beforeend", `
      <details class="sequence" id="seq-${id}" ${id === "add" ? "open" : ""}>
        <summary>${title}<span class="operation" data-type="${type}">${type}</span></summary>
        <div class="sequence-source"><a href="screens.html#${screen}">${screens[screen]}</a></div>
        <div class="map-viewport" tabindex="0" role="region" aria-label="${title}">
          <svg viewBox="0 0 ${width} ${height}" style="--diagram-width:${width}px" role="group" aria-label="${title}の通信">
          ${participants}${arrows}</svg>
        </div>${notes.join("")}
      </details>`);
  }

  // Every return arrow in a write carries only the operation outcome.
  function write(section, id, target, title, type, screen, action, input, request, rule, label) {
    const outcome = [label + "（成功・失敗）", "失敗時のエラーメッセージ"];
    const payload = [user, ...request];
    const steps = typeof target === "string" ? [[target, action, payload]] : target;
    const exchanges = steps.map(([concept, operation, data, context]) =>
      [concept, operation, data, outcome, context]);
    renderFlow(section, id, exchanges, title, type, screen, action, input, payload, rule,
      label, outcome, label, outcome);
  }

  function read(section, id, target, title, screen, action, input, request, rule, result, view, note) {
    const payload = [user, ...request];
    const exchanges = typeof target === "string" ? [[target, action, payload, result]] : target;
    renderFlow(section, id, exchanges, title, "取得", screen, action, input, payload, rule,
      "取得結果", result, "画面への反映", view, note);
  }

  function renderFlow(section, id, exchanges, title, type, screen, action, input, payload, rule,
    response, result, viewLabel, view, note) {
    const notes = typeof rule === "string" ? { concept: rule } : rule;
    const names = [...actors, ...new Set(exchanges.map(([concept]) => concept))];
    const messages = exchanges.flatMap(([concept, label, data, reply, context], i) => {
      const index = names.indexOf(concept);
      return [
        [2, index, label, data, context ?? (i === 0 ? notes.concept : undefined)],
        [index, 2, type === "取得" ? concept + "の応答" : response, reply]
      ];
    });
    diagram(section, id, title, type, screen, [
      [0, 1, action, input, notes.input],
      [1, 2, action + "を依頼", payload, notes.request],
      ...messages,
      [2, 1, response, result],
      [1, 0, viewLabel, view, note]
    ], names);
  }

  write("habits", "add", "習慣", "習慣を追加する", "作成", "habits",
    "習慣の追加", ["入力した習慣名"], ["新しい習慣名"],
    "空白だけの名前と登録中の習慣との重複を防ぐ。削除済みの習慣と同名でも新しい習慣として登録する。",
    "追加結果");
  const registered = ["登録中の各習慣を区別できる情報", "各習慣の名前", "ホームの場合は各習慣の表示・非表示"];
  const listActors = [...actors, "習慣", "習慣の達成"];
  const listMessages = [
    [1, 2, "習慣一覧の取得を依頼", [user, "ホームの場合は表示日"],
      "ホームでは一覧・表示設定・チェック状態を一度に取得する。習慣管理画面とAPIを共通にするかはAPI設計（#16）で検討する。"],
    [2, 3, "登録中の習慣を取得", [user], "ホームで非表示の習慣も含める。"],
    [3, 2, "習慣と表示設定", registered],
    [2, 4, "表示日の達成を取得", [user, "ホームの表示日"], "ホームでチェック状態を表示するための処理。習慣管理画面での扱いはAPI設計で決める。"],
    [4, 2, "達成済みの習慣", ["表示日に達成済みの習慣を特定できる情報の一覧"], "取り消した達成は含めない。"],
    [2, 1, "習慣一覧の取得結果", [...registered, "ホームの場合は表示日の各習慣のチェック状態"],
      "ホームでは各習慣と表示日の達成を対応付ける。習慣管理画面の応答項目はAPI設計で決める。"]
  ];
  diagram("habits", "list", "習慣一覧・ホームの表示設定・チェック状態を取得する", "取得", "habits", [
    [0, 1, "表示する画面を選択", ["ホームまたは習慣タブの選択"],
      "表示日の最新の一覧を保持していれば、画面の切り替えや表示設定を開くときの通信は不要。"],
    ...listMessages,
    [1, 0, "選択中の画面に反映", ["習慣タブの全習慣名", "ホームの表示日、表示対象の習慣名とチェック状態", "表示設定の全習慣名と選択状態"],
      '習慣タブでは非表示の習慣も一覧に含める。<a href="screens.html#home">ホーム</a>では表示対象の習慣にチェック状態を反映する。']
  ], listActors);
  const calendarRule = "同じ習慣なら改名前の達成日も含める。取り消した達成と、削除後に同名で登録した別の習慣の達成は含めない。";
  const period = [habit, "取得期間"];
  const dates = ["取得期間内の達成日"];
  read("habits", "habit-detail", "習慣の達成", "習慣の詳細を取得する（カレンダー）", "habits",
    "達成日の取得", ["習慣一覧で選んだ習慣"], period,
    { request: '初期表示は今月。先月や週・年を表示する場合も、<a href="#seq-calendar">取得期間を変えて同じAPIを使う</a>。', concept: calendarRule }, dates,
    ["一覧で取得した習慣名", "表示期間と単位（週・月・年）", "達成日の印"],
    '習慣名は<a href="#seq-list">習慣一覧</a>から引き継ぐ。');
  write("habits", "rename", "習慣", "習慣を改名する", "更新", "habits",
    "習慣の改名", ["選んだ習慣", "変更後の習慣名"], [habit, "変更後の習慣名"],
    "過去の習慣の達成と庭への貢献には、達成を記録したときの習慣名を残す。",
    "改名結果");
  write("habits", "delete", "習慣", "習慣を削除する", "削除", "habits",
    "習慣の削除", ["選んだ習慣", "削除の確認結果"], [habit],
    { input: "削除を確定した場合だけ送信する。キャンセル時は送信しない。削除しても庭への貢献と引き継ぎ待ちの達成は残る。" }, "削除結果");
  write("habits", "visible", "習慣", "ホームに表示する習慣を変更する", "更新", "home",
    "表示設定の変更", ["対象の習慣", "表示・非表示の選択"], [habit, "変更後の表示設定"],
    "習慣の達成と庭への貢献は変わらない。", "変更結果");

  const date = [habit, "チェックを押した日"];
  const check = ["選んだ習慣カード"];
  const recheck = "再チェック時に保存済みの庭への貢献が残る場合と、0ステップ開始時に引き継ぎ対象から外した場合は、チェックとカレンダーの印だけを戻す。";
  const growth = [
    ["習慣の達成", "達成の記録", [user, ...date]],
    ["庭への貢献", "育成中の庭への反映", [user, ...date], "チェックと印だけを戻す場合は、この処理と成長ステップの更新を省く。貢献には記録時の習慣名を残す。"],
    ["庭", "成長ステップの更新", [user, ...date],
      '庭への貢献1回につき1ステップ進む。7回目の貢献で完成する。庭の姿・完成日・庭の内訳は<a href="screens.html#finish">庭の保存</a>で固定する。']
  ];
  const retractInput = [user, habit, "取り消しを押した日"];
  const retract = [
    ["習慣の達成", "当日の達成の取り消し", retractInput],
    ["庭への貢献", "貢献の取り消し", retractInput, "未保存の庭への貢献は、完成後も取り消せる。保存済みの庭への貢献は残す。"],
    ["庭", "成長ステップの更新", retractInput, "未保存の庭への貢献を取り消すと、内訳と成長を1回分戻す。7→6では完成日を外す。0ステップの庭は戻さない。"]
  ];
  write("checks", "grow", growth, "習慣の達成を記録する", "作成", "home",
    "達成の記録", check, date,
    "チェック済みなら重複を防ぐ。" + recheck, "記録結果");
  write("checks", "after", "習慣の達成", "庭の完成後に習慣の達成を記録する", "作成", "home",
    "達成の記録", check, date,
    "チェック済みなら重複を防ぐ。" + recheck + "それ以外は引き継ぎ待ちに加える。", "記録結果");
  write("record", "retract", retract, "当日の習慣の達成を取り消す", "削除", "undo",
    "達成の取り消し", ["取り消す習慣の達成"], [habit, "取り消しを押した日"],
    { input: "当日のチェックがある習慣だけ、取り消しを選べる。",
      concept: "当日の達成を取り消す。引き継ぎ待ちならその1件を外す。" }, "取り消し結果");
  read("record", "calendar", "習慣の達成", "カレンダーの表示期間を変更して達成日を取得する", "habits",
    "達成日の取得", ["表示単位（週・月・年）または移動方向（前・次）"], period,
    { input: "前後への移動には選択中の単位を使う。",
      request: "取得済みの範囲は再利用し、不足する期間だけを指定する。", concept: calendarRule }, dates,
    ["表示期間と単位", "達成日の印"], "週は日曜から7日間、年は12か月を表示する。");

  read("contribution", "breakdown", "庭への貢献", "庭への貢献を集計した庭の内訳を取得する", "home",
    "庭の内訳の取得", ["選んだ庭カードまたはグラフ"], [garden],
    { input: "もう一度押すと庭画像に戻る。この場合は通信しない。",
      concept: "その庭への貢献だけを、習慣と達成記録時の習慣名ごとに数える。削除後に登録した同名の習慣とは区別する。" },
    [breakdown], ["達成記録時の習慣名と貢献回数の棒グラフ"]);

  read("themes", "themes", "テーマ", "最初の庭のテーマを取得する", "start",
    "テーマ一覧の取得", ["候補から選んだ習慣名または自由入力の習慣名"], [],
    { input: "空白だけの習慣名ではテーマ選択に進めない。",
      request: "習慣名と選択の進み具合はアプリに保持する。習慣名は最初の庭を始めるときに送信する。" },
    [themes], ["選べるテーマ名の一覧"]);
  read("themes", "options", [
    ["テーマ", "テーマ一覧の取得", [user], [themes]],
    ["習慣の達成", "引き継ぎ待ちの集計", [user], [waiting]]
  ], "次の庭のテーマと引き継ぎ待ちの達成の件数を取得する", "finish",
    "開始方法の取得", ["「庭を保存」または「次の庭を選ぶ」の選択"], [],
    { request: 'ダイアログを開くたびに、選べるテーマと引き継ぎ待ちの達成の件数を確認する。完成時の<a href="#seq-breakdown">庭の内訳</a>は未取得の場合だけ別途取得する。' },
    [themes, waiting],
    ["保存した庭のテーマ名・完成日・完成形の庭画像・庭の内訳", "選べるテーマ名の一覧", waiting,
      "引き継いだ場合の開始ステップ数と持ち越す件数", "0ステップを選ぶ場合の対象外件数とカレンダーに残る旨の案内"],
    'テーマ名・完成日・庭画像はホームの庭から引き継ぐ。待ち件数が0件なら「このテーマで始める」を表示する。');

  const allocation = ["生成済みの配置", "配置の割り当て", [user, theme], "選んだテーマの最新版から生成済みの配置を一つ割り当てる。"];
  const newGarden = ["庭", "庭の作成", [user, theme], "同時に育てられる庭は一つだけ。"];
  write("start", "first", [
    ["習慣", "最初の習慣の登録", [user, "最初の習慣名"]],
    allocation, newGarden
  ], "最初の習慣を登録し、最初の庭を始める", "作成", "start",
    "最初の庭の開始", ["選んだ習慣名または入力した習慣名", "選んだテーマ"], ["最初の習慣名", theme],
    { request: "最初の習慣の登録と、0ステップからの庭の開始をまとめて依頼する。" }, "開始結果");
  read("start", "current", "庭", "ホームの庭を取得する", "home",
    "ホームの庭の取得", ["ホームの選択"], [],
    "次の庭を始めるまで完成した庭をホームに残す。", [garden, "テーマ名", ...progress],
    ["テーマ名", "成長ステップと進捗バー", "完成時の「庭を保存」または保存後の「次の庭を選ぶ」"], "庭の完成時は花吹雪を表示する。" + showImage);
  read("start", "progress", "庭", "達成の記録・訂正後に庭の成長を取得する", "home",
    "庭の成長の取得", ["習慣の達成の記録・訂正"], [garden],
    { request: "未保存の庭は7ステップでも取り消し後に再取得する。保存済みの庭の成長は変わらない。" }, progress,
    ["成長ステップと進捗バー", "庭の完成時の花吹雪と「庭を保存」の表示"],
    '7→6に戻ったら「庭を保存」を隠し、育成中の表示に戻す。成長ステップが変わり、対応する<a href="#seq-image">庭画像</a>がない場合だけ取得する。');
  write("start", "save", "庭", "完成した庭を「過去の庭」に保存する", "更新", "finish",
    "庭の保存", ["保存する庭"], [garden],
    "利用者本人の庭が7ステップの場合だけ保存し、庭の姿・完成日・庭の内訳を固定する。同じ庭は「過去の庭」に1件だけ残る。",
    "保存結果");
  const startRequest = [garden + "（直前に保存した庭）", theme];
  const carry = [user, ...startRequest, "開始方法（引き継ぐ）"];
  write("start", "carry", [
    ["習慣の達成", "引き継ぎの確定", carry],
    allocation, newGarden,
    ["庭への貢献", "引き継いだ達成の反映", carry, "保存済みの庭に貢献した達成と、0ステップ開始時に対象から外した達成は引き継がない。"],
    ["庭", "成長ステップの更新", carry, "7件なら開始と同時に完成する。"]
  ], "引き継ぎ待ちの達成を反映して次の庭を始める", "作成", "finish",
    "次の庭の開始", ["選んだテーマ", "引き継ぐ選択"], [...startRequest, "開始方法（引き継ぐ）"],
    "達成IDの昇順で最大7件を引き継ぎ、残りは次の庭に持ち越す。", "開始結果");
  write("start", "zero", [
    ["習慣の達成", "引き継ぎ対象から除外", [user, ...startRequest, "開始方法（0ステップ）"]],
    allocation, newGarden
  ], "次の庭を0ステップから始める", "作成", "finish",
    "次の庭の開始", ["選んだテーマ", "0ステップから始める選択"], [...startRequest, "開始方法（0ステップ）"],
    "開始時点の引き継ぎ待ちの達成を全件対象から外す。カレンダーの印は残す。", "開始結果");
  read("start", "library", "庭", "「過去の庭」の一覧を取得する", "library",
    "保存した庭の取得", ["「過去の庭」タブの選択"], [],
    "保存済みの庭を新しい順に並べる。同じ配置で育てた庭も別々に数える。",
    ["保存した庭の総数", "各庭を区別できる情報", ...history],
    ["保存した庭の総数", "各庭のテーマ名と完成日", "0件の場合の庭の完成条件の案内"], "2列のカードに並べる。" + showImage);
  read("start", "detail", "庭への貢献", "保存した庭の詳細を取得する", "library",
    "庭の内訳の取得", ["選んだ庭カード"], [garden],
    { request: "完成時の内訳を保持していればこの通信を省く。",
      concept: "保存後の習慣の改名・削除や達成の取り消しにかかわらず、保存時の7回分を示す。" },
    [breakdown], ["一覧で取得したテーマ名・完成日・完成形の庭画像", breakdown],
    '<a href="#seq-library">過去の庭の一覧</a>から表示情報を引き継ぐ。完成形には進捗バーを重ねない。');

  const picture = ["該当する庭画像と表示形式、または取得エラー"];
  diagram("images", "image", "成長ステップに対応する庭画像を取得する", "取得", "other", [
    [1, 2, "庭画像を要求", [user, image]],
    [2, 3, "庭画像を指定", ["割り当てた8枚のうち該当する1枚を特定できる情報"]],
    [3, 2, "庭画像の取得結果", picture],
    [2, 1, "庭画像の取得結果", picture, "転送が途切れた場合も同じ庭画像の取得を再試行する。"],
    [1, 0, "庭画像を表示", ["読み込み状態", "対象の庭画像"], "ホームで庭が育ったときは約2秒の成長表示を行う。"],
    [1, 4, "ホームの庭を反映", ["ホームの庭画像", "テーマ名", "成長ステップと進捗バー"],
      "ホームの庭の最新の庭画像が揃ったときだけ、まとめて更新する。「過去の庭」の閲覧では変えない。"]
  ], ["利用者", "アプリ", "Workers", "R2", "ウィジェット"]);
  diagram("images", "share", "共有用の庭画像を取得する", "取得", "library", [
    [0, 1, "シェアを選択", ["ホームの庭または保存した庭の詳細で選んだ庭画像"]],
    [1, 2, "庭画像を渡す", ["文字や進捗バーを含まない庭画像", "庭画像の形式"],
      "表示用に取得済みの庭画像を使う。保存した庭の場合は完成形を渡す。"],
    [2, 0, "共有先を表示", ["庭画像を受け取れるアプリの一覧", "画像の保存先の選択肢"]]
  ], ["利用者", "アプリ", "Android共有シート"]);

  diagram("sync", "recover", "通信復旧後に最新の状態を取得する（習慣の追加の例）", "取得", "habits", [
    [1, 0, "通信エラーを表示", ["通信エラーと登録結果を確認できない旨の案内"],
      "「読書」の追加後に応答が途切れた例。登録に失敗したとは断定しない。"],
    ...listMessages,
    [1, 0, "最新の習慣一覧を表示", ["登録中の習慣名の一覧"],
      '「読書」があれば追加は不要。なければ利用者が<a href="#seq-add">習慣を追加する</a>。']
  ], listActors);
})();
