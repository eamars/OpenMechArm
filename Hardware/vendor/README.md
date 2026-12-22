# EYOU's files

EYOU's own models, drawings and sheets for the arm's three joint types. They are not committed
(vendor copyright): this folder is ignored by git except for this file.

- **Source:** EYOU's shared Feishu folder "意优关节资料包" (provided for external technical support),
  <https://hqx24ftdp6t.feishu.cn/drive/folder/Y4pZfRYaglED62d4qXxc3dGWnWf>.
- **Fetched:** 2026-12-21. Each file's size matched the folder's listing.

| File | From (folder) | Bytes | Used for |
|---|---|---|---|
| `PHU-20H-90-XX-XX-E&C-A04-20260203.stp` | `PHU产品发布包/8、3D压缩模型/PHU-20H-90-XX-XX-XX/` | 6 978 175 | J1, J2 in CAD |
| `PHU-17H-80-XX-XX-E&C-A04-20260227.STEP` | `PHU产品发布包/8、3D压缩模型/PHU-17H-80-XX-XX-XX/` | 8 510 940 | J3 in CAD |
| `RHU-14L-52-X-XX-E&C-A01-2026.4.7.STEP` | `RHU产品发布包/7、3D压缩模型/RHU-14L/` | 8 439 916 | J4–J6 in CAD. One revision behind its drawing |
| `PHU-20H-90-XX-XX-E&C-A04-20261014.pdf` | `PHU产品发布包/9、2D外形图/PHU-20H-90-XX-XX-XX/` | 91 354 | outline drawing |
| `PHU-17H-80-XX-XX-E&C-A04-20261014.pdf` | `PHU产品发布包/9、2D外形图/PHU-17H-80-XX-XX-XX/` | 302 879 | outline drawing |
| `RHU-14L-52-X-XX-E&C-A02-2026.10.14.pdf` | `RHU产品发布包/8、2D外形图/RHU-14L/` | 410 698 | outline drawing |
| `RHU系列产品规格书v1.47-20260811.pdf` | `RHU产品发布包/1、产品规格书/` | 253 194 | wrist joint figures |
| `EYOU_ServoModule_261021_V0.66.eds` | `PHU产品发布包/5、最新版本固件/CANopen设备描述文件/` | 101 563 | the joint service's CANopen objects |

## Checked in Fusion, 2026-12-21

Each STEP file was imported into Fusion and its coaxial cylinders measured against its drawing.

| Model | What Fusion shows | Against the drawing |
|---|---|---|
| RHU-14L-52 (A01) | an assembly of 43 parts with both power leads. Mounting ring Ø52 × 4.7, body Ø51.8 then Ø50, output stage Ø42, centring step Ø32, bore Ø8. Rear to ring face 50.0, output stage 9.0, step 2.1: 61.1 overall | matches on every one of these, although the file is revision A01 and the drawing's file name says A02 |
| PHU-17H-80 (A04) | an assembly of 40 parts. Ring Ø80, body Ø79.5, output Ø60 (Ø59.5 relief), bore Ø10.8, about 78 long | matches |
| PHU-20H-90 (A04) | one solid body, an outline without inner parts. Ring Ø90, body Ø89.5, output Ø70 (Ø69.5 relief), bore Ø13, about 85 long | matches |

To fetch them again: the folder lists and downloads without a login, but only from inside its own
page in a browser.
