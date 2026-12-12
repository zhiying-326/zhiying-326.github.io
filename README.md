# zhiying-326.github.io

GitHub Pages 站点：<https://zhiying-326.github.io/>

| 路径 | 作用 |
|---|---|
| `index.html` | nixos-config 介绍页（静态，无外部请求） |
| `assets/style.css` / `assets/app.js` | 样式与交互（复制按钮、导航高亮） |
| `assets/fonts/*.subset.woff2` | Maple Mono CN 子集字体（自托管） |
| `favicon.svg` | 站点图标 |
| `nix` | **安装器短链 bootstrap，不要改动**：`curl -fsSL https://zhiying-326.github.io/nix \| sudo bash` |
| `.nojekyll` | 关闭 Jekyll 处理，原样发布 |
| `tools/subset-fonts.py` | 重新生成字体子集 |

## 改页面

直接编辑 `index.html` 后提交到 `main`，Pages 会自动重新构建（legacy 构建，分支 `main`、路径 `/`）。
本地预览：

```bash
chromium --headless=new --window-size=1280,1600 --screenshot=/tmp/shot.png "file://$PWD/index.html"
```

页面只写不会随升级变化的内容：**不写版本号、提交数、最近提交**（升级不用改页面）。
概览里的结构数字（模块数、配置档数、主机数）只有在仓库结构变化时才需要手动更新。

## 改文案后字体缺字

字体子集 = 页面用到的字 + GB2312 一级汉字（3755）+ 常用符号。超出这个范围的字会回退到系统字体；
想保持全站 Maple Mono 观感，重新生成子集：

```bash
# 1. 取 Maple Mono CN（v7.9，OFL-1.1）并解压
curl -LO https://github.com/subframe7536/maple-font/releases/download/v7.9/MapleMono-CN.zip
unzip MapleMono-CN.zip -d maplefont

# 2. 生成 assets/fonts/*.subset.woff2
nix shell --impure --expr \
  'let pkgs = import <nixpkgs> {}; in pkgs.python3.withPackages (ps: [ ps.fonttools ps.brotli ])' \
  -c python3 tools/subset-fonts.py --src ./maplefont
```

脚本会报告「页面缺字」数量，为 0 即表示当前文案全部被覆盖。

## 字体许可

Maple Mono © subframe7536，SIL Open Font License 1.1（见
<https://github.com/subframe7536/maple-font>）。子集化不改变许可。
