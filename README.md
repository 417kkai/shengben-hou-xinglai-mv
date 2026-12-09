# 《升本后醒来》像素 RPG MV

**[▶ 在线观看完整 MV](https://417kkai.github.io/shengben-hou-xinglai-mv/)** · [下载 MP4](./mv.mp4)

[![像素 MV 封面，点击进入播放器](./poster.jpg)](https://417kkai.github.io/shengben-hou-xinglai-mv/)

上饶天选之子的《升本后醒来》，被拍成了一局会穿帮的像素 RPG。黄外套学生沿信江骑车冲向图书馆，掏出掌机学英语，回家又忍不住刷新录取通知。32 个镜头跟着说唱在宿舍、校园、汽修班和游戏界面之间切换。全片 2 分 52 秒，含逐句同步的中文字幕。

## 制作与署名

- **原曲**　《升本后醒来》，上饶天选之子（发行署名「上饒天選之子」）。[网易云音乐原曲](https://music.163.com/song?id=3442747167)
- **像素引擎**　基于 **10291124jcjc-dotcom** 的 **pixel-rpg-mv-skill** 制作。使用了上游的像素字形绘制、角色动作和场景注册机制。[上游项目](https://github.com/10291124jcjc-dotcom/pixel-rpg-mv-skill) · [本片使用的版本](https://github.com/10291124jcjc-dotcom/pixel-rpg-mv-skill/tree/ee4a8e316ee56f098c465591899472b2f14f9050)
- **本片制作**　为这首歌编排了 18 种像素场景。骑车时的车轮高光、信江水面反射和迎面落叶，掌机里的跑跳与拾取效果，以及录取查询时的踱步、点按与屏幕震动，都在渲染时逐帧绘制。[镜头时间轴](./source/timeline.json)

## 在本机重新渲染

准备 Python 3.10 或更新版本、带有 libx264 和 AAC 编码器的 FFmpeg，以及本地持有的 **2:52 版本原曲 FLAC**。在仓库根目录运行以下 PowerShell 命令，把引号中的音频路径换成自己的文件路径。

```powershell
py -m pip install -r source/requirements.txt
py source/render.py --audio "音乐/升本后醒来.flac" --output "output/升本后醒来.mp4"
```

程序默认从 PATH 查找 FFmpeg，也可以在渲染命令末尾加上 `--ffmpeg "工具/ffmpeg.exe"`。Windows 会自动查找已安装的中文字体。在其他系统或精简版 Windows 上，可用环境变量 `MV_CJK_FONT` 指定一个本地中文字体文件。

画面按 320 × 180 像素逐帧绘制，使用最近邻插值放大到 1280 × 720，以 24 fps 输出 H.264 / AAC。场景由 `source/timeline.json` 控制，[SRT 字幕](./source/work/song.srt) 在渲染时绘入画面。

## 权利说明

随仓库附带的上游引擎位于 `source/vendor/pixel-rpg-mv/`，该目录中的上游代码采用 MIT 许可证，版权声明为 `Copyright (c) 2026 10291124jcjc-dotcom`。[上游许可证全文](./source/vendor/pixel-rpg-mv/LICENSE)

原歌曲的词曲、歌词及录音版权归各自权利人所有。上游引擎的 MIT 许可仅适用于相应代码。音乐和成片的转载、发行或商业使用请向相应权利人取得许可。
