# 海讯
双击 index.html 浏览。联网打开报道。关键词订阅是浏览器内筛选，不发送通知。可在同目录运行 python3 update.py 刷新，需要 curl。只保存标题、链接和时间，最多 1500 条，历史覆盖从首次收录开始。航运界网时间按首次抓取的相对日期估算，可能跨日。

## 免费公开部署
1. 新建 GitHub 公开仓库，把 index.html 和 update.py 放在默认分支根目录，保留 .github/workflows/news.yml 路径（隐藏目录可用 Add file → Create new file 输入完整路径）。确认有权公开使用来源内容。
2. 在 Settings → Pages → Source 选择 GitHub Actions，允许 Actions 写入默认分支。
3. 在 Actions → Haixun → Run workflow 执行一次，从 Pages 获取网址。此后每小时第 12、42 分钟计划执行，可能延迟。公开仓库长期无活动时定时任务可能被暂停。打开的网站每五分钟检查一次新数据。
4. 部分来源失败时沿用既有记录，全部失败时保留上次部署。检查 Actions 日志了解状态。公开网址任何人均可访问。
