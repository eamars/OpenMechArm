# EYOU's own EC arms: specification sheet v1.1

Made from [`ec-arm-spec-sheet-v1.1.pdf`](ec-arm-spec-sheet-v1.1.pdf) by `to_markdown.py`. Where a table or figure is unclear here, the PDF decides. Page numbers are the PDF's own, not the printed ones.

---

**PDF page 1**

```text
                                                                EC系列机械臂规格书A
                                                      EC Series Robotic Arm Specification A
                       序号                             1            2                            3           4            5                            6
                        No.
                    产品型号                                           EC02                                                  EC03
                Product Model
                                                                                 6                                                     6
                                 自由度
                       Degrees of Freedom                        2（重心偏移≤100mm）                                         3（重心偏移≤100mm）
                                                         2 (Center of Gravity Offset ≤ 100 mm)                 3 (Center of Gravity Offset ≤ 100 mm)
                           有效载荷（kg）
                           Payload（kg）                                         490                                                   680
     规格                   工作半径（mm）                                 220                                                   280
Specification                Reach (mm)
                           最大功率（W）                                 200                                                   260
                       Maximum Power (W)
                                                                   -10~50                                                -10~50
                           平均功率（W）
                        Average Power (W)                          ≤90                                                   ≤90
                           工作温度（℃）                                 1                                                     1.5
                  Operating Temperature (℃)
                                                                         ±0.02                                                 ±0.03
                    工作湿度（%RH）(无冷凝)
               Operating Humidity (%RH) (Non-                       运动范围（°）                                               运动范围（°）
                                                                   Joint Range (°)                                       Joint Range (°)
                             condensing)
                      工具端最大速度（m/s）                                        ±175                                                  ±175
                  Maximum Tool Speed (m/s)
                       重复定位精度（mm）
                        Repeatability (mm)
                       J1                               关节型号                        最大速度（°/s）                 关节型号                           最大速度（°/s）
                                                      Joint Model                   Maximum Speed           Joint Model                      Maximum Speed
                                                        PHU14H                               (°/s)            PHU17H                                  (°/s)
                                                        PHU14H                                                PHU17H
                                                        PHU14H                               180              PHU14H                                  180
                                                      PHU11H-52                                             PHU11H-52
运动
Motion                 J2                                          ±120                         180                      ±120                         180
               关节运动参数
               Joint Motion J3                                     ±150                         180                      ±150                         180
               Parameters
                       J4                                          ±175                         180                      ±175                         180
                       J5                             PHU11H-52    ±175                         180         PHU11H-52    ±175                         180
                                                  J6  PHU11H-52    ±175                         180         PHU11H-52    ±175                         180
                         工作电压（VDC）                                 24~48                                                 24~48
                    Operating Voltage (VDC)
                                                                   CANopen                                               CANopen / EtherCAT
                               通信协议
   特点              Communication Protocol                                             ≤60                                                      ≤60
Features
                             噪声（dB）                                                任意方向                                                     任意方向
   物理                         Noise (dB)                                        Any Direction                                            Any Direction
Physical                                                                                                    数字输入2、数字输出2、RS485、24V、CAN、EtherCAT
                               安装方式                        数字输入2、数字输出2、RS485、24V、CAN                              Digital Input ×2, Digital Output ×2, RS485, 24V,
                         Mounting Method              Digital Input ×2, Digital Output ×2, RS485, 24V, CAN                              CAN,EtherCAT
                                I/O端口                              120                                                                         125
                               I/O Ports
                                                                                            无                                                    无
                          基座尺寸（mm）
                     Base Dimensions (mm)                                         WS16-4B Z方座                                               SA2413-P9
                                                                                WS16-4B Z Socket
                              基座电路板                                   M8 8针内螺纹接头*2、示教按钮*1                                   M8 8针内螺纹接头*2、示教按钮*1
                              Base PCB                M8 8-pin Female Connector ×2、Teach Pendant Button ×1  M8 8-pin Female Connector ×2、Teach Pendant Button ×1
                      连接器类型（可定制）                                             EN ISO-9409-1-50-4-M6                                 EN ISO-9409-1-50-4-M6
                    工具法兰连接器(按钮)数量                                                   铝、塑料、钢                                                铝、塑料、钢
               Connector Type (Customizable)                                Aluminum、Plastic、Steel                                Aluminum、Plastic、Steel
                            工具端螺纹孔                                                         7.28                                                  8.8
                   Tool-side Threaded Holes
                                                                   ≥8000                                                 ≥8000
                               结构材料
                        Structural Material
                           本体重量（kg）
                        Robot Weight (kg)
                           使用寿命（h）
                          Service Life (h)
```

