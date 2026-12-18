# Path-only redacted copy of independent QA-GATE1-RW1. Verdict/content unchanged; machine-local path tokens replaced.

# QA-GATE1-RW1 — 独立 Verifier 正式复核：EMBER《余烬》Gate 1 有界返修 rework1

- **审阅角色/独立性：** fresh、独立 Verifier（verifier-rw1-final）；无前序对话记忆，不参与制作，未创建子代理，未改交付物、脚本、artifacts、旧报告；仅写本报告及 `review/verifier-rw1-final/` 自写证据。未运行/授权 1080p，未打包/提交，未碰 token，未复制挂牌商业信息。
- **结论：正式 Gate 1 QA = FAIL（不予放行）。** Blocker **4** / Major **4** / Minor **2**。
- **Gate 2 / 1080p：不支持进入。** 应立即停线升级；不得把本候选或旧候选的 PASS 用于 Gate 2、终渲、打包或提交。返工第 2 轮仍失败按共享停损规则交 Lead/用户，不擅自开下一轮终渲。
- **权利：OPEN。** 本报告仅技术 QA；不等于 Art PASS、权利/合同/验收通过或平台提交许可。

## 1. 独立复核范围与证据边界

**我本人独立复算/复跑的（自写脚本及原始输出在 `review/verifier-rw1-final/`）：**
1. `verify_integrity.py` → `integrity_check.json`：核心 15 文件 bytes/SHA-256；`frozen_inventory.csv` 854 行逐文件重算 bytes/SHA-256、总数/总字节、目录覆盖和残留。
2. `own_media_check.py` → `own_media_report.json`（另有 `own_ffprobe.json`、`own_framemd5_video.txt`、`own_decode_stderr.txt`、`own_m4a_ebur128.log`、`own_wav_ebur128.log`、`own_mp4_ebur128.log`）：用指定 Shotcut ffmpeg/ffprobe 独立 probe、`-xerror -err_detect explode` 解码视频、音轨解码、showinfo/帧 MD5/PTS；用 Pillow/NumPy 自读 720 PNG 的 chunks/CRC/IHDR/像素/元数据/luma，核对 36 stills 与 5 sheets；解析 WAV、重测 EBU R128；扫 MP4/M4A/WAV、blend raw bytes 的敏感串。
3. 源码审计：逐行读 `artifacts/qa/rework1_qa_true_mesh.py`（233 行）、`rework1_merge_qa.py`（85 行）、`rework1_media_audit.py`、`rework1_snapshot.py`、`rework1_readback_audit.py` 产物；读 `deliverables/08_preview/rework1/README.md`、`artifacts/REWORK1-BUILD-REPORT.md`、Builder report JSON、8 个 batch JSON/CSV 头信息、`blend_readback_audit.json` 关键字段。`audit_builder_data.py` 为只读抽核脚本。

**仅审计 Builder 自跑原始数据、未独立重跑的部分（不得写成我的独立实测）：**
- **没有独立运行 Blender、没有自建 BVH、没有亲眼见未见的场景、没有独立重算 720 帧逐顶点/三角面几何。** 因收口时间盒与共享 Blender 槽约束，本次未申请/等待槽位；不对任何文件作独立变形、IK、相机投影或物理复算。下文网格数值均为“审计 Builder 原始 QA 产物”；其可信度来自脚本确为 depsgraph evaluated mesh + BVHTree.FromPolygons、批量原始数据存在且合并一致，但**不是**独立几何复证。
- `review/verifier-rw1/independent_media_report.json`、`luma_independent.csv`、`independent_media_check.py` 等是前一位 recovery Verifier 的 scratch，不是正式通过报告；本次没有盲信，也没有把它算作我的独立重跑。其媒体方向结论与我的独立复跑一致；`independent_mesh_audit.json` 仅为 scratch 审计，不作为正式独立 BVH 证据。
- 未亲耳听审音轨、未逐帧人工看完整 animatic；艺术可读性/表演留 Art Director，不能替代 AC-A01。最终 1080p/PNG16/manifest/ZIP/audit_delivery/blend_preflight 属 Gate2/3，不在本轮已做范围。

## 2. 完整性、格式、隐私与媒体独立通过项（范围明确：仅 rework1 低清候选）

