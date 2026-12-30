# 发布指南（PUBLISH）

本目录是**可公开发布副本**：私有路径、宿主环境引用、内部协作术语已改写，权限已统一为 `644/755`，
许可与署名文件齐备（`LICENSE` / `NOTICE.md`），可直接推到公共仓库或静态托管。

## 发布前自检（每次发布前跑一遍）

```sh
# 1) 验收器：文件齐备 / 题库合规 / 命令溯源 / 工具链端到端
python3 verify.py

# 2) 敏感信息复扫（应全部无输出）
grep -rIlE 'sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|github_pat_|AKIA[0-9A-Z]{16}' . || echo OK
grep -rIlE '([0-9]{1,3}\.){3}[0-9]{1,3}' --include='*.md' --include='*.json' . | head
grep -rInE '/(var|home|Users)/[A-Za-z0-9_.-]+' --include='*.md' --include='*.json' . || echo OK
```

## 方式 A：GitHub 仓库（+ GitHub Pages 托管控制台）

```sh
cd omp-tutorial-public
git init && git add -A && git commit -m "omp 入门教程：学习闭环 + 72 题题库 + 答题工具"
git branch -M main
git remote add origin https://github.com/<you>/omp-tutorial.git
git push -u origin main
```

**开启 Pages**（Settings → Pages → Source → Deploy from a branch）：

- 分支选 `main`，目录选 `/ (root)` → 会直接托管根目录的 Markdown 与 `tools/console.html`；
- 想要干净的链接，把控制台复制成根目录 `index.html` 再提交：
  ```sh
  cp tools/console.html index.html   # 单文件、题库已内嵌，无需任何外部依赖
  git add index.html && git commit -m "add console entry" && git push
  ```
  访问 `https://<you>.github.io/omp-tutorial/` 即可刷题。

> `.gitignore` 已排除 `data/` 与 `feedback/`——**别把个人答题记录推上去**。

## 方式 B：Cloudflare Pages / Netlify / Vercel（纯静态）

- 构建命令：**无**（纯静态）；输出目录：仓库根（或 `tools/`，若只托管控制台）
- 想只发布控制台：输出目录设为 `tools`，入口文件改名为 `index.html`：
  ```sh
  cp tools/console.html tools/index.html
  ```
- 三者免费额度都足够（本包总大小 < 500 KB，单文件控制台 ~82 KB）

## 发布后要做的事

| 事项 | 命令/说明 |
|---|---|
| 上游更新后同步事实 | 改 `quiz/_parts/L*.json` → `python3 quiz/build-bank.py` → `python3 tools/build-console.py` |
| 离线校验（可选） | 见 [`references/README.md`](./references/README.md)，把上游文档抓下来后可 `OMP_CLI_REF=... python3 verify.py` |
| 署名不能丢 | `NOTICE.md` 与 `LICENSE` 需随仓库保留；引用上游文档原文的部分按 MIT 署名 |

## 许可

- 文本与题库：CC BY 4.0
- 脚本与工具：MIT
- 上游引用：遵循 [can1357/oh-my-pi](https://github.com/can1357/oh-my-pi) 的 MIT 许可，详见 `NOTICE.md`