---

**PDF page 2**

```text
                                                                EC系列机械臂规格书B
                                                      EC Series Robotic Arm Specification B
                       序号                             7            8                            9             10           11                            12
                        No.
                                                                   EC05                                                    EC07
                    产品型号
                Product Model                                                    6                                                        6
                                 自由度                             5（重心偏移≤100mm）                                            7（重心偏移≤100mm）
                       Degrees of Freedom                5 (Center of Gravity Offset ≤ 100 mm)                    7 (Center of Gravity Offset ≤ 100 mm)
                           有效载荷（kg）                                            700                                                      920
                           Payload（kg）
     规格                                                            400                                                     1080
Specification             工作半径（mm）
                             Reach (mm)
                                                                   350                                                     1040
                           最大功率（W）
                       Maximum Power (W)                           -10~50                                                  -10~50
                           平均功率（W）                                 ≤90                                                     ≤90
                        Average Power (W)
                                                                   2                                                       2.5
                           工作温度（℃）
                  Operating Temperature (℃)                              ±0.03                                                   ±0.03
                    工作湿度（%RH）(无冷凝)                                  运动范围（°）                                                 运动范围（°）
               Operating Humidity (%RH) (Non-                      Joint Range (°)                                         Joint Range (°)
                             condensing)                                  ±175                                                    ±175
                      工具端最大速度（m/s）
                  Maximum Tool Speed (m/s)
                       重复定位精度（mm）
                        Repeatability (mm)
                       J1                               关节型号                           最大速度（°/s）                关节型号                           最大速度（°/s）
                                                      Joint Model                      Maximum Speed          Joint Model                      Maximum Speed
                                                        PHU20H                                  (°/s)           PHU25H                                  (°/s)
                                                        PHU20H                                                  PHU25H
                                                        PHU17H                                  180             PHU25H                                  180
                                                        PHU14H                                                  PHU14H
运动
Motion                 J2                                          ±120                         180                        ±120                          180
               关节运动参数
               Joint Motion J3                                     ±150                         180                        ±150                          180
               Parameters
                       J4                                          ±175                         180                        ±175                          180
                       J5                             PHU14H       ±175                         180           PHU14H       ±175                          180
                                                  J6  PHU14H       ±175                         180           PHU14H       ±175                          180
                         工作电压（VDC）                                 24~48                                                   24~48
                    Operating Voltage (VDC)
                                                                   CANopen / EtherCAT                                      CANopen / EtherCAT
                               通信协议
   特点              Communication Protocol                                                ≤60                                                     ≤60
Features
                             噪声（dB）                                                   任意方向                                                    任意方向
   物理                         Noise (dB)                                           Any Direction                                           Any Direction
Physical                                              数字输入2、数字输出2、RS485、24V、CAN、EtherCAT                      数字输入2、数字输出2、RS485、24V、CAN、EtherCAT
                               安装方式                         Digital Input ×2, Digital Output ×2, RS485, 24V,        Digital Input ×2, Digital Output ×2, RS485, 24V,
                         Mounting Method                                          CAN,EtherCAT                                            CAN,EtherCAT
                                I/O端口                                                    140                                                     165
                               I/O Ports
                                                                                           无                                                       无
                          基座尺寸（mm）
                     Base Dimensions (mm)                                             SA2413-P9                                               SA2413-P9
                              基座电路板                                   M8 8针内螺纹接头*2、示教按钮*1                                     M8 8针内螺纹接头*2、示教按钮*1
                              Base PCB                M8 8-pin Female Connector ×2、Teach Pendant Button ×1    M8 8-pin Female Connector ×2、Teach Pendant Button ×1
                      连接器类型（可定制）                                             EN ISO-9409-1-50-4-M6                                   EN ISO-9409-1-50-4-M6
                    工具法兰连接器(按钮)数量                                                   铝、塑料、钢                                                  铝、塑料、钢
               Connector Type (Customizable)                                Aluminum、Plastic、Steel                                  Aluminum、Plastic、Steel
                            工具端螺纹孔                                                         13.3                                                   19.76
                   Tool-side Threaded Holes
                                                                   ≥8000                                                   ≥8000
                               结构材料
                        Structural Material
                           本体重量（kg）
                        Robot Weight (kg)
                           使用寿命（h）
                          Service Life (h)
```