### 2.1 哈希、字节、清单覆盖
- 核心 15/15 全部匹配。关键：`deliverables/01_project/rework1/BA_4649_EMBER_rw1.blend` **43,947,933 B / SHA-256 `31cf27eae0465f283a0edc1ca79d47d9db596e0ad5a2d78d698caf1ca88c6481`**；`deliverables/08_preview/rework1/ember_animatic_rework1_640x360.mp4` **2,873,217 B / SHA-256 `3522b651d9323c12fea0f20a6bfeb9418af2fb53fa72ba0262e0a71508a6138f`**；WAV/M4A 与 Build Report 全部 15 项一致。
- `artifacts/qa/rework1/frozen_inventory.csv` 854 行/854 唯一路径：逐项独立重算 **854/854 OK，bad=0**，总字节 **242,265,176 B**，与摘要一致。清单 CSV SHA-256 `d2a0408ce32669b1603f278051ffa8034fa791e2eb357ccf4b0cc594798b318a`（136,131 B）；summary SHA-256 `5d08df1aa749736608f2c7affb2d11879c4b76af97d86adca838ea0cefb799ef`。
- 覆盖类别：rework1_qa 32 文件/2,470,654 B；run_logs 48/243,148 B；`deliverables/01_project/rework1` 9/44,153,772 B；`deliverables/08_preview/rework1` 765/195,397,602 B。实际遍历 rework1 声明范围含清单自身、summary 与生成器 `artifacts/qa/rework1_snapshot.py` 共 857 文件；清单按设计排除这 3 个，不是缺项。未发现未登记生产文件、`.pyc`/`__pycache__`/`.blend1`/`.raw.*`。另见空目录 `artifacts/rework1/`、`artifacts/rework2/`（0 文件，不在清单范围；建议 Lead/Builder 只读确认来源后清理，不计 B/M）。

### 2.2 MP4 / 画面媒体（我独立 probe + 全解码）
- ffprobe：MP4 2 流，H.264 **High** / **yuv420p** / **640×360** / SAR 1:1 / **24/1 r_frame_rate & avg_frame_rate** / duration **30.000000 s** / **nb_frames 720** / progressive，视频码率约 559,126 bps；音频 AAC LC **48,000 Hz stereo**，duration 30.000000 s，1408 AAC frames。容器 duration 30.000000、bitrate 766,191、faststart(moov before mdat)。
- 独立 `ffmpeg -xerror -err_detect explode` 视频全解码 exit **0**，stderr 空；输出 framemd5 **720 行全 stream0、每帧 345,600 B**、MD5 **720 唯一**，与 Builder `animatic_decoded_framemd5.txt` 视频 720 行逐行一致；PTS=0…719、DTS=0…719 连续、每帧 duration=1、tb=1/24。音轨 null 解码 exit 0。故编码层不存在重复静帧/缺帧/错序/时长漂移，这是低清 H.264 预览，不冒充最终 PNG16/1080p。
- 原始代理 PNG 720 张：全部我自读 chunks/CRC 与 Pillow load 成功；IHDR 全部 **640×360、bit depth 8、color type 2 RGB**；总 **173,760,840 B**；SHA-256 **720 唯一**。无 tEXt/iTXt/zTXt 文本块；仅技术色彩/分辨率 chunks（IHDR,cICP,iCCP,sRGB,gAMA,cHRM,eXIf,oFFs,pHYs,IDAT,IEND；eXIf 为技术 72dpi 类），无账号/项目/本机路径串。（低清代理是 RGB8，不是最终 RGB16 母版。）
- 36 stills：全部 `still_fNNNN.png` 的 SHA-256 与该帧 `anim_frames/anim_NNNN.png` 完全一致（36/36），总数 36、8,649,994 B、132,357–284,701 B；包含全部 16 个必选帧 S01 {1,78,91,180}、S02 {181,271,298,360}、S03 {361,451,479,540}、S04 {541,631,668,720}。5 张 sheets 均为 PNG 8-bit palette P、无文本 chunks、<1 MB；S01–S04 各 1920×1080，REQUIRED_KEYS 2560×1440。结构化齐备，不等同于内容/艺术审核。

