# 老徐专用 · IPTV 源

自己的频道列表，只维护一个 txt，m3u 自动生成。

## 我的订阅地址

主用（改完立刻生效）：

```
https://ghproxy.net/https://raw.githubusercontent.com/xu986288/laoxu-iptv/main/老徐专用.m3u
```

备用：

```
https://gh-proxy.com/https://raw.githubusercontent.com/xu986288/laoxu-iptv/main/老徐专用.m3u
https://gcore.jsdelivr.net/gh/xu986288/laoxu-iptv@main/老徐专用.m3u
https://fastly.jsdelivr.net/gh/xu986288/laoxu-iptv@main/老徐专用.m3u
```

> `raw.githubusercontent.com` 直连在国内多数网络打不开，所以套一层 ghproxy；jsDelivr 那两条有缓存（最长 12 小时），当备用。

## 怎么加台 / 改台

1. 在 GitHub 上点开 `频道表.txt`
2. 右上角铅笔图标 ✏️
3. 照着格式加一行：`名字,地址`（也可以 `名字,地址,分组`）
4. 页面底部 **Commit changes**

半分钟左右，`老徐专用.m3u` 会自动重建好（Actions 那栏能看到「生成 老徐专用.m3u」跑完）。

## 频道表.txt 的写法

```text
名字,地址
名字,地址,分组
名字,地址,分组,台标图片地址
```

- 分隔符：英文逗号 / 中文逗号 / Tab / 竖线 `|` 都认
- 空行、`#` 开头的行都是说明，不生成
- 地址必须是可播直链：`http://…m3u8`、`https://…flv`、`rtmp://…` 等
- 同一个地址写两次只保留第一个

**分组标题行**（播放器里那行点开是一堆台的标题）：

```text
====== ➡️午夜 | 无用个_986288 ======,#genre#
```

地址写 `#genre#`，它下面那些台就归进这一组。

## 文件说明

| 文件 | 作用 |
| --- | --- |
| `频道表.txt` | 你改的就是这个 |
| `build.py` | 把 txt 翻译成 m3u 的小脚本（纯标准库，不联网） |
| `老徐专用.m3u` | 自动生成的成品，别手改，会被覆盖 |
| `.github/workflows/build.yml` | 改完 txt 自动重跑 |

## 常见问题

**改完播放器里没变？** 播放器有缓存，重新拉一次订阅；或看 Actions 是不是还在跑。raw 地址也有 CDN 缓存，等 1–5 分钟。

**加进去放不出来？** 地址本身的问题，不是列表的问题。把地址粘到浏览器地址栏，能下到一段以 `#EXTM3U` 开头的文本才算直链；带 `token=` `expire=` 的通常几小时就失效。

**别人那行点开要密码，抄过来能有密码吗？** 不能。m3u 格式没有密码字段，`#genre#` 只是分组标题，密码是对方 App / 源自己的付费墙。
