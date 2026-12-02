# 台账排序演示

[打开公开台账](https://yihuicui.github.io/archive-release-demo/) · [查看 GitHub Actions 发布记录](https://github.com/yihuicui/archive-release-demo/actions/workflows/deploy.yml)

找《十一月支委会记录》。v1 默认按章节排列，这份材料在第三行。发布 v2 后它升到第一行，重新部署 v1 后回到第三行。三个材料名称和归档日期均为演示数据。

## 发布或回退

在 Actions 打开「台账发布」，点 Run workflow，填 `v1` 或 `v2`。也可以在 main 分支把 `release-version.txt` 改为对应版本并推送。等待该版本运行中的「核对线上页面」通过，再刷新公开台账。

GitHub Actions 读取选定标签的代码，检验两种排序和三份材料，随后发布同一个构建产物。最后一步访问公众网址，核对网页的 SHA-256。回退会重新部署原标签，保留提交历史。main 的其余代码变更会发布该次提交，拉取请求只运行检查。发布任务从本站的 gh-pages 分支执行。