### 2.3 Luma（我独立从 720 原 PNG 全量重算；数值与 Builder CSV max abs diff=0.0）
- 全片 mean luma **0.70698–46.96077**，均值 26.891，最暗 f295、最亮 f196；**40 帧 f283–322** 均值超出 AC-V03 [12,150]；clip(任一通道≥250)最大 **1.6688%**，无帧>2%；近黑(luma<4)最大 **97.5577%**，**332 帧**近黑占比>20%。
- 分镜：S01 mean 21.861–28.438，near-black>20% **180/180**，最大38.535%，clip最大0.2075%；S02 mean 0.707–46.961，均值越界 **40 帧 f283–322**，near-black>20% **85 帧**，最大97.558%，clip最大1.6688%；S03 mean25.948–28.653，near-black>20% **0**，最大19.625%，clip最大0.0026%（S03 明显改善且在这三项独立达标）；S04 mean20.891–33.723，near-black>20% **67 帧**，最大25.352%，clip最大0.0577%。
- 没有实测全零帧不等于达标：AC-V03 写明无帧均值<10，实测有 6 帧均值<1、40 帧<12；S02 熄灭关键段大面积极近黑是实质可读性风险。clip 项全片通过、S03 三项通过应保留。

### 2.4 音频真实性与隐私
- WAV 我独立读：PCM 16-bit stereo 48,000 Hz，1,440,000 samples/ch = 30.0 s，sample peak 0.699951≈**−3.099 dBFS**，RMS **−25.783 dBFS**；ffmpeg ebur128 集成响度 **−22.6 LUFS**, LRA 12.3, peak −3.1 dBFS。归一化 M4A 与 MP4 内 AAC 我独立重测均 **−16.4 LUFS / LRA 10.1 LU / −1.2 dBFS**，与 Builder/README 一致。
- rework1 两音频文件 SHA-256 与首轮旧原件逐字节相同（WAV `e8fce290…78a62`、M4A `df20a477…f0496`）：证实是**原程序化音轨原样复用**，不是伪造“重新演奏/重新混音”，也不是第三方新素材证据；我未独立验证其完整创作过程或主观听感。README/Build Report 如实披露 optional、未按 rework 手势重排；声画同步 AC-S02 未验证/未通过，列 Minor m-02。
- MP4 moov 内可读字符串仅 title `EMBER - Gate 1 rework1 low-res animatic`、comment 中性候选声明、encoder `Lavf63.102/libx264`、handler 等；raw bytes 对账号名、项目目录名、[profile-dir-term]、<redacted-local-path> 路径、/Users、/home 等扫描 0 命中。M4A/WAV 同类扫描 0。blend raw bytes（未压缩 BLENDER）对账号名、项目目录名、`<redacted-local-path>`、`<redacted-local-path>`、[profile-dir-term]、/Users、/home 扫描 0 命中；有 1 个中性 `REL_LOCAL_` 净化占位符。未发现敏感/本机路径泄漏。注意：blend 对象/属性全加载读回是 Builder readback 产物，我只审计 JSON，未独立跑 Blender。

## 3. Builder 自跑 true-mesh QA 审计（不是我的独立 BVH 复算）

### 3.1 方法是否真 deform mesh、是否 720 帧逐帧
- `artifacts/qa/rework1_qa_true_mesh.py:62–70` `evalm()`：`bpy.context.evaluated_depsgraph_get()` → `ob.evaluated_get(dg)` → `eo.to_mesh()` → `eo.matrix_world @ v.co`，保留 evaluated polygons；`evalm` 在每帧 `sc.frame_set(f)` 后对 22 个命名对象执行。因此**代码层面是真 depsgraph-evaluated deformed mesh**，不是 rest mesh、AABB/OBB、手腕中心。`:105–115` 每帧每对象新建 `BVHTree.FromPolygons(vs,ps,all_triangles=False,epsilon=0.0)`，`B[a].overlap(B[b])` 返回相交多边形对；`gap_mm` 双向最近顶点→BVH表面（非解析三角-三角最小距离）；`penetration_mm` 仅对重叠帧做顶点-表面有符号最近深度估计，**不是 CSG/体积深度**。
- 帧覆盖：8 个 batch JSON 各 `frames_checked=90`、range [1,90]…[631,720]、`sampling_skipped=0`、各自 CSV 90 数据行；`elapsed_s` 分别 109.03/133.58/123.01/116.21/120.21/126.58/121.27/101.35，相加 951.24 s，与 merged `frames_checked=720`、`sampling_skipped=0`、`elapsed_s=951.24`、provenance 16 项一致。未发现抽帧跳帧证据。
- 合并 `rework1_merge_qa.py:27–30` 只按原 8 段合并 CSV；`:50–56` 从每帧原始 CSV 重建重叠统计与 contacts；接触 gap 有重叠时记 0.0 sentinel；合并时 `hit=[f for f,g,n in rr if n==0 and g<=2.0]`, `miss=[...n==0 and g>2.0]`，**重叠帧不被算作 gap≤2 通过**，不计入 hit/miss；原 batch JSON 的 hit 曾把 sentinel计入，但正式 `true_mesh_report.json` 是 merge 后口径（K6 gap_le_2=22 等印证），没有用 batch 旧汇总粉饰。
- **阈值未见放宽：** AC-T01 接触要求 tri overlap==0 且 gap≤2mm；K16 按 AC-T04 护火 ≥20mm（并另要求无交叠）；K15 躯干-座面只是 seated support 诊断并明确不能替代脚-地；`reach>0.97` 仍是失败线。重叠对无 whitelist/容差免除，组装件内部重叠与腕缝也 raw 记录。未找到 rework1 errata；`artifacts/qa/true_mesh_report_errata.json` 是首轮旧文件，未用于本轮。Builder 自跑报告结论本身为 QA FAIL overall，与我从原始数据读到的相符，没有洗成 PASS。

