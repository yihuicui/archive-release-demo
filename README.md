# 台账排序演示

演示时看《十一月支委会记录》这一行。发布 v2 后它从第三行移到第一行，重新发布 v1 后回到第三行。同一份材料始终保留。

[查看 GitHub Actions 发布记录](https://github.com/yihuicui/archive-release-demo/actions/workflows/deploy.yml)

从章节顺序切换到最新归档优先，然后重新部署上一版本。三个材料名称均为虚构示例。工作流测试两种排序，发布页面后还会比对线上文件与构建文件的 SHA-256。

首次运行前在仓库的 Settings → Pages → Source 选择 GitHub Actions。在 Actions 里打开「台账发布」，使用 Run workflow 选择标签 v1 或 v2。三个节点通过后，可从该次运行的摘要打开已验证的网页。首次演示按 v1、v2、v1 的次序逐次运行。每次等页面核验成功再开始下一次。

main 分支后续的提交会自动发布。选择标签重新部署时沿用该次提交中的代码和排序配置。源文件在 release.py 和 index.template.html，排序配置位于 排序.txt。
