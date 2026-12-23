# EYOU's files

EYOU's own models, drawings and sheets for the arm's three joint types. They are not committed
(vendor copyright): this folder is ignored by git except for this file.

- **Source:** EYOU's shared Feishu folder "意优关节资料包" (provided for external technical support),
  <https://hqx24ftdp6t.feishu.cn/drive/folder/Y4pZfRYaglED62d4qXxc3dGWnWf>.
- **Fetched:** 2026-12-21, the PHU14's on 2026-12-23. Each file's size matched the folder's listing.

| File | From (folder) | Bytes | Used for |
|---|---|---|---|
| `PHU-20H-90-XX-XX-E&C-A04-20260203.stp` | `PHU产品发布包/8、3D压缩模型/PHU-20H-90-XX-XX-XX/` | 6 978 175 | J1, J2 in CAD |
| `PHU-17H-80-XX-XX-E&C-A04-20260227.STEP` | `PHU产品发布包/8、3D压缩模型/PHU-17H-80-XX-XX-XX/` | 8 510 940 | J3 in CAD |
| `PHU-14H-70-XX-XX-E&C-A04-20260203.STEP` | `PHU产品发布包/8、3D压缩模型/PHU-14H-70-XX-XX-XX/` | 7 798 189 | J4, J5, J6 in CAD |
| `PHU-20H-90-XX-XX-E&C-A04-20261014.pdf` | `PHU产品发布包/9、2D外形图/PHU-20H-90-XX-XX-XX/` | 91 354 | outline drawing |
| `PHU-17H-80-XX-XX-E&C-A04-20261014.pdf` | `PHU产品发布包/9、2D外形图/PHU-17H-80-XX-XX-XX/` | 302 879 | outline drawing |
| `PHU-14H-70-XX-XX-E&C-A04-20261014.pdf` | `PHU产品发布包/9、2D外形图/PHU-14H-70-XX-XX-XX/` | 303 659 | outline drawing |
| `EYOU_ServoModule_261021_V0.66.eds` | `PHU产品发布包/5、最新版本固件/CANopen设备描述文件/` | 101 563 | the joint service's CANopen objects |

## Checked against the drawings

Each model's coaxial cylinders were measured against its drawing: the PHU17 and PHU20 in Fusion on 2026-12-21, the PHU14 from the STEP file on 2026-12-23.

| Model | What it shows | Against the drawing |
|---|---|---|
| PHU-14H-70 (A04) | an assembly. Ring Ø70, body Ø69.5, output Ø50 (Ø49.5 in front of the ground part), bore Ø10.8, 75.4 long, 78.6 with its sockets | matches. EYOU marks this drawing "Preview" |
| PHU-17H-80 (A04) | an assembly of 40 parts. Ring Ø80, body Ø79.5, output Ø60 (Ø59.5 relief), bore Ø10.8, about 78 long | matches |
| PHU-20H-90 (A04) | one solid body, an outline without inner parts. Ring Ø90, body Ø89.5, output Ø70 (Ø69.5 relief), bore Ø13, about 85 long | matches |

To fetch them again: the folder lists and downloads without a login, but only from inside its own
page in a browser.