### 3.2 自跑原始结果（720 帧真实测量中的失败；深度/间隙为启发式估计，仅作量级，不当作精确 CSG）

| 目标/期望窗口 | 原始重叠帧 | 非重叠 gap≤2mm | gap>2mm（无接触） | 关键原始数值与结论 |
|---|---:|---:|---:|---|
| K1 A右手↔火把柄 f1–392 | **68**：[287–322],[341–372] | 11 | **313** | 323/392 帧不是重叠就是>2mm；gap 最大121.387mm；估计深度最大15.846mm/102对。长期握持不成立。 |
| K2 火把柄/头静置座 f392–720 | 柄×Seat 0；头×Seat 0 | 0 | **329 各** | 全部悬空间隙：柄–Seat 14.3799mm；头–Seat 10.7654mm；riser更远。 |
| K3 燃焰/余烬/烟 | — | — | — | **not mesh-audited**，仅作者关键帧声明，不能给接触/附着 PASS。 |
| K4 B右手↔刷 f1–389 | 对柄0、对毛0 | 0 | **389 各** | 从未抓握：柄gap16.2947–159.9695mm(中位121.7873)；毛35.6447–203.6006mm。 |
| K5 刷毛↔罐 f1–90 | **90 全部 f1–90** | 0 | 0 | 设计接触段持续相交；估计最大28.433mm/102对；整片 Jar×Bristles 99帧含窗口外[93],[98–100],[366–368]。 |
| K6 B左手↔罐（K11同） f1–358,526–720 | **500/553** | 22 | **31**：[586–590],[597–622] | 第一次全段穿罐、第二次大部分穿罐；非重叠段31帧脱离>2mm；估计最大266.466mm/275对。 |
| K7 罐↔支承 f1–589 | Jar×Riser **589/589** | 0 | 0 | 全程三角相交（估计最大39对，深度估计0mm）；Jar×Plinth 0重叠 gap280mm。换到新增 Riser，非原设计台面。 |
| K8 A左手↔罐 f422–630 | **89/209** | 42 | **78** | 仅42帧非重叠gap≤2；[495–522],[581–630]脱离；整片重叠169帧，估计最大265.375mm/256对。 |
| K9 B右手↔罐 f452–720 | **91/269** | 0 | **178**：[462–639] | 搜索/覆罐178帧脱离，最大 gap215.9556mm 中位200.1188；只有起止段相交。 |
| K9 B右手覆A左手 f478–630 | 0 | 0 | **153 全部** | 情感核心“覆手”全程未接触：gap33.0184–190.6114mm，中位180.2928mm。 |
| K10 A右手↔罐底 f472–652 | **181/181** | 0 | 0 | 全部相交，估计最大56.249mm/204对；整片444帧重叠包括非托底时段。 |
| K12 f662–720 B独持 | — | — | — | B双手/身仍与罐相交，root位移不等于被抱稳；独立承托未建立。 |
| K13 A右手↔B左肩 f676–720 | 0 | 0 | **45 全部** | 搭肩全程未贴合：gap22.4297–32.8791mm，中位27.1221mm。 |
| K14 螺旋光揭示 f640–668 | — | — | — | 作者 emission/spot keys；无独立语义/测光通过，不是我的视觉背书。 |
| K15 脚/坐姿承重 | — | — | — | **NOT TESTABLE**：半身无腿脚几何；A躯干×Seat 0重叠 gap0.0001mm 仅支撑诊断；B躯干×Seat重叠720帧且×Riser720帧。 |
| K16 A左手护火 f211–315 | 对柄0；对头 **79** [237–315] | 柄0；头4 | 柄105；头22 | 柄 gap最小36.3239mm≥20mm（柄这一对达标）；但头相交79/105，整片80帧，估计最大92.329mm/246对→整体FAIL。 |

