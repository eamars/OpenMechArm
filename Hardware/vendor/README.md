# EYOU's files

EYOU's own files for the arm's three joint types, PHU14, PHU17 and PHU20. They are EYOU's work and copyright, kept here so that the arm can be built and checked without their share.
The one file here of another maker is [`orbiter/orbiter-v3.0.step`](orbiter/orbiter-v3.0.step), the hot tool's printhead: [`CAD/bought/models.toml`](../../CAD/bought/models.toml) says where it is from and why it may be here.
**What they settle about the joints is written down in [`docs/joints.md`](../../docs/joints.md).** Look there first.

- **Source:** EYOU's public Feishu folder "意优关节资料包", <https://hqx24ftdp6t.feishu.cn/drive/folder/Y4pZfRYaglED62d4qXxc3dGWnWf>, in it
  [`PHU产品发布包`](https://hqx24ftdp6t.feishu.cn/drive/folder/LqDAfPnKGlmNgYdeiCzcW0Eznkg) for the PHU joints.
- **Compared with the share on 2026-12-24:** every file here is the newest version there, and its size matches the listing.

## Where to look for what

Each manual is there twice: the PDF, and the same as text (`.md`) with its pictures in the folder beside it. Search the text; it is in Chinese and English. Where they differ, trust the Chinese.

| Looking for | File |
|---|---|
| Torque, speed, weight, stiffness, loads | [`manuals/spec-sheet-v1.15.md`](manuals/spec-sheet-v1.15.md), page 2 |
| Sockets and pins (41 to 47), mounting and screws (54 to 61), loads on the output (61 to 69), power and wires (72 to 80), brake (87, 88), safe stop (88 to 91), faults (from 124) | [`manuals/user-manual-v1.27.md`](manuals/user-manual-v1.27.md) |
| CANopen: PDO and sync (24 to 32), heartbeat (33 to 37), modes and state machine (47 to 90), fault codes (91 to 141), every object by its index such as `0x221A` (153 to 253), worked examples (254 on) | [`manuals/communication-manual-v1.12.md`](manuals/communication-manual-v1.12.md) |
| The set-up program on the serial port | [`manuals/servo-studio-manual-v1.0.md`](manuals/servo-studio-manual-v1.0.md) |
| EYOU's own arms. The EC05 has our six joints | [`manuals/ec-arm-spec-sheet-v1.1.md`](manuals/ec-arm-spec-sheet-v1.1.md), [`manuals/ec-arm-manual-v1.1.md`](manuals/ec-arm-manual-v1.1.md), [`drawings/EC-05-700-N.pdf`](drawings/EC-05-700-N.pdf), [`models/EC-05-700-N.STEP`](models/EC-05-700-N.STEP) (the outside only: its tubes are filled) |
| What was certified | [`manuals/ce-machinery-verification.md`](manuals/ce-machinery-verification.md) |
| The joints' shape | [`models/`](models/) (STEP) and [`drawings/`](drawings/) (PDF, one page each). The arm's scripts read the models from here |
| The objects as a CANopen tool reads them | [`can/EYOU_ServoModule_261021_V0.66.eds`](can/EYOU_ServoModule_261021_V0.66.eds). Its default values are not reliable |
| A library and examples in C++ | [`can/sdk/`](can/sdk/): the header and the examples unpacked, the compiled library in one zip for each system |
| Firmware V0.66 for PHU11 to PHU40 | [`can/firmware/`](can/firmware/): `.yam` for the serial port, `.efw` for the EtherCAT way. The wrong file or a broken upgrade can spoil a joint: the user manual, page 92 |

## Models checked against the drawings

Each model's coaxial cylinders were measured against its drawing: the PHU17 and PHU20 in Fusion on 2026-12-21, the PHU14 from the STEP file on 2026-12-23.

| Model | What it shows | Against the drawing |
|---|---|---|
| PHU-14H-70 (A04) | an assembly. Ring Ø70, body Ø69.5, output Ø50 (Ø49.5 in front of the ground part), bore Ø10.8, 75.4 long, 78.6 with its sockets | matches. EYOU marks this drawing "Preview" |
| PHU-17H-80 (A04) | an assembly of 40 parts. Ring Ø80, body Ø79.5, output Ø60 (Ø59.5 relief), bore Ø10.8, about 78 long | matches |
| PHU-20H-90 (A04) | one solid body, an outline without inner parts. Ring Ø90, body Ø89.5, output Ø70 (Ø69.5 relief), bore Ø13, about 85 long | matches |

## On the share, not here

The share holds 947 files, 4.8 GB. Left there on purpose:

- **Programs for Windows:** EYouServoStudio v1.8 (serial port, the one EYOU recommends) and the CANopen tool, in `PHU产品发布包/4、上位机/`. Fetch them when the first joint is on the bench.
- **Other joints and other makes of drive:** PHU08, 11, 25, 32, 40, the versions with a torque sensor (-F), and the RHU, RP, RL, PH and PP series. The PH series' CANopen papers look alike but describe another drive.
- **The other EC arms** (EC02, EC03, EC07), and the EC05 with connectors beside its tool flange: drawings and models in `EC产品发布包/`.
- **EtherCAT:** its XML file and library. The arm uses CAN.
- **EYOU's own braking module PD50.** Ours is another make (`BOM.csv`).
- **Older versions, renderings, sales brochures, and the EMC, UL and RoHS papers.** The folder for reference designs is empty.

## Fetching again

The share lists and downloads without a login, also from a program: open the folder's page once and keep its cookies, then
`/space/api/explorer/v3/children/list/?length=200&asc=1&rank=5&token=<folder>` lists a folder and `/space/api/box/stream/download/all/<obj_token of the file>/` gives a file; send the share's address as Referer.
A new manual becomes text with `python Hardware/vendor/to_markdown.py`; the top of that file says how.

| Here | On the share |
|---|---|
| `manuals/user-manual-v1.27.pdf` | `PHU产品发布包/2、用户手册/EYou-PHU&RHU关节模组用户手册v1.27-20261105.pdf` |
| `manuals/communication-manual-v1.12.pdf` | `PHU产品发布包/3、软件使用手册/EYou-PHU&RHU系列关节CANopen与EtherCAT通信手册v1.12-20261105.pdf` |
| `manuals/spec-sheet-v1.15.pdf` | `PHU产品发布包/1、产品规格书/PHU系列规格书v1.15-20260717.pdf` |
| `manuals/servo-studio-manual-v1.0.pdf` | `PHU产品发布包/4、上位机/1、UART调试上位机（推荐）/EYouServoStudio使用手册v1.0-20260303.pdf` |
| `manuals/ce-machinery-verification.pdf` | `PHU产品发布包/11、认证/CE/PHU系列CE-MD证书.pdf` |
| `manuals/ec-arm-manual-v1.1.pdf` | `EC产品发布包/2、用户手册/EC机械臂用户手册V1.1 20261211.pdf` |
| `manuals/ec-arm-spec-sheet-v1.1.pdf` | `EC产品发布包/1、产品规格书/EC系列规格书v1.1-20261208.pdf` |
| `drawings/EC-05-700-N.pdf`, `models/EC-05-700-N.STEP` | `EC产品发布包/9、2D外形图/EC-05-700-XX-N/EC-05-700-E-N/EC05机械臂-无工具IO.pdf` and `8、3D压缩模型/`, the same path, `.STEP` |
| the other `models/` and `drawings/` | `PHU产品发布包/8、3D压缩模型/` and `9、2D外形图/`, same names |
| `can/` | `PHU产品发布包/5、最新版本固件/` and `6、SDK/CANopen/`, same names |
