# 使用和扩充角度库

V4.5 新任务优先按[双模式规则](modes45.md)选择用途、修饰、商品证据和验收字段。下文保留基础流程。

数据源为 assets/angles 下的独立 A编号.json 。公开版 A01–A07 提供构图示意图，A08–A13 提供文字。原图模式在本地未配图时回退到文字。脚本使用 Python 3 与 Pillow，Windows 优先使用 Codex 运行时的 Python，启用 UTF-8。以下示例在技能目录运行，图片用实际绝对路径。读取 JSON 也能直接选片。

- python scripts/angles.py list 列出实时目录。支持 --ids A05 A01 等有序选择。秋日学院风七机位对应 A01 至 A07。A08 至 A13 初始仅文字，后续以库中实际文件为准。
- python scripts/angles.py plan --model "新模特.png" --outfit "穿搭.jpg" --ids A07 A01 输出按角色分开的引用清单，供生成时读取。可在 --model 后提供同一模特的多图。文字穿搭可省略 --outfit。该命令只读，不持久化模特或穿搭，也不负责生成照片。上传图无本地路径时直接按相同角色分配。
- 用户明确要求入库时，先查看原图，提炼简洁名称及机位高度、方向、主体位置、动作支点、留白和背景层次，去掉身份与服装信息。用 python scripts/angles.py add --image "原图.jpg" --name "斜侧回眸" --notes "沿栏杆斜拍，右手扶栏，身体朝前，侧头回望"。自动分配下一个编号，起始 A14。要为已有文字位配图时追加 --slot A09 等。仅在动作匹配时补位。支持 PNG、JPEG、WebP。收录的是完整图片副本，不自动收入拍摄用的其他图片。若附件没有可复制的文件路径，先查本次可访问素材，缺失则请求原文件。
- 每次只添加一张，拒绝重复文件或覆盖已配图编号。完成后运行 python scripts/angles.py check 校验解码及 SHA-256，回报新增编号和名称。发现半写入或冲突时保留文件并核查，避免盲目重试。无需手改目录索引。
## 按机位分配局部参考

plan 支持 --face、--body、--skin、--nails 和 --wardrobe，各可传一张或多张实际文件，依次对应脸、体态、肤色、指甲、服装细节。参数均可省略。综合卡只需用 --model 提供一次，手部等区域直接看原卡。只有额外特写才单列。若沿用旧装，用 --outfit 明确提供实穿图。不要把组合板里的不同视图当成多个人。脚本分配路径，不识别图片内容，也不自动发给生成工具。

示例：python scripts/angles.py plan --model "角色卡.png" --face "面部.png" --body "全身.png" --nails "手部.jpg" --outfit "穿搭.png" --wardrobe "包扣.png" --ids A04 A01 A06 --pose-text

按输出顺序读 notes、pose 和 review。details 是候选额外参考，半身省略独立全身图；按当前可见部位选取，若用户特意要求保留肩背比例则仍看体态图。指甲太小只检查色调和明显长度。--pose-text 只从生成用清单中去掉角度图路径，保留姿态文字。先观察库图并补足空间关系。默认采用 V3 混合模式。

[原七机位的取景提示](framing.json) 每项依次为景别、取景描述、检查重点。百分比是原竖图中从顶部量的约数，仅作定位提示。新机位使用自己的 notes，未配置时走 custom。入库时记录头顶/眼线位置、朝向与视线、支点、主体边界、前后景关系和可变道具。A08–A13 补图后同样以实际记录为准。

## V3 分镜参数

- python scripts/angles.py catalog 列出场景、表情和风格。plan 支持 --mode hybrid|image|text，--pose-text 等价于 --mode text，--policy strict|adapt|free。--scene 和 --expression 可给一个通用编号，或按 --ids 顺序逐张提供，--style 选整组摄影风格。--closed-mouth 和 --no-bag 分别约束闭唇和无包。用户说自然语言即可，未收录内容直接写进分镜。
- 例：python scripts/angles.py plan --model "人物.png" --outfit "服装.jpg" --ids A04 A05 A06 --scene S06 S05 S02 --mode hybrid --policy strict --style F02 --closed-mouth --no-bag
- composition_only 是唯一候选构图图路径。hybrid 返回示意图，image 返回机位原照，text 不返回图。无示意图退到文字，free 只取灵感。读取每条实际 mode 和 fallback。notes 是机位原始信息，遇到新场景、新表情或新穿搭时，只取未被覆盖的部分。参考处理见 direction.md。
- 新角度可以照旧入库。要新增示意图时，参考 joints.json 的 360×640 相对坐标，依次填写头部中心半径及朝向线偏移、肩和胯左右端点、两臂、两腿、道具折线。未入画肢体用空数组。运行 python scripts/build_guides.py 仅补缺图，可传独立预览目录。查看新图，核实支点与边界后再用于生成。不得覆盖用户旧图。

## V4.5 兼容入口
不传机位可自由分镜。数量、角色档案、参考位优先级及复盘命令见 [工作流程](workflow-v4.md)。相同编号的多版示意图优先取 plan 返回的 composition_only。