**非目标对的广泛原始三角重叠（无白名单，全部计失败）：**
- **自穿5组：** A_Body×A_HandL 720f/最大450对；A_Body×A_HandR 720f/980；B_Body×B_HandL 627f/490；B_Body×B_HandR 540f/520；B_HandL×B_HandR 4f（f369,381–383）/348。体-手可能含蒙皮腕缝，报告给出的数百mm深度估计可能夸大、不可当CSG；但**原始相交未获白名单、未排除**，不能写全模型零自穿。
- **角色↔角色9组：** **A_Body×B_Body 720/720帧、最大5781对**（估计424.25mm）持续躯干互穿；其余 A_Body×B_HandL 183f、×B_HandR61f、A_HandL×B_Body114f、A_HandL×B_HandL114f、A_HandR×B_Body525f等共8组。近景不消除模型互穿。
- **角色↔环境5组非空：** A_Body×Riser81f、A_HandR×Riser74f、**B_Body×Riser720f（452对）**、**B_Body×Seat720f（24对）**、B_HandR×Riser57f。这些非目标身体/环境相交是实际穿台/穿座缺陷。
- **角色↔道具24组非空，超出K窗口或非抓握身体：** 例如 A_Body×Jar 514f、A_Body×Torch_Handle467f、A_Body×Torch_Head13f、A_HandL×Jar169f(含非目标f242–319等)、A_HandL×Torch_Head80f、A_HandR×Jar444f(含f1–36等非托举)、A_HandR×Brush_*多段；**B_Body×Jar720f**、B_Body×Torch_Handle359f/Head323f、B_HandL×Jar667f、B_HandR×Jar507f、B_HandR×Torch_Handle218f/Head27f等。完整 ranges 在 JSON。
- **道具↔道具12组非空：** 除K5/K7外，Jar×Brush_Bristles99f、Jar×Brush_Ferrule9f、Jar×Brush_Handle12f、Jar×Torch_Handle321f、Jar×Torch_Head242f、Torch_Handle×Riser323f、Brush_Bristles×Riser20f、Brush_Ferrule×Riser3f；以及装配内 Torch_Head×Torch_Handle720f/26对、Brush_Handle×Ferrule720f、Ferrule×Bristles720f。装配内重叠未豁免，动态刷掉到座面亦未豁免。

### 3.3 Reach/骨缩放：仅数值可行性正面项，不等于抓握/IK target 通过
- 审计 merged `reach`：A.L max **0.94068**@f630，A.R max **0.87065**@f392，B.L max **0.76910**@f144，B.R max **0.81462**@f613；四臂 >0.97 与 >1.0 都 **0 帧**。公式 `(hand.head立腕-S upper_arm.head) / (upper_arm.length+forearm.length)`，据读值 bone scale偏差 A5.42e-6/B5.36e-6≪0.001，指骨 rotation max A1.2566rad/B1.0821rad。自然臂长修复方向有效，旧超伸/长臂问题在此数值口径下已不复现。
- **但 AC-T02 是复合硬项：** 这些比率只证明肩→腕可达/未拉长，不证明腕/掌根/指腹落在最终接触点，也不证明臂链不穿道具/躯干；原报告无 IK constraint stack，作者解析旋转直接落姿。K1/K4/K6/K8/K9/K10/K13等大量未贴合或穿入已在原始数据失败。故 AC-T02 **不得判 PASS**；仅保留“reach 数值项通过、无 >0.97 帧”作为优点。

