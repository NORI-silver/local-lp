# まちの今

https://local.shiokonbu.com の公開用ファイル。`CNAME` と `.nojekyll` は消さない。

## 構成

- `/` まちを選ぶボタン、知りたいこと（テーマ）の一覧、ランキングへの入口、注目の記事
- `/<自治体>/` 自治体ごとのページ（テーマで選べる記事の一覧）
- `/ranking/` 比較とランキング（数字は `tools/ranking.py`）
- `/theme/<テーマ>/` テーマごとのページ（自治体でしぼれる）
- `/<自治体>/<記事>/`、佐倉市の期限つきの記事だけ `/n/<記事>/`

## 直し方

HTMLは直接直さず、`tools/` を直して組み立てる。

- 記事と自治体：`tools/cities/<自治体>.py`。同じ形のファイルを足すと、全部のページに自動で入る
- テーマ：`tools/layout.py` の `THEMES` と `ASK`（色は `tools/assets/style.css` の `.t-<id>`）

```
python3 tools/build.py /tmp/local-out && cp -r /tmp/local-out/. .
```

記事を消したときは、公開用フォルダに残った古いページも手で消す。

事実でない説明（取材、提携、紹介、料金など）は、実際に始めるまで書かない。