---

**PDF page 3**

```text
                                                                EC-F系列机械臂规格书
                                                      EC-F Series Robotic Arm Specification
                       序号                             1            2                            3             4            5                            6
                        No.
                                                                   EC05                                                    EC07
                    产品型号
                Product Model                                                    6                                                       6
                                 自由度                             5（重心偏移≤100mm）                                           7（重心偏移≤100mm）
                       Degrees of Freedom                5 (Center of Gravity Offset ≤ 100 mm)                   7 (Center of Gravity Offset ≤ 100 mm)
                           有效载荷（kg）                                            700                                                     920
                           Payload（kg）
     规格                                                            360                                                     1080
Specification             工作半径（mm）
                             Reach (mm)
                                                                   340                                                     1040
                           最大功率（W）
                       Maximum Power (W)                           -10~50                                                  -10~50
                           平均功率（W）                                 ≤90                                                     ≤90
                        Average Power (W)
                                                                   2                                                       2.5
                           工作温度（℃）
                  Operating Temperature (℃)                              ±0.03                                                   ±0.03
                    工作湿度（%RH）(无冷凝)                                  运动范围（°）                                                 运动范围（°）
               Operating Humidity (%RH) (Non-                      Joint Range (°)                                         Joint Range (°)
                             condensing)                                  ±175                                                    ±175
                      工具端最大速度（m/s）
                  Maximum Tool Speed (m/s)
                       重复定位精度（mm）
                        Repeatability (mm)
                       J1                               关节型号                           最大速度（°/s）                关节型号                           最大速度（°/s）
                                                      Joint Model                      Maximum Speed          Joint Model                      Maximum Speed
                                                       PHU20H-F                                                PHU25H-F
                                                       PHU20H-F                                 (°/s)          PHU25H-F                                 (°/s)
                                                       PHU17H-F                                                PHU25H-F
                                                       PHU14H-F                                 180            PHU14H-F                                 180
运动
Motion                 J2                                          ±120                         180                        ±120                         180
               关节运动参数
               Joint Motion J3                                     ±150                         180                        ±150                         180
               Parameters
                       J4                                          ±175                         180                        ±175                         180
                       J5                             PHU14H-F     ±175                         180           PHU14H-F     ±175                         180
                                                  J6  PHU14H-F     ±175                         180           PHU14H-F     ±175                         180
                         工作电压（VDC）                                 24~48                                                   24~48
                    Operating Voltage (VDC)
                                                                   CANopen / EtherCAT                                      CANopen / EtherCAT
                               通信协议
   特点              Communication Protocol                                                ≤60                                                     ≤60
Features
                             噪声（dB）                                                   任意方向                                                    任意方向
   物理                         Noise (dB)                                           Any Direction                                           Any Direction
Physical                                              数字输入2、数字输出2、RS485、24V、CAN、EtherCAT                      数字输入2、数字输出2、RS485、24V、CAN、EtherCAT
                               安装方式                         Digital Input ×2, Digital Output ×2, RS485, 24V,        Digital Input ×2, Digital Output ×2, RS485, 24V,
                         Mounting Method                                          CAN,EtherCAT                                            CAN,EtherCAT
                                I/O端口                                                    140                                                     165
                               I/O Ports
                                                                                           无                                                       无
                          基座尺寸（mm）
                     Base Dimensions (mm)                                             SA2413-P9                                               SA2413-P9
                              基座电路板                                   M8 8针内螺纹接头*2、示教按钮*1                                     M8 8针内螺纹接头*2、示教按钮*1
                              Base PCB                M8 8-pin Female Connector ×2、Teach Pendant Button ×1    M8 8-pin Female Connector ×2、Teach Pendant Button ×1
                      连接器类型（可定制）                                             EN ISO-9409-1-50-4-M6                                   EN ISO-9409-1-50-4-M6
                    工具法兰连接器(按钮)数量                                                   铝、塑料、钢                                                  铝、塑料、钢
               Connector Type (Customizable)                                Aluminum、Plastic、Steel                                  Aluminum、Plastic、Steel
                            工具端螺纹孔                                                         14.5                                                    21.5
                   Tool-side Threaded Holes
                                                                   ≥8000                                                   ≥8000
                               结构材料
                        Structural Material
                           本体重量（kg）
                        Robot Weight (kg)
                           使用寿命（h）
                          Service Life (h)
```