## 4. 正式发现与 AC 映射

### Blocker（4）
- **B-01 [AC-T01; AC-T02; AC-T04; AC-P02/P03] 核心设计接触不成立，绝大多数 gated grip/transfer/cradle 要么从未接触要么持续穿模。** 原始 true_mesh_report 720帧：K1无持续握持（68帧相交+313帧>2mm）；K2柄/头静置均悬空10.77–14.38mm；K4刷从未握持（389帧 gap>2mm，中位>121mm）；K5刷毛×罐90帧连续相交；K6第一次握罐+第二次大部分穿罐，仅22非重叠帧gap≤2而31帧>2mm；K8左手89帧相交、78帧脱离；K9 B右手对罐178帧脱离、B覆A手153帧全程脱离33–190mm；K10托底全程相交；K13搭肩全程离22–33mm；K16火把头79帧相交。这些不是“已披露的边界”可接受为通过，直接击穿 Gate1 真实表面接触门和“动作完成且可读”。复现：审计 `artifacts/qa/rework1/true_mesh_report.json` `contacts` 或 `true_mesh_frames.csv` `contact_gap_mm_json`/`overlaps_json`；源测量 `artifacts/qa/rework1_qa_true_mesh.py:31–49,100–131`。
- **B-02 [AC-T01; AC-P04; AC-T04] 无豁免的广泛真实网格互穿：角色-角色、角色-环境、角色-道具、道具-道具、自身；接触窗口外也不为零。** **A_Body×B_Body 全720帧最大5781对**；**B_Body×Jar全720帧**、A_Body×Jar514帧；A_HandR×Jar444帧含f1–36非接触；**B躯干×Riser与×Seat各720帧**；A躯干×Riser81帧；刷毛×罐窗口外f93,98–100,366–368；道具碰座/火把；自穿/腕缝未豁免。AC-T01要求窗口外相交=0、接触内外最大穿深≤0.5mm容差且无可见穿模；原始任何量级均远超“0相交”。深度估计为启发式，报告不以其精确mm下结论，仅以原始三角相交布尔及frames/pairs判定。复现同B-01 `character_*_overlap`/`self_overlap`/`prop_prop_overlap`。
- **B-03 [AC-T03; AC-H02; AC-T01脚↔地] 腿/脚几何被有意省略，AC-T03 不可测=未通过，且半身绑定不覆盖全身。** `README.md`/Build Report承认坐姿半身无腿脚；merged `feet.status=NOT_TESTABLE_IN_BOUNDED_REWORK`，`ground_min_z_mm` A800/B763.2只是躯干顶点、`foot_bone_max_drift=0`是batch reset伪影不可用。诊断seat_top800mm；A躯干最低=800mm贴seat gap0.0001mm，B躯干最低763.2mm=−36.8mm嵌入且×Seat/×Riser原始相交720帧。不能以“省略不叙事腿部”“support-like”改口径视作AC完成；原客户/项目硬项要求两角色全身 rig、脚底全程承重≤2mm/穿入≤0.5mm无滑步，本候选明确取消该能力。复现 `true_mesh_report.json:feet/seated_support_diagnostic` + CSV `seat_support_*`；`ember_chars.py` Builder报告承认无腿脚。
- **B-04 [AC-P04; AC-T02; 共享Gate1道具父级硬项] 道具根仅独立关键帧，未绑定到角色骨架/手/口袋约束。** Builder `blend_readback_audit.json:props_roots`：`PROP_Jar` MESH parent=null constraints=[] action=PROP_JarAction；`PROP_Torch` EMPTY parent=null constraints=[] action=PROP_TorchAction；`PROP_Brush` EMPTY parent=null constraints=[] action=PROP_BrushAction（子件挂到prop根不等于挂到角色）。Build Report§3明确“no armature parent or IK/Child-Of constraint attaches these prop roots to hands/chest”“pocket brush uses computed matrix with prior-frame rig state (one-frame coupling)”。所以道具随动作移动是坐标巧合，握持/承托/入袋不能由结构保证，且已表现为K1/K4脱离与K6/K10穿入。可编辑动画存在是优点，但不能满足“所有道具必须有父级和动画、不允许独立Action漂移”的硬条件。复现 `blend_readback_audit.json:props_roots`；`ember_anim.py:124–126`（Builder报告定位）；我们审计readback JSON非独立Blender加载。

