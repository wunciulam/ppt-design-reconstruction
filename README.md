# PPT Design Reconstruction · AI 生图转可编辑 PPT

把 AI 生成的 PPT 图片、截图或 PDF 高保真重建成可编辑的 PowerPoint。不是把 OCR 文本贴回截图，而是**先建立一整份 PPT 的设计系统，再重建文字、图形与素材**。

## 为什么做这个 Skill？

一次真实的 PPT 还原工作反复遇到这些问题：段落被切成多个文本框、字号和粗细各不相同，文字拥挤、同类标题位置不统一，复杂阴影与样机失真。最后把修正过程沉淀成一套可重复执行的工作流：

1. 读完整份稿，建立全局字体、角色、对齐与间距规范。提取主色、辅色和强调色，写入 PowerPoint 原生主题色。
2. 先做代表页试还原，后批量重建。
3. 自然段单文本框，简单图形原生化，复杂视觉保留独立高质量素材。
4. 自动审查结构、字体、字号、字距及已标注的源文本。
5. 逐页渲染、整份检查，并实际测试内容替换和媒体。

## 真实可编辑效果（原创教学示例）

以下是虚构「折页书市」的演示案例：前一版正文被切成三个文本框，后一版统一层级并合成自然段，书册作为独立高质量素材保留。第三张图展示补充一句后的排版效果；本示例不包含实际公司资料。

| 初次还原 | 按设计体系重建 |
|---|---|
| ![碎文本框](examples/folio/before.png) | ![整段可编辑](examples/folio/after.png) |

**增加一句后仍保持原生文本：**

![补充内容后的排版](examples/folio/after-edit.png)

- [下载单图输入 PPT](examples/folio/image-input.pptx)
- [下载碎文本框示例](examples/folio/before.pptx)
- [下载三页原生可编辑示例](examples/folio/editable.pptx)
- [查看配套设计契约](examples/folio/contract.json)
- [查看主辅色、取色依据及主题槽](examples/folio/palette.json)

在仓库目录实际运行示例：

```bash
python3 scripts/audit_pptx.py examples/folio/editable.pptx --contract examples/folio/contract.json --report audit.json
```

示例已完成结构检查：3 页、18 个文字对象、0 项违例或警告。实际 Keynote 中已测试选中正文并输入更长内容自然换行；主辅色已写入原生主题且关联文字与背景色，主题化前后第 1 页原生渲染一致。

## 安装与使用

适用于支持 Agent Skills 的工具。以 Codex 为例，在终端运行：

```bash
git clone https://github.com/wunciulam/ppt-design-reconstruction.git ~/.codex/skills/ppt-design-reconstruction
```

如已有同名 Skill，请先手动备份；不要覆盖正在使用的版本。重启或刷新技能列表后，在对话中使用：

> 使用 ppt-design-reconstruction，把这份 AI 生成的幻灯片还原成可编辑的 PPT。保持原文，先梳理全局排版规范，再做代表页验证。微软雅黑、默认字间距、字号使用偶数整点，最后逐页检查并交付。

## 结构检查

Python 3.9+，不需安装额外依赖：

```bash
python3 scripts/audit_pptx.py ./output.pptx --contract examples/contract.json --report audit.json
```

示例 contract 仅用于了解格式，请根据实际源文件、形状 ID 与设计规范生成自己的 contract。省略 --contract 可获得基础文字清单。审查不修改原件；返回码 2 表示发现明确的违反规则项。

- [Skill 入口](SKILL.md)
- [设计规范与验收](references/design-contract.md)
- [结构审查脚本](scripts/audit_pptx.py)
- [色彩体系提取与主题色配置](references/color-system.md)
- [PowerPoint 主题色配置脚本](scripts/theme_palette.py)

**边界：** 这不是一键 OCR 转 PPT 软件；实际重建需要具备输入理解、PPTX 创建和渲染能力的 Agent。脚本不能代替视觉判断、真实编辑与渲染测试。真实 UI、复杂光效和 3D 插画可能保留为独立可替换图片；文字与可合理重建的图形应保持原生可编辑。

如果这套方法帮你少走弯路，欢迎 Star 或分享你遇到的 PPT 还原难题。
