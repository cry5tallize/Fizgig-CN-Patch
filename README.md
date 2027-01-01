# Fizgig 简体中文补丁

适配 **[Fizgig](https://github.com/shootthesound/Fizgig) `1c949c26`**（v10.0.2 后第 1 个提交）。翻译离线生效；模型名、训练参数值、已有配置、提示词、文件名和日志原样保留。部分模型专用说明和服务端动态提示仍为英文。

### 本次汉化更新

- 补译 LoRA 隔离测试集的制作、载入、恢复设置及状态提示。
- 补译 Krea 2 快速身份模式预设、工作室身份类预设、训练启动检查和 v10.0.2 首页公告。

### 偏好设置汉化完善

- 补齐偏好设置的主题、显卡加速、推理性能、目录、标注模型、Web 访问与云实例说明。
- 补译主要模型的文件选项、用途、下载授权和下载状态。原始设置值、模型名、文件名与路径不变。

### e935b252 适配

- 补译 v10.0.1 首页公告和 SDXL 预测类型设置，包括 V-Pred、零终端 SNR 及 NoobAI V-Pred 的噪声偏移说明。
- 增补视频模型的 LoRA 隔离提示：主体照片不足 16 张时，可从视频选取清晰的正脸画面补足并排训练图。

### 近期汉化

- 更新移出素材和重复项的提示：其他同名文件仍在目录时，共用的标注与遮罩会保留。
- 补译跨设备检查点的获取说明，以及文件传输不完整时的重试提示。文件名会按原样显示。

### v10.0.0 汉化

- 汉化「偏好设置」中的 Stream Deck 与状态屏设置、网页端编辑器的主要操作，以及手机按键面板的界面控件。
- 补译「标注」页的未标注筛选和统计、SenseNova U1.6 的预设和模型文件说明，以及 v9.9.9 / v10.0.0 首页公告。
- 保留上游按键、动作和布局的原始值。设备按键和状态屏上的服务器生成图像，以及少量硬件诊断仍使用上游原文。

## 一键应用或还原

关闭 Fizgig，把补丁文件夹放到对应版本的 `fizgig.py` 旁边。需要 Git 和 Python 3；Fizgig 可以来自 Git 克隆或同版本源码 ZIP。

如果通过 Git 获取补丁，在 Fizgig 根目录运行：

```sh
git clone https://github.com/cry5tallize/Fizgig-CN-Patch.git fizgig-zh-CN
```

- **Windows：**双击 `fizgig-zh-CN\fizgig-zh-CN.bat`。
- **Linux：**在 Fizgig 根目录运行 `sh fizgig-zh-CN/fizgig-zh-CN.sh`。
- 菜单中选 **1** 应用、**2** 还原、**3** 查看状态。命令行也可传 `apply`、`restore` 或 `status`。补丁目录与源码分开时，加 `--root` 指向源码根目录：

  ```powershell
  & '.\Fizgig-CN-Patch\fizgig-zh-CN.bat' apply --root 'D:\Fizgig'
  ```

各分件按 `patches/series` 读取，合并检查后一次性应用。缺分件、只应用了一部分或某段冲突时，脚本停止，不会继续写入。分件按维护范围划分，不用于单独安装。应用后重启 Fizgig，桌面和浏览器界面都会生效。

**以后拉取上游前，用当时安装的同一包执行 `restore`。** 旧版补丁仍用旧版包还原，新版补丁不能替代旧包。

## 去哪里找译文

文件均位于 `patches/`，下表省略 `.patch` 后缀。静态页面文字与相应交互尽量放在同一分件；从表单或 API 读取的通用译文在词库分件。

| 分件 | 汉化范围 |
| --- | --- |
| `00-language-runtime` | 加载词库和服务端静态文件路由 |
| `01-translation-catalog` | 动态字段名、说明、选项、公告和通用提示 |
| `02-shared-shell-styles` | 导航、启动、通用对话框、全局样式 |
| `10-start-news-and-uploads` | 开始页、公告、训练文件夹和上传 |
| `20-training-forms-and-samples` | 训练与预览表单、参数控件 |
| `21-run-launch-and-resume` | 启动、校验、续训和任务迁移 |
| `22-run-history-and-metrics` | 任务历史、损失和训练图 |
| `23-active-training-run` | 正在运行的训练、进度和摘要 |
| `24-preview-gallery-and-likeness` | 预览图库、轮次对比和相似度 |
| `25-job-queue-and-drafts` | 当前编辑任务、队列与草稿切换 |
| `30-image-prep-and-masks` | 图像预处理、人脸筛选、查重和遮罩 |
| `31-captions-editor` | 标注页、标注编辑、搜索和表格 |
| `32-viewer-and-file-picker` | 大图查看器和文件选择 |
| `40-studio-setup-and-queue` | 工作室设置、修复和生成队列 |
| `41-studio-audio-and-mixing` | 工作室音频、试听和 LoRA 混合 |
| `42-studio-lora-blocks-and-presets` | 工作室 LoRA、模型块控制、预设和保存 |
| `43-studio-render-and-upscale` | 工作室视频、出图、超分和输出预览 |
| `44-lora-royale` | LoRA Royale 对比和渲染 |
| `45-profiler-extract-metadata` | 性能分析、LoRA 提取和元数据 |
| `46-output-downloads` | 输出文件和下载 |
| `47-refmod-toolkit` | RefMod 工具箱 |
| `50-preferences-and-model-files` | 偏好设置、模型文件和下载 |
| `51-pods-and-helpers` | 云节点和协作节点 |
| `52-hardware-controls` | 硬件设置、按键和状态屏编辑器、手机按键面板 |

## 改一处译文，再导出分件

在与上游版本对应的**维护副本**中应用整套补丁，找到并编辑实际的 `app.js`、`index.html` 或 `schema_cn.js`。保留上游代码行为和原始设置值，只改显示文字。不要暂存这些译文；新增词库仅用 `git add -N` 加入差异：

```powershell
git -C "<维护副本>" add -N src/fizgig/web/static/schema_cn.js
python fizgig-zh-CN/patch_series.py --repo "<维护副本>"
```

导出器按英文源文件中的页签、函数分段标记分配 Git 补丁段，重建 `patches/series`，并确认重组后的差异与导出的原差异一致。上游改了分段标记时，更新 `patch_series.py` 中对应的标记；如果应用报冲突，优先保留新上游逻辑，再把对应分件的译文合并过去。发布前用干净的新版源码验证应用和还原，并同步更新本页和测试中的基线提交。

补丁基于 Fizgig，遵循 Apache-2.0。详见 [LICENSE](LICENSE) 和 [NOTICE](NOTICE)。