### Major（4）
- **M-01 [AC-V03; AC-V02可读性; Gate1低清曝光]** 我独立全量luma确认S02关键熄灭段发黑坍塌、S01/S04暗场超限：**f283–322共40帧均值<12（最低f295=0.707<10）**；S02最大近黑占比**97.558%**、85帧>20%；S01 **180/180**帧>20%、最大38.535%；S04 **67**帧>20%、最大25.352%。Builder“无全黑帧因min mean0.707>0”口径不能抵消AC-V03均值下限12且无帧<10，也不符合“不得靠改口径略过已知瑕疵”。正面对照：clip≥250全片max1.6688%≤2%通过；S03均值25.948–28.653/近黑最大19.625%≤20%/clip0.0026%三项通过。复现 `review/verifier-rw1-final/own_media_report.json:luma_own/luma_shots_own`，`artifacts/qa/rework1/luma_frames.csv`，`anim_frames/anim_0283..0322.png`。
- **M-02 [AC-T04; AC-C04; AC-P02/P03; AC-C01表演交接]** 道具状态机/关键节拍与基线实质偏离且未以物理成立：①火把f392起并未落稳承托，全329帧与座面间隙；②罐全程f1–589与Riser相交且支承从原Plinth改为新增Riser，原Plinth gap280mm；③起抬峰值≈+6.6cm（f590 z1.002→f6181.058），低于AC-C04/设计f618离台12–18cm，实际final z1.066位移主要水平，f662起B独持未成立；④刷trip f366–379仍与Jar相交且底座碰Riser；⑤f478覆手、f492–500轻捏、f526四手、f676–684搭肩这些验收动作由原始gap/overlap直接否定。Art/自跑报告可批评表演；QA这里只据数值判状态/交接硬项。复现 Builder报告§3–4、`prop_tracking`、CSV props/contact；`ember_anim.py`定位。
- **M-03 [AC-V01; AC-V02佐证]** 严格入框未通过且面部不在我的独立视觉验证范围：审计 merged `camera.frame_stats`——S01四镜段全部对象全顶点入框180/180、wrong camera全0；S04全部180/180；**S02 A_Body 全顶点入框0/180（min inside fraction0.98028@f181）、B_Body 0/180（min0.92459@f276）、Torch_Handle 0/180（min0.47577@f348）**；Torch_Head、双手、Jar在S02为180/180。S02为近景，AC-V01明文仅要求两人面部与火把头部在框内，全躯干被裁本身不违规，但**原始报告全顶点口径无法证明面部未裁**，且火把柄大部分顶点长期在框外；无独立Art面部入框结论时不得把AC-V01写成通过。需Art实看，不能以全顶点指标代替。
- **M-04 [AC-T01; AC-A02方法/覆盖]** 即使采信Builder自跑，QA覆盖面仍不足以支撑“全配对720帧真实碰撞已验”：①`rework1_qa_true_mesh.py:25–29` GROUPS 的 `character_environment` 仅角色×{Plinth,Seat,Riser,Fg_Rocks,Puddle}，`prop_prop` 对道具×环境也只这5个；**角色/道具×Wall_Back/Wall_Left/Wall_Right/Ceiling/Floor 从未做相交测试**（这些环境仅在`:185–188`用于相机最近距离）。所以“其他组合无重叠”只能指已测集合，不能关闭AC-T01 角色/道具↔岩壁/洞顶/地面。②自穿仅跨 Body×Hand、Hand×Hand 6对；**同网格内部**（A/B_Body内手臂穿躯干、手指彼此等）没有 `BVHTree.overlap(self)`/内部自交测试，跨mesh手腕相交也全部未豁免。③K3焰/余烬/烟、K14光环及多数FX无网格/附着/FX碰撞审计（报告已承认但仍属未覆盖硬项）。④仅整数帧、无子帧/运动模糊/连续碰撞保证；gap是顶点→表面启发式不是解析最小表面距；深度 heuristic 非CSG。以上不否定已测到的失败是真实原始测量，但限制任何“全场景零穿模/其余安全”的外推。复现脚本行号与merged keys。

