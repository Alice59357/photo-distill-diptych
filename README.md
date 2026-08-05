# Photo Distill Diptych

把一张原照片与它的照片蒸馏海报，自动排成适合小红书发布的 3:4 上下对照图：原照片在上，蒸馏海报在下。

## 包含内容

- `.agents/skills/photo-distill-diptych/`：上下拼图 Skill
- `.agents/skills/photo-distill/`：生成下半部分蒸馏海报的依赖 Skill

`photo-distill-diptych` 不是单独的照片生成 Skill。当没有现成的蒸馏海报时，它会调用同仓库中的 `photo-distill` 先生成海报，再完成上下拼图。因此请安装整个 `.agents/skills/` 目录，不要只复制 `photo-distill-diptych`。

## 安装

```bash
git clone https://github.com/Alice59357/photo-distill-diptych.git
mkdir -p ~/.agents/skills
cp -R photo-distill-diptych/.agents/skills/. ~/.agents/skills/
```

如果你的客户端使用其他 Skill 目录，请把仓库中的两个 Skill 目录一起复制到对应位置，并保持它们为同级目录。

## 使用

给 agent 一张照片，并说明想要做成“原图在上、蒸馏海报在下”的 3:4 对照图。触发 `photo-distill-diptych` 后，Skill 会：

1. 在没有现成海报时，调用 `photo-distill` 生成下半部分；
2. 用 `scripts/compose_diptych.py` 合成 1242 × 1656 的 RGB 成品；
3. 检查原图裁切、下方海报可读性和最终画幅。

也可以手动运行拼图脚本：

```bash
python3 .agents/skills/photo-distill-diptych/scripts/compose_diptych.py \
  ORIGINAL PROCESSED OUTPUT.jpg
```

## 运行测试

```bash
python3 -m unittest .agents/skills/photo-distill-diptych/scripts/test_compose_diptych.py
```

需要 Python 3 和 Pillow：

```bash
python3 -m pip install Pillow
```

## 归属与图片版权

上下拼图 Skill 与 `compose_diptych.py` 随本仓库发布。仓库中的 `photo-distill` 依赖来自 [yangcodingmaster/photo-distill](https://github.com/yangcodingmaster/photo-distill)，其原始说明与方法论保留在对应目录中。示例照片及生成图片的版权归各自作者所有，请勿未经许可转用。