### Minor（2）
- **m-01 [AC-V01轻微裁切]** S03 `Torch_Handle` 全顶点入框176/180，4帧轻微出框，min inside fraction **0.99872@f363**（0.128%顶点级别）；同镜 A/B bodies/hands、Jar、Torch_Head 均180/180。属于次要/可能视觉不可见的严格裁切，不是S03主体普遍出框；Art仍需看首/中/尾/峰值。复现 merged `camera.frame_stats[2]`。
- **m-02 [AC-S02声画同步/可选音频边界]** 音轨确定是首轮原件逐字节复用（WAV/M4A新SHA与旧原件相同），格式/响度/非剪裁达标；但未按rework新停止/落下/握罐/覆手时机重做，README/Build Report明确“not re-performed…not a verified sync pass”。本轮任务把音频标为可选复用，故不升Blocker；不得声称AC-S02已过或“声画同步PASS”。我未听审，主观听感/爆音/情绪拟合留Art/Lead；若Lead书面豁免音频则按建议记录，否则仍需同步实测。

## 5. 优点、是否愿署名、放行建议
- **保留的优点（不因总体FAIL抹去）：** 返修从1.45拉回自然臂长，reach四臂全720帧<0.97（max A.L0.94068）且骨缩放稳定，旧超伸不再；S03冷色可读性在独立luma测量确实改善且三项达标；低清代理/帧数/编码/解码/PTS/静帧对应/文件哈希/清单自洽度很高；Builder自跑真实deform BVHTree并如实报告FAIL、明确未测量脚/父级/FX，是值得肯定的诚实；元数据清理本轮未见泄漏。
- **独立 Verifier 是否愿署名：** 我愿意署名并承担这份独立技术审阅结论——**Gate 1 rework1 QA FAIL（B4/M4/m2）**及上述证据边界；**我不愿签署任何 Gate1 QA PASS、Art通过、可进Gate2/可启动1080p/可提交的结论**。本报告不是拒绝作品价值，而是冻结技术门禁的诚实结果。
- **建议立即动作：** Lead 接收并冻结本报告（勿改候选）；停止本候选推广/打包/1080p；按最多一轮返工仍FAIL规则升级用户/根lead复盘（现象→根因→为何早期检查漏→根治→回归断言）。待真正解决需至少：完整四肢/全身可编辑rig及脚地实测；道具父子/约束与重排动作；真实接触目标重做使K1/K4/K5/K6/K8/K9/K10/K13/K16及覆手/搭肩经逐帧deformed-mesh证实；无豁免身体/道具/环境穿插清零或合法逐项白名单复核；补测角色/道具对墙顶地、网格内自穿、FX；S02/暗部重新调色达到AC-V03；音频或同步重新处理/豁免；独立Blender复算与新SHA才可重新审。任何新返工改一字节旧报告仅历史，不继承PASS。
- **权利/验收状态：** 合同/授权/权属/署名/BOM/AI披露/客户验收仍 OPEN；本FAIL报告不是权利结论、客户验收、平台提交或商务承诺。

## 6. 可复现命令/产物索引
- 独立复算：`PY review/verifier-rw1-final/verify_integrity.py`；`ffprobe ... -show_streams -show_format -of json`；`ffmpeg -xerror -err_detect explode -i <mp4> -map 0:v:0 -f framemd5 ...`；`PY review/verifier-rw1-final/own_media_check.py`；`PY review/verifier-rw1-final/audit_builder_data.py`。本报告仅列相对项目根路径；自写脚本/JSON原始输出均在 `review/verifier-rw1-final/`，不改交付。
- Builder 原始证据路径：`artifacts/qa/rework1/true_mesh_report.json`、`true_mesh_frames.csv`、`batch/rw1_f*_true_mesh_{report.json,frames.csv}`、`luma_frames.csv`、`luma_report.json`、`source_proxy_frame_hashes.json`、`blend_readback_audit.json`、`ffprobe_animatic.json`、`animatic_decoded_framemd5.txt`、`frozen_inventory.csv`；`deliverables/REWORK1-BUILD-REPORT`（实为 `artifacts/REWORK1-BUILD-REPORT.md`）与 `deliverables/08_preview/rework1/README.md`、实际 `deliverables/01_project/rework1/*.py`。旧 `review/QA-GATE1.md` 仅首轮历史，不是本轮结论。
- 本报告所有检查为只读；报告文件不绑定交付哈希为PASS，相反其结论绑定并否定上述冻结候选进入下一门。
