# EYOU PHU and RHU joints: user manual v1.27

Made from [`user-manual-v1.27.pdf`](user-manual-v1.27.pdf) by `to_markdown.py`. Where a table or figure is unclear here, the PDF decides. Page numbers are the PDF's own, not the printed ones.

---

**PDF page 1**

PHU&RHU 系列关节模组用户手册 PHU&RHU Series Joint Module User Manual V1.27

![figure, page 1](user-manual-v1.27-figures/p001-1.png)

---

**PDF page 2**

## 版本变更说明

## **Version Change Description**

|||**PHU&**<br>**Version Cha**<br>|**RHU** 关节用户手册版本变更说明<br>**nge Description for PHU Joint User Manual**<br>||
|---|---|---|---|---|
|序号|版本号|变更日期|修订内容|变更人|
|1|v1.0|20250901|初版发布<br>First Edition Released|--|
|2|v1.1|20250928|重新排版，细化机械与电气安装，更新软件参数<br>Reformatting, Refining Mechanical and Electrical<br>Installation, Updating Software Parameters|--|
|3|v1.11|20251114|更新关节规格表<br>Updated Joint Specifications Table|--|
|4|v1.12|20251125|更新电源插头母头型号<br>Updated Power Plug Female Model|--|
|5|v1.13|20251128|新增英文翻译<br>Add English translation|--|
|6|v1.14|20251209|新增STO功能说明、产品外观由银色变黑色<br>Added STO feature description, product appearance<br>changed from silver to black|--|
|7|v1.2|20260121|新增力控功能，新增PHU11L/H、PHU25、PHU-F<br>Added force control function, new PHU11L/H and<br>PHU25、PHU-F models|--|
||||新增规格参数名词解释，优化部分细节||
|8|v1.21|20260206|Added explanations for specification terms and<br>optimized some details|--|
|9|1.22|20260224|更正描述错误|--|

---

**PDF page 3**

||||Correct some description errors||
|---|---|---|---|---|
|10|1.23|20260312|新增PHU32/40型号，新增FOE固件升级方法，<br>补充机械安装螺丝要求，复核母线电流要求及线<br>束要求，更正其它错误描述。<br>Added PHU32/40 models, added FOE firmware<br>upgrade method, supplemented mechanical<br>installation screw requirements, corrected bus<br>current requirements and wiring harness<br>requirements, and corrected other description<br>errors.|--|
|11|1.24|20260409|新增PHU08L，删除防护等级，修正部分描述<br>Add PHU08L, remove the protection rating, and<br>revise part of the description.|--|
|12|1.25|20260626|新增摩擦力补偿、速度前馈、转矩前馈、位置全<br>闭环，完善负载安装章节，合并PHU与RHU<br>Added friction compensation, speed feedforward,<br>torque feedforward, full-position closed loop,<br>improved the load installation section, and merged<br>PHU and RHU.|--|
||||新增CAN升级说明、PI参数调节说明||
|13|1.26|20260825|Added CAN upgrade instructions and PI parameter<br>adjustment instructions||
||||新增STO模式4，停机模式说明，历史故障读取<br>说明，软复位说明，更正报警代码||
|14|1.27|20261105|Added STO mode 4, shutdown mode description,<br>historical fault reading instructions, soft reset<br>instructions, corrected alarm codes||

---

**PDF page 4**

## 安全警告与重要须知

## **Safety Warnings and Important Notes**

在进行本产品的安装、操作、维护或检查之前，请务必仔细阅读本用户手册及所有附录。 错误操作关节模组可能导致人员受伤或财产损失。因此，操作人员必须确保已充分阅读并理 解本手册全部内容，严格遵守其中所列的所有安全注意事项。

Before installing, operating, maintaining, or inspecting this product, please carefully read this user manual and all appendices. Incorrect operation of the joint module may lead to pe rsonal injury or property damage. Therefore, operators must ensure that they have fully read and understood all content in this manual and strictly adhere to all safety precautions listed. 下文所示标志用于定义本手册中所涉及的危险等级及相关说明，请在使用前予以关注。 The following symbols are used to define the hazard levels and related descriptions inv olved in this manual. Please pay attention to them before use.

####  告标志 **Warning Symbols**

![figure, page 4](user-manual-v1.27-figures/p004-1.png)

**:**

这指的是即将引发危险的用电情况，如果不避免，可导致人员伤害或 设备严重损坏。

This refers to an imminent electrical hazard that, if not avoided, co uld lead to personal injury or serious equipment damage.

![figure, page 4](user-manual-v1.27-figures/p004-2.png)

**:**

这指的是即将引发危险的情况，如果不避免，可导致人员伤害或设 备严重损坏。

This refers to a potentially dangerous situation that, if not avoide d, could lead to personal injury or serious equipment damage.

![figure, page 4](user-manual-v1.27-figures/p004-3.png)

**:**

这指的是可能引发危险的热表面，如果接触了，可造成人员伤害。 This refers to potentially dangerous hot surfaces that, if touched, could ca use personal injury.

---

**PDF page 5**

####  必遵守以下事项，以避免造成模组损坏

#### **Please strictly follow the following precautions to avoid damage to the**

#### **module:**

|警告标志|警告说明|详细解释|
|---|---|---|
|**Warning**<br>**Sign **|**Warning Explanation**|**Detailed Explanation**|
||1、请勿在带电时插拔电源线<br>Do not plug or unplug the power<br>cord when powered on.|请确认在电源指示灯熄灭后，再进<br>行接线和检查作业。<br>Ensure that the power indicator light<br>is off before performing wiring and<br>inspection.|
||2、请勿在带电时插拔UART通讯<br>线<br>Do not plug or unplug the UART|由于主站控制器与关节两端的<br>GND在没接线时电平可能不一样<br>，在接通的瞬间，两端GND之间<br>的压差会导致UART接口损坏。<br>Since the GND between the main<br>controller and the joint may have|
||communication line when powered<br>on.|different voltage levels when not<br>connected, the voltage difference<br>between the GNDs at the moment<br>of connection can damage the<br>UART interface.|
||3、请正确、牢固地连接电源端子<br>Ensure proper and secure connection<br>of the power terminals.|确保电源端子牢固连接，避免因接<br>触不良而造成电源问题。<br>Ensure that the power terminals are<br>securely connected to avoid power<br>issues caused by poor contact.|

---

**PDF page 6**

![figure, page 6](user-manual-v1.27-figures/p006-1.png)

||关节外壳如不进行合理的接地处<br>理，可能导致外壳积累电荷而带电|
|---|---|
|4、注意外壳接地防护|，应对外壳进行合理的接地处理。|
|Pay attention to grounding<br>protection of the shell.|If the shell is not properly grounded,<br>it may accumulate charge and<br>become energized. Proper<br>grounding of the shell is required.|
|5、请勿超过允许的电压和电流值<br>Do not exceed the allowed voltage<br>and current values.|请根据所选产品规格确认连接条<br>件，如果超过允许的电压值或电流<br>值，则会损坏电机，比如电机出现<br>过热的情况。<br>Verify the connection conditions<br>according to the selected product<br>specifications. Exceeding the<br>allowed voltage or current can<br>damage the motor, such as causing<br>overheating.|
||在操作本产品的力矩模式时，若上<br>位控制器下发目标指令不正确，可<br>能导致意外飞车情况。请注意在上<br>位控制器和本产品驱动器设定适|
|1、设置适当的保护限制<br>Set appropriate protection limits.|当的保护限制，包括位置限制、速<br>度限制和电流限制，以确保设备和<br>人身安全。<br>When operating in torque mode, if<br>the upper controller sends incorrect<br>target instructions, it may cause an|

---

**PDF page 7**

||unexpected runaway situation.<br>Please ensure that appropriate<br>protection limits, such as position<br>limits, speed limits, and current<br>limits, are set on both the upper<br>controller and the product driver to<br>ensure device and personal safety.|
|---|---|
|2、进行空载试运行<br>Perform a no-load test run.|在试运行时，为防止意外事故的发<br>生，请对关节模组进行空载（不与<br>传动轴连接的状态）试运行，否则<br>可能会导致受伤。<br>During the test run, to avoid<br>accidents, please perform the test<br>with the joint module unloaded (not<br>connected to the drive shaft).<br>Otherwise, it may result in injury.|
||施加转矩请不要超出瞬间容许最<br>大转矩。否则可能会出现拧紧部螺<br>丝松动、产生晃动、破坏等，导致|
|3、负载请勿超出容许转矩/弯矩|产品故障。|
|Do not exceed the allowed|Do not apply torque that exceeds|
|torque/bending moment.|the instantaneous maximum allowed<br>torque. Otherwise, screws may<br>loosen, cause vibration, or damage,<br>leading to product failure.|
|4、请勿拆解/更换产品组合<br>Do not disassemble/replace product|本产品为高精密设备，必须由专业<br>人员进行安装、调试，严禁对组合|

---

**PDF page 8**

|combinations.|产品实施拆解、重新组装。非正常<br>使用导致的产品异常将失去保修<br>权利。<br>This product is a high-precision<br>device and must be installed and<br>debugged by professionals.<br>Disassembling or reassembling the<br>combined product is strictly<br>prohibited. Any abnormal product<br>behavior due to improper use will<br>void the warranty.|
|---|---|
|5、请在规定环境下使用<br>Use within the specified<br>environment.|①工作温度：-20~60℃，力控系列<br>（-10~60℃）；②使用与保存湿度：<br>10%~90%RH；③无粉尘、金属粉、<br>腐蚀性气体、易燃气体、油雾等。<br>①Operating temperature:<br>-20~60℃，Force Control Sensor<br>Series (-10~60℃);②Storage and<br>operating humidity: 10%~90%RH;<br>③No dust, metal powder, corrosive<br>gases, flammable gases, or oil mist.|
|6、请小心取用及运输产品<br>Handle and transport the product<br>with care.|①请勿使用坚硬物品敲击；②请<br>勿摔落本产品；③运输时保持原<br>包装，避免挤压碰撞。<br>①Do not strike with hard objects;<br>②Do not drop the product;③<br>Keep the original packaging during|

---

**PDF page 9**

![figure, page 9](user-manual-v1.27-figures/p009-1.png)

||transportation to avoid pressure and<br>collisions.|
|---|---|
|7、请按要求使用力控关节<br>Please use the force-controlled joint<br>as required|力控关节在输出端集成力控传感<br>器，若超过其所能承受的轴向与径<br>向力，会造成力矩传感器损坏。<br>The force-controlled joint integrates<br>a force control sensor at the output<br>end. If the axial and radial forces it<br>can withstand are exceeded, it may<br>cause damage to the torque sensor.|
|1、当心高温表面<br>Caution: High Temperature Surface|电机在运行过程中，根据它们的防<br>护类别，表面可能会非常烫。表面<br>温度会超过85℃，当心轻度烧伤。<br>测量温度并等待，直到电机冷却到<br>40℃以下再去触碰。<br>The motor surfaces may become<br>very hot during operation,<br>depending on their protection<br>category. The surface temperature<br>can exceed 85°C, which could cause<br>mild burns. Measure the<br>temperature and wait until the motor<br>cools down below 40°C before<br>touching.|
|2、悬空空载运行<br>No-load operation in suspension|关节模组出厂时会通过严格的功<br>耗测试。空载运行也会因摩擦，搅<br>油损失保持制动器功耗等原因产|

---

**PDF page 10**

|生热量，模组的紧凑设计和光滑表|
|---|
|面使其在未安装(如放置桌面)环|
|境下不足以散发自身产生的热量|
|而使表面温度上升，可能会触发温|
|度保护并请注意高温烫伤风险。|
|The joint module undergoes strict|
|power consumption testing during|
|production. Even in no-load|
|operation, heat is generated due to|
|friction, oil loss, and the power|
|consumed by the brake. The|
|compact design and smooth surface|
|of the module make it difficult to|
|dissipate the generated heat in an|
|uninstalled environment (e.g.,|
|placed on a table), causing the|
|surface temperature to rise and|
|potentially triggering temperature|
|protection. Please be aware of the|
|risk of burns from high|
|temperatures.|

---

**PDF page 11**

# 目录 **Table of Contents**

|版本变更说明................................................................................................................................... I|
|---|
|Version Change Description .............................................................................................................. I|
|安全警告与重要须知.................................................................................................................... III|
|Safety Warnings and Important Notes ............................................................................................ III|
|目录Table of Contents.................................................................................................................... X|
|一、产品概述.......................................................................................................................... 1|
|Product Overview ..................................................................................................................... 1|
|1.1产品简介与特点........................................................................................................ 1|
|Product Introduction and Features ................................................................................... 1|
|1.2型号说明与命名规则................................................................................................ 2|
|Model Explanation and Naming Rules ............................................................................ 2|
|1.3技术规格与性能参数表............................................................................................ 4|
|Technical Specifications and Performance Parameter Table ............................................ 4|
|1.4规格参数名词解释.................................................................................................. 11|
|Specification Parameter Terminology Explanation ........................................................ 11|
|1.5应用领域.................................................................................................................. 17|
|Application Areas ........................................................................................................... 17|
|二、结构介绍与工作原理.................................................................................................... 19|
|Structure Introduction and Working Principle ....................................................................... 19|
|2.1结构爆炸图.............................................................................................................. 19|
|Structural Explosion Diagram ........................................................................................ 19|
|2.2各部件功能简介...................................................................................................... 19|
|Component Function Introduction ................................................................................. 19|
|2.3系统工作原理框图.................................................................................................. 23|
|System Working Principle Block Diagram .................................................................... 23|
|2.4接口与指示灯定义.................................................................................................. 26|

---

**PDF page 12**

|Interface and Indicator Light Definitions ....................................................................... 26|
|---|
|三、安装与机械集成............................................................................................................ 34|
|Installation and Mechanical Integration ................................................................................. 34|
|3.1开箱检查与内容清单.............................................................................................. 34|
|Unboxing Inspection and Item Checklist ....................................................................... 34|
|3.2安装前准备.............................................................................................................. 36|
|Pre-installation Preparation ............................................................................................ 36|
|3.3机械安装步骤与指导.............................................................................................. 39|
|Mechanical Installation Steps and Guidelines ............................................................... 39|
|3.4负载安装指南.......................................................................................................... 46|
|Load Installation Guide .................................................................................................. 46|
|四、电气连接........................................................................................................................ 57|
|Electrical Connections ............................................................................................................ 57|
|4.1供电要求.................................................................................................................. 57|
|Power Supply Requirements .......................................................................................... 57|
|4.2接线图与引脚定义.................................................................................................. 59|
|Wiring Diagram and Pin Definitions .............................................................................. 59|
|4.3线缆与连接器选型建议.......................................................................................... 64|
|Cable and Connector Selection Recommendations ....................................................... 64|
|4.4回收动能方法建议.................................................................................................. 65|
|Energy Recovery Methods Recommendations .............................................................. 65|
|五、软件配置与调试............................................................................................................ 68|
|Software Configuration and Debugging................................................................................. 68|
|5.1调试工具介绍与下载.............................................................................................. 68|
|Debugging Tool Introduction and Download ................................................................. 68|
|5.2通信协议说明.......................................................................................................... 68|
|Communication Protocol Explanation ........................................................................... 68|

---

**PDF page 13**

|5.3首次上电配置向导.................................................................................................. 69|
|---|
|First Power-Up Configuration Wizard ........................................................................... 69|
|5.4参数设置与功能说明.............................................................................................. 71|
|Parameter Settings and Function Descriptions ............................................................... 71|
|5.5零点标定与回零流程.............................................................................................. 71|
|Zero Calibration and Zeroing Process ............................................................................ 71|
|5.6制动器控制与使能逻辑.......................................................................................... 72|
|Brake Control and Enabling Logic ................................................................................. 72|
|5.7 STO（安全转矩关闭）功能.................................................................................. 73|
|STO (Safe Torque Off) Function .................................................................................... 73|
|5.8位置全闭环.............................................................................................................. 77|
|Position full closed-loop ................................................................................................. 77|
|5.9固件升级.................................................................................................................. 77|
|Firmware Upgrade .......................................................................................................... 77|
|5.10 SDK二次开发....................................................................................................... 79|
|SDK Secondary Development ....................................................................................... 79|
|六、操作与运行.................................................................................................................... 81|
|Operation and Running .......................................................................................................... 81|
|6.1正常运行模式.......................................................................................................... 81|
|Normal Operating Mode ................................................................................................ 81|
|6.2状态监控与数据读取.............................................................................................. 86|
|Status Monitoring and Data Collection .......................................................................... 86|
|6.2.1状态监控....................................................................................................... 86|
|Status Monitoring ................................................................................................... 86|
|6.2.2数据采集....................................................................................................... 87|
|Data Collection ....................................................................................................... 87|
|6.2.3数据保存....................................................................................................... 88|

---

**PDF page 14**

|Data Saving ............................................................................................................ 88|
|---|
|6.3异常状态处理与复位.............................................................................................. 89|
|Abnormal Status Handling and Reset ............................................................................ 89|
|6.4 PID参数整定.......................................................................................................... 89|
|PID Parameter tuning ..................................................................................................... 89|
|6.5常用功能.................................................................................................................. 93|
|Common Parameter Functions ....................................................................................... 93|
|七、维护与保养.................................................................................................................. 103|
|Maintenance and Care .......................................................................................................... 103|
|7.1日常检查项目........................................................................................................ 103|
|Daily Inspection Items ................................................................................................. 103|
|7.2定期维护................................................................................................................ 105|
|Periodic Maintenance ................................................................................................... 105|
|7.3存储条件与期限.................................................................................................... 106|
|Storage Conditions and Period ..................................................................................... 106|
|7.4维修与更换建议.................................................................................................... 107|
|Repair and Replacement Recommendations ................................................................ 107|
|八、故障诊断与排除.......................................................................................................... 109|
|Fault Diagnosis and Troubleshooting ................................................................................... 109|
|8.1故障代码................................................................................................................ 109|
|Fault Codes ................................................................................................................... 109|
|8.2异常现象排查........................................................................................................ 115|
|Troubleshooting for Abnormal Phenomena ................................................................. 115|
|8.3详细故障代码及原因............................................................................................ 119|
|Detailed Fault Codes and Causes ................................................................................. 119|
|九、附录.............................................................................................................................. 120|
|Appendix .............................................................................................................................. 120|

---

**PDF page 15**

|9.1外形尺寸图............................................................................................................ 120|
|---|
|Outline Dimensions Diagram ....................................................................................... 120|
|9.2保修政策与期限.................................................................................................... 120|
|Warranty Policy and Duration ...................................................................................... 120|
|9.3联系方式与技术支持............................................................................................ 124|
|Contact Information and Technical Support................................................................. 124|
|9.4术语表.................................................................................................................... 127|
|Glossary ........................................................................................................................ 127|

---

**PDF page 16**

## 一、产品概述

## Product Overview

#### 1.1 产品简介与特点

#### Product Introduction and Features

PHU 系列是意优科技推出的新一代高度集成谐波关节模组。该系列基于自研伺服驱动 技术与双绝对值编码器（电机端与输出端）架构，在紧凑空间内集成了无框力矩电机、制 动器及精密谐波减速机。此设计显著降低了客户在零部件选型、结构堆叠及装配环节的复 杂度，有效缩短研发周期，提升系统开发效率。

The PHU series represents a new generation of highly integrated harmonic joint modules from Yiyou Technology. Built on proprietary servo drive technology and a dual absolute encoder architecture (motor-side and output-side), this series integrates a frameless torque motor, brake, and precision harmonic reducer within a compact footprint. This design significantly reduces complexity in component selection, structural stacking, and assembly, effectively shortening R&D cycles and enhancing overall system development efficiency.

RHU 系列是专为高性能人形机器人设计的超轻量化关节模组。通过创新性地融合力控 传感器与谐波减速器，实现了高精度的力矩感知与高效的动力传输。其极致紧凑的结构大 幅降低了肢体惯量，配合高功率密度设计，能够充分满足机器人行走、跳跃等动态动作的 敏捷性与动力需求。模块化的力控设计使得该系列能快速适配多种构型，以“小体积、大力 量、精控制”的特性，为人形机器人提供理想的驱动解决方案。

The RHU series comprises ultra-lightweight joint modules engineered specifically for high-performance humanoid robots. By innovatively integrating a force-torque sensor with the harmonic reducer, it achieves high-precision torque sensing and efficient power transmission. Its extremely compact structure drastically reduces limb inertia, while the high power density ensures the agility and dynamic performance required for demanding actions such as walking and jumping. Featuring a modular force-control design for rapid adaptation to various configurations, the RHU series provides an ideal drive solution characterized by its "compact size, high torque,

---

**PDF page 17**

and precise control."

![figure, page 17](user-manual-v1.27-figures/p017-1.png)

图 1-1 关节外形示意图

Figure 1-1 Schematic Diagram of Joint Shape

#### 1.2 型号说明与命名规则

Model Explanation and Naming Rules

![figure, page 17](user-manual-v1.27-figures/p017-2.png)

图 1-2 PHU 关节型号说明

Figure 1-2 PHU Joint Model Explanation

---

**PDF page 18**

![figure, page 18](user-manual-v1.27-figures/p018-1.png)

图 1-3 RHU 关节型号说明

Figure 1-3 RHU Joint Model Explanation 表 1-1 产品型号详细说明

Table 1-1 Detailed Product Model Explanation

|Parameter|Basic Explanation|
|---|---|
|PHU/RHU|PHU谐波关节升级款，RHU谐波轻量化关节<br>PHU Upgraded Harmonic Actuator，RHU Lightweight Harmonic Actuator|
|11H|谐波减速器型号。L、H分别代表低扭矩与高扭矩减速器。<br>Harmonic Reducer Model.  L (Low-torque) / H (High-torque)|
|60|关节外径，单位mm。<br>Outer diameter of the joint, in mm.|
|B|B：带制动器，N：不带制动器。<br>B: With brake, N: Without brake.|
|101|减速器减速比101，即内部电机旋转101圈，关节端旋转一圈。<br>Reducer reduction ratio 101, meaning the internal motor rotates 101<br>revolutions for one revolution of the actuator output end.|
|E|通信协议E：EtherCAT，C：CANopen<br>Communication Protocol E: EtherCAT, C: CANopen|
|F|指力控传感器版本。<br>Force-sensing control sensor version.|

---

**PDF page 19**

#### 1.3 技术规格与性能参数表

#### Technical Specifications and Performance Parameter Table

表 1-2 PHU 关节参数表 A

Table 1-2 PHU Joint Parameter Table A

![figure, page 19](user-manual-v1.27-figures/p019-1.png)

```text
PHU系列关节规格书A
PHU Series Joint Specification A
序号No. 1 2 3 4 5 6 7 8
模组型号Model PHU-08L-40 PHU-11L-52 PHU-11H-52 PHU-11H-60
减速器方式 谐波 谐波 谐波 谐波
Reducer Type Harmonic Harmonic Harmonic Harmonic
内部电机额定输出功率（W） 17 46 46 46
Internal Motor Rated Output Power (W)
内部电机额定扭矩（N.m） 0.04 0.11 0.11 0.11
Internal Motor Rated Torque (N.m)
内部电机峰值扭矩（N.m） 0.12 0.33 0.33 0.33
Internal Motor Peak Torque (N.m)
Reduction Ratio减速比 51 101 51 101 51 101 51 101
Joint Rated Output Power (W)- Life Constraint关节额定输出功率（W）-寿命约束 5 3 10 6 14 10 14 10
Rated Torque at Input 2000 rpm (N.m)输入2000rpm时额定扭矩（N.m） 1.25 1.65 2.4 3 3.5 5 3.5 5
Average Load Torque at Output (N.m)输出端平均负载扭矩（N.m） 1.6 2.3 3.5 5.5 5.5 8.9 5.5 8.9
Stop Peak Torque at Output (N.m)输出端启停峰值扭矩（N.m） 2.3 3.3 5.8 6.5 8.3 11 8.3 11
输出端瞬间容许外部最大扭矩（N.m）
Instantaneous Maximum Allowable External Torque 4.6 6.3 11.5 15 17 25 17 25
at Output (N.m)
Backlash (Arcsec)背隙（Arcsec） ≤40 ≤40 ≤30 ≤30 ≤30 ≤30 ≤30 ≤30
Rated Speed at Output (rpm) - Life Constraint输出端额定转速（rpm）-寿命约束 39 20 39 20 39 20 39 20
Structure结构 Output Peak Speed (rpm)输出端峰值转速（rpm） 100 50 100 50 100 50 100 50
是否抱闸（B/N） N B/N B/N B/N
With Brake? (B/N)
尺寸（外径x轴向）（mm） Φ40 x 56 Φ52 x 65 Φ52 x 70 Φ60 x 68.5
Dimensions - Ø Dia. x Axial (mm)
重量（Kg）（B/N） 0.196 0.39 / 0.35 0.44 / 0.40 0.59 / 0.54
Weight (Kg) (B/N)
中空直径（mm） 4.4 8 8 8
Hollow Diameter (mm)
壳体外观（工艺颜色） 黑色阳极氧化（不喷沙）
Housing Appearance (Finish/Color) Black Anodized (Non-Sandblasting)
减速器外观（工艺颜色） 外圈发黑
Reducer Appearance (Finish/Color) Outer Ring Blackened
输出端径向（动/静）允许载荷（N） 622 719 863 863
Output Radial Load (N) (Dynamic/Static)
输出端轴向（动/静）允许载荷（N） 622 719 863 863
Output Axial Load (N) (Dynamic/Static)
输出端允许负载弯矩（N.m） 9 16 30 30
Allowable Output Tilting Moment (N.m)
Reducer Torsional Stiffness (N.m/rad)减速器扭转刚性（N.m/rad） 560 800 2250 2430 2250 2430 2250 2430
Reducer Input Moment of Inertia (Kg.mm²)减速器输入端转动惯量（Kg.mm2） 1.97 1.97 11.236 11.236 13.248 13.248 16.88 16.88
Converted Joint Output Moment of Inertia (Kg.mm²)折算关节输出端转动惯量（Kg.mm2） 5124 20096 29225 114618 34458 135143 43905 172193
额定工作电压（VDC） 48
Rated Operating Voltage (VDC)
工作电压范围（VDC） 24~48
Operating Voltage Range (VDC)
驱动器 内置
Driver Built-in
硬件
Hardware 双绝对 / 电机端17Bit&减速器
Encoder / Resolution (bit)编码器/位数（bit） 端Dual Absolute / 17-Bit atMotor End & 19-Bit at19Bit Dual Absolute / 19-Bit at Motor End & 19-Bit at Reducer End双绝对 / 电机端19Bit&减速器端19Bit
Reducer End
驱动器接口（端子型号见说明）Driver Interface Power (DC in DC out)、CAN FD (In, Out)、 EtherCAT (In, Out)、STO（1、2）
通讯协议（详见通信说明）Communication Protocol EtherCAT / CANopen
Software软件 Control Modes控制模式 轮廓位置模式Profile Position (PP), Profile Velocity (PV), Profile Torque (PT), Cyclic Synchronous Position (CSP), Cyclic SynchronousVelocity (CSV), etc.(PP)、轮廓速度模式(PV)、轮廓转矩模式(PT)、循环同步位置模式(CSP)、循环同步速度模式(CSV)等
工作环境温度（°C） -20~60
Operating Ambient Temperature (°C)
可靠性与寿命 Housing Operating Temperature Rise (°C)外壳工作温升（°C） ≤60
Reliability &
Lifetime 噪音（dB） ≤60
Noise (dB)
寿命（h） >8000
Lifetime (h)
```

---

**PDF page 20**

表 1-3 PHU 关节参数表 B

Table 1-3 PHU Joint Parameter Table B

|||**PHU**|**PHU系**<br>**Series**|**列关节规**<br>**Joint Sp**|**格**<br>**ecifi**|**书B**<br>**cati**|**on B**||
|---|---|---|---|---|---|---|---|---|
||**序号**<br>**No.**|**9**<br>**10**|**11**<br>**12**|**13**<br>**14**|**15**|**16**|**17**|**18**|
||**模组型号**<br>**Model**|**PHU-14H-70**|**PHU-17H-80**|**PHU-20H-90**|||**PHU-25H-11**|**0**|
||**减速器方式**<br>**Reducer Type**|谐波<br>Harmonic|谐波<br>Harmonic|谐波<br>Harmonic|||谐波<br>Harmonic||
||**内部电机额定输出功率（W）**<br>**Internal Motor Rated Output Power (W)**|105|251|267|||586||
||**内部电机额定扭矩（N.m）**<br>**Internal Motor Rated Torque (N.m)**|0.25|0.6|0.85|||1.6||
||**内部电机峰值扭矩（N.m）**<br>**Internal Motor Peak Torque (N.m)**|0.75|1.8|2.55|||4.8||
||**减速比**<br>**Reduction Ratio**|51<br>101|51<br>101|81<br>101|121|81|101|121|
||**关节额定输出功率（W）-寿命约束**<br>**Joint Rated Output Power (W)- Life Constraint**|27<br>20|81<br>62|109<br>104|87|202|174|145|
||**输入2000rpm时额定扭矩（N.m）**<br>**Rated Torque at Input 2000 rpm (N.m)**|6.6<br>9.6|19.8<br>30|42<br>50|50|78|84|84|
||**输出端平均负载扭矩（N.m）**<br>**Average Load Torque at Output (N.m)**|8.6<br>13.5|32<br>49|58<br>61|61|107|133|133|
||**输出端启停峰值扭矩（N.m）**<br>**Stop Peak Torque at Output (N.m)**|23<br>34|42<br>66|91<br>102|108|169|194|207|
||**输出端瞬间容许外部最大扭矩（N.m）**<br>**Instantaneous Maximum Allowable External**<br>**~~Torque atOutput(Nm)~~**|43<br>66|86<br>134|158<br>182|182|315|351|376|
||**~~.~~**<br>**背隙（Arcsec）**<br>**Backlash (Arcsec)**|≤20<br>≤20|≤20<br>≤20|≤20<br>≤20|≤20|≤20|≤20|≤20|
||**输出端额定转速（rpm）-寿命约束**<br>**Rated Speed at Output (rpm) - Life Constraint**|39<br>20|39<br>20|25<br>20|17|25|20|17|
|**结构**<br>**Structure**|**输出端峰值转速（rpm）**<br>**Output Peak Speed (rpm)**|90<br>45|88<br>44|38<br>31|25|44|36|30|
||**是否抱闸（B/N）**<br>**With Brake? (B/N)**|B/N|B/N|B/N|||B/N||
||**尺寸（外径x轴向）（mm）**<br>**Dimensions - Ø Dia. x Axial (mm)**|Φ70 x 75.4|Φ80 x 78|Φ90 x 85.8|||Φ110 x 94||
||**重量（Kg）（B/N）**<br>**Weight (Kg) (B/N)**|0.89 / 0.81|1.25 / 1.14|1.74 / 1.58|||2.61 / 2.42||
||**中空直径（mm）**<br>**Hollow Diameter (mm)**|10.8|10.8|13|||13||
||**壳体外观（工艺颜色）**<br>**Housing Appearance (Finish/Color)**||Blac|黑色阳极氧化（不喷沙）<br>k Anodized (Non-Sandblas|ting)||||
||**减速器外观（工艺颜色）**<br>**Reducer Appearance (Finish/Color)**|||外圈发黑<br>Outer Ring Blackened|||||
||**输出端径向（动/静）允许载荷（N）**<br>**Output Radial Load (N) (Dynamic/Static)**|1040|1727|2826|||3909||
||**输出端轴向（动/静）允许载荷（N）**<br>**Output Axial Load (N) (Dynamic/Static)**|1040|1727|2826|||3909||
||**输出端允许负载弯矩（N.m）**<br>**Allowable Output Tilting Moment (N.m)**|42|78|141|||243||
||**减速器扭转刚性（N.m/rad）**<br>**Reducer Torsional Stiffness (N.m/rad)**|4600<br>6000|10700<br>13000|23000|||46000||
||**减速器输入端转动惯量（Kg.mm2）**<br>**Reducer Input Moment of Inertia (Kg.mm²)**|36.733<br>36.733|85.734<br>85.734|137.378<br>137.378|137.378|251.975|251.975|251.975|
||**折算关节输出端转动惯量（Kg.mm2）**<br>**Converted Joint Output Moment of Inertia**<br>**~~²~~**|95543<br>374713|222994<br>874573|901337<br>1401393|2011351|1653208|2570397|3689166|
||**~~(Kg.mm)~~**<br>**额定工作电压（VDC）**<br>**Rated Operating Voltage (VDC)**|||48|||||
||**工作电压范围（VDC）**<br>**Operating Voltage Range (VDC)**|||24~48|||||
|**硬件**<br>**Hardware**|**驱动器**<br>**Driver**|||内置|||||
||**编码器/位数（bit）**<br>**Encoder / Resolution (bit)**||双绝<br>Dual Absolute /|对/电机端19Bit&减速器端1<br>19-Bit at Motor End & 19-Bi|9Bit<br>t at Reducer|End|||
||**驱动器接口（端子型号见说明）**<br>**Driver Interface**|P|ower (DC in DC out)、C|AN FD (In, Out)、EtherCA|T (In, Out)、S|TO（1、2）|||
||<br>**通讯协议（详见通信说明）**<br>**Communication Protocol**|||EtherCAT  / CANopen|||||
|**软件**<br>**Software**|**控制模式**<br>|轮廓位置模式(PP)、轮廓速度<br>Profile Position (PP), Profile|模式(PV)、轮廓转矩模<br>Velocity (PV), Profile To|式(PT)、循环同步位置模式(<br>rque (PT), Cyclic Synchron|CSP)、循环同<br>ous Position|步速度模式(<br>(CSP), Cyclic|CSV)等<br>Synchronou|s Velocity|
||**Control Modes**|(CSV), etc.|||||||
||**工作环境温度（°C）**||||||||
||**Operating Ambient Temperature (°C)**|||-20~60|||||
|**可靠性与寿命**<br>**Reliability &**|**外壳工作温升（°C）**<br>**Housing Operating Temperature Rise (°C)**|||≤60|||||
|<br>**Lifetime**|**噪音（dB）**<br>**Noise (dB)**|||≤60|||||
||**寿命（h）**<br>**Lifetime (h)**|||>10000|||||

The same page, laid out as printed:

```text
                                                                     表 1-3 PHU 关节参数表 B
                                                              Table 1-3 PHU Joint Parameter Table B
                                                                             PHU系列关节规格书B
                                                                      PHU Series Joint Specification B
                               序号                             9                10   11               12   13           14                    15   16         17           18
                                No.
                                                              PHU-14H-70            PHU-17H-80                 PHU-20H-90                                    PHU-25H-110
                            模组型号
                              Model                                谐波                    谐波                         谐波                                             谐波
                                                               Harm onic             Harm onic                  Harm onic                                      Harm onic
                                        减速器方式
                                      Reducer Type                 105                   251                         267                                           586
                            内部电机额定输出功率（W）                             0.25                  0.6                        0.85                                  1.6
                   Internal Motor Rated Output Power (W)
                                                                      0.75                  1.8                        2.55                                  4.8
                             内部电机额定扭矩（N.m）
                       Internal Motor Rated Torque (N.m)      51            101     51              101   81           101                   121  81         101          121
                             内部电机峰值扭矩（N.m）                    27            20      81              62    109          104                   87   202        174          145
                        Internal Motor Peak Torque (N.m)
                                                              6.6           9.6     19.8             30   42           50                    50   78         84           84
                                           减速比
                                    Reduction Ratio           8.6           13.5    32               49   58           61                    61   107        133          133
                        关节额定输出功率（W）-寿命约束                      23               34   42               66   91           102                   108  169        194          207
               Joint Rated Output Power (W)- Life Constraint
                                                              43               66   86              134   158          182                   182  315        351          376
                        输入2000rpm时额定扭矩（N.m）
                    Rated Torque at Input 2000 rpm (N.m)      ≤20           ≤20     ≤20           ≤20     ≤20          ≤20      ≤20               ≤20        ≤20          ≤20
                            输出端平均负载扭矩（N.m）                    39            20      39              20    25           20                    17   25         20           17
                     Average Load Torque at Output (N.m)
   结构                                                         90            45      88              44    38           31                    25   44         36           30
Structure                   输出端启停峰值扭矩（N.m）
                       Stop Peak Torque at Output (N.m)               B/N                   B/N                        B/N                                   B/N
   硬件                 输出端瞬间容许外部最大扭矩（N.m）
Hardware         Instantaneous Maximum Allowable External         Φ70 x 75.4              Φ80 x 78             Φ90 x 85.8                                    Φ110 x 94
   软件                          Torque at Output (N.m)             0.89 / 0.81           1.25 / 1.14                1.74 / 1.58                               2.61 / 2.42
Software                             背隙（Arcsec）
                                   Backlash (Arcsec)                  10.8                  10.8                                        13                    13
                                                                      1040                  1727                                                             3909
                        输出端额定转速（rpm）-寿命约束                                                                       黑色阳极氧化（不喷沙）
               Rated Speed at Output (rpm) - Life Constraint                                             Black Anodized (Non-Sandblasting)
                               输出端峰值转速（rpm）                                                                                外圈发黑
                              Output Peak Speed (rpm)                                                             Outer Ring Blackened
                                   是否抱闸（B/N）                                                                                           2826
                                   With Brake? (B/N)
                                                                      1040                  1727                       2826                                  3909
                            尺寸（外径x轴向）（mm）
                        Dimensions - Ø Dia. x Axial (mm)              42                    78                         141                                   243
                                  重量（Kg）（B/N）                 4600          6000    10700         13000               23000                                  46000
                                   Weight (Kg) (B/N)
                                                              36.733        36.733  85.734        85.734  137.378 137.378 137.378 251.975 251.975 251.975
                                   中空直径（mm）
                               Hollow Diameter (mm)           95543         374713 222994 874573 901337 1401393 2011351 1653208 2570397 3689166
                                壳体外观（工艺颜色）                                                                     48
                       Housing Appearance (Finish/Color)
                                                                                                               24~48
                               减速器外观（工艺颜色）
                       Reducer Appearance (Finish/Color)                                                                             内置
                       输出端径向（动/静）允许载荷（N）                                                                        双绝对 / 电机端19Bit&减速器端19Bit
                   Output Radial Load (N) (Dynamic/Static)                                      Dual Absolute / 19-Bit at Motor End & 19-Bit at Reducer End
                       输出端轴向（动/静）允许载荷（N）                                            Power (DC in DC out)、CAN FD (In, Out)、 EtherCAT (In, Out)、STO（1、2）
                    Output Axial Load (N) (Dynamic/Static)
                                                                                                          EtherCAT / CANopen
                            输出端允许负载弯矩（N.m）
                   Allowable Output Tilting Moment (N.m)
                            减速器扭转刚性（N.m/rad）
                     Reducer Torsional Stiffness (N.m/rad)
                       减速器输入端转动惯量（Kg.mm2）
                 Reducer Input Moment of Inertia (Kg.mm²)
                      折算关节输出端转动惯量（Kg.mm2）
                 Converted Joint Output Moment of Inertia
                                         (Kg.mm²)
                                额定工作电压（VDC）
                          Rated Operating Voltage (VDC)
                                工作电压范围（VDC）
                         Operating Voltage Range (VDC)
                                           驱动器
                                           Driver
                                  编码器/位数（bit）
                             Encoder / Resolution (bit)
                          驱动器接口（端子型号见说明）
                                     Driver Interface
                             通讯协议（详见通信说明）
                              Communication Protocol
                   控制模式                                       轮廓位置模式(PP)、轮廓速度模式(PV)、轮廓转矩模式(PT)、循环同步位置模式(CSP)、循环同步速度模式(CSV)等
               Control Modes                                  Profile Position (PP), Profile Velocity (PV), Profile Torque (PT), Cyclic Synchronous Position (CSP), Cyclic Synchronous Velocity
                                                              (CSV), etc.
可靠性与寿命                        工作环境温度（°C）                                                                       -20~60
Reliability &    Operating Ambient Temperature (°C)                                                              ≤60
                                                                                                                 ≤60
   Lifetime                   外壳工作温升（°C）
               Housing Operating Temperature Rise (°C)                                                         >10000
                                   噪音（dB）
                                    Noise (dB)
                                    寿命（h）
                                   Lifetime (h)
```

---

**PDF page 21**

###### 表 1-4 PHU 关节参数表 C

Table 1-4 PHU Joint Parameter Table C

|||**P**|**PHU系**<br>**HU Series**|**列关**<br>**Joint**|**节规**<br>**Spe**|**格书C**<br>**cification**|**C**|
|---|---|---|---|---|---|---|---|
||**序号**<br>**No.**|**19**|**20**<br>**21**|**22**|**23**|**24**<br>**25**|**26**|
||**模组型号**<br>**Model**||**PHU-32H-142**|||**PHU-40H-170**||
||**减速器方式**<br>**Reducer Type**||谐波<br>Harmonic|||谐波<br>Harmonic||
||**内部电机额定输出功率（W）**<br>**Internal Motor Rated Output Power (W)**||603|||905||
||**内部电机额定扭矩（N.m）**<br>**Internal Motor Rated Torque (N.m)**||2.4|||3.6||
||**内部电机峰值扭矩（N.m）**<br>**Internal Motor Peak Torque (N.m)**||9.6|||14.4||
||**减速比**<br>**Reduction Ratio**|81|101<br>121|161|81|101<br>121|161|
||**关节额定输出功率（W）-寿命约束**<br>**Joint Rated Output Power (W)- Life Constraint**|377|350<br>293|220|659|664<br>554|416|
||**输入2000rpm时额定扭矩（N.m）**<br>**Rated Torque at Input 2000 rpm (N.m)**|146|169<br>169|169|255|320<br>320|320|
||**输出端平均负载扭矩（N.m）**<br>**Average Load Torque at Output (N.m)**|206|267<br>267|267|351|460<br>557|557|
||**输出端启停峰值扭矩（N.m）**<br>**Stop Peak Torque at Output (N.m)**|376|411<br>436|459|641|702<br>762|800|
||**输出端瞬间容许外部最大扭矩（N.m）**<br>**Instantaneous Maximum Allowable External Torque**<br>**at Output (N.m)**|<br>702|800<br>848|848|1210|1334<br>1458|1458|
||<br>**背隙（Arcsec）**<br>**Backlash (Arcsec)**|≤20|≤20<br>≤20|≤20|≤20|≤20<br>≤20|≤20|
||**输出端额定转速（rpm）-寿命约束**<br>**Rated Speed at Output (rpm) - Life Constraint**|25|20<br>17|12|25|20<br>17|12|
|**结构**<br>**Structure**|**输出端峰值转速（rpm）**<br>**Output Peak Speed (rpm)**|30|24<br>20|15|30|24<br>20|15|
||**是否抱闸（B/N）**<br>**With Brake? (B/N)**||B/N|||B/N||
||**尺寸（外径x轴向）（mm）**<br>**Dimensions - Ø Dia. x Axial (mm)**||Ф142 x 144|||Ф170 x 149||
||**重量（Kg）（B/N）**<br>**Weight (Kg) (B/N)**||6.13 / 5.65|||9.29 / 8.65||
||**中空直径（mm）**<br>**Hollow Diameter (mm)**||22|||23||
||**壳体外观（工艺颜色）**<br>**Housing Appearance (Finish/Color)**||Bl|黑色阳极氧化<br>ack Anodized (N|（不喷沙）<br>on-Sandblastin|g)||
||**减速器外观（工艺颜色）**<br>**Reducer Appearance (Finish/Color)**|||外圈<br>Outer Ring|发黑<br>Blackened|||
||**输出端径向（动/静）允许载荷（N）**<br>**Output Radial Load (N) (Dynamic/Static)**||4724|||6566||
||**输出端轴向（动/静）允许载荷（N）**<br>**Output Axial Load (N) (Dynamic/Static)**||4724|||6566||
||**输出端允许负载弯矩（N.m）**<br>**Allowable Output Tilting Moment (N.m)**||465|||820||
||**减速器扭转刚性（N.m/rad）**<br>**Reducer Torsional Stiffness (N.m/rad)**||99000|||186000||
||**减速器输入端转动惯量（Kg.mm2）**<br>**Reducer Input Moment of Inertia (Kg.mm²)**|1171.326|1171.326<br>1171.326|1171.326|1876.452|1876.452<br>1876.452|1876.452|
||**折算关节输出端转动惯量（Kg.mm2）**<br>**Converted Joint Output Moment of Inertia (Kg.mm²**|**)**<br>7685070|11948697<br>17149384|30361941|12311402|19141687<br>27473134|48639512|
||**额定工作电压（VDC）**<br>**Rated Operating Voltage (VDC)**|||4|8|||
||**工作电压范围（VDC）**<br>**Operating Voltage Range (VDC)**|||24~|48|||
|**硬件**<br>**Hardware**|**驱动器**<br>**Driver**|||内<br>Built|置<br>-in|||
||**编码器/位数（bit）**<br>**Encoder / Resolution (bit)**||双<br>Dual Absolute|绝对/电机端17B<br>/ 17-Bit at Motor|it&减速器端19<br>End & 19-Bit a|Bit<br>t Reducer End||
||**驱动器接口（端子型号见说明）**<br>**Driver Interface**||Power (DC in DC out)、|CAN FD (In, Ou|t)、EtherCAT (|In, Out)、STO（1、2）||
||**通讯协议（详见通信说明）**<br>**Communication Protocol**|||EtherCAT /|CANopen|||
|**软件**<br>**Software**|**控制模式**<br>|轮廓位置模式(P<br>Profile Position|P)、轮廓速度模式(PV)、轮廓转<br>(PP), Profile Velocity (PV), Prof|矩模式(PT)、循<br>ile Torque (PT),|环同步位置模式<br>Cyclic Synchro|(CSP)、循环同步速度模式(CSV<br>nous Position (CSP), Cyclic Syn|)等<br>chronous|
||**Control Modes**|<br>Velocity (CSV),|<br>etc.|||||
||**工作环境温度（°C）**<br>**Operating Ambient Temperature (°C)**|||-20~|60|||
|**可靠性与寿命**<br>**Rlibilit &**|**外壳工作温升（°C）**<br>**Housing Operating Temperature Rise (°C)**||≤60|||≤80||
|**eay**<br>**Lifetime**|**噪音（dB）**<br>**Noise (dB)**|||≤6|0|||
||**寿命（h）**<br>**Lifetime (h)**|||>10|000|||

The same page, laid out as printed:

```text
                                                               表 1-4 PHU 关节参数表 C
                                                        Table 1-4 PHU Joint Parameter Table C
                                                                         PHU系列关节规格书C
                                                                  PHU Series Joint Specification C
                                  序号                                  19    20                21      22            23                   24                25           26
                                  No.
                                                                      81    PHU-32H-142                                                  PHU-40H-170                   161
                               模组型号                                  377                                                                                               416
                                Model                                146          谐波                                                           谐波                      320
                                                                     206      Harm onic                                                    Harm onic                   557
                                            减速器方式                    376                                                                                               800
                                          Reducer Type               702          603                                                          905                     1458
                                                                     ≤20                                                                                               ≤20
                               内部电机额定输出功率（W）                          25              2.4                                                          3.6                  12
                       Internal Motor Rated Output Power (W)          30                                                                                                15
                                                                                      9.6                                                          14.4
                                 内部电机额定扭矩（N.m）                    1171.326                                                                                          1876.452
                           Internal Motor Rated Torque (N.m)      7685070   101               121     161           81                   101               121     48639512
                                 内部电机峰值扭矩（N.m）                              350               293     220           659                  664               554
                            Internal Motor Peak Torque (N.m)
                                                                            169               169     169           255                  320               320
                                               减速比
                                        Reduction Ratio                     267               267     267           351                  460               557
                            关节额定输出功率（W）-寿命约束                                411               436     459           641                  702               762
                  Joint Rated Output Power (W)- Life Constraint
                                                                            800               848     848           1210                 1334              1458
                            输入2000rpm时额定扭矩（N.m）
                        Rated Torque at Input 2000 rpm (N.m)                ≤20               ≤20     ≤20           ≤20                  ≤20               ≤20
                               输出端平均负载扭矩（N.m）                               20                17      12            25                   20                17
                        Average Load Torque at Output (N.m)
   结构                                                                       24                20      15            30                   24                20
Structure                       输出端启停峰值扭矩（N.m）
                           Stop Peak Torque at Output (N.m)                           B/N                                                          B/N
   硬件                     输出端瞬间容许外部最大扭矩（N.m）
Hardware       Instantaneous Maximum Allowable External Torque                   Ф142 x 144                                                   Ф170 x 149
                                        at Output (N.m)                          6.13 / 5.65                                                  9.29 / 8.65
                                         背隙（Arcsec）
                                       Backlash (Arcsec)                               22                    黑色阳极氧化（不喷沙）                            23
                                                                                      4724            Black Anodized (Non-Sandblasting)            6566
                            输出端额定转速（rpm）-寿命约束
                   Rated Speed at Output (rpm) - Life Constraint                                                        外圈发黑
                                                                                                               Outer Ring Blackened
                                   输出端峰值转速（rpm）
                                  Output Peak Speed (rpm)                             4724                                                         6566
                                       是否抱闸（B/N）                                      465                                                          820
                                       With Brake? (B/N)
                                                                                 99000                                                         186000
                                尺寸（外径x轴向）（mm）
                            Dimensions - Ø Dia. x Axial (mm)                1171.326        1171.326  1171.326      1876.452             1876.452        1876.452
                                      重量（Kg）（B/N）                           11948697 17149384 30361941 12311402 19141687 27473134
                                       Weight (Kg) (B/N)
                                                                                                                48
                                       中空直径（mm）
                                   Hollow Diameter (mm)                                                                   24~48
                                    壳体外观（工艺颜色）                                                                             内置
                           Housing Appearance (Finish/Color)                                                             Built-in
                                  减速器外观（工艺颜色）                                                         双绝对 / 电机端17Bit&减速器端19Bit
                           Reducer Appearance (Finish/Color)                          Dual Absolute / 17-Bit at Motor End & 19-Bit at Reducer End
                           输出端径向（动/静）允许载荷（N）
                       Output Radial Load (N) (Dynamic/Static)
                           输出端轴向（动/静）允许载荷（N）
                        Output Axial Load (N) (Dynamic/Static)
                               输出端允许负载弯矩（N.m）
                       Allowable Output Tilting Moment (N.m)
                                减速器扭转刚性（N.m/rad）
                         Reducer Torsional Stiffness (N.m/rad)
                           减速器输入端转动惯量（Kg.mm2）
                     Reducer Input Moment of Inertia (Kg.mm²)
                          折算关节输出端转动惯量（Kg.mm2）
               Converted Joint Output Moment of Inertia (Kg.mm²)
                                    额定工作电压（VDC）
                              Rated Operating Voltage (VDC)
                                    工作电压范围（VDC）
                             Operating Voltage Range (VDC)
                                               驱动器
                                               Driver
                   编码器/位数（bit）
               Encoder / Resolution (bit)
   软件          驱动器接口（端子型号见说明）                                                                    Power (DC in DC out)、CAN FD (In, Out)、 EtherCAT (In, Out)、STO（1、2）
Software                 Driver Interface
                                                                                                                                       EtherCAT / CANopen
                  通讯协议（详见通信说明）
                  Communication Protocol                          轮廓位置模式(PP)、轮廓速度模式(PV)、轮廓转矩模式(PT)、循环同步位置模式(CSP)、循环同步速度模式(CSV)等
                                                                  Profile Position (PP), Profile Velocity (PV), Profile Torque (PT), Cyclic Synchronous Position (CSP), Cyclic Synchronous
                              控制模式                                Velocity (CSV), etc.
                         Control Modes
可靠性与寿命                        工作环境温度（°C）                                              ≤60                  -20~60                                  ≤80
Reliability &    Operating Ambient Temperature (°C)
                                                                                                             ≤60
   Lifetime                   外壳工作温升（°C）                                                                   >10000
               Housing Operating Temperature Rise (°C)
                                   噪音（dB）
                                    Noise (dB)
                                    寿命（h）
                                   Lifetime (h)
```

---

**PDF page 22**

###### 表 1-5 PHU 关节参数表 D

Table 1-5 PHU Joint Parameter Table D

### **PHU-F系列关节规格书 PHU-F Series Joint Specification**

||**序号**<br>**No.**|**1**<br>**2**|**3**<br>**4**|**5**<br>**6**<br>**7**|**8**|**9**|**10**|
|---|---|---|---|---|---|---|---|
||**模组型号**<br>**Model**|**PHU-14H-70-F**|**PHU-17H-80-F**|**PHU-20H-90-F**|**P**|**HU-25H-110-**|**F**|
||**减速器方式**<br>**Reducer Type**<br>|谐波<br>Harmonic|谐波<br>Harmonic|谐波<br>Harmonic||谐波<br>Harmonic||
||**内部电机额定输出功率（W）**<br>**Internal Motor Rated Output Power (W)**|105|251|267||586||
||**内部电机额定扭矩（N.m）**<br>**Internal Motor Rated Torque (N.m)**|0.25|0.6|0.85||1.6||
||**内部电机峰值扭矩（N.m）**<br>**Internal Motor Peak Torque (N.m)**|0.75|1.8|2.55||4.8||
||**减速比**<br>**Reduction Ratio**|50<br>100|50<br>100|80<br>100<br>120|80|100|120|
||**关节额定输出功率（W）-寿命约束**<br>**Joint Rated Output Power (W)- Life Constraint**|28<br>20|83<br>63|110<br>105<br>87|204|176|147|
||**输入2000rpm时额定扭矩（N.m）**<br>**Rated Torque at Input 2000 rpm (N.m)**|6.6<br>9.6|19.8<br>30|42<br>50<br>50|78|84|84|
||**输出端平均负载扭矩（N.m）**<br>**Average Load Torque at Output (N.m)**|8.6<br>13.5|32<br>49|58<br>61<br>61|107|133|133|
||**输出端启停峰值扭矩（N.m）**<br>**Stop Peak Torque at Output (N.m)**|23<br>34|42<br>66|91<br>102<br>108|169|194|207|
||**输出端瞬间容许外部最大扭矩（N.m）**<br>**Instantaneous Maximum Allowable External**<br>**Torque at Output(N.m)**|43<br>66|86<br>134|158<br>182<br>182|315|351|376|
||**背隙（Arcsec）**<br>**Backlash (Arcsec)**|≤20<br>≤20|≤20<br>≤20|≤20<br>≤20<br>≤20|≤20|≤20|≤20|
||**输出端额定转速（rpm）-寿命约束**<br>**Rated Speed at Output (rpm) - Life Constraint**|40<br>20|40<br>20|25<br>20<br>17|25|20|17|
|**结构**<br>**Structure**|**输出端峰值转速（rpm）**<br>**Output Peak Speed (rpm)**|90<br>45|88<br>44|38<br>31<br>25|44|36|30|
||**是否抱闸（B/N）**<br>**With Brake? (B/N)**|B/N|B/N|B/N||B/N||
||**尺寸（外径x轴向）（mm）**<br>**Dimensions - Ø Dia. x Axial (mm)**|Φ70 x 84|Φ80 x 86|Φ90 x 94||Φ110 x 106||
||**重量（Kg）（B/N）**<br>**Weight (Kg) (B/N)**|1.02 / 0.94|1.39 / 1.28|1.95  / 1.79||3.14 / 2.95||
||**中空直径（mm）**<br>**Hollow Diameter (mm)**|9|10|13||13||
||**壳体外观（工艺颜色）**<br>**Housing Appearance (Finish/Color)**||Blac|黑色阳极氧化（不喷沙）<br>k Anodized(Non-Sandblasting)||||
||**减速器外观（工艺颜色）**<br>**Reducer Appearance (Finish/Color)**|||外圈发黑<br>Outer RingBlackened||||
||**输出端径向（动/静）允许载荷（N）**<br>**Output Radial Load (N) (Dynamic/Static)**|1626|2176|2642||3535||
||**输出端轴向（动/静）允许载荷（N）**<br>**Output Axial Load (N) (Dynamic/Static)**|1626|2176|2642||3535||
||**输出端允许负载弯矩（N.m）**<br>**Allowable Output Tilting Moment (N.m)**|41|64|91||156||
||**减速器扭转刚性（N.m/rad）**<br>**Reducer Torsional Stiffness (N.m/rad)**|4600<br>6000|10700<br>13000|23000||46000||
||**减速器输入端转动惯量（Kg.mm2）**<br>**Reducer Input Moment of Inertia (Kg.mm²)**|36.733<br>36.733|85.734<br>85.734|137.378<br>137.378<br>137.378|251.975|251.975|251.975|
||**折算关节输出端转动惯量（Kg.mm2）**<br>**Converted Joint Output Moment of Inertia**<br>**(Kg.mm²)**|91833<br>367330|214335<br>857340|879219<br>1373780<br>1978243|1612640|2519750|3628440|
||**力矩传感器量程（N.m）**<br>**Torque Sensor Range (N.m)**|35|70|110||220||
||**力矩传感器扭矩准度（%F.S）**<br>**Torque Sensor Accuracy​ (%F.S)**|||≤±0.5||||
||**力矩传感器扭矩精度（%F.S）**<br>**Torque Sensor Precision​ (%F.S)**|||≤±0.5||||
|**力控**|**力矩传感器分辨率（%F.S）**<br>**Torque Sensor Resolution (%F.S.)**|||0.1||||
|**Force Control**|**力矩传感器极限过载（%F.S）**<br>**Torque Sensor Overload Limit (%F.S.)**|||300||||
||**力矩传感器采样频率（KHZ）-数字量**<br>**Torque Sensor Sampling Frequency (kHz) – Digita**|**l**||8||||
||**力控闭环带宽（HZ）**<br>**Force Control Closed-loop Bandwidth (Hz)**|||30||||
||**阻抗控制频率（KHZ）**<br>**Impedance Control Frequency (kHz)**|||1||||
||**额定工作电压（VDC）**<br>**Rated Operating Voltage (VDC)**|||48||||
||**工作电压范围（VDC）**<br>**Operating Voltage Range (VDC)**|||24~48||||
|**硬件**<br>**Hardware**|**驱动器**<br>**Driver**|||内置<br>Built-in||||
||**编码器/位数（bit）**<br>**Encoder / Resolution (bit)**||双绝<br>Dual Absolute /|对/电机端19Bit&减速器端19Bit<br>19-Bit at Motor End & 19-Bit at Reduce|r End|||
||**驱动器接口（端子型号见说明）**<br>**Driver Interface**||Power (DC in DC out)、|CAN FD (In, Out)、EtherCAT (In, Out)、|STO（1、2|）||
||**通讯协议（详见通信说明）**<br>**Communication Protocol**|||EtherCAT  / CANopen||||
|**软件**<br>**Software**|**控制模式**|轮廓位置模式(PP)、轮廓<br>(PP) Profile Velocity Mo|速度模式(PV)、轮廓转矩<br>e (PV) Profile Torque M|模式(PT)、循环同步位置模式(CSP)、力<br>ode (PT) Cyclic Synchronous Position|控模式(CSF<br>Mode (CSP)|)等Profile Po<br>Force Contr|sition Mode<br>ol Mode|
||**Control Modes**|,<br>(CSF) etc|,|,||,||
||**工作环境温度（°C）**<br>**Operating Ambient Temperature (°C)**|, .||-10~60||||
|**可靠性与寿命**<br>|**外壳工作温升（°C）**<br>**Housing Operating Temperature Rise (°C)**|||≤60||||
|**Reliability &**<br>**Lifetime**|**噪音（dB）**<br>**Noise (dB)**|||≤60||||
||**寿命（h）**<br>**Lifetime (h)**|||>10000||||

The same page, laid out as printed:

```text
                                                                 表 1-5 PHU 关节参数表 D
                                                          Table 1-5 PHU Joint Parameter Table D
                                                                           PHU-F系列关节规格书
                                                                     PHU-F Series Joint Specification
                               序号                              1                2    3                4   5           6                     7  8        9              10
                               No.
                                                               PHU-14H-70-F          PHU-17H-80-F              PHU-20H-90-F                             PHU-25H-110-F
                            模组型号
                             Model                                   谐波                    谐波                        谐波                                        谐波
                                                                 Harm onic             Harm onic                 Harm onic                                 Harm onic
                                        减速器方式
                                       Reducer Type                   105                   251                       267                                       586
                             内部电机额定输出功率（W）                             0.25                  0.6                      0.85                              1.6
                    Internal Motor Rated Output Power (W)
                                                                       0.75                  1.8                      2.55                              4.8
                              内部电机额定扭矩（N.m）
                        Internal Motor Rated Torque (N.m)      50            100     50            100    80          100     120              80       100            120
                              内部电机峰值扭矩（N.m）                    28             20     83            63     110         105     87               204      176            147
                        Internal Motor Peak Torque (N.m)
                                                               6.6            9.6    19.8          30     42          50      50               78       84             84
                                           减速比
                                     Reduction Ratio           8.6           13.5    32            49     58          61      61               107      133            133
                         关节额定输出功率（W）-寿命约束                      23             34     42            66     91          102     108              169      194            207
                Joint Rated Output Power (W)- Life Constraint
                                                               43             66     86            134    158         182     182              315      351            376
                         输入2000rpm时额定扭矩（N.m）
                     Rated Torque at Input 2000 rpm (N.m)      ≤20           ≤20     ≤20           ≤20    ≤20         ≤20     ≤20              ≤20          ≤20        ≤20
                                                                                                                                                25           20         17
                             输出端平均负载扭矩（N.m）                    40             20     40            20     25          20      17                44           36         30
                      Average Load Torque at Output (N.m)                                                                                                    B/N
      结构                                                       90             45     88            44     38          31      25                        Φ110 x 106
   Structure                 输出端启停峰值扭矩（N.m）                                                                                                             3.14 / 2.95
                        Stop Peak Torque at Output (N.m)               B/N                   B/N                      B/N                                     13
      力控
Force Control         输出端瞬间容许外部最大扭矩（N.m）                            Φ70 x 84             Φ80 x 86                   Φ90 x 94
                 Instantaneous Maximum Allowable External
      硬件                                                           1.02 / 0.94           1.39 / 1.28           1.95 / 1.79
   Hardware                    Torque at Output (N.m)
                                                                       9                      10                                        13
      软件                             背隙（Arcsec）                                              2176
   Software                         Backlash (Arcsec)                  1626                                     黑色阳极氧化（不喷沙）                               3535
可靠性与寿命                                                                                                   Black Anodized (Non-Sandblasting)                3535
 Reliability &           输出端额定转速（rpm）-寿命约束                                                                                                                 156
    Lifetime    Rated Speed at Output (rpm) - Life Constraint                                                              外圈发黑                          46000
                                                                                                                  Outer Ring Blackened                  251.975
                                输出端峰值转速（rpm）
                              Output Peak Speed (rpm)                                                                                 2642
                                    是否抱闸（B/N）                          1626                  2176                     2642
                                    With Brake? (B/N)
                                                                       41                    64                       91
                             尺寸（外径x轴向）（mm）
                         Dimensions - Ø Dia. x Axial (mm)      4600          6000    10700         13000            23000
                                  重量（Kg）（B/N）                  36.733        36.733  85.734        85.734 137.378 137.378 137.378              251.975                 251.975
                                    Weight (Kg) (B/N)
                                                               91833 367330          214335 857340 879219 1373780 1978243 1612640 2519750 3628440
                                    中空直径（mm）
                                Hollow Diameter (mm)                   35                    70                       110                               220
                                 壳体外观（工艺颜色）                                                                    ≤±0.5
                        Housing Appearance (Finish/Color)
                                                                                                               ≤±0.5
                                减速器外观（工艺颜色）
                        Reducer Appearance (Finish/Color)                                                      0.1
                       输出端径向（动/静）允许载荷（N）                                                                       300
                    Output Radial Load (N) (Dynamic/Static)
                        输出端轴向（动/静）允许载荷（N）
                     Output Axial Load (N) (Dynamic/Static)
                             输出端允许负载弯矩（N.m）
                    Allowable Output Tilting Moment (N.m)
                             减速器扭转刚性（N.m/rad）
                      Reducer Torsional Stiffness (N.m/rad)
                        减速器输入端转动惯量（Kg.mm2）
                  Reducer Input Moment of Inertia (Kg.mm²)
                       折算关节输出端转动惯量（Kg.mm2）
                  Converted Joint Output Moment of Inertia
                                          (Kg.mm²)
                                力矩传感器量程（N.m）
                             Torque Sensor Range (N.m)
                             力矩传感器扭矩准度（%F.S）
                           Torque Sensor Accuracy​ (%F.S)
                             力矩传感器扭矩精度（%F.S）
                           Torque Sensor Precision​ (%F.S)
                              力矩传感器分辨率（%F.S）
                          Torque Sensor Resolution (%F.S.)
                             力矩传感器极限过载（%F.S）
                       Torque Sensor Overload Limit (%F.S.)
                力矩传感器采样频率（KHZ）-数字量 Torque Sensor Sampling Frequency (kHz) – Digital 8
                               力控闭环带宽（HZ）                                                                                                         30
                Force Control Closed-loop Bandwidth (Hz)
                                                                                                                                                   1
                              阻抗控制频率（KHZ）
                    Impedance Control Frequency (kHz)                                                                                             48
                              额定工作电压（VDC）                                                                                                      24~48
                        Rated Operating Voltage (VDC)                                                                                            内置
                                                                                                                                               Built-in
                              工作电压范围（VDC）                                                                                  双绝对 / 电机端19Bit&减速器端19Bit
                       Operating Voltage Range (VDC)                                                       Dual Absolute / 19-Bit at Motor End & 19-Bit at Reducer End
                                                                                               Power (DC in DC out)、CAN FD (In, Out)、 EtherCAT (In, Out)、STO（1、2）
                                         驱动器
                                         Driver                                                                                      EtherCAT / CANopen
                                                               轮廓位置模式(PP)、轮廓速度模式(PV)、轮廓转矩模式(PT)、循环同步位置模式(CSP)、力控模式(CSF)等Profile Position Mode
                                编码器/位数（bit）                    (PP), Profile Velocity Mode (PV), Profile Torque Mode (PT), Cyclic Synchronous Pos ition Mode (CSP), Force Control Mode
                           Encoder / Resolution (bit)          (CSF), etc.
                        驱动器接口（端子型号见说明）                                                                                                         -10~60
                                   Driver Interface
                                                                                                                                                 ≤60
                           通讯协议（详见通信说明）
                            Communication Protocol                                                                                               ≤60
                                       控制模式                                                                                                    >10000
                                   Control Modes
                                工作环境温度（°C）
                   Operating Ambient Temperature (°C)
                                外壳工作温升（°C）
                Housing Operating Temperature Rise (°C)
                                     噪音（dB）
                                      Noise (dB)
                                      寿命（h）
                                     Lifetime (h)
```

---

**PDF page 23**

###### 表 1-6 RHU 关节参数表 A

Table 1-6 RHU Joint Parameter Table A

||||**RHU**|**RHU**<br>**Seri**|**系列关节规格**<br>**es Joint Speci**|**书A**<br>**fica**|**tion A**||
|---|---|---|---|---|---|---|---|---|
||**序号**<br>**No.**|**1**|**2**|**3**|**4**<br>**5**<br>**6**|**7**|**8**|**9**|
||**模组型号**<br>**Model**||**RHU-14L-52**||**RHU-17L-60**||**RHU-20L-70**||
||**减速器方式**<br>**Reducer Type**||谐波<br>Harmonic||谐波<br>Harmonic||谐波<br>Harmonic||
||**内部电机额定输出功率（W）**<br>**Internal Motor Rated Output Power (W)**||46||121||180||
||**内部电机额定扭矩（N.m）**<br>**Internal Motor Rated Torque (N.m)**||0.11||0.32||0.49||
||**内部电机峰值扭矩（N.m）**<br>**Internal Motor Peak Torque (N.m)**||0.33||0.96||1.48||
||**减速比**<br>**Reduction Ratio**|50|80|100|50<br>80<br>100|50|80|100|
||**关节额定输出功率（W）-寿命约束**<br>**Joint Rated Output Power (W)- Life Constraint**|15|14|11|46<br>39<br>34|71|63|59|
||**输入2000rpm时额定扭矩（N.m）**<br>**Rated Torque at Input 2000 rpm (N.m)**|3.7|5.4|5.4|11<br>15<br>16|17|24|28|
||**输出端平均负载扭矩（N.m）**<br>**Average Load Torque at Output (N.m)**|4.8|7.7|7.7|18<br>19<br>27|24|33|34|
||**输出端启停峰值扭矩（N.m）**<br>**Stop Peak Torque at Output (N.m)**|12|16|19|23<br>29<br>37|39|51|57|
||**输出端瞬间容许外部最大扭矩（N.m）**<br>**Instantaneous Maximum Allowable External**<br>**Torque at Output (N.m)**|24|35|35|48<br>61<br>71|69|89|95|
||**背隙（Arcsec）**<br>**Backlash (Arcsec)**|≤20|≤20|≤20|≤20<br>≤20<br>≤20|≤20|≤20|≤20|
||**输出端额定转速（rpm）-寿命约束**<br>**Rated Speed at Output (rpm) - Life Constraint**|40|25|20|40<br>25<br>20|40|25|20|
|**结构**<br>**Structure**|**输出端峰值转速（rpm）**<br>**Output Peak Speed (rpm)**|99|62.5|50|79<br>50<br>40|79|50|40|
||**是否抱闸（B/N）**<br>**With Brake? (B/N)**||B/N||B/N||B/N||
||**尺寸（外径x轴向）（mm）**<br>**Dimensions - Ø Dia. x Axial (mm)**||Ф52 x 61.1||Ф60 x 66||Ф70 x 68||
||**重量（Kg）（B/N）**<br>**Weight (Kg) (B/N)**||0.397 / 0.382||0.538 / 0.521||0.832 / 0.811||
||**中空直径（mm）**<br>**Hollow Diameter (mm)**||8||10||13||
||**壳体外观（工艺颜色）**<br>**Housing Appearance (Finish/Color)**||||黑色阳极氧化（不喷沙）<br>Black Anodized (Non-Sandblasting)||||
||**减速器外观（工艺颜色）**<br>**Reducer Appearance (Finish/Color)**||||外圈发黑<br>Outer Ring Blackened||||
||**输出端径向（动/静）允许载荷（N）**<br>**Output Radial Load (N) (Dynamic/Static)**||1050||1300||1500||
||**输出端轴向（动/静）允许载荷（N）**<br>**Output Axial Load (N) (Dynamic/Static)**||1050||1300||1500||
||**输出端允许负载弯矩（N.m）**<br>**Allowable Output Tilting Moment (N.m)**||35||50||72||
||**减速器扭转刚性（N.m/rad）**<br>**Reducer Torsional Stiffness (N.m/rad)**||5000||5000||7080||
||**减速器输入端转动惯量（Kg.mm2）**<br>**Reducer Input Moment of Inertia (Kg.mm²)**|7.71|7.71|7.71|16.84<br>16.84<br>16.84|33.42|33.42|33.42|
||**折算关节输出端转动惯量（Kg.mm2）**<br>**Converted Joint Output Moment of Inertia**<br>**(Kg.mm²)**|19275|49344|77100|42100<br>107776<br>168400|83550|213888|334200|
||**额定工作电压（VDC）**<br>**Rated Operating Voltage (VDC)**||||48||||
||**工作电压范围（VDC）**<br>**Operating Voltage Range (VDC)**||||24~48||||
|**硬件**<br>**Hardware**|**驱动器**<br>**Driver**||||内置<br>Built-in||||
||**编码器/位数（bit）**<br>**Encoder / Resolution (bit)**|||Dual Ab|双绝对/电机端17Bit&减速器端19Bit<br>solute / 17-Bit at Motor End & 19-Bit at Redu|cer End|||
||**驱动器接口（端子型号见说明）**<br>**Driver Interface**||Po|wer (DC in D|C out)、CAN FD (In, Out)、EtherCAT (In, Out|)、STO（1、|2）||
||<br>**通讯协议（详见通信说明）**<br>**Communication Protocol**||||EtherCAT  / CANopen||||
|**软件**<br>**Software**|**控制模式**|轮廓位置模<br>Profile Pos|式(PP)、轮廓速度<br>ition (PP) Profile|模式(PV)、轮<br>Velocity (PV)|廓转矩模式(PT)、循环同步位置模式(CSP)、循<br>rofile Torque (PT) Cyclic Synchronous Posi|环同步速度<br>tion (CSP) C|模式(CSV)等<br>yclic Synchrono|s Velocity|
||**Control Modes**|<br>(CSV) etc|,|,|,|,|||
||**工作环境温度（°C）**<br>**Operating Ambient Temperature (°C)**|, .|||-20~60||||
|**可靠性与寿命**<br>**Reliabilit &**|**外壳工作温升（°C）**<br>**Housing Operating Temperature Rise (°C)**||||≤60||||
|**y**<br>**Lifetime**|**噪音（dB）**<br>**Noise (dB)**||||≤60||||
||**寿命（h）**<br>**Lifetime (h)**||||>8000||||

The same page, laid out as printed:

```text
                                                                表 1-6 RHU 关节参数表 A
                                                         Table 1-6 RHU Joint Parameter Table A
                                                                       RHU系列关节规格书A
                                                                RHU Series Joint Specification A
               序号                                        1      2              3      4       5                   6      7                      8         9
               No.
                        模组型号                                    RHU-14L-52                    RHU-17L-60                         RHU-20L-70
                          Model
                                                                     谐波                            谐波                                 谐波
                                   减速器方式                         Harm onic                     Harm onic                          Harm onic
                                 Reducer Type
                                                                      46                           121                                180
                       内部电机额定输出功率（W）
               Internal Motor Rated Output Power (W)
                     内部电机额定扭矩（N.m）                              0.11                          0.32                                              0.49
               Internal Motor Rated Torque (N.m)
                    内部电机峰值扭矩（N.m）                               0.33                          0.96                                              1.48
               Internal Motor Peak Torque (N.m)
                     减速比                                 50     80             100    50      80                  100    50                     80        100
               Reduction Ratio
               关节额定输出功率（W）-寿命约束 Joint Rated Output Power (W)- Life Constraint 15 14 11 46 39 34 71 63 59
               输入2000rpm时额定扭矩（N.m） Rated Torque at Input 2000 rpm (N.m) 3.7 5.4 5.4 11 15 16 17 24 28
               输出端平均负载扭矩（N.m） Average Load Torque at Output (N.m) 4.8 7.7 7.7 18 19 27 24 33 34
                          输出端启停峰值扭矩（N.m）                  12     16             19     23      29                  37     39                     51        57
                     Stop Peak Torque at Output (N.m)     24     35             35     48      61                  71     69                     89        95
                                                         ≤20    ≤20            ≤20    ≤20     ≤20                 ≤20    ≤20                    ≤20       ≤20
                    输出端瞬间容许外部最大扭矩（N.m）
               Instantaneous Maximum Allowable External
                            Torque at Output (N.m)
                                  背隙（Arcsec）
                                 Backlash (Arcsec)
               输出端额定转速（rpm）-寿命约束 Rated Speed at Output (rpm) - Life Constraint 40 25 20 40 25 20 40 25 20
      结构        输出端峰值转速（rpm）                             99     62.5           50     79      50                  40     79                     50        40
  Structure    Output Peak Speed (rpm)
      硬件       是否抱闸（B/N） B/N B/N B/N
  Hardware     With Brake? (B/N)
      软件           尺寸（外径x轴向）（mm）                                Ф52 x 61.1                    Ф60 x 66                                          Ф70 x 68
   Software    Dimensions - Ø Dia. x Axial (mm)
可靠性与寿命
Reliability &  重量（Kg）（B/N）                                      0.397 / 0.382                 0.538 / 0.521                      0.832 / 0.811
   Lifetime     Weight (Kg) (B/N)
                               中空直径（mm）                           8                                         10                                   13
                           Hollow Diameter (mm)                 1050                                                                            1500
                                                                                             黑色阳极氧化（不喷沙）
                            壳体外观（工艺颜色）                                                Black Anodized (Non-Sandblasting)
                  Housing Appearance (Finish/Color)
                                                                                                        外圈发黑
                          减速器外观（工艺颜色）                                                          Outer Ring Blackened
                  Reducer Appearance (Finish/Color)
                                                                                                          1300
                  输出端径向（动/静）允许载荷（N）
               Output Radial Load (N) (Dynamic/Static)
                  输出端轴向（动/静）允许载荷（N）                             1050                          1300                                              1500
               Output Axial Load (N) (Dynamic/Static)
                      输出端允许负载弯矩（N.m） 35 50 72
               Allowable Output Tilting Moment (N.m)
                     减速器扭转刚性（N.m/rad）                           5000                          5000                                              7080
               Reducer Torsional Stiffness (N.m/rad)
                     减速器输入端转动惯量（Kg.mm2）                   7.71   7.71           7.71   16.84   16.84          16.84       33.42                  33.42     33.42
               Reducer Input Moment of Inertia (Kg.mm²)  19275  49344          77100  42100   107776         168400      83550                  213888    334200
                   折算关节输出端转动惯量（Kg.mm2）
               Converted Joint Output Moment of Inertia
                                      (Kg.mm²)
                    额定工作电压（VDC） 48
               Rated Operating Voltage (VDC)
                     工作电压范围（VDC）                                                                                       24~48
               Operating Voltage Range (VDC)
                                                                                                                        内置
                                驱动器                                                                                    Built-in
                                Driver                                                             双绝对 / 电机端17Bit&减速器端19Bit
                                                                                   Dual Absolute / 17-Bit at Motor End & 19-Bit at Reducer End
                       编码器/位数（bit）
                  Encoder / Resolution (bit)                           Power (DC in DC out)、CAN FD (In, Out)、 EtherCAT (In, Out)、STO（1、2）
               驱动器接口（端子型号见说明）
                          Driver Interface
               通讯协议（详见通信说明）                                                                   EtherCAT / CANopen
               Communication Protocol
                   控制模式                                  轮廓位置模式(PP)、轮廓速度模式(PV)、轮廓转矩模式(PT)、循环同步位置模式(CSP)、循环同步速度模式(CSV)等
               Control Modes                             Profile Position (PP), Profile Velocity (PV), Profile Torque (PT), Cyclic Synchronous Position (CSP), Cyclic Synchronous Velocity
                                                         (CSV), etc.
                           工作环境温度（°C）                                                         -20~60
               Operating Ambient Temperature (°C)
                              外壳工作温升（°C）                                                      ≤60
               Housing Operating Temperature Rise (°C)
                    噪音（dB）                                                                    ≤60
                    Noise (dB)
                    寿命（h）                                                                     >8000
                    Lifetime (h)
```

---

**PDF page 24**

###### 表 1-7 RHU 关节参数表 B

Table 1-7 RHU Joint Parameter Table B

|||**RH**|**RH**<br>**U Seri**|**U系列**<br>**es J**|**关节规格**<br>**oint Specifi**|**书B**<br>**cation B**|
|---|---|---|---|---|---|---|
||**序号**<br>**No.**|**10**|**11**|**12**|**13**<br>**14**|**15**<br>**16**|
||**模组型号**<br>**Model**||**RHU-25L-80**||**RHU-32H-120**|**RHU-40H-130**|
||**减速器方式**<br>**Reducer Type**||谐波<br>Harmonic||谐波<br>Harmonic|谐波<br>Harmonic|
||**内部电机额定输出功率（W）**<br>**Internal Motor Rated Output Power (W)**||381||471|879|
||**内部电机额定扭矩（N.m）**<br>**Internal Motor Rated Torque (N.m)**||1.04||1.8|3.6|
||**内部电机峰值扭矩（N.m）**<br>**Internal Motor Peak Torque (N.m)**||3.12||4.5|10.8|
||**减速比**<br>**Reduction Ratio**|50|80|100|120<br>160|120<br>160|
||**关节额定输出功率（W）-寿命约束**<br>**Joint Rated Output Power (W)- Life Constraint**|113|115|98|216<br>221|433<br>475|
||**输入2000rpm时额定扭矩（N.m）**<br>**Rated Torque at Input 2000 rpm (N.m)**|27|44|47|124<br>169|248<br>363|
||**输出端平均负载扭矩（N.m）**<br>**Average Load Torque at Output (N.m)**|38|60|75|197<br>267|448<br>557|
||**输出端启停峰值扭矩（N.m）**<br>**Stop Peak Torque at Output (N.m)**|69|96|110|270<br>459|648<br>800|
||**输出端瞬间容许外部最大扭矩（N.m）**<br>**Instantaneous Maximum Allowable External Torque**<br>**at Output (N.m)**|127|179|184|848<br>848|1458<br>1458|
||**背隙（Arcsec）**<br>**Backlash (Arcsec)**|≤20|≤20|≤20|≤20<br>≤20|≤20<br>≤20|
||**输出端额定转速（rpm）-寿命约束**<br>**Rated Speed at Output (rpm) - Life Constraint**|40|25|20|17<br>12.5|17<br>12.5|
|**结构**<br>**Structure**|**输出端峰值转速（rpm）**<br>**Output Peak Speed (rpm)**|79|50|40|22<br>16.25|22<br>16.25|
||**是否抱闸（B/N）**<br>**With Brake? (B/N)**||B/N||B/N|B/N|
||**尺寸（外径x轴向）（mm）**<br>**Dimensions - Ø Dia. x Axial (mm)**||Ф80*80.5||Ф120*126|Ф130*136|
||**重量（Kg）（B/N）**<br>**Weight (Kg) (B/N)**||1.294/1.266||4.36/4.08|6.15/5.82|
||**中空直径（mm）**<br>**Hollow Diameter (mm)**||18||22|22|
||**壳体外观（工艺颜色）**<br>**Housing Appearance (Finish/Color)**|||黑<br>Black An|色阳极氧化（不喷沙）<br>odized (Non-Sandblasting)||
||**减速器外观（工艺颜色）**<br>**Reducer Appearance (Finish/Color)**|||O|外圈发黑<br>uter Ring Blackened||
||**输出端径向（动/静）允许载荷（N）**<br>**Output Radial Load (N) (Dynamic/Static)**||1500||3300|4260|
||**输出端轴向（动/静）允许载荷（N）**<br>**Output Axial Load (N) (Dynamic/Static)**||1500||3300|4260|
||**输出端允许负载弯矩（N.m）**<br>**Allowable Output Tilting Moment (N.m)**||85||313|450|
||**减速器扭转刚性（N.m/rad）**<br>**Reducer Torsional Stiffness (N.m/rad)**||12700||99000|186000|
||**减速器输入端转动惯量（Kg.mm2）**<br>**Reducer Input Moment of Inertia (Kg.mm²)**|75.95|75.95|75.95|397<br>397|961<br>961|
||**折算关节输出端转动惯量（Kg.mm2）**<br>**Converted Joint Output Moment of Inertia (Kg.mm²)**|<br>189875|486080|759500|5716800<br>10163200|13838400<br>24601600|
||**额定工作电压（VDC）**<br>**Rated Operating Voltage (VDC)**||||48||
||**工作电压范围（VDC）**<br>**Operating Voltage Range (VDC)**||||24~48||
|**硬件**<br>**Hardware**|**驱动器**<br>**Driver**||||内置<br>Built-in||
||**编码器/位数（bit）**<br>**Encoder / Resolution (bit)**||Dual|双绝对/<br>Absolute / 17-B|电机端17Bit&减速器端19Bit<br>it at Motor End & 19-Bit at Reducer E|nd|
||**驱动器接口（端子型号见说明）**<br>**Driver Interface**||Power (DC in|DC out)、CAN|FD (In, Out)、EtherCAT (In, Out)、S|TO（1、2）|
||**通讯协议（详见通信说明）**<br>**Communication Protocol**|||E|therCAT  / CANopen||
|**软件**<br>**Software**|**控制模式**|轮廓位置模式(P<br>Pfil Piti|P)、轮廓速度模式(PV<br>PP Pfil Vlit|)、轮廓转矩模<br>PV Pfil T|式(PT)、循环同步位置模式(CSP)、循<br>PT Cli Sh Pi|环同步速度模式(CSV)等<br>i CSP Cli Sh|
||**Control Modes**|roe oson<br>Velocity (CSV),|(), roe eocy<br>etc.|), roe o|que (), ycc yncronous os|on (), ycc yncronous|
||**工作环境温度（°C）**<br>**Operating Ambient Temperature (°C)**||||-20~60||
|**可靠性与寿命**<br>**Reliabilit &**|**外壳工作温升（°C）**<br>**Housing Operating Temperature Rise (°C)**||||≤60||
|**y**<br>**Lifetime**|**噪音（dB）**<br>**Noise (dB)**||||≤60||
||**寿命（h）**<br>**Lifetime (h)**||||>8000||

The same page, laid out as printed:

```text
                                                               表 1-7 RHU 关节参数表 B
                                                        Table 1-7 RHU Joint Parameter Table B
                                                                         RHU系列关节规格书B
                                                                  RHU Series Joint Specification B
               序号                                                 10      11           12      13                 14                             15                16
               No.
                      模组型号                                                RHU-25L-80               RHU-32H-120                                       RHU-40H-130
                        Model
                                                                               谐波                        谐波                                                谐波
                                   减速器方式                                   Harm onic                 Harm onic                                         Harm onic
                                 Reducer Type
                                                                               381                       471                                               879
                       内部电机额定输出功率（W）
               Internal Motor Rated Output Power (W)
                     内部电机额定扭矩（N.m）                                        1.04                          1.8                                                3.6
               Internal Motor Rated Torque (N.m)
                    内部电机峰值扭矩（N.m）                                         3.12                          4.5                                                10.8
               Internal Motor Peak Torque (N.m)
                          减速比                                     50      80           100     120                160                            120               160
                    Reduction Ratio
               关节额定输出功率（W）-寿命约束 Joint Rated Output Power (W)- Life Constraint 113 115 98 216 221 433 475
               输入2000rpm时额定扭矩（N.m） Rated Torque at Input 2000 rpm (N.m) 27 44 47 124 169 248 363
               输出端平均负载扭矩（N.m） Average Load Torque at Output (N.m) 38 60 75 197 267 448 557
                               输出端启停峰值扭矩（N.m）                      69      96          110     270                459                             648               800
                           Stop Peak Torque at Output (N.m)       127     179          184     848                848                            1458              1458
                                                                  ≤20     ≤20          ≤20     ≤20                ≤20                            ≤20               ≤20
                         输出端瞬间容许外部最大扭矩（N.m）
               Instantaneous Maximum Allowable External Torque
                                       at Output (N.m)
                                        背隙（Arcsec）
                                       Backlash (Arcsec)
               输出端额定转速（rpm）-寿命约束 Rated Speed at Output (rpm) - Life Constraint 40 25 20 17 12.5 17 12.5
      结构        输出端峰值转速（rpm）                                      79      50           40      22                 16.25                          22                16.25
  Structure    Output Peak Speed (rpm)
      硬件       是否抱闸（B/N） B/N                                                                            B/N                                                B/N
  Hardware     With Brake? (B/N)
      软件           尺寸（外径x轴向）（mm）                                          Ф80*80.5                     Ф120*126                                        Ф130*136
   Software    Dimensions - Ø Dia. x Axial (mm)
可靠性与寿命
Reliability &  重量（Kg）（B/N）                                                1.294/1.266                  4.36/4.08                                       6.15/5.82
   Lifetime     Weight (Kg) (B/N)
                               中空直径（mm）                                    18                                            22                                 22
                           Hollow Diameter (mm)                           1500                                                                             4260
                                                                                              黑色阳极氧化（不喷沙）
                            壳体外观（工艺颜色）                                                 Black Anodized (Non-Sandblasting)
                  Housing Appearance (Finish/Color)
                                                                                                         外圈发黑
                          减速器外观（工艺颜色）                                                           Outer Ring Blackened
                  Reducer Appearance (Finish/Color)
                                                                                                                        3300
                  输出端径向（动/静）允许载荷（N）
               Output Radial Load (N) (Dynamic/Static)
                  输出端轴向（动/静）允许载荷（N）                                       1500                          3300                                               4260
               Output Axial Load (N) (Dynamic/Static)
                      输出端允许负载弯矩（N.m） 85                                                                 313                                                450
               Allowable Output Tilting Moment (N.m)
                     减速器扭转刚性（N.m/rad）                                     12700                         99000                                              186000
               Reducer Torsional Stiffness (N.m/rad)
               减速器输入端转动惯量（Kg.mm2） Reducer Input Moment of Inertia (Kg.mm²) 75.95 75.95 75.95 397 397 961 961
                          折算关节输出端转动惯量（Kg.mm2）                     189875  486080       759500  5716800         10163200                          13838400        24601600
               Converted Joint Output Moment of Inertia (Kg.mm²)
                    额定工作电压（VDC） 48
               Rated Operating Voltage (VDC)
                     工作电压范围（VDC）                                                                                        24~48
               Operating Voltage Range (VDC)
                                                                                                                         内置
                                驱动器                                                                                     Built-in
                                Driver
                                                                                                    双绝对 / 电机端17Bit&减速器端19Bit
                       编码器/位数（bit）                                                  Dual Absolute / 17-Bit at Motor End & 19-Bit at Reducer End
                  Encoder / Resolution (bit)
               驱动器接口（端子型号见说明）                                             Power (DC in DC out)、CAN FD (In, Out)、 EtherCAT (In, Out)、STO（1、2）
                         Driver Interface
               通讯协议（详见通信说明）                                                                                                           EtherCAT / CANopen
               Communication Protocol
                                                                  轮廓位置模式(PP)、轮廓速度模式(PV)、轮廓转矩模式(PT)、循环同步位置模式(CSP)、循环同步速度模式(CSV)等
                           控制模式                                   Profile Position (PP), Profile Velocity (PV), Profile Torque (PT), Cyclic Synchronous Position (CSP), Cyclic Synchronous
                      Control Modes                               Velocity (CSV), etc.
                           工作环境温度（°C）                                                          -20~60
               Operating Ambient Temperature (°C)
                              外壳工作温升（°C）                                                       ≤60
               Housing Operating Temperature Rise (°C)
                    噪音（dB）                                                                     ≤60
                    Noise (dB)
                    寿命（h）                                                                      >8000
                    Lifetime (h)
```

---

**PDF page 25**

表 1-8 RHU 关节参数表 C

Table 1-8 RHU Joint Parameter Table C

||||**RH**|**U-**|**RHU-F**<br>**F Serie**|**系列关节**<br>**s Joint**|**规**<br>**Spec**|**格书**<br>**ific**|**ati**|**on**||
|---|---|---|---|---|---|---|---|---|---|---|---|
||**序号**|||||||||||
||**No.**|**1**|**2**|**3**|**4**<br>**5**|**6**<br>**7**|**8**|**9**|**10**|**11**|**12**|
||**模组型号**<br>**Model**||**RHU-14L-52-F**||**RHU-17L-60-**|**F**<br>**R**|**HU-20L-70-F**|||**RHU-25L-80-F**||
||**减速器方式**<br>**Reducer Type**||谐波<br>Harmonic||谐波<br>Harmonic||谐波<br>Harmonic|||谐波<br>Harmonic||
||**内部电机额定输出功率（W）**<br>**Internal Motor Rated Output Power (W)**||46||121||180|||381||
||**内部电机额定扭矩（N.m）**<br>**Internal Motor Rated Torque (N.m)**||0.11||0.32||0.49|||1.04||
||**内部电机峰值扭矩（N.m）**<br>**Internal Motor Peak Torque (N.m)**||0.33||0.96||1.48|||3.12||
||**减速比**<br>**Reduction Ratio**|50|80|100|50<br>80|100<br>50|80|100|50|80|100|
||**关节额定输出功率（W）-寿命约束**<br>**Joint Rated Output Power (W)- Life Constraint**|15|14|11|46<br>39|34<br>71|63|59|113|115|98|
||**输入2000rpm时额定扭矩（N.m）**<br>**Rated Torque at Input 2000 rpm (N.m)**|3.7|5.4|5.4|11<br>15|16<br>17|24|28|27|44|47|
||<br>**输出端平均负载扭矩（N.m）**<br>**Average Load Torque at Output (N.m)**|4.8|7.7|7.7|18<br>19|27<br>24|33|34|38|60|75|
||**输出端启停峰值扭矩（N.m）**<br>**Stop Peak Torque at Output (N.m)**|12|16|19|23<br>29|37<br>39|51|57|69|96|110|
||**输出端瞬间容许外部最大扭矩（N.m）**<br>**Instantaneous Maximum Allowable External**<br>**Torque at Output (N.m)**|24|35|35|48<br>61|71<br>69|89|95|127|179|184|
||**背隙（Arcsec）**<br>**Backlash (Arcsec)**|≤20|≤20|≤20|≤20<br>≤20|≤20<br>≤20|≤20|≤20|≤20|≤20|≤20|
||**输出端额定转速（rpm）-寿命约束**<br>**Rated Speed at Output (rpm) - Life Constraint**|40|25|20|40<br>25|20<br>40|25|20|40|25|20|
|**结构**<br>**Structure**|**输出端峰值转速（rpm）**<br>**Output Peak Speed (rpm)**|99|62.5|50|79<br>50|40<br>79|50|40|79|50|40|
||**是否抱闸（B/N）**<br>**With Brake? (B/N)**<br>**尺寸（外径轴向）（）**||B/N||B/N||B/N|||B/N||
||**xmm**<br>**Dimensions - Ø Dia. x Axial (mm)**||Ф52 x 65||Ф60 x 66||Ф70 x 68|||Ф80*80.5||
||**重量（Kg）（B/N）**<br>**Weight (Kg) (B/N)**||0.397 / 0.382||0.538 / 0.521|<br>|0.832 / 0.811|||1.294/1.266||
||**中空直径（mm）**<br>**Hollow Diameter (mm)**||8||10||13|||18||
||**壳体外观（工艺颜色）**<br>**Housing Appearance (Finish/Color)**||||Black|黑色阳极氧化（不喷沙）<br>Anodized(Non-Sandbla|sting)|||||
||**减速器外观（工艺颜色）**<br>**Reducer Appearance (Finish/Color)**|||||外圈发黑<br>Outer RingBlackened||||||
||**输出端径向（动/静）允许载荷（N）**<br>**Output Radial Load (N) (Dynamic/Static)**||370||650||785|||1100||
||**输出端轴向（动/静）允许载荷（N）**<br>**Output Axial Load (N) (Dynamic/Static)**||370||650||785|||1100||
||**输出端允许负载弯矩（N.m）**<br>**Allowable Output Tilting Moment (N.m)**||12||30||37|||62||
||**减速器扭转刚性（N.m/rad）**<br>**Reducer Torsional Stiffness (N.m/rad)**||5000||5000||7080|||12700||
||**减速器输入端转动惯量（Kg.mm2）**<br>**Reducer Input Moment of Inertia (Kg.mm²)**|7.71|7.71|7.71|16.84<br>16.84|16.84<br>33.42|33.42|33.42|75.95|75.95|75.95|
||**折算关节输出端转动惯量（Kg.mm2）**<br>**Converted Joint Output Moment of Inertia**<br>**(Kg.mm²)**|19275|49344|77100|42100<br>107776|168400<br>83550|213888|334200|189875|486080|759500|
||**力矩传感器量程（N.m）**<br>**Torque Sensor Range (N.m)**||18||35||56|||104||
||**力矩传感器扭矩准度（%F.S）**<br>**Torque Sensor Accuracy​ (%F.S)**|||||≤±0.5||||||
||**力矩传感器扭矩精度（%F.S）**<br>**Torque Sensor Precision​ (%F.S)**|||||≤±0.5||||||
|**力控**<br>|**力矩传感器分辨率（%F.S）**<br>**Torque Sensor Resolution (%F.S.)**|||||0.1||||||
|**Force Control**|**力矩传感器极限过载（%F.S）**<br>|||||300||||||
||**Torque Sensor Overload Limit (%F.S.)**<br>**力矩传感器采样频率（KHZ）-数字量**<br>**Torque Sensor Sampling Frequency (kHz) –**<br>**~~Digital~~**|||||8||||||
||**力控闭环带宽（HZ）**<br>**Force Control Closed-loop Bandwidth (Hz)**|||||30||||||
||**阻抗控制频率（KHZ）**<br>**Impedance Control Frequency (kHz)**<br>|||||1||||||
||**额定工作电压（VDC）**<br>**Rated Operating Voltage (VDC)**<br>|||||48||||||
||**工作电压范围（VDC）**<br>**Oeratin Voltae Rane (VDC)**|||||24~48||||||
|**硬件**<br>**Hardware**|**pg g g**<br>**驱动器**<br>**Driver**|||||内置<br>Built-in||||||
||**编码器/位数（bit）**<br>**Encoder / Resolution (bit)**||||双绝对<br>Dual Absolute / 17|/电机端17Bit&减速器端<br>-Bit at Motor End & 19-B|19Bit<br>it at Reducer|End||||
||**驱动器接口（端子型号见说明）**<br>**Driver Interface**|||Po|wer (DC in DC out)、CA|N FD (In, Out)、EtherC|AT (In, Out)、|STO（1、|2）|||
|**软件**|**通讯协议（详见通信说明）**<br>**Communication Protocol**|||||EtherCAT  / CANopen||||||
|**Software**|**控制模式**|轮廓位置|模式(PP)、轮廓速|度模式(P|V)、轮廓转矩模式(PT)、|循环同步位置模式(CSP)|、力控模式(C|SF)等Profi|le Position|Mode (PP), Pro|file|
||**Control Modes**|Velocity M|ode (PV), Profile|Torque M|ode (PT), Cyclic Synchro|nous Position Mode (C|SP), Force Co|ntrol Mod|e (CSF), et|c.||
||**工作环境温度（°C）**<br>**Operating Ambient Temperature (°C)**|||||-20~60||||||
|**可靠性与寿命**<br>|**外壳工作温升（°C）**<br>**Housing Operating Temperature Rise (°C)**|||||≤60||||||
|**Reliability &**<br>**Lifetime**|**噪音（dB）**<br>**Noise (dB)**|||||≤60||||||
||**寿命（h）**<br>**Lifetime (h)**|||||>8000||||||

---

**PDF page 26**

#### 1.4 规格参数名词解释

Specification Parameter Terminology Explanation

内部电机额定输出功率： 在特定工况条件下，谐波减速器内部电机输出轴能够持续传递 且不致使内部组件温升、疲劳寿命或运动精度超过允许限值的最大机械功率，该工况条件 包括额定输出扭矩与转速、规定热环境以及充分润滑状态。

Rated power output rate of the internal motor: Under specific operating conditions, the maximum mechanical power that the output shaft of the harmonic reducer's internal motor can continuously transmit without causing the internal components' temperature rise, fatigue life, or motion accuracy to exceed permissible limits. These conditions include rated output torque and speed, specified thermal environment, and adequate lubrication.

内部电机额定扭矩： 是谐波减速器内部电机在标准工况下可长期、连续输出的最大稳态 扭矩。

The rated torque of the internal motor refers to the maximum steady-state torque that the harmonic reducer's internal motor can output continuously under standard operating conditions. 内部电机峰值扭矩： 是谐波减速器内部电机在极短时间内可承受或输出的最大瞬时扭矩。 Internal motor peak torque: refers to the maximum instantaneous torque that the harmonic reducer's internal motor can withstand or output in an extremely short period.

减速比： 指输入轴转速与输出轴转速之比，由弹性齿轮与刚性齿轮的齿轮数决定。本公 司轮数为PHUReduction ratio: The ratio of input shaft speed to output shaft speed, determined by the gear 𝑍 系列非力控版本是帽型， **𝑍** ，刚性齿轮的齿轮数为𝑍PHU-F **𝑍** ，额定表的减速比数值用 系列力控版本是杯型。在下列公式中弹性齿轮的齿𝑅𝑅1，𝑅𝑅2表示。

Reduction ratio: The ratio of input shaft speed to output shaft speed, determined by the gear 𝑍 系列非力控版本是帽型， **𝑍 𝑍** ratios of elastic and rigid gears. Our PHU series non-force-controlled versions are cap-shaped, while the PHU-F series force-controlled versions are cup-shaped.In the following formula, the number of gears for the elastic gear is 𝑍 **𝑍** , the number of gears for the rigid gear is 𝑍 **𝑍** , and the 下面的公式为杯型的减速比公式： reduction ratios in the rated table are denoted as 𝑅𝑅1 and 𝑅𝑅2.

The following formula is the cup-type reduction ratio formula:

---

**PDF page 27**

![figure, page 27](user-manual-v1.27-figures/p027-1.png)

```text
i1 = 1
R1
=  𝑍𝑍𝑓𝑓 −𝑍𝑍𝑐𝑐
下面的公式为帽型的减速比公式：
𝑍𝑍𝑓𝑓
```

![figure, page 27](user-manual-v1.27-figures/p027-2.png)

```text
The following formula is the deceleration ratio formula for the cap type.
=  𝑍𝑍𝑐𝑐 −𝑍𝑍𝑓
注： 杯型与帽型输入均为波发生器，但是输出轮与固定轮是相反的。杯型输出轮为弹性𝑖𝑖2 = 1
𝑅𝑅2 𝑍𝑍𝑐𝑐
```

注： 杯型与帽型输入均为波发生器，但是输出轮与固定轮是相反的。杯型输出轮为弹性𝑖𝑖2 齿轮，固定轮为刚性齿轮；帽型输出轮为刚性齿轮，固定轮为弹性齿轮。

Note: Both cup-type and cap-type inputs are wave generators, but the output wheels and fixed wheels are opposite. The cup-shaped output wheel is a flexible gear, and the fixed wheel is a rigid gear; the cap-shaped output wheel is a rigid gear, and the fixed wheel is a flexible gear.

关节额定输出功率 **-** 寿命约束： 指在减速器输入 2000rpm 时且满足温升与寿命要求时的 输出机械功率。

Joint rated output power-lifetime constraint: refers to the output mechanical power when the reducer input is 2000rpm and the temperature rise and lifetime requirements are met.

输入 **2000rpm** 时额定扭矩： 在波发生器输入轴以 2000rpm 的恒定转速旋转，且谐波减 速器处于标准工作温度、充分润滑及规定安装精度的条件下，其输出轴能够长期、连续、 稳定输出的最大机械扭矩，且在此扭矩下运行时，减速器内部关键部件的应力、温升及磨 损率均不超出设计允许的安全极限。

Rated torque at 2000 rpm: When the wave generator input shaft rotates at a constant speed of 2000 rpm, and the harmonic reducer operates under standard temperature, adequate lubrication, and specified installation precision, the output shaft can deliver a maximum mechanical torque for prolonged, continuous, and stable operation. Under this torque, the stress, temperature rise, and wear rates of the reducer's critical components remain within the design-specified safety limits.

输出端的平均负载扭矩 **(** 平均负载转矩的容许最大值 **)** ： 当负载转矩或输入转速变化时， 需要另行计算负载转矩的平均值。规格书中的数值，即为此平均负载转矩的容许值。若平 均负载转矩超过规格书中的数值，将因发热导致润滑剂提前劣化，或加剧齿轮磨损。请务 必注意。

---

**PDF page 28**

The rated average load torque (maximum allowable value) at the output end: When load torque or input speed changes, the average load torque must be recalculated. The specification value represents the permissible average load torque. Exceeding this value may cause premature lubricant degradation due to overheating or accelerated gear wear. This must be strictly observed.

![figure, page 28](user-manual-v1.27-figures/p028-1.png)

```text
图 1-3  负载转矩模式示例
```

Figure 1-3 Load Torque Mode Example

输出端的启停峰值扭矩 **(** 起动、停止时的容许峰值转矩 **)** ： 在启动、停止时，因负载惯 性力矩的影响，输出端将承受比恒定转矩更大的负载。规格书中的数值，为此时的峰值转 矩容许值。（如图 1-3 所示）

Peak torque at output during start/stop (permissible peak torque during operation): During startup and shutdown, the output end will experience a load exceeding the constant torque due to load inertia. The value specified in the technical data sheet represents the permissible peak torque under these conditions.

输出端瞬时容许外部最大扭矩 **(** 瞬时容许最大转矩 **)** ： 除了通常负载转矩、启动或停止时 的负载转矩外，也可能出现来自外部无法预期的冲击转矩。但冲击转矩的最大值不得超过 规格书中的瞬时最大转矩。（如图 1-3 所示）

Maximum allowable external torque at the output end (transient maximum allowable torque): In addition to standard load torque and torque during startup or shutdown, unexpected external shock torque may occur. However, the maximum value of shock torque must not exceed the specified transient maximum torque. (As shown in the figure below)

---

**PDF page 29**

背隙： 迟滞损耗主要由内部摩擦产生，转矩极小时则几乎不存在，线图上仅显示微小的 背隙。这一量值即表现为背隙量。关节处于制动条件下，输出端在±3%额定转矩作用下输 出端的转角值之差。[来源:GB/T 35089—2018, 3.7, 有修改]

Back clearance: Hysteresis loss is primarily caused by internal friction and is virtually non-existent at minimal torque, with only a negligible back clearance displayed on the line graph. This quantity is referred to as the back clearance value. When the joint is under braking conditions, it represents the difference in output torque angle values at ±3% of the rated torque.

输出端额定转速 **-** 寿命约束： 输入端 2000rpm 经减速比换算的转速，即满足输出额定扭 矩时的温升与寿命要求的转速。

Output rated speed-lifetime constraint: The input speed of 2000 rpm converted through a reduction ratio, which satisfies the temperature rise and lifespan requirements for achieving the rated output torque.

输出端峰值转速： 指谐波减速器输出轴在极短时间内可达到的最高允许转速，超过此转 速可能导致零件过热、润滑失效或结构共振，进而损害传动精度与使用寿命。

Peak output speed: refers to the maximum allowable rotational speed that the output shaft of a harmonic reducer can reach in an extremely short time. Exceeding this speed may cause parts to overheat, lubrication failure, or structural resonance, thereby damaging transmission accuracy and service life.

抱闸： 是产品内部一种通过机械方式强制锁止旋转运动的制动装置，产品分为携带抱闸 （B）和不携带抱闸(N)。

Brake: A mechanical braking device that forcibly locks the rotational movement of a product. The product is categorized as either with brake (B) or without brake (N).

重量 **:** 产品净重，分为携带抱闸和不携带抱闸两种质量。（误差在±20g 以内）

Weight: Net weight of the product, divided into two categories based on whether the brake is carried or not. (Error margin within ±20g)

中空直径： 实际产品中中空部分圆柱横截面的直径。

Hollow diameter: The diameter of the cylindrical cross-section of the hollow part in the

---

**PDF page 30**

actual product.

输出端径向（动 **/** 静）允许载荷： 是指谐波减速器在静止或运动过程中在径向方向上所 能承受的最大外力的允许值。

The radial (dynamic/static) allowable load at the output end refers to the maximum permissible external force that the harmonic reducer can withstand in the radial direction during both stationary and dynamic operation.

输出端轴向（动 **/** 静）允许载荷： 是指谐波减速器在静止或运动过程中在其输出轴方向 上所能承受的最大外力的允许值。

The allowable load at the output shaft (dynamic/static) refers to the maximum external force that the harmonic reducer can withstand along its output shaft direction during both stationary and dynamic operation.

输出端负载允许弯矩： 是指在谐波减速器的输出法兰或输出轴上，由外部负载作用产生 的弯曲力矩的允许值。

Output load bending moment: The permissible bending moment value induced external loads on the output flange or output shaft of a harmonic reducer. **𝑎**

on the output flange or output shaft of a harmonic reducer. 最大负载静力矩(𝑀𝑀m𝑎 **𝑎** )的计算方法如下： The calculation method for the maximum load static moment (𝑀𝑀m𝑎 **𝑎** ) is as follows: 𝑀𝑀m𝑎 **𝑎** = 𝐹 **𝐹** m𝑎 **𝑎** (𝐿𝐿𝐹𝐹+ 𝑅𝑅) + 𝐹 **𝐹** max ⋅𝐿𝐿𝐹𝐹 请确认𝑀𝑀m𝑎 **𝑎** ≤𝑀𝑀𝑍𝑍，𝑀𝑀𝑍𝑍为容许静力距，这种情况下符合使用弯矩的要求。 注：𝐹 **𝐹** m𝑎 **𝑎** 为最大径向负载，𝐹 **𝐹** max为最大轴向负载，R 为偏置量 with the bending moment requirements. Verify that 𝑀𝑀m𝑎 **𝑎** ≤𝑀𝑀𝑍𝑍, where 𝑀𝑀𝑍𝑍 is the permissible static moment, ensuring compliance offset. Note: 𝐹 **𝐹** m𝑎 **𝑎** is the maximum radial load, 𝐹 **𝐹** max is the maximum axial load, and R is the

减速器扭转刚性： 将输入侧（波发生器）固定，向输出侧（柔轮）施加转矩后，输出轴 会产生几乎与转矩成正比的扭转。

Torsional rigidity of the reducer: When the input side (wave generator) is fixed and torque is

---

**PDF page 31**

applied to the output side (flexible wheel), the output shaft will generate torsion almost proportional to the torque.

减速器输入端转动惯量： 是指从减速器的输入轴（即与电机直接相连的轴）处观测，整 个传动链上所有旋转部件质量的总惯性效应在该轴上的动力学等效值。

The input shaft of the reducer is directly connected to the motor. The input shaft of the reducer is the shaft where the dynamic equivalent value of the inertial effect of the mass of all rotating parts in the transmission chain is observed.

折算关节输出端转动惯量： 经过减速比统一折算到关节的输出轴上的总等效转动惯量。 The total equivalent moment of inertia at the output shaft of the joint, converted uniformly to the joint output shaft through the reduction ratio.

额定工作电压： 可确保产品长期安全可靠运行并实现全部额定性能的理想输入电压值， 额定性能包括额定转速、峰值转速、额定转矩等。

Rated operating voltage: The ideal input voltage that ensures long-term safe and reliable operation of the product while achieving all rated performance parameters, including rated speed, peak speed, and rated torque.

工作电压范围： 本产品在确保整体系统能实现基本性能、稳定控制、安全运行及符合电 磁兼容标准的前提下，其主电源输入端可长期耐受并正常工作的直流电压区间。

Operating voltage range: The DC voltage range that the main power input of this product can withstand and operate normally under long-term conditions, while ensuring the system achieves basic performance, stable control, safe operation, and compliance with electromagnetic compatibility standards.

编码器 **/** 位数： 本产品采用双绝对编码器，在一个闭环运动控制单元同时配置两个绝对 式位置传感器，双绝对/电机端 19Bit&减速器端 19Bit 指输入与输出都是 19 位绝对式编码器， 双绝对/电机端 17Bit&减速器端 19Bit 指输入 17 位与输出 19 位绝对式编码器。

Encoder/Bit Depth: This product uses dual absolute encoders, with two absolute position sensors configured in a single closed-loop motion control unit. Dual absolute/motor side 19Bit & reducer side 19Bit means both input and output are 19-bit absolute encoders, while dual

---

**PDF page 32**

absolute/motor side 17Bit & reducer side 19Bit means the input is a 17-bit and the output is a 19-bit absolute encoder.

寿命： 关节模组的使用寿命取决于减速器的使用寿命,而减速器的使用寿命又取决于波 发生器轴承的使用寿命。与普通滚珠轴承相同,可通过转速和负载转矩计算出来。

Service life: The service life of the joint module depends on the service life of the reducer, which in turn is determined by the service life of the wave generator bearings. Similar to conventional ball bearings, it can be calculated based on rotational speed and load torque. The calculation formula for the service life (Lh) under actual operating conditions实际运转条件下使用寿命(𝐿𝐿ℎ)的计算公式： ：

![figure, page 32](user-manual-v1.27-figures/p032-1.png)

```text
�3 �
𝐿𝐿ℎ = 𝐿𝐿𝑛𝑛 × � 𝑇𝑇𝑟𝑟 × � 𝑁𝑁𝑟𝑟
𝑇𝑇𝑎𝑎 𝑎 𝑎𝑎 𝑁𝑁𝑎𝑎 𝑎 𝑎𝑎
或𝐿𝐿50的使用寿命时间（𝐿𝐿10𝐿𝐿50的使用寿命时间（𝐿𝐿1050的使用寿命时间（𝐿𝐿10的使用寿命时间（𝐿𝐿10𝐿𝐿1010指产品
```

𝑇𝑇𝑎𝑎 **𝑎** 𝑎𝑎 𝑁𝑁𝑎𝑎 **𝑎** 𝑎𝑎 注：𝐿𝐿ℎ为使用寿命，𝐿𝐿𝑛𝑛一般是𝐿𝐿10或𝐿𝐿50的使用寿命时间（𝐿𝐿10𝐿𝐿50的使用寿命时间（𝐿𝐿1050的使用寿命时间（𝐿𝐿10的使用寿命时间（𝐿𝐿10𝐿𝐿1010指产品 10%破损率的使用寿命， 𝐿𝐿50指产品平均使用寿命）;𝑇𝑇𝑟𝑟是减速机额定转矩;𝑁𝑁𝑟𝑟是用于减速机额定扭矩测试的电机端额 电机输出）平均转速。 定测试转速，一般是 2000RPM;𝑇𝑇𝑎 **𝑎** 𝑎𝑎指减速器输出端的平均负载转矩;𝑁𝑁𝑎 **𝑎** 𝑎𝑎指减速机输入（或 Note: 𝐿𝐿ℎ denotes the service life, while 𝐿𝐿𝑛𝑛typically represents the service life at either 𝐿𝐿10 (10% failure rate) or 𝐿𝐿50 (50% failure rate); 𝑇𝑇𝑟𝑟 is the rated torque of the reducer; 𝑁𝑁𝑟𝑟 is the rated test speed at the motor end for torque measurement, usually 2000 RPM; 𝑇𝑇𝑎 **𝑎** 𝑎𝑎 indicates the reducer's input (or motor output). average load torque at the reducer's output end; and 𝑁𝑁𝑎 **𝑎** 𝑎𝑎 denotes the average speed at the

#### 1.5 应用领域

#### Application Areas

PHU 系列凭借其高度集成、结构紧凑及高精度力控的特性，广泛应用于工业机器人、 协作机器人、人型机器人、精密自动化设备（半导体封装设备、精密检测仪器）、医疗机 器人（手术机器人关节、康复训练设备）及航空航天等领域，为高扭矩密度、高动态响应 及精密力控要求的应用场景提供可靠的核心关节解决方案。

The PHU series, with its high integration, compact structure, and high-precision force control

---

**PDF page 33**

characteristics, is widely used in industrial robots, collaborative robots, humanoid robots, precision automation equipment (semiconductor packaging equipment, precision testing instruments), medical robots (surgical robot joints, rehabilitation training equipment), and aerospace fields. It provides reliable core joint solutions for applications requiring high torque density, high dynamic response, and precise force control.

---

**PDF page 34**

## 二、结构介绍与工作原理

## Structure Introduction and Working Principle

#### 2.1 结构爆炸图

#### Structural Explosion Diagram

![figure, page 34](user-manual-v1.27-figures/p034-1.png)

```text
驱动器 制动器 谐波减速器
Drive  Brake  Harmonic Drive
双绝对磁编/感编 无框力矩电机 力矩传感器（-F）
Dual Absolute Magnetic/  Frameless Torque  Torque Sensor (-F)
inductive Encoder  Motor
图 2-1 关节爆炸示意图
```

Figure 2-1 Joint Explosion Diagram

#### 2.2 各部件功能简介

#### Component Function Introduction

##### 2.2.1 驱动器

Driver

内置高性能伺服驱动器，是整套关节模组的控制核心与“智能大脑”。它高度集成于关节 内部，负责接收指令、处理信息、驱动电机并确保系统安全、可靠地运行。

The built-in high-performance servo driver is the core control unit and "brain" of the entire joint module. It is highly integrated within the joint, responsible for receiving instructions, processing information, driving the motor, and ensuring the system operates safely, and reliably.

---

**PDF page 35**

##### 2.2.2 编码器

Encoder

关节集成双路高分辨率绝对值编码器，分别位于电机端与输出端，共同构成了实现超高 运动精度的核心感知与反馈系统。该设计是本产品实现真正全闭环控制、超越传统单编码 器方案的关键。

The joint integrates dual high-resolution absolute encoders located at both the motor end and output end, forming the core sensing and feedback system that achieves ultra-high motion accuracy. This design is the key to realizing true closed-loop control, surpassing traditional single-encoder solutions.

编码器分辨率是指编码器能够检测并反馈的最小位置变化量。输出端旋转一圈的脉冲是 2<sup>19</sup> 即 524288，意味着 19 位的绝对值编码器能够将关节的每一转精确地划分为 524288 个 独立的脉冲或步长。

Encoder resolution defines the minimum detectable position increment. With 524,288 pulses per revolution (PPR) at the output shaft—corresponding to a 19-bit absolute encoder—the joint's rotation is precisely divided into 524,288 discrete steps per turn.

角度与脉冲换算：位置反馈脉冲数 / 524288 * 360°= 当前角度°

速度换算：速度反馈脉冲数 / 524288 * 60 = 转速 rpm

Angle and Pulse Conversion: Position feedback pulse count / 524288 * 360° = Current Angle° Speed Conversion: Speed feedback pulse count / 524288 * 60 = RPM

##### 2.2.3 制动器

Brake

内置的制动器是一个关键的安全与功能部件，其主要作用可归纳为以下几点：

The built-in brake is a key safety and functional component. Its main functions can be summarized as follows:

①静态位置保持：在机器人断电或伺服未使能（下使能）时，制动器会自动闭合（抱 闸），产生巨大的静摩擦力矩以锁住关节。

---

**PDF page 36**

Static Position Holding: When the robot is powered off or the servo is disabled (disabled mode), the brake will automatically close (engage), generating significant static friction torque to lock the joint.

②安全制动：当系统触发急停、故障或意外断电时，制动器会立即动作，紧急刹停机 构运动，作为最后一道安全屏障，防止事故发生。

Emergency Braking: When the system triggers an emergency stop, fault, or unexpected power failure, the brake will immediately engage, halting the mechanism's movement as the last line of safety defense to prevent accidents.

③供电与控制：制动器由驱动板电源供电，无需额外接线。其状态（松开/抱闸）由使 能信号（上使能/下使能） 自动控制。

Power Supply and Control: The brake is powered by the driver board's power supply, requiring no additional wiring. Its state (release/engaged) is automatically controlled by the enable signal (enable/disable).

④时序要求：制动器物理动作有延迟（约 150ms）。下使能后，必须等待至少 300ms 才能重新上使能；上使能后，需等待至少 500ms（确保制动器完全释放）再发送运动指令。

Timing Requirements: The brake's physical action has a delay (approximately 150ms). After disabling, you must wait at least 300ms before re-enabling; after enabling, wait at least 500ms (to ensure the brake is fully released) before sending motion commands.

⑤使用限制：避免在高转速、重载荷工况下触发急停，以免制动器闭合造成剧烈冲击 损坏设备。严禁将其作为频繁工作的动态制动器使用，它主要设计用于静态保持。避免在 强磁场环境中使用，否则需做磁屏蔽。

Usage Restrictions: Avoid triggering emergency stops under high-speed or heavy-load conditions to prevent severe impact damage from the brake closing. It is strictly prohibited to use it as a dynamic brake for frequent work; it is primarily designed for static holding. Avoid using in strong magnetic field environments unless proper magnetic shielding is provided.

⑥使用寿命：拥有超过 10 万次的吸合寿命，并能承受偶发的强制拖动，可靠性高。 Service Life: The brake has over 100,000 engage cycles and can withstand occasional forced

---

**PDF page 37**

dragging, offering high reliability.

##### 2.2.4 无框力矩电机

Frameless Torque Motor

无框力矩电机是一种高性能直驱电机，由独立的转子和定子组成，集成在关节内部。谐 波减速器与无框力矩电机深度融合，构成紧凑、高精度的动力单元。其优势在于通过直驱 方式提供零背隙的传动，实现了极高的定位精度、刚性及扭矩密度，同时，省去传统传动 部件，大幅简化结构，使关节更轻量、紧凑、高效。

The frameless torque motor is a high-performance direct-drive motor composed of an independent rotor and stator, integrated within the joint. The harmonic reducer and frameless torque motor are deeply integrated to form a compact, high-precision power unit. Its advantages lie in providing zero-backlash transmission through direct drive, achieving extremely high positioning accuracy, rigidity, and torque density, while eliminating traditional transmission components, greatly simplifying the structure and making the joint lighter, more compact, and efficient.

##### 2.2.5 谐波减速器

##### Harmonic Reducer

谐波减速器是一种利用柔性元件弹性变形来传递运动和动力的精密减速装置。其核心优 势在于超高的单级传动比、极小的运动背隙、高精度定位、紧凑轻量的结构及高扭矩输出。 它通过波发生器、柔轮和刚轮三者的相互作用实现运动传递，广泛用于机器人关节、航空 航天等高精度需求领域，是实现精密传动和精简设计的理想解决方案。

The harmonic reducer is a precision reduction device that transmits motion and power using the elastic deformation of flexible components. Its core advantages include an extremely high single-stage transmission ratio, minimal motion backlash, high-precision positioning, a compact and lightweight structure, and high torque output. It achieves motion transmission through the interaction of the wave generator, flexible wheel, and rigid wheel, and is widely used in robotic joints, aerospace, and other high-precision fields. It is the ideal solution for achieving precise

---

**PDF page 38**

transmission and simplified design.

##### 2.2.6 力矩传感器

Torque Sensor

力矩传感器的工作原理主要基于应变效应：当传感器弹性体受外力作用发生微小形变时， 粘贴其上的应变片电阻值会发生变化，通过测量电路转换为电信号，从而计算出力/力矩值。

The working principle of a torque sensor is mainly based on the strain effect: when the elastic body of the sensor undergoes slight deformation under an external force, the resistance of the strain gauges attached to it changes. This change is converted into an electrical signal through a measurement circuit, enabling the calculation of force/torque values.

#### 2.3 系统工作原理框图

System Working Principle Block Diagram

![figure, page 38](user-manual-v1.27-figures/p038-1.png)

图 2-2 系统工作原理框图

Figure 2-2 System Operation Principle Block Diagram

##### 1） <mark>指令输入</mark>

##### Instruction Input

路径：上位机控制器（如 PLC、运动控制卡）通过通信总线（如 EtherCAT、CANopen）

---

**PDF page 39**

向关节内置的伺服驱动器发送目标位置、速度或扭矩指令。

Path: The upper controller (e.g., PLC, motion control card) sends target position, speed, or torque commands to the servo driver built into the joint via a communication bus (e.g., EtherCAT, CANopen).

2） <mark>核心控制与驱动</mark>

Core Control and Drive

核心：伺服驱动器作为系统大脑，接收指令并与反馈信号进行实时比对，基于先进的控 制算法计算出所需的驱动电流，通过功率电路输出 PWM（脉宽调制）信号来驱动无框 力矩电机旋转。

Core: The servo driver acts as the system's brain, receiving instructions and comparing them in real-time with feedback signals. Using advanced control algorithms, it calculates the required driving current and outputs PWM (pulse-width modulation) signals through the power circuit to drive the frameless torque motor.

3） <mark>执行与传动</mark>

Execution and Transmission

电机执行：无框力矩电机在驱动信号的作用下产生高速、低扭矩的旋转运动。

减速增矩：电机的旋转运动通过精密谐波减速机进行减速，并显著增大输出扭矩，最终 驱动负载端（机械臂连杆等）运动。

Motor Execution: The frameless torque motor generates high-speed, low-torque rotational motion under the driving signal.

Speed Reduction and Torque Increase: The motor's rotational motion is slowed down by the precision harmonic reducer, significantly increasing the output torque, which eventually drives the load end (e.g., robotic arm linkage) movement.

4） <mark>双闭环反馈-系统精度的关键</mark>

Dual Closed-loop Feedback - Key to System Accuracy

电机端反馈：电机端绝对值编码器实时检测电机的转子位置和速度，并反馈给驱动器， 形成内环（电流/速度环） 闭环，确保电机本身的控制精度。

---

**PDF page 40**

输出端反馈：输出端绝对值编码器直接检测负载端的实际位置，并反馈给驱动器，形成 外环（位置环） 闭环。此举消除了谐波减速机本身的传动误差、背隙和弹性变形的影 响，实现了全闭环控制，达到了极高的末端定位精度。

Motor-End Feedback: The motor-end absolute encoder detects the motor rotor's position and speed in real-time, feeding it back to the driver, forming an inner loop (current/speed loop) to ensure motor control accuracy.

Output-End Feedback: The output-end absolute encoder directly detects the actual position of the load end and feeds it back to the driver, forming an outer loop (position loop). This eliminates transmission errors, backlash, and elastic deformation in the harmonic reducer, achieving full closed-loop control and extremely high terminal positioning accuracy.

5） <mark>安全与辅助功能</mark>

Safety and Auxiliary Functions

制动器：在断电或系统故障时，驱动器发送信号使制动器自动抱闸，防止负载下滑，保 障设备与人员安全。

状态监控：驱动器持续监控系统状态（如电流、位置、温度、错误代码），并将这些实 时数据上传至上位机，实现可视化监控和故障诊断。

Brake: In the event of a power failure or system malfunction, the drive sends a signal to automatically engage the brake, preventing the load from dropping and ensuring the safety of both equipment and personnel.

Status Monitoring: The drive continuously monitors system status parameters (such as current, position, temperature, and error codes). This real-time data is uploaded to the host system, enabling visual monitoring and facilitating fault diagnosis.

---

**PDF page 41**

#### 2.4 接口与指示灯定义

Interface and Indicator Light Definitions

##### 2.4.1 48V 供电电源接口

48V Power Supply Interface

表 2-1 供电电源接口说明

Table 2-1 Power Supply Interface Specifications

![figure, page 41](user-manual-v1.27-figures/p041-1.png)

```text
电源端子引脚定义 功能
Pin
Terminal Pin Definition  Function
电源正极
1  DC+
Power Positive
电源负极
2  DC-
Power Negative
电源引脚位置示意 接线端子
Power Pinout Diagram  Terminal Block
接插件信息 配线端子信息
Connector Information  Terminal Block Information
型号：XT30AW-M，AMASS  型号：XT30UW-F，AMASS
Model：XT30AW-M，AMASS  Model：XT30UW-F，AMASS
规格：2Pin，脚间距 5mm，脚长 2mm  规格：2Pin，脚间距 5mm
Specification：2Pin, 5mm pitch, 2mm pin length  Specification：2Pin, 5mm pitch
```

---

**PDF page 42**

##### 2.4.2 UART 通信接口

UART Communication Interface

表 2-2 UART 通信接口说明

Table 2-2 UART Communication Interface Specifications

![figure, page 42](user-manual-v1.27-figures/p042-1.png)

```text
UART 端子引脚定义 功能
Pin
UART Terminal Pin Definition  Function
串口输出
1  TX
Serial Output
串口输入
2  RX
Serial Input
3  GND  GND
4  +5V  +5V
UART 引脚位置示意 接线端子
UART Pinout Diagram  Terminal Block
接插件信息 配线端子信息
Connector Information  Terminal Block Information
型号：BM04B-GHS-TBT，JST  型号：GHR-04V-S，JST
Model：BM04B-GHS-TBT，JST  Model：GHR-04V-S，JST
规格：单排 4Pin，间距 1.25mm
规格：单排 4Pin，间距 1.25mm
Specification：Single Row
Specification：Single Row 4Pin, 1.25mm pitch
4Pin, 1.25mm pitch
```

---

**PDF page 43**

##### 2.4.3 CAN 通信接口

CAN Communication Interface

表 2-3 CAN 通信接口说明

Table 2-3 CAN Communication Interface Specifications

![figure, page 43](user-manual-v1.27-figures/p043-1.png)

```text
CAN 端子引脚定义 功能
Pin
CAN Terminal Pin Definition  Function
CAN 信号高
1  CAN-H
CAN High Signal
CAN 信号低
2  CAN-L
CAN Low Signal
金属外壳地
3  E_GND
Metal Shell Ground
CAN 引脚位置示意 接线端子
CAN Pinout Diagram  Terminal Block
接插件信息 配线端子信息
Connector Information  Terminal Block Information
型号：BM03B-GHS-TBT，JST  型号：GHR-03V-S，JST
Model: BM03B-GHS-TBT，JST  Model: GHR-03V-S，JST
规格：单排 3Pin，间距 1.25mm
规格：单排 3Pin，间距 1.25mm
Specification: Single Row
Specification: Single Row 3Pin, 1.25mm pitch
3Pin, 1.25mm pitch
```

---

**PDF page 44**

##### 2.4.4 EtherCAT 通信接口

EtherCAT Communication Interface

表 2-4 EtherCAT 通信接口说明

Table 2-4 EtherCAT Communication Interface Specifications

|**Pin**|**ECAT**<br>端子引脚定义<br>**Terminal Pin**<br>**Definition**|**IN**<br>功能<br>**Function**|**ECAT O**<br>端子引脚定义<br>**Terminal Pin Definition**|**UT**<br>功能<br>**Function**|
|---|---|---|---|---|
|1|ECAT IN_TX+|输入发送+<br>Input Send+|ECAT OUT_TX+|输出发送+<br>Output Send+|
|2|ECAT IN_TX-|输入发送-<br>Input Send-|ECAT OUT_TX-|输出发送-<br>Output Send-|
|3|ECAT IN_RX+|输入接收+<br>Input Receive+|ECAT OUT_RX+|输出接收+<br>Output Receive+|
|4|ECAT IN_RX-|输入接收-<br>Input Receive-|ECAT OUT_RX-|输出接收-<br>Output Receive-|
|5|E_GND|金属外壳地<br>Metal Shell<br>Ground|E_GND|金属外壳地<br>Metal Shell<br>Ground|
||引脚位置示|意|接线端|子|
||**Pinout Diagra**|**m**|**Terminal B**|**lock**|

![figure, page 44](user-manual-v1.27-figures/p044-1.png)

![figure, page 44](user-manual-v1.27-figures/p044-2.png)

---

**PDF page 45**

![figure, page 45](user-manual-v1.27-figures/p045-1.png)

```text
接插件信息 配线端子信息
Connector Information  Terminal Block Information
型号：BM05B-GHS-TBT，JST  型号：GHR-05V-S，JST
Model: BM05B-GHS-TBT，JST  Model: GHR-05V-S，JST
规格：单排 5Pin，间距 1.25mm  规格：单排 5Pin，间距 1.25mm
Specification: Single Row 5Pin, 1.25mm pitch  Specification: Single Row 5Pin, 1.25mm pitch
```

##### 2.4.5 STO 接口

STO Communication Interface

表 2-5 STO 通信接口说明

Table 2-5 STO Communication Interface Specifications

|**Pin**|**STO** 端子引脚定义<br>**STO Terminal Pin Definition**|功能<br>**Function**|
|---|---|---|
|1|STO1+|安全输入通道1正极|
|2|STO1-|安全输入通道1负极|
|3|STO2+|安全输入通道2正极|
|4|STO2-|安全输入通道2负极|
||**STO** 引脚位置示意|接线端子|
||**STO Pinout Diagram**|**Terminal Block**|
||接插件信息|配线端子信息|

---

**PDF page 46**

|**Connector Information**|**Terminal Block Information**|
|---|---|
|型号：BM04B-GHS-TBT，JST|型号：GHR-04V-S，JST|
|Model：BM04B-GHS-TBT，JST|Model：GHR-04V-S，JST|
|规格：单排4Pin，间距1.25mm<br>Specification：Single Row 4Pin, 1.25mm pitch|规格：单排4Pin，间距1.25mm<br>Specification：Single Row 4Pin,<br>1.25mm pitch|

##### 2.4.6 RS485 接口（力矩传感器）

RS485 Interface (Torque Sensor)

表 2-6 RS485 通信接口说明

Table 2-6 RS485 Communication Interface Specifications

![figure, page 46](user-manual-v1.27-figures/p046-1.png)

```text
RS485 端子引脚定义 功能
Pin
RS485 Terminal Pin Definition  Function
1  A  RS485-A
2  B  RS485-B
3  GND  RS485-GND
4  +5V  RS485-5V
RS485 引脚位置示意 接线端子
RS485 Pinout Diagram  Terminal Block
接插件信息 配线端子信息
Connector Information  Terminal Block Information
```

---

**PDF page 47**

|型号：BM04B-GHS-TBT，JST|型号：GHR-04V-S，JST|
|---|---|
|Model：BM04B-GHS-TBT，JST|Model：GHR-04V-S，JST|
|规格：单排4Pin，间距1.25mm|规格：单排4Pin，间距1.25mm<br>Specification：Single Row 4Pin,|
|Specification：Single Row 4Pin, 1.25mm pitch|1.25mm pitch|

##### 2.4.7 指示灯功能

Indicator Light Function

表 2-7 关节运行状态指示灯说明

Table 2-7 Joint Operational Status Indicator Specifications

|**LED** 标识|**LED** 说明|**LED** 状态||**LED** 状态图|
|---|---|---|---|---|
|**LED Marking**|**LED Description**|**LED Status**||**LED Status Image**|
|RUN|系统运行正常<br>System Running<br>Normally|绿色常亮<br>Solid Green|||
||系统运行异常<br>System Running<br>Abnormally<br>关节运<br>**Joint Operational**|红色闪烁<br>Solid Red<br>行状态指示灯位<br>**Status Indicator L**|置示意<br>**ocation**|**Diagram**|

![figure, page 47](user-manual-v1.27-figures/p047-1.png)

```text
第 32  页
```

---

**PDF page 48**

###### 表 2-8 EtherCAT 状态指示灯说明

Table 2-8 EtherCAT Status Indicator Light Explanation

|**LED** 标识<br>**LED**<br>**Label**|**LED** 说明<br>**Description**|**ECAT** 状态机<br>**ECAT State**<br>**Machine**|**LED** 状态<br>**LED State**|**LED** 状态图<br>**LED State Diagram**|
|---|---|---|---|---|
|||INIT|熄灭<br>Off||
||ECAT状态|PREOP|绿色闪烁<br>Green Blinking||
|ECAT|机指示<br>ECAT State|SAFEOP|绿色单闪<br>Green, Single||
|STA|Machine||Flash||
||Indicator|OP|绿色常亮<br>Green Steady On||
||**Et**|BOOT<br>**EtherCAT** <br>**herCAT Status I**|绿色快速闪烁<br>Green Fast<br>Blinking<br>状态指示灯位置示意<br>**ndicator Location D**|**iagram**|

![figure, page 48](user-manual-v1.27-figures/p048-1.png)

---

**PDF page 49**

## 三、安装与机械集成

## Installation and Mechanical Integration

#### 3.1 开箱检查与内容清单

Unboxing Inspection and Item Checklist

1） <mark>内容清单</mark>

Contents Checklist

开箱后，请首先对照本清单清点所有物品。清单通常置于箱内最上层或粘贴于外箱内侧。 After unpacking, please first check and count all items against this checklist. The checklist is usually placed at the top of the box or pasted on the inside of the outer box.

表 3-1 开箱清单

Table 3-1 Unpacking Checklist

|序号<br>**No.**|物品名称<br>**Item Name**|型号**/**规格<br>**Model/Specification**|数量<br>**Quantity**|备注**/**序列号<br>**Remarks/Serial**<br>**Number**|
|---|---|---|---|---|
|1|关节模组<br>Joint Module|PHU/RHU系列|1|--|
|2|电源转接线<br>Power Conversion Cable|XT30UW-F|1|--|
|3|调试信号线<br>Debugging Signal Cable|GHR-04V-S|1|--|
|4|CAN或者EtherCAT信号线<br>CAN or EtherCAT Signal<br>Cable|GHR-03V-S or<br>GHR-05V-S|1|--|

注意：

##### **Notes:**

- ① <mark>以上清单为示例，请以实际收到的产品配置为准；</mark>

<mark>The above list is an example. Please refer to the actual product configuration you receive.</mark>

---

**PDF page 50**

- ② <mark>请核对产品型号和序列号是否与您的订单一致；</mark>

<mark>Please verify that the product model and serial number match your order.</mark>

   - ③ <mark>请妥善保管所有包装材料（内衬、泡沫等），以便在需要返厂维修或运输时使用。 Please keep all packaging materials (inner liners, foam, etc.) properly for use in case factory return, repair, or transportation is needed.</mark>

- 2） <mark>开箱检查</mark>

Unpacking Inspection

清点完毕后，请立即对产品进行仔细的外观和初步功能检查。

After completing the inventory, please immediately conduct a careful visual and preliminary functional inspection of the product.

- ① <mark>基本外观检查：仔细检查关节外壳、减速器外壳、输出法兰端是否有任何 磕碰、划</mark>

   - <mark>伤、凹陷或裂纹 ；</mark>

<mark>Basic Visual Inspection: Carefully check the joint housing, reducer housing, and output flange end for any bumps, scratches, dents, or cracks.</mark>

- ② <mark>机械接口检查：检查输出法兰的安装孔和端面是否有 损伤或变形 ；</mark>

<mark>Mechanical Interface Inspection: Check the mounting holes and end face of the output flange for damage or deformation.</mark>

- ③ <mark>电气接口检查：检查连接器的针脚是否平直、完好，有无弯曲或锈蚀。</mark>

<mark>Electrical Interface Inspection: Check the pins of the connectors to ensure they are straight, intact, and free from bending or corrosion.</mark>

- 3） <mark>问题处理流程</mark>

Problem Handling Procedure

如果在开箱检查中发现任何问题，请立即停止并按照以下流程处理：

If any issues are found during the unpacking inspection, please stop immediately and follow this procedure:

- ① <mark>拍照取证：对问题部位（包装损坏、产品外观损伤、配件缺失等）进行多角度、清 晰地拍摄；</mark>

---

**PDF page 51**

<mark>Photograph for Evidence: Take clear, multi-angle photographs of the problematic areas</mark>

<mark>(e.g., damaged packaging, product exterior damage, missing accessories).</mark>

- ② <mark>联系我方：立即通过电话或邮件联系我们的客户服务部门（联系方式见附录 9.3 章节）； Contact Us: Immediately contact our customer service department via phone or email (refer to Appendix 9.3 for contact details).</mark>

- ③ <mark>切勿自行处理：请不要自行尝试拆卸、修理或安装存在问题的产品，以免造成进一 步损坏或影响保修权益。等待我司技术支持人员给出处理方案。</mark>

   - <mark>Do Not Attempt Self-Repair: Do not attempt to disassemble, repair, or install the faulty product yourself, as this may cause further damage or void the warranty. Wait for</mark>

<mark>instructions from our technical support personnel.</mark>

#### 3.2 安装前准备

#### Pre-installation Preparation

##### 警告：

##### **Warning**

   - <mark>不正确的安装和操作可能导致产品性能下降、损坏或人员伤害。</mark>

      - <mark>Incorrect installation and operation may result in performance degradation, damage, or personal injury.</mark>

   - <mark>安装工作必须由经过培训的、了解机械和电气危险的专业技术人员进行。</mark>

   - <mark>Installation must be carried out by trained professionals familiar with mechanical and electrical hazards.</mark>

   - <mark>在进行任何操作前，请务必阅读并理解本手册的全部相关内容。</mark>

   - <mark>Before performing any operations, please ensure that you read and understand all relevant sections of this manual.</mark>

- 1） <mark>工具与材料准备</mark>

Tools and Materials Preparation:

请预先准备好以下工具和材料，以确保安装过程高效、准确。

Please prepare the following tools and materials in advance to ensure the installation process 第 36 页

---

**PDF page 52**

is efficient and accurate.

###### 表 3-2 安装工具材料

Table 3-2 Installation Tools and Materials

|类别<br>**Category**|推荐工具**/**材料<br>**Recommended**<br>**Tools/Materials**|说明与要求<br>**Description and Requirements**|
|---|---|---|
|机械工具|扭矩扳手<br>Torque Wrench|【必备】量程需覆盖螺丝的紧固扭矩范<br>围<br>**Essential.**The range must cover the<br>fastening torque specification of the|
|**Mechanical**||screws.|
|**Tools**|内六角扳手组<br>Hex Wrench Set|必须为高质量产品，与螺丝头完美匹<br>配，防止拧圆。<br>Must be high-quality and perfectly match<br>the screw heads to prevent rounding.|
||无绒布（如拭镜纸）<br>Lint-free Cloth (e.g., Lens<br>Paper)|【必备】用于清洁配合表面。<br>Essential. For cleaning mating surfaces.|
|清洁用品|高纯度异丙醇或专用清洗剂|【必备】用于清洗螺丝孔和配合面，禁<br>止使用汽油等刺激性溶剂。|
|**Cleaning**<br>**supplies**|High-Purity Isopropyl Alcohol<br>or Dedicated Cleaner|**Essential.**For cleaning screw holes and<br>mating surfaces. The use of irritating<br>solvents such as gasoline is prohibited.|
||不起毛的手套<br>Lint-free Gloves|防止手部油脂和汗液污染精密部件。<br>To prevent contamination of precision<br>components by skin oils and sweat.|
|材料|螺纹锁固剂（中等强度）|【必备】用于防止螺丝松动。|
|**Material**|Thread locker (Medium|**Essential.**Used to prevent screw|

---

**PDF page 53**

Strength) loosening.

- 2） <mark>环境与人员准备</mark>

- Environment and Personnel Preparation

环境要求：工作环境温度-20~60℃。

人员要求：操作人员需熟悉装配流程，理解扭矩控制的重要性，并能正确使用扭矩扳手。 Environmental Requirements: Operating environment temperature: -20~60°C.

Personnel Requirements: Operators must be familiar with the assembly process, understand

the importance of torque control, and be able to correctly use the torque wrench.

- 3） <mark>关键数据确认与查阅</mark>

Confirmation and Review of Key Data

在开始安装前，请务必在本手册中查阅以下关键数据，并记录下来：

Before starting installation, please ensure to review the following key data in this manual and record them:

- ①紧固扭矩值：查阅螺丝紧固扭矩表，确认输出法兰连接螺丝和输入轴锁紧螺钉的准确 扭矩值。该值取决于螺丝的规格、等级和螺纹锁固剂的使用情况；

Screw Tightening Torque Values: Refer to the screw tightening torque table to confirm the correct torque values for output flange screws and input shaft locking screws.

- ②允许的负载：查阅“性能参数”章节，确认模组的最大（弯矩负载）、最大（径向负载） 和 最大（轴向负载）。确保您的设计负载在此范围内；

Allowable Loads: Refer to the "Performance Parameters" section to confirm the module's maximum (bending moment load), maximum (radial load), and maximum (axial load). Ensure that your design load falls within this range.

- ③同心度与垂直度要求：查阅“安装指导”章节，确认对相连机械部件的径向跳动和端面 跳动的公差要求；

Concentricity and Verticality Requirements: Refer to the "Installation Guidelines" section to confirm the tolerance requirements for radial runout and end face runout of the connected mechanical components.

---

**PDF page 54**

④电气参数：查阅“规格表”额定电压等参数。

Electrical Parameters: Refer to the "Specification Table" for rated voltage and other parameters.

- 4） <mark>部件检查与安全准备</mark>

Component Check and Safety Preparation

- ①部件准备：确保配合部件正常，螺丝长度合适，涂抹适量螺纹紧固剂。

Component Preparation: Ensure that the mating parts are in good condition, the screw lengths are appropriate, and the correct amount of thread locking agent is applied.

- ②安全准备：设备系统断电，穿戴防护手套。

Safety Preparation: Ensure the system is powered off and wear protective gloves.

#### 3.3 机械安装步骤与指导

Mechanical Installation Steps and Guidelines

警告：

##### **Warning:**

- <mark>严禁使用任何锤击、冲击或碾压的方式将模组装入机座 ！ 这将导致精密齿轮的永 久性损坏。</mark>

<mark>Do not use any hammering, impact, or crushing methods to install the module into the</mark>

<mark>housing! This will cause permanent damage to the precision gears.</mark>

- <mark>严禁对输出法兰施加任何径向或轴向的冲击力！</mark>

<mark>Do not apply any radial or axial impact force to the output flange!</mark>

- <mark>严禁以输出法兰为杠杆来移动或抬起整个模组，应用手托住外壳。</mark>

<mark>Do not use the output flange as a lever to move or lift the entire module. Always support the shell with your hands.</mark>

- <mark>所有螺丝必须使用 扭矩扳手 按规定的扭矩和顺序拧紧。</mark>

<mark>All screws must be tightened using a torque wrench according to the specified torque and order.</mark>

---

**PDF page 55**

##### 3.3.1 安装步骤

Installation Steps

![figure, page 55](user-manual-v1.27-figures/p055-1.png)

图 3-1 安装步骤

Figure 3-1 Installation Steps

- `1` ） <mark>准备工作：确认环境、工具、相关扭力数据。</mark>

Preparations: Confirm the environment, tools, and relevant torque data.

- `2` ） <mark>清洁与预处理：使用无绒布和高纯度清洗剂，彻底清洁模组输出法兰端面和负载连接板 的配合面，确保无任何油污、灰尘和毛刺。</mark>

Cleaning and Pre-treatment: Use a lint-free cloth and high-purity cleaning agents to thoroughly clean the module's output flange face and the mating face of the load connection plate, ensuring no oil, dust, or burrs.

- `3` ） <mark>螺丝安装：在螺丝螺纹上涂抹适量的中强度螺纹锁固剂，使用扭矩扳手，按对角交叉顺 序分三步拧紧螺丝。第一步： 将所有螺丝拧至规定扭矩值的 30%，第二步：将所有螺 丝拧至规定扭矩值的 60%，第三步： 再次按对角顺序，将所有螺丝拧至 100%的规定扭 矩值。</mark>

Screw Installation: Apply an appropriate amount of medium-strength thread locking agent to the screw threads. Use a torque wrench to tighten the screws in a cross-diagonal order in three steps. Step 1: Tighten all screws to 30% of the specified torque value. Step 2: Tighten all screws to 60% of the specified torque value. Step 3: Tighten all screws to 100% of the specified torque value.

注意： 务必查阅扭矩表，使用准确的扭矩值。

**Note:** It is imperative to consult the torque table and use the accurate torque values.

---

**PDF page 56**

##### 3.3.2 连接法兰要求

Flange Connection Requirements

![figure, page 56](user-manual-v1.27-figures/p056-1.png)

图 3-2 PHU 安装示意图

Figure 3-2 PHU Installation Diagram

负载端止口的深度须严格按图 3-2 所示位置进行控制，具体模组型号对应的深度值见表 3-3。连接法兰端面不得存在披锋或其他凸起；钻孔时需注意避免孔口产生凸起或披锋。

The depth of the load end stop must be strictly controlled according to the position shown in Figure 3-2. The specific depth values corresponding to different module models are shown in Table 3-3. The flange end face must not have burrs or other protrusions; care should be taken to avoid burrs or protrusions at the hole opening when drilling.

注释：L0 关节长度，L1 止口深度，L2 输出轴长度，D0 输出轴直径，D1 输出钢轮直径， D2 减速器直径，h 指带有螺钉头的高度，固定螺丝即固定关节螺丝，法兰螺丝即输出旋转 端固定螺丝。

Notes: L0: Joint Length, L1: Mounting Register Depth, L2: Output Shaft Length, D0: Output Shaft Diameter, D1: Output Steel Wheel Diameter, D2: Reducer Diameter, h: Height including the screw head, Fixing Screw (joint fixing screw),Flange Screw (output rotating end fixing screw). 第 41 页

---

**PDF page 57**

表 3-3 PHU 安装尺寸(单位为 mm)

Table 3-3 PHU Installation Dimensions (Unit: mm)

|型号<br>**Model**|**L0**|**L1**|**L2**|**D0**|**D1**|**D2**|**h**|止口圆度<br>**Register**<br>**Roundness**|止口平面度<br>**Register**<br>**Flatness**|
|---|---|---|---|---|---|---|---|---|---|
|PHU08L|51.5|4.5|2.5|29.5|30|40|/|0.01|0.01|
|PHU11L|57.5|8.5|3|37.5|38|52|/|0.01|0.01|
|PHU11H-52|59|9|2.5|37.5|38|52|2.5|0.01|0.01|
|PHU11H-60|60|8.5|4|41.5|42|60|2.5|0.01|0.01|
|PHU14H|65.4|10|3|49.5|50|70|/|0.01|0.01|
|PHU17H|67.5|10.5|3|59.5|60|80|/|0.01|0.01|
|PHU20H|73|12.5|4|69.5|70|90|/|0.01|0.01|
|PHU25H|78|16|4|84.5|85|110|/|0.01|0.01|
|PHU32H|122|22|5|109.5|110|142|/|0.01|0.01|
|PHU40H|123|26|5|134.5|135|170|/|0.01|0.01|

注：公差范围详见 **2D** 总成图

**Note: For tolerance ranges, please refer to the 2D assembly drawing.**

表 3-4 PHU 固定螺钉型号

Table 3-4 PHU Fixing Screw Specifications

|||固定关节螺丝|||法兰转接螺丝||
|---|---|---|---|---|---|---|
||**Joi**|**nt Fixing Screw**||**Fla**|**nge Adapter Scre**|**w**|
|型号<br>**Model**|螺丝型号<br>**Screw Type**|螺丝孔深度<br>**Screw Hole**<br>**Depth**|个数<br>**Qty**|螺丝型号<br>**Screw**<br>**Type**|螺丝孔深度<br>**Screw Hole**<br>**Depth**|个数<br>**Qty**|
|PHU08L|M2|4|8|M1.6|5+3（有效）|8|
|PHU11L|M2.5|5|8|M2.5|3+5（有效）|8|
|PHU11H-52|M2.5|5|8|M2.5|2.5+5（有效）|8|
|PHU11H-60|M2.5|5|8|M2.5|4+5（有效）|8|

---

**PDF page 58**

|PHU14H|M3|5.5|8|M3|9+6（有效）|8|
|---|---|---|---|---|---|---|
|PHU17H|M3|6|12|M3|9.5+6（有效）|16|
|PHU20H|M3|6|12|M3|11.5+6（有效）|16|
|PHU25H|M4|8|12|M4|14+8（有效）|16|
|PHU32H|M5|10|12|M5|21+8（有效）|16|
|PHU40H|M6|12.5|12|M6|25+10（有效）|16|

注：深度数字， **+** 号前面代表通孔长度， **+** 后面代表螺纹孔长度

Note: Regarding the depth notation (e.g., X+Y), the number before the '+' sign represents the

through-hole length, and the number after the '+' sign represents the threaded hole length.

![figure, page 58](user-manual-v1.27-figures/p058-1.png)

![figure, page 58](user-manual-v1.27-figures/p058-2.png)

图 3-3 RHU 安装示意图

Figure 3-3 RHU Installation Diagram

负载端止口的深度须严格按图 3-2 所示位置进行控制，具体模组型号对应的深度值见表

---

**PDF page 59**

3-3。连接法兰端面不得存在披锋或其他凸起；钻孔时需注意避免孔口产生凸起或披锋。

The depth of the load end stop must be strictly controlled according to the position shown in Figure 3-2. The specific depth values corresponding to different module models are shown in Table 3-3. The flange end face must not have burrs or other protrusions; care should be taken to avoid burrs or protrusions at the hole opening when drilling.

注释： L0 关节长度，L1 止口深度，D0 输出轴直径，D1 钢轮直径，D2 减速器直径， D3 关节安装面直径，固定螺丝即固定关节螺丝，法兰螺丝即输出旋转端固定螺丝。

Notes: L0: Joint Length, L1:Mounting Register Depth, L2:Output Shaft Length, D0: Output Shaft Diameter, D1: Steel Wheel Diameter, D2:Reducer Diameter, D3:Joint Mounting Surface Diameter Fixing Screw (joint fixing screw),Flange Screw (output rotating end fixing screw).

表 3-5 RHU 安装尺寸(单位为 mm)

Table 3-3 RHU Installation Dimensions (Unit: mm)

|型号<br>**Model**|**L0**|**L1**|**D0**|**D1**|**D2**|**D3**|止口圆度<br>**Register**<br>**Roundness**|止口平面度<br>**Register**<br>**Flatness**|
|---|---|---|---|---|---|---|---|---|
|RHU14L|50|2|32|42|52|/|0.03|0.03|
|RHU17L|51.8|2|38|49|60|/|0.03|0.03|
|RHU20L|53|2|47|59|70|/|0.03|0.03|
|RHU25L|63.5|2.1|59|69|80|/|0.03|0.03|
|RHU32H|119.5|/|26|/|120|137|/|/|
|RHU40H|131.5|/|32|/|130|146|/|/|

注：公差范围详见 2D 总成图

Note: For tolerance ranges, please refer to the 2D assembly drawing.

表 3-6 RHU 固定螺钉型号

Table 3-6 RHU Fixing Screw Specifications

||固定关节螺丝|法兰转接螺丝||
|---|---|---|---|
||**Joint Fixing Screw**|**Flange Adapter Scre**|**w**|
|型号|螺丝型号<br>螺丝孔深度<br>个数|螺丝型号<br>螺丝孔深度|个数|

---

**PDF page 60**

|**Model**|**Screw Type**|**Screw Hole**<br>**Depth**|**Qty**|**Screw**<br>**Type**|**Screw Hole**<br>**Depth**|**Qty**|
|---|---|---|---|---|---|---|
|RHU14L|M2.5|5|12|M3|5|8|
|RHU17L|M3|5.5|12|M3|6.3|12|
|RHU20L|M3|5.5|12|M3|6|12|
|RHU25L|M3|6|16|M3|6|12|
|RHU32H|M10|9|8|M4|4.5(通孔<br>through-hole)|16|
|RHU40H|M10|9|8|M4|4.5(通孔<br>through-hole)|16|

注意：未按规范安装关节输出法兰，可致输出轴永久变形。

Important: Not installing the joint output flange properly can cause the output shaft to become permanently deformed..

L1 安装止口深度的设定旨在确保：①输出法兰的径向定位精度②负载力矩可通过输出 法兰止口有效传递至直接支撑外部负载的精密交叉滚子轴承，建议安装深度为止口 3/5 以上。

The setting of the L1 installation stop depth is intended to ensure ① the radial positioning accuracy of the output flange, and ② that the load torque can be effectively transmitted via the output flange register to the precision cross roller bearing which directly supports the external load.

力控线束避位要求：力控关节信号插头避位深度需增加至 > 8 mm.

The signal-connector clearance depth on the force-controlled joint shall be increased to > 8 mm.

客户负载法兰止口：圆度、平面度应尽量接近规定值；偏差过大会使模组输出端受力不 均，引发异响或抖动

Customer load flange stop: Roundness and flatness should be as close to the specified values as possible; excessive deviation can cause uneven stress on the module output, leading to abnormal noise or vibration.

---

**PDF page 61**

##### 3.3.3 螺丝扭矩标准

Screw Torque Standard

##### 螺丝锁紧力参照下表 3-5

Screw fastening forces shall comply with Table 3-5 below.

表 3-7 螺丝锁紧扭矩表

Table 3-7 Screw Fastening Torque Table

|**Screw Size**|M1.6|M2|M2.5|M3|M4|M5|M6|M10|
|---|---|---|---|---|---|---|---|---|
|锁紧扭矩（N*m）|||||||||
||0.3|0.6|1.2|2|4|9|15|60|
|Fastening Torque (N.m)|||||||||

注：锁紧扭矩不仅与螺丝强度有关，而且与内螺纹强度有关，螺丝强度推荐 12.9 级。

Note: The fastening torque depends not only on the screw strength grade but also on the strength of the internal threads. A screw strength grade of 12.9 is recommended.

#### 3.4 负载安装指南

Load Installation Guide

##### 3.3.1 确认使用弯矩

Confirm Working Tilting Moment

最大倾覆静力矩为外部负载在输出端产生的最大静态倾覆力矩，需满足以下要求：

式中：

The maximum overturning static moment refers to the maximum static overturning moment

generated by the external load at the output end, which shall meet the following requirements:

Mmɑx=Frmɑx (Lr + R)+Famɑx·La ≤ Mc

###### 表 3-8 弯矩公式说明

Table 3-8 Moment Formula Explanation

|符号|含义|单位|取值来源|
|---|---|---|---|
|**Symbol**|**Description**|**Unit**|**Source**|
|Mmɑx|最大静态倾覆力矩<br>Maximum static overturningmoment|N*m|参照图3-4<br>refer to Figure 3-4|
|Frmɑx|最大径向载荷<br>Maximum radial load|N|参照图3-4<br>refer to Figure 3-4|

---

**PDF page 62**

|符号<br>**Symbol**|含义<br>**Description**|单位<br>**Unit**|取值来源<br>**Source**|
|---|---|---|---|
|Famɑx|最大轴向载荷<br>Maximum axial load|m|参照图3-4<br>refer to Figure 3-4|
|Lr|径向载荷悬臂长度<br>Overhanglength for radial load|m|参照图3-4<br>refer to Figure 3-4|
|La|轴向载荷作用点距离<br>Distance to axial load applicationpoint|m|参照图3-4<br>refer to Figure 3-4|
|R|柔轮分度圆半径<br>Pitch circle radius of the flexspline|m|见表3-9<br>See Table 3-9|
|Mc|额定容许倾覆力矩<br>Rated allowable overturningmoment|N*m|见表3-9<br>See Table 3-9|

表 3-9 关节负载能力表

Table 3-9 Joint Load Capacity Table

|关节型号<br>**Joint**|滚子节圆直径<br>**Roller Bearing**<br>**Pitch Diameter**|偏置量<br>**Offset**<br>**R**|基本动<br>**Basic D**<br>**Load**|额定负载<br>**ynamic**<br>**Rating**|基本静额<br>**Basic sta**<br>**lo**|定负载<br>**tic rated**<br>**ad**|容许<br>**Allowa**<br>**mo**|静力矩<br>**ble static**<br>**ment**|
|---|---|---|---|---|---|---|---|---|
|**Model**|**dp**|||**C**|**C**|**o**||**Mc**|
||m|m|KN|Kgf|KN|Kgf|Nm|Kgfm|
|PHU08|0.031|0.0067|1.4|143|1.8|184|9|0.9|
|PHU11L-52|0.04|0.009|2.3|235|3.2|326|16|1.6|
|PHU11H-52|0.04|0.014|2.3|235|3.2|326|30|3.1|
|PHU11H-60|0.042|0.0135|2.3|235|3.2|326|30|3.1|
|PHU14|0.05|0.016|6.9|703|10.6|1081|42|4.3|
|PHU17|0.059|0.0184|10.8|1104|16.8|1712|78|8.0|
|PHU20|0.0705|0.0195|16.2|1653|25.2|2574|141|14.4|
|PHU25|0.085|0.0239|23.5|2395|36.5|3725|243|24.8|
|PHU32|0.108|0.0364|32.5|3314|54.7|5577|465|47.4|
|PHU40|0.134|0.044|43.7|4453|77.9|7941|820|83.6|
|PHU14-F|0.035|0.0095|4.7|480|6.1|620|41|4.2|
|PHU17-F|0.0425|0.0095|5.3|540|7.6|770|64|6.5|
|PHU20-F|0.05|0.0095|5.8|590|9.0|920|91|9.3|
|PHU25-F|0.062|0.0115|9.6|980|15.1|1540|156|16|

The same page, laid out as printed:

```text
 符号                        含义                  单位                                    取值来源
Symbol                                                                                Source
Famɑx              Description                 Unit
                                                                                    参照图 3-4
   Lr         最大轴向载荷                                                            refer to Figure 3-4
   La                                                      m
   R                                                                                参照图 3-4
  Mc       Maximum axial load                                                   refer to Figure 3-4
关节型号             径向载荷悬臂长度                                                           参照图 3-4
  Joint                                                           m             refer to Figure 3-4
 Model
           Overhang length for radial load                                           见表 3-9
                                                                                  See Table 3-9
                     轴向载荷作用点距离
                                                                       m             见表 3-9
                                                                                  See Table 3-9
           Distance to axial load application point
                     柔轮分度圆半径
                                                                    m
           Pitch circle radius of the flexspline
                     额定容许倾覆力矩                  N*m
           Rated allowable overturning moment
                                   表 3-9 关节负载能力表
                                  Table 3-9 Joint Load Capacity Table
           滚子节圆直径          偏置量     基本动额定负载                                基本静额定负载               容许静力矩
           Roller Bearing  Offset  Basic Dynamic                          Basic static rated  Allowable static
           Pitch Diameter            Load Rating
                              R                                                   load            moment
                  dp                        C                                     Co                 Mc
           m                   m   KN          Kgf                        KN    Kgf           Nm     Kgfm
PHU08      0.031           0.0067  1.4         143                        1.8   184           9      0.9
PHU11L-52  0.04            0.009   2.3         235                        3.2   326           16     1.6
PHU11H-52  0.04            0.014   2.3         235                        3.2   326           30     3.1
PHU11H-60  0.042           0.0135  2.3         235                        3.2   326           30     3.1
PHU14      0.05            0.016   6.9         703                        10.6  1081          42     4.3
PHU17      0.059           0.0184  10.8        1104                       16.8  1712          78     8.0
PHU20      0.0705          0.0195  16.2        1653                       25.2  2574          141    14.4
PHU25      0.085           0.0239  23.5        2395                       36.5  3725          243    24.8
PHU32      0.108           0.0364  32.5        3314                       54.7  5577          465    47.4
PHU40      0.134           0.044   43.7        4453                       77.9  7941          820    83.6
PHU14-F    0.035           0.0095  4.7         480                        6.1   620           41     4.2
PHU17-F    0.0425          0.0095  5.3         540                        7.6   770           64     6.5
PHU20-F    0.05            0.0095  5.8         590                        9.0   920           91     9.3
PHU25-F    0.062           0.0115  9.6         980                        15.1  1540          156    16
```

---

**PDF page 63**

|关节型号<br>**Joint**<br>**Model**|滚子节圆直径<br>**Roller Bearing**<br>**Pitch Diameter**<br>**dp**|偏置量<br>**Offset**<br>**R**|基本动<br>**Basic D**<br>**Load**<br>|额定负载<br>**ynamic**<br>**Rating**<br>**C**|基本静<br>**Basic sta**<br>**lo**<br>**C**|额定负载<br>**tic rated**<br>**ad**<br>**o**|容许<br>**Allowab**<br>**mo**<br>**M**|静力矩<br>**le static**<br>**ment**<br>**c**|
|---|---|---|---|---|---|---|---|---|
|RHU14|0.035|0.007|4.26|435|5.46|557|35|3.6|
|RHU17|0.041|0.0088|4.76|486|6.3|643|50|5.1|
|RHU20|0.051|0.0085|5.78|590|9|918|72|7.4|
|RHU25|0.06|0.01|7.31|746|11.71|1194|85|8.7|
|RHU32|0.08|0.013|15.0|1530|25.0|2550|313|32|
|RHU40|0.096|0.0145|21.0|2170|36.5|3720|450|46|
|RHU14-F|0.035|0.007|2.13|217|2.73|278|12|1.2|
|RHU17-F|0.041|0.0088|2.3|235|3.2|326|30|3.1|
|RHU20-F|0.051|0.0085|2.9|296|4.3|439|37|3.8|
|RHU25-F|0.06|0.01|5.2|530|8.1|826|62|6.3|

基本额定动载荷 **C** ：指交叉滚子轴承在纯径向载荷下运转 100 万转时，90%的轴承不发 生疲劳剥落的最大径向载荷。

**Basic Dynamic Load Rating (C):** Defined as the constant radial load that a crossed roller bearing can endure for 1 million revolutions with 90% reliability against fatigue spalling, under purely radial loading conditions.

基本额定静载荷 **Co** ：指轴承最大承载滚动体与滚道接触中心处产生 4200MPa 接触应力 时，轴承所能承受的最大静态径向载荷，此时滚动体永久变形量不超过滚动体直径的 0.0001。

**Basic Static Load Rating (C₀):** Defined as the maximum static radial load the bearing can withstand when the contact stress at the center of the most heavily loaded rolling element-to-raceway contact reaches 4200 MPa. Under this load, the permanent deformation of the rolling element shall not exceed 0.0001 times its diameter.

额定容许倾覆力矩 **Mc** ：指输出端在保证传动精度、无永久变形的前提下，可长期承受 的最大静态倾覆力矩，为负载校核的核心基准值。

**Rated Permissible Overturning Moment (M꜀):** Defined as the maximum static overturning

The same page, laid out as printed:

```text
关节型号     滚子节圆直径          偏置量       基本动额定负载                   基本静额定负载               容许静力矩
  Joint  Roller Bearing  Offset    Basic Dynamic             Basic static rated  Allowable static
 Model   Pitch Diameter              Load Rating
                            R                                        load            moment
 RHU14          dp                          C                        Co                 Mc
                         0.007
               0.035               4.26    435               5.46  557           35   3.6
RHU17    0.041           0.0088    4.76    486               6.3   643           50   5.1
RHU20    0.051           0.0085    5.78    590               9     918           72   7.4
RHU25    0.06            0.01      7.31    746               11.71 1194          85   8.7
RHU32    0.08            0.013     15.0  1530                25.0  2550          313  32
RHU40    0.096           0.0145    21.0  2170                36.5  3720          450  46
RHU14-F  0.035           0.007     2.13    217               2.73  278           12   1.2
RHU17-F  0.041           0.0088    2.3     235               3.2   326           30   3.1
RHU20-F  0.051           0.0085    2.9     296               4.3   439           37   3.8
RHU25-F  0.06            0.01      5.2     530               8.1   826           62   6.3
     基本额定动载荷 C：指交叉滚子轴承在纯径向载荷下运转 100 万转时，90%的轴承不发
生疲劳剥落的最大径向载荷。
Basic Dynamic Load Rating (C): Defined as the constant radial load that a crossed roller
bearing can endure for 1 million revolutions with 90% reliability against fatigue spalling, under
purely radial loading conditions.
     基本额定静载荷 Co：指轴承最大承载滚动体与滚道接触中心处产生 4200MPa 接触应力
时，轴承所能承受的最大静态径向载荷，此时滚动体永久变形量不超过滚动体直径的 0.0001。
Basic Static Load Rating (C₀): Defined as the maximum static radial load the bearing can
withstand when the contact stress at the center of the most heavily loaded rolling
element-to-raceway contact reaches 4200 MPa. Under this load, the permanent deformation of the
rolling element shall not exceed 0.0001 times its diameter.
     额定容许倾覆力矩 Mc：指输出端在保证传动精度、无永久变形的前提下，可长期承受
的最大静态倾覆力矩，为负载校核的核心基准值。
Rated Permissible Overturning Moment (M꜀): Defined as the maximum static overturning
```

---

**PDF page 64**

moment that can be applied to the output end over the long term without compromising transmission accuracy or causing permanent deformation. It serves as the core reference value for load verification.

![figure, page 64](user-manual-v1.27-figures/p064-1.png)

```text
图 3-4 外部负载作用图
```

Figure 3-4 External Load Effect Diagram

示例：已知选用 PHU20，La=0.3m,Lr=0.1m,Frmax=600N,Famax=50N。查表 3-8 得 R=0.0195m， Mc=141Nm。

Example: Given the selection of model PHU20, with La=0.3m,Lr=0.1m,Frmax=600N,Famax=50N, R=0.0195m，Mc=141Nm.

代入公式：

Substituting into the formula:

Mmɑx=Frmɑx (Lr + R)+Famɑx·La=600*（0.1+0.0195）+50*0.3=86.7Nm 因为 Mmɑx（86.7Nm）＜ Mc（141Nm），符合弯矩使用要求。

Since Mmɑx（86.7Nm）＜ Mc（141Nm）the bending moment requirement is satisfied.

注：规格书中 Fa 与 Fr 呈互斥耦合关系，单一方向满载时另一方向应降额使用；若 Fr 作 用点悬臂较长，应以 Mmɑx 校核为准，而非单独比对 Fa/Fr。

---

**PDF page 65**

**Note:** In the specification, and exhibit a mutually exclusive coupling relationship. When one direction operates at full load, the other must be derated. If the radial load has a significant overhang length, verification should prioritize rather than comparing or individually.

##### 3.3.2 确认主轴承寿命

Confirm Required Service Life

主轴承的使用寿命计算公式为：

The formula for calculating the service life of the main bearing is；

![figure, page 65](user-manual-v1.27-figures/p065-1.png)

###### 表 3-10 寿命公式说明

Table 3-10 Life Formula Description

|符号<br>**Symbol**|含义<br>**Description**|单位<br>**Unit**|取值来源<br>**Source**|
|---|---|---|---|
|L10|使用寿命<br>**Service Life**|Hour|--|
|Nav|平均输出转速<br>Average Output Speed|r/min|--|
|C|基本额定动负载<br>Basic Dynamic Load Rating|N|见表3-9<br>See Table 3-8|
|Pc|径向当量动负载<br>Radial Equivalent Dynamic Load|N|--|
|fw|负载系数<br>Load Factor|--|--|

𝑑 表 3-11 径向当量动负载公式 𝑃𝑃𝑍𝑍= 𝑋𝑋· �𝐹 **𝐹** 𝐹 **𝐹** +<sup>2(𝐹</sup><sup>**𝐹**𝐹</sup><sup>**𝐹**(𝐿𝐿𝐹𝐹+ 𝑅𝑅) + 𝐹</sup><sup>**𝐹**𝐹</sup><sup>**𝐹**⋅𝐿𝐿𝐹𝐹)</sup> �+ 𝑌𝑌∗𝐹 **𝐹** 𝐹 **𝐹**

Table 3-11 Radial Equivalent Dynamic Load Formula

|符号|含义|单位|取值来源|
|---|---|---|---|
|**Symbol**|**Description**|**Unit**|**Source**|
|Frav|平均径向负载<br>Average Radial Load|N|/|
|Faav|平均轴向负载<br>Average Axial Load|N|/|

---

**PDF page 66**

|符号<br>**Symbol**|含义<br>**Description**|单位<br>**Unit**|取值来源<br>**Source**|
|---|---|---|---|
|X|径向负载系数<br>Radial Load Factor|--|/|
|Y|轴向负载系数<br>Axial Load Factor|--|/|
|db|滚子的节圆直径<br>Pitch Diameter of Rollers|m|见表3-9<br>See Table 3-9|
|R|偏置量<br>Offset|m|见表3-9<br>See Table 3-9|
|Lr,La|--|m|见图3-4<br>See Fig. 3-4|
||表3-12|负载系数||

Table 3-12 Application Factor

|**Load Condition**|**fw**|
|---|---|
|无冲击和振动、平滑运转时<br>Smooth operation without shock or vibration|1~1.2|
|通常运转时<br>Normal operatingconditions|1.2~1.5|
|伴随冲击、振动运转时<br>Operation with shock and vibration|1.5~3|

平均负载的计算方法。径向负载和轴向负载变动时，如图3-5所示，需换算为平均负载， 确认轴承的使用寿命。

Methodology for Determining Average Load. When subjected to variable radial and axial loading conditions, the loads shall be converted into an average equivalent load, as illustrated in Fig. 3-5, to facilitate accurate bearing life verification.

---

**PDF page 67**

![figure, page 67](user-manual-v1.27-figures/p067-1.png)

###### 图 3-5 外部负载作用图

Figure 3-5 External Load Effect Diagram

平均径向负载：

Average radial load:

![figure, page 67](user-manual-v1.27-figures/p067-2.png)

平均轴向负载：

Average axial load:

![figure, page 67](user-manual-v1.27-figures/p067-3.png)

平均输出转数：

Average output revolutions:

![figure, page 67](user-manual-v1.27-figures/p067-4.png)

```text
第 52  页
```

---

**PDF page 68**

径向负载系数（X）、轴向负载系数（Y）的计算方法。

The calculation methods for the radial load factor (X) and the axial load factor (Y).

表 3-13 负载系数计算

Table 3-13

|负载系数|
|---|
|**Load Factor**|

![figure, page 68](user-manual-v1.27-figures/p068-1.png)

![figure, page 68](user-manual-v1.27-figures/p068-2.png)

|X|Y|
|---|---|
|1|0.45|
|0.67|0.67|

##### 3.3.3 确认安全系数

Confirm Safety Factor

一般情况下将基本额定静负载（Co）认定为当量静负载的容许值，但可根据使用条件 及要求条件确定其容许值。

In general, the basic rated static load (Co) is considered the permissible value of the equivalent static load, but its permissible value can be determined according to the usage conditions and requirement conditions.

![figure, page 68](user-manual-v1.27-figures/p068-3.png)

式中，Co 为基本额定静负载，Po 为径向当量静负载，可根据上述公式计算得出。 In the formula, Co is the basic rated static load, and Po is the equivalent radial stati c load, which can be calculated according to the above formula.

![figure, page 68](user-manual-v1.27-figures/p068-4.png)

式中，Frmax、Famax、Mmax 参照表3-8。不同使用条件下，静态安全系数的一般取值 参照表 3-14所示。

In the formula, Frmax, Famax, and Mmax refer to Table 3-8. Under different usage conditions, the general values of the static safety factor refer to Table 3-14.

---

**PDF page 69**

表 3-14 静态安全系数

Table 3-14 Static Safety Factor

|使用条件<br>Terms of Use|**fs**|
|---|---|
|需要较高旋转精度时<br>When high rotational accuracy is required|≥3|
|伴随振动、冲击时<br>During vibrations and impacts|≥2|
|通常运转条件时<br>Under normal operating conditions|≥1.5|

##### 3.3.4 警告与原则

Warnings and Principles

- ①严禁锤击：绝对禁止使用锤子或其他冲击工具将负载敲击到位。冲击载荷会瞬间损 坏柔轮和轴承。

No Hammering: It is strictly forbidden to use a hammer or other impact tools to drive the load into position. Impact loads can instantly damage the flex wheel and bearings.

②精确对中：负载轴孔与输出法兰必须完美对齐。任何强制性的偏心安装都会产生巨 大的附加弯矩，显著降低模组寿命。

Precise Alignment: The load shaft hole and output flange must be perfectly aligned. Any forced eccentric installation will generate significant additional bending moments, drastically reducing module life.

③扭矩控制：必须使用扭矩扳手，并严格按照规定的扭矩值紧固螺栓。这是防止松动 或过紧导致失效的唯一方法。

Torque Control: A torque wrench must be used, and bolts must be tightened strictly according to the specified torque values. This is the only method to prevent failure caused by loosening or over-tightening.

④清洁无尘：微小的颗粒物都会影响连接刚度和平行度，安装必须在清洁环境下进行。 Cleanliness: Minute particles can affect connection stiffness and parallelism. Installation

---

**PDF page 70**

must be performed in a clean environment.

- 1）预安装与对准

Pre-installation and Alignment

- ①在输出法兰螺栓上涂抹适量的螺纹锁固剂；

Apply an appropriate amount of thread locker to the output flange bolts.

- ②将螺栓先用手轻轻旋入负载的螺纹孔中 2-3 牙，不要拧紧；

Hand-start the bolts into the load's threaded holes for 2-3 threads; do not tighten.

- ③将负载小心地套在输出法兰上，利用螺栓进行初步的对准和悬挂。

Carefully place the load onto the output flange, using the bolts for preliminary alignment and temporary support.

- 2）分布交叉紧固

Cross-pattern Tightening

   - ①使用扭矩扳手，按照 “对角交叉”顺序 分步拧紧螺栓。第一步将所有螺栓拧至最终 扭矩值的 30%，第二步再次按对角顺序，将所有螺栓拧至最终扭矩值的 60%，第三步 按顺序将所有螺栓拧至 100%的规定扭矩值；

   - Using a torque wrench, tighten the bolts in a "diagonal crisscross pattern" in multiple steps. First, tighten all bolts to 30% of the final torque value. Second, following the same diagonal sequence, tighten all bolts to 60% of the final torque value. Finally, tighten all bolts to 100% of the specified torque in sequence.

   - ② 注意： 此分步交叉方法能确保负载被均匀地拉紧，贴合平顺，避免法兰面产生变形。 Note: This incremental cross-pattern method ensures the load is pulled evenly and seats flatly, preventing distortion of the flange face.

- 3）常见错误与后果

Common Errors and Consequences

- ①错误：使用锤子强行安装。后果：立即导致柔轮产生塑性变形或齿面压溃，模组报 废；

Error: Using a hammer to forcibly install. Consequence: Immediately causes plastic

---

**PDF page 71**

deformation of the flexible wheel or tooth surface crushing, resulting in module scrapping. ②错误：螺栓未按顺序或扭矩拧紧。后果：结合面受力不均，连接刚度下降，运行时 产生振动和异响，螺栓易松动脱落；

Error: Bolts not tightened in sequence or to the proper torque. Consequence: Uneven stress on the joint surface, reduced connection stiffness, vibration, and abnormal noise during operation, with bolts prone to loosening and falling off.

③错误： <mark>安装面有污物或毛刺。后果：负载与法兰接触不良，导致实际跳动远大于测 量跳动，影响精度，并产生附加弯矩；</mark>

Error: Contaminants or burrs on the installation surface. Consequence: Poor contact between the load and the flange, causing the actual runout to be much larger than the measured runout, affecting accuracy, and generating additional bending moments.

④错误： <mark>未使用螺纹锁固剂或未等待固化即运行。后果：在振动下螺栓极易松动，可 能导致负载脱落，引发严重事故。</mark>

Error: Not using thread-locking agent or running before it has cured. Consequence: Under vibration, bolts are highly likely to loosen, potentially causing the load to fall off and triggering serious accidents.

---

**PDF page 72**

## 四、电气连接

## Electrical Connections

#### 4.1 供电要求

Power Supply Requirements

##### 4.1.1 额定电压电流

Rated Voltage and Current

本设备采用 DC48V 电源供电（电源允许波动范围±10%），母线电压允许范围为 24V 至 60V。当检测到母线电压超过 60V 时，驱动器将触发过压报警；当电压低于 24V 时，则 会出现欠压报警。单关节额定电压电流如下表 4-1 所示。

This equipment uses a DC 48V power supply (with an allowable fluctuation range of ±10%), and the bus voltage range is 24V to 60V. If the bus voltage exceeds 60V, the driver will trigger an overvoltage alarm; if the voltage is below 24V, an undervoltage alarm will be triggered. The rated voltage and current for a single joint are shown in Table 4-1 below.

表 4-1 额定电压电流

Table 4-1  Rated Voltage and Current

|**Model**|**Voltage (V)**|**Current (A)**|
|---|---|---|
|PHU08L|48±10%|0.4|
|PHU11L/H|48±10%|1.3|
|PHU14H|48±10%|1.7|
|PHU17H|48±10%|3.8|
|PHU20H|48±10%|5|
|PHU25H|48±10%|8|
|PHU32H|48±10%|10|
|PHU40H|48±10%|18|
|RHU14L|48±10%|0.5|
|RHU17L|48±10%|1.3|

---

**PDF page 73**

|**Model**|**Voltage (V)**|**Current (A)**|
|---|---|---|
|RHU20L|48±10%|2|
|RHU25L|48±10%|3|
|RHU32H|48±10%|7|
|RHU40H|48±10%|14|

##### 4.1.2 正常运行最高电压

Maximum Operating Voltage

关节正常运行的最高电压为 DC60V，输入超过 60V 将导致关节无法正常运行，报警过 压。

使用电池（常见锂电池或其他种类蓄电池）供电时，再生能量可回灌至电池，因此通常 不需要外接额外的泄放电阻来抑制母线电压升高，但需注意电池的充电接受能力，并且还 需修改关节的最高容许与最低容许电压设定。

The maximum operating voltage for the joint is DC 60V. If the input voltage exceeds 60V, the joint will not operate normally, and an overvoltage alarm will be triggered.

When powered by a battery (commonly lithium batteries or other types of rechargeable batteries), regenerative energy can be returned to the battery. Therefore, it is generally not necessary to connect external discharge resistors to suppress the bus voltage rise. However, attention should be paid to the battery's charging capacity, and the joint's maximum and minimum allowable voltage settings should be modified.

##### 4.1.3 正常运行最低电压

Minimum Operating Voltage

关节正常运行的最低电压为 DC22V，低于 22V 将导致制动器无法正常打开。当输入电 压低于额定电压时将会降低实际最高转速，但不会降低转矩性能。

The minimum operating voltage for the joint is DC 22V. If the voltage drops below 22V, the brake will fail to release properly. When the input voltage is below the rated voltage, the actual

---

**PDF page 74**

maximum speed will decrease, but the torque performance will not be affected.

#### 4.2 接线图与引脚定义

Wiring Diagram and Pin Definitions

##### 4.2.1 电源接线说明

Power Wiring Instructions

本公司关节模组电源接线提供三种方式：单轴直连、树形拓扑连接与链型拓扑连接，示 意图分别参见图 4-1 至图 4-3。基于多轴协作应用中采用 48V 开关电源供电时的实际压降测 试结果，推荐按以下顺序选择接线方式：

The company’s joint module power wiring provides three options: single-axis direct connection, tree topology connection, and chain topology connection. The schematic diagrams are shown in Figures 4-1 to 4-3. Based on actual voltage drop test results when using a 48V switch power supply in multi-axis collaborative applications, the following wiring options are recommended:

注意： 关节在减速运行时会发电，导致母线电压升高，接入电源泄放模块可以将多余能 量通过电阻消耗，从而避免动能回馈导致的电源电压升高。

**Note:** When the joint is decelerating, it generates power, which leads to an increase in bus voltage. Connecting a power discharge module can consume the excess energy through resistors, preventing the bus voltage from rising due to energy recovery.

- ① <mark>单轴直连 ：为最优方式，接线电阻最小，线路损耗压降最低，适用于大功率模组；</mark> **Single-axis direct connection:** This is the optimal method, with the least wiring resistance and minimal line loss, suitable for high-power modules.

---

**PDF page 75**

![figure, page 75](user-manual-v1.27-figures/p075-1.png)

```text
图 4-1 单轴电源串联
```

Figure 4-1 Single-Axis Power Series Connection

- ② <mark>树形拓扑连接 ：性能较优；</mark>

**Tree topology connection:** This method offers better performance.

![figure, page 75](user-manual-v1.27-figures/p075-2.png)

```text
图 4-2 树形拓扑连接
```

Figure 4-2 Tree Topology Connection

- ③ <mark>链型拓扑连接 ：相较单轴直连与树形拓扑接线电阻较大，线路损耗压降明显，仅推 荐用于小功率模组。</mark>

**Chain topology connection:** Compared to single-axis direct and tree topology connections, this method has greater wiring resistance and noticeable line loss. It is only recommended for small-power modules.

---

**PDF page 76**

![figure, page 76](user-manual-v1.27-figures/p076-1.png)

图 4-3 链型拓扑连接

Figure 4-3 Chain Topology Connection

警告： 严禁在电源回路中串联其他用电设备，以免因不可预知的压降或电压波动导致模 组工作异常。

**Warning:** Never connect other electrical equipment in series within the power circuit. Any unforeseen voltage drop or fluctuation may cause abnormal module operation.

##### 4.2.2 CAN 通信接线说明

CAN Communication Wiring Instructions

![figure, page 76](user-manual-v1.27-figures/p076-2.png)

图 4-4 CAN 通信接线

Figure 4-4 CAN Communication Wiring

注意事项：

##### **Notes:**

- ①CAN 通信需采用双绞线，并应带独立屏蔽层。意优关节模组固定以 1Mbps 速率通信， CAN 总线最远通信距离为 25m（指距离最远两节点间）；

CAN communication must use a twisted-pair cable with an independent shield. The joint modules are set to communicate at a fixed rate of 1Mbps. The maximum communication

---

**PDF page 77**

distance for the CAN bus is 25m (refers to the distance between the two farthest nodes).

②请在控制器端与末端伺服的 CAN 接口处各并联一个 120Ω 终端电阻；

Please connect a 120Ω termination resistor at both the controller end and the CAN interface of the last servo drive.

③建立 CAN 通信前，请为每个关节模组设置唯一的 CAN ID；

Before establishing CAN communication, set a unique CAN ID for each joint module.

④E-GND 是机壳地，为电磁干扰和静电提供低阻抗泄放路径，提高设备稳定性。 E-GND is the chassis ground. It provides a low-impedance discharge path for electromagnetic interference (EMI) and electrostatic discharge (ESD), improving equipment stability.

##### 4.2.3 EtherCAT 通信接线说明

EtherCAT Communication Wiring Instructions

![figure, page 77](user-manual-v1.27-figures/p077-1.png)

图 4-5 EtherCAT 通信接线

Figure 4-5 EtherCAT Communication Wiring

##### 注意事项：

##### **Notes:**

EtherCAT 通信线应使用双绞屏蔽线，并独立屏蔽，以保证信号传输质量。 <mark>关节之间的 ECAT In 与 ECAT Out 接口接反，仍可能建立通信连接，但将导致 EtherCAT 主站控制器识 别到的伺服轴顺序与实际物理连接顺序不一致，可能影响多轴协同控制。</mark>

EtherCAT communication cables should use independently shielded twisted-pair cables to ensure signal transmission quality. If the ECAT In and ECAT Out interfaces between joints are connected in reverse, communication may still be established. However, this will cause the servo

---

**PDF page 78**

axis order recognized by the EtherCAT master controller to be inconsistent with the actual physical connection sequence, which may affect multi-axis coordinated control.

##### 4.2.4 UART 通信接线说明

UART Communication Wiring Instructions

![figure, page 78](user-manual-v1.27-figures/p078-1.png)

图 4-6 UART 通信接线

Figure 4-6 UART Communication Wiring

##### 4.2.5 STO 接线说明

STO Wiring Instructions

![figure, page 78](user-manual-v1.27-figures/p078-2.png)

图 4-7 STO 接线

Figure 4-7 STO Wiring 第 63 页

---

**PDF page 79**

注意事项： 两路 STO 必须同时接通 24V，关节才能正常运行。（两路冗余，防止一路 硬件失效）

**Precautions:** Both STO circuits must be connected to 24V at the same time for the joint to operate normally. (Two circuits provide redundancy to prevent hardware failure in one path)

#### 4.3 线缆与连接器选型建议

Cable and Connector Selection Recommendations

关节电源线与信号线选型规格如下表 4-2。

The recommended specifications for joint power and signal cables are shown in Table 4-2 below.

表 4-2 关节线缆规格

Table 4-2 Joint Cable Specifications

|模组型号<br>**Module**|信号接口<br>**Signal**|所需连接器型<br>号<br>**Recommende**|持续额定推荐<br>**Continuous D**<br>**Recommende**<br>**Specification**|线缆规格<br>**uty**<br>**d Cable**|机械臂推荐线缆<br>**Robotic Arm**<br>**Application**<br>**Recommended**<br>**Specification**|规格<br>**Cable**|
|---|---|---|---|---|---|---|
|**Series**|**Interface**|**d Connector**<br>**Model**|截面积<br>**Cross-sectio**<br>**nal**<br>**Area(mm²)**|**AWG#**|截面积<br>**Cross-sectiona**<br>**l Area (mm²)**|**AWG#**|
||CAN|GHR-03V-S|0.05~0.13|30~26|0.05~0.13|30~26|
|全系列|EtherCAT|GHR-05V-S|0.05~0.13|30~26|0.05~0.13|30~26|
|Full series|UART|GHR-04V-S|0.05~0.13|30~26|0.05~0.13|30~26|
||STO|GHR-04V-S|0.05~0.13|30~26|0.05~0.13|30~26|
|PHU08L||XT30UW-F|0.32|22|0.2|24|
|PHU11||XT30UW-F|0.32|22|0.32|22|
|PHU14H|电|XT30UW-F|0.32|22|0.32|22|
|PHU17H|48V源<br>|XT30UW-F|0.81|18|0.52|20|
|PHU20H|DC IN|XT30UW-F|0.81|18|0.52|20|
|PHU25H||XT30UW-F|1.31|16|0.81|18|
|PHU32H||XT30UW-F|1.31|16|1.31|16|

---

**PDF page 80**

|PHU40H|XT30UW-F|1.31|16|1.31|16|
|---|---|---|---|---|---|
|RHU14L|XT30UW-F|0.32|22|0.32|22|
|RHU17L|XT30UW-F|0.32|22|0.32|22|
|RHU20L|XT30UW-F|0.81|18|0.81|18|
|RHU25L|XT30UW-F|1.31|16|1.31|16|
|RHU32H|XT30UW-F|1.31|16|1.31|16|
|RHU40H|XT30UW-F|1.31|16|1.31|16|

#### 4.4 回收动能方法建议

#### Energy Recovery Methods Recommendations

在 48V 开关电源供电的模组系统中，电机在正常工作状态下由电源提供电能，驱动负 载运转。但在减速或制动过程中，电机转变为发电机状态，将机械动能转化为电能，回馈 至电源端。这一过程会导致电源母线电容电压上升，其回馈功率与负载扭矩及电机转速成 正比。若回馈能量过大，母线电压超过驱动器所设定的最高允许值（如 60V），系统将触 发过压保护并报错停机。表 4-3 提供了 3 种动能回收方式。

In a module system powered by a 48V switch power supply, the motor is powered by the supply and drives the load during normal operation. However, during deceleration or braking, the motor switches to generator mode, converting mechanical energy into electrical energy and feeding it back to the power supply. This process causes the bus capacitor voltage to rise, and the recovery power is proportional to the load torque and motor speed. If the recovered energy is too high and the bus voltage exceeds the maximum allowable value set by the driver (e.g., 60V), the system will trigger overvoltage protection and shut down. Table 4-3 provides three energy recovery methods.

推荐采用泄放电阻方式进行放电，这是一种成本低、结构简单且可靠性高的解决方案。 建议使用本公司 PD50 专用放电模块，该模块内置 50W 标准放电能力，并支持并联外接扩 展电阻，最大可将泄放功率提升至 550W，满足不同应用场景下的放电需求。

The use of a bleeder resistor (dump resistor) for discharge is recommended, as it is a low-cost,

---

**PDF page 81**

simple, and highly reliable solution. We recommend using our company's dedicated PD50 discharge module. This module has a built-in standard 50W discharge capability and supports connecting an external parallel expansion resistor, allowing the maximum bleed power to be increased up to 550W to meet the discharge requirements of different application scenarios.

表 4-3 动能回收方式

Table 4-3 Regenerative Braking Methods

|方法<br>**Method**|能量处理方式<br>**Energy**<br>**Handling**|适用场景<br>**Applicable Scenarios**|关键特点<br>**Key Characteristics**|
|---|---|---|---|
|泄放电阻<br>Bleeder<br>Resistor|消耗为热能<br>Dissipated as heat|小功率、间歇性制动<br>Low power, intermittent<br>braking|成本低，简单可靠效率低<br>Low cost, simple, reliable,<br>low efficiency|
|超级电容<br>Supercapacitor|暂存并复用<br>Temporarily<br>stored and reused|频繁启停、短时大功率回馈<br>Frequent start-stop,<br>short-term high-power<br>regeneration|响应快，循环寿命长<br>Fast response, long cycle<br>life|
|蓄电池<br>Battery|储存并复用<br>Stored and reused|需要能量回收的长期运行<br>系统<br>Long-term operating systems<br>requiring energy recovery|能效高，系统复杂<br>High energy efficiency,<br>complex system|

使用 PD50 泄放模块，各型号关节推荐并联外接扩展电阻规格如表 4-4 所示。

Table 4-4 Recommended Parallel Expansion Resistors for the PD50 Module

表 4-4 PD50 并联扩展电阻推荐

Table 4-4 Recommended Parallel Expansion Resistors for the PD50 Module

|关节型号<br>**Joint Model**|直流电源规格<br>**DC Power Supply Specification**|外接并联扩展电阻规格<br>**Recommended External Parallel**<br>**Expansion Resistor**|
|---|---|---|
|PHU11L/H|100W、48VDC|无需外接扩展<br>Not required|
|PHU14|200W、48VDC|无需外接扩展|

---

**PDF page 82**

|||Not required|
|---|---|---|
|PHU17|400W、48VDC|50W、5Ω|
|PHU20|400W、48VDC|50W、5Ω|
|PHU25|800W、48VDC|250W、5Ω|
|PHU32|800W、48VDC|250W、5Ω|
|PHU40|1200W、48VDC|250W、5Ω|
|RHU14L|100W、48VDC|无需外接扩展<br>Not required|
|RHU17L|200W、48VDC|无需外接扩展<br>Not required|
|RHU20L|400W、48VDC|50W、5Ω|
|RHU25L|800W、48VDC|250W、5Ω|
|RHU32H|800W、48VDC|250W、5Ω|
|RHU40H|1200W、48VDC|250W、5Ω|

---

**PDF page 83**

## 五、软件配置与调试

## Software Configuration and Debugging

#### 5.1 调试工具介绍与下载

Debugging Tool Introduction and Download

EYouServoStudio 是意优关节串口调试上位机，是一款专为关节设计的调试与控制软件。 该软件通过串口通信协议与谐波关节硬件连接，为用户提供直观的设备状态监控、参数配 置和运动控制功能。

EYouServoStudio is the upper computer serial debugging tool developed by EYou for joint modules. It is a debugging and control software specifically designed for the joints. This software connects with the harmonic joint hardware through the serial communication protocol, providing users with intuitive device status monitoring, parameter configuration, and motion control functions.

下载方式：

Download Methods:

- ① <mark>云链接下载：访问意优科意优关节资料包 -</mark> <u><mark>飞书云文档</mark></u> <mark>，根据您的产品型号搜索 并下载对应的调试软件和所需驱动。</mark>

   - <mark>Cloud Link Download: Access the EYou joint module documentation on Feishu Cloud Documents, search for your product model, and download the corresponding debugging software and required drivers.</mark>

- ② <mark>联系技术支持：通过技术支持获取最新版本软件资源。</mark>

   - <mark>Contact Technical Support: Obtain the latest version of the software resources through technical support.</mark>

#### 5.2 通信协议说明

#### Communication Protocol Explanation

PHU 系列采用标准 CANopen 或者 EtherCAT 通信协议，详细说明见《EYou-PHU 系列 关节 CANopen 与 EtherCAT 通信手册》，请前往意优帮助中心查找，或者联系技术支持。 第 68 页

---

**PDF page 84**

The PHU series uses the standard CANopen or EtherCAT communication protocol. For detailed instructions, please refer to the "EYou-PHU Series Joint CANopen and EtherCAT Communication Manual," available at the EYou Help Center, or contact technical support.

#### 5.3 首次上电配置向导

First Power-Up Configuration Wizard

##### 5.3.1 硬件接线

Hardware Wiring

串口引脚定义详见 <u>2.4.2 UART</u> 通信接口，接线说明详见 <u>4.2.4 UART 通信接线。电源引</u> 脚定义详见 <u>2.4.1 48V</u> 电源引脚，接线说明详见 <u>4.2.1 电源接线。</u>

The serial port pin definitions are detailed in section 2.4.2 UART Communication Interface, and the wiring instructions are described in section 4.2.4 UART Communication Wiring. The power pin definitions are detailed in section 2.4.1 48V Power Supply Pins, and the wiring instructions are described in section 4.2.1 Power Wiring.

##### 5.3.2 软件通信

Software Communication

①通信端口连接，下拉菜单选择可用端口（COM 口），通信参数默认，点击连接。

Communication Port Connection: From the dropdown menu, select the available port (COM port), use default communication parameters, and click Connect.

②控制权选择：控制权决定使用哪种通信协议下发指令。PC 是指电脑串口上位机， EtherCAT 是指 EtherCAT 主站，CANopen 是指 CANopen 主站（固件版本 V0.0.0.37 之后支 持）。

Control Selection: Control determines which communication protocol is used to issue commands. PC refers to the computer serial port host, EtherCAT refers to the EtherCAT master, and CANopen refers to the CANopen master (supported in firmware versions after V0.0.0.37).

---

**PDF page 85**

![figure, page 85](user-manual-v1.27-figures/p085-1.png)

图 5-1 通信连接

Figure 5-1 Communication Connection

- ③关节型号与固件信息确认。

Confirm Joint Model and Firmware Information.

![figure, page 85](user-manual-v1.27-figures/p085-2.png)

图 5-2 关节型号

Figure 5-2 Joint Model

---

**PDF page 86**

#### 5.4 参数设置与功能说明

Parameter Settings and Function Descriptions

出厂默认参数：P00（伺服电机参数）、P01（基本控制参数）、P02（位置控制参数）、 P03（速度控制参数）、P04（电流控制参数）、P05（故障与保护）、P06（辅助功能参数）、 P07（监控参数）

注：默认参数无特殊情况无需修改。

Factory Default Parameters: P00 (Servo Motor Parameters), P01 (Basic Control Parameters), P02 (Position Control Parameters), P03 (Speed Control Parameters), P04 (Current Control Parameters), P05 (Faults and Protection), P06 (Auxiliary Functions), P07 (Monitoring Parameters).

**Note:** The default parameters do not need modification unless specified otherwise.

![figure, page 86](user-manual-v1.27-figures/p086-1.png)

图 5-3 关节参数

Figure 5-3 Joint Parameters

#### 5.5 零点标定与回零流程

Zero Calibration and Zeroing Process

串口上位机零点标定是确保关节当前位置为零点。请按照指示操作：

Zero calibration ensures the current position of the joint is set to zero. Please follow the

instructions:

---

**PDF page 87**

- ① <mark>位置控制参数 P02.62（回零模式）默认 35 设置当前位置为零位；</mark>

<mark>Position control parameter P02.62 (zeroing mode) default setting 35 will set the current position to zero.</mark>

- ② <mark>位置控制参数 P02.63（回零启动），双击即可设置当前位置为零位。</mark>

   - <mark>Position control parameter P02.63 (zeroing start) allows you to set the current position to zero with a double-click.</mark>

- ③ <mark>点击保存，然后重启，即可标定当前位置为零位。</mark>

<mark>Click Save, then restart to set the current position as the zero position.</mark>

**<mark>SDO</mark>** <mark>控制： 设置模式 0x6060=6，0x6040=0x10，然后当前位置就是 0 点了，保存指令</mark>

- <mark>0x2130=1，然</mark> 后重启，即可标定当前位置为零位。

**<mark>SDO control:</mark>** <mark>set mode 0x6060=6, 0x6040=0x10, then the current position will be zero, and</mark>

<mark>save the command 0x2130=1. then restart to set the current position as the zero position.</mark>

![figure, page 87](user-manual-v1.27-figures/p087-1.png)

图 5-4 设置零位参数

Figure 5-4 Set Zero Position Parameter

#### 5.6 制动器控制与使能逻辑

#### Brake Control and Enabling Logic

关节模组中的制动器是断电抱闸、通电松闸，在上位机参数控制里可选择制动器的打开 是手动还是自动。

---

**PDF page 88**

The brake in the joint module is a power-off brake, which releases when powered on. In the upper computer parameter control, you can select whether the brake should be manually or automatically released.

- ① <mark>手动开制动器：与驱动器使能无关，只需给控制指令，即可打开关闭制动器。 Manual Brake Release: It is independent of the driver enable signal; the brake can be released or applied simply by sending a control command.</mark>

- ② <mark>自动开制动器：跟随驱动器使能命令，在伺服驱动器已使能且稳定（已经建立足够 扭矩）后，才能松开抱闸，在制动器完全抱闸后，才能断开伺服驱动器使能。 Automatic Brake Release: Follows the driver enable command. The brake will only release once the servo driver is enabled and stable (enough torque has been established). The servo driver enable will only be disabled after the brake is fully engaged.</mark>

![figure, page 88](user-manual-v1.27-figures/p088-1.png)

图 5-5 制动器控制参数

Figure 5-5 Brake Control Parameters

#### 5.7 STO（安全转矩关闭）功能

STO (Safe Torque Off) Function

表 5-1 STO 配置参数

Table 5-1 STO Configuration Parameters

|参数名称<br>**Parameter**<br>**Name**|串口地址<br>**Serial Port**<br>**Address**|范围<br>**Range**|默认值<br>**Default**<br>**Value**|功能说明<br>**Function Description**|
|---|---|---|---|---|
|STO故障|P053B|0~3|0|定义STO安全输入被触发（断开）时，驱动|

---

**PDF page 89**

|模式|（0x253B）|器的响应行为：|
|---|---|---|
|STO Fault||Defines the drive's response behavior when the|
|Mode||STO safety input is triggered (open):<br>**0**：关闭-STO功能失效，不产生任何提示。<br>（仅用于调试，禁止用于运行）<br>Disabled - The STO function is deactivated, and<br>no prompt is generated. (For debugging only,<br>prohibited during operation)<br>**1**：智能响应**-**STO触发时，若驱动器未使能<br>则产生报警；若已使能则报故障并紧急停机。<br>Smart Response - When STO is triggered, an<br>alarm is generated if the drive is not enabled; if<br>enabled, a fault is reported, and an emergency<br>stop is initiated.<br>**2**：仅报警-STO触发时，产生报警，恢复STO<br>信号即正常。<br>Alarm Only - When STO is triggered, an alarm<br>is generated; normal operation resumes once the<br>STO signal is restored.<br>**3**：仅故障-STO触发时，立即报故障并紧急<br>停机。<br>Fault Only - When STO is triggered, a fault is<br>reported immediately, and an emergency stop is<br>initiated.<br>**4**：仅故障-STO触发时，立即报故障并缓坡<br>停机。<br>Only when a fault-STO is triggered,|

---

**PDF page 90**

|||||immediately report the fault and stop the<br>machine with a ramp-down.|
|---|---|---|---|---|
|STO故障<br>恢复模式<br>STO Fault<br>Recovery<br>Mode|P053C<br>（0x253C）|0~1|0|定义STO安全输入恢复（闭合）后，驱动器<br>的恢复方式：<br>Defines the drive's recovery method after the<br>STO safety input is restored (closed):<br>**0**：手动恢复- STO故障/报警需手动清除（复<br>位）后才能继续运行。<br>Manual Recovery - The STO fault/alarm must<br>be cleared manually (reset) before operation can<br>continue.<br>**1**：自动恢复- STO信号恢复后，故障/报警自<br>动清除，驱动器可根据使能信号继续或恢复<br>运行。<br>Auto Recovery - After the STO signal is<br>restored, the fault/alarm is cleared<br>automatically, and the drive can continue or<br>resume operation based on the enable signal.|

---

**PDF page 91**

![figure, page 91](user-manual-v1.27-figures/p091-1.png)

图 5-6 STO 功能地址

Figure 5-6 STO Functional Address

配置建议说明：

Configuration Recommendations:

安全应用：在需要功能安全的场合，建议将 STO 故障模式设置为 1 或 3，以确保运 行中断动能立即停机；STO 故障恢复模式 应设置为 0（手动恢复），强制人工介入确认安 全。

Safety Applications: In applications requiring functional safety, it is recommended to set the STO Fault Mode to 1 or 3 to ensure immediate stoppage upon activation. The STO Fault Recovery Mode should be set to 0 (Manual Recovery) to enforce manual intervention for confirmation of safety.

调试应用：在调试阶段，可临时设置为 2-仅报警和 1-自动恢复，以便于排查线路，但 必须注意安全风险。

Debugging Applications: During the debugging phase, it can be temporarily set to 2 (Alarm Only) and 1 (Auto Recovery) to facilitate troubleshooting wiring, but safety risks must be noted.

警告：禁止在正常运行中将 STO 故障模式设为 0（关闭）。

Warning: It is prohibited to set the STO Fault Mode to 0 (Disabled) during normal operation.

---

**PDF page 92**

#### 5.8 位置全闭环

Position full closed-loop

关节模组默认出厂半闭环控制（以电机位置闭环），如果想要提高定位精度，可以使用 位置全闭环（以输出端位置闭环）.

模式修改：P02.1A 第二位置模式（0x221A:00- uint8）更改为 2。

Mode modification: P02.1A second position mode (0x221A) changed to 2.

保存：字典 0x2130:00 (uint8) 写入 1，即可保存。

Save Configuration：Write 1to Object Dictionary 0x2130:00(uint8) to save settings.

![figure, page 92](user-manual-v1.27-figures/p092-1.png)

图 5-7 位置全闭环模式

Figure 5-7 Full closed-loop position mode

#### 5.9 固件升级

Firmware Upgrade

重要警告： 固件升级存在风险，操作不当可能导致设备损坏。请确保在升级前已备份 重要参数。

**Important Warning:** Firmware upgrades carry risks, and improper operation may cause device damage. Please make sure to back up important parameters before upgrading. 1) <mark>串口升级方法</mark> Serial Port Upgrade Method

选择固件升级，选择.yam 文件；确定使用串口，点击升级， 部分版本有警告提醒可保 存重启即可清除 。

Select firmware upgrade. Select the .yam firmware file.Confirm using the serial port. Click Upgrade, Some versions have warnings that can be cleared by saving and restarting.

---

**PDF page 93**

![figure, page 93](user-manual-v1.27-figures/p093-1.png)

图 5-8 串口升级方法

Figure 5-8 Serial Port Upgrade Method

##### 2) FOE 升级方法

FOE Upgrade Method

Twincat 主站升级：online 界面选择升级，切换至 boot 状态，选择升级固件，名称：eyou, 密码：0x87654321。等升级完成，切换至 init 状态，电机即可重启。

Twincat master station upgrade: In the online interface, select upgrade, switch to boot mode, choose to upgrade firmware, and enter the password: 0x87654321. Wait for the upgrade to complete, switch to init mode, and the motor can restart.

![figure, page 93](user-manual-v1.27-figures/p093-2.png)

---

**PDF page 94**

###### 图 5-9 EtherCAT 升级方法

Figure 5-9 EtherCAT Upgrade Method

##### 3）CAN 升级方法

CAN Upgrade Method

![figure, page 94](user-manual-v1.27-figures/p094-1.png)

图 5-10 CAN 升级方法（版本＞61）

Figure 5-10 CAN Upgrade Method **(Version > 61)**

#### 5.10 SDK 二次开发

#### SDK Secondary Development

PHU 系列 SDK 是一套完整的软件开发工具包，它提供了丰富的应用程序编程接口 (API)。通过调用这些 API，高级用户或开发者可以在 PC、嵌入式主板（如树莓派、Jetson 系列）或自定义控制系统中，直接、灵活地控制关节。

获取 SDK：请访问我们的官方网站或联系技术支持获取最新版本的 SDK 及完整开发文 档。

The PHU series SDK is a complete software development toolkit that provides a rich set of application programming interfaces (APIs). By calling these APIs, advanced users or developers can directly and flexibly control the joints in a PC, embedded motherboard (e.g., Raspberry Pi, Jetson series), or custom control system, achieving complex motion trajectories.

Getting the SDK: Please visit our official website or contact technical support to obtain the latest version of the SDK and complete development documentation.

---

**PDF page 95**



---

**PDF page 96**

## 六、操作与运行

## Operation and Running

#### 6.1 正常运行模式

Normal Operating Mode

##### 6.1.1 位置模式

Position Mode

- ① <mark>点击使能；</mark>

<mark>Click enable;</mark>

- ② <mark>运动控制选项卡：运行模式选择位置模式；</mark>

<mark>Motion control tab: Select position mode for the operating mode;</mark>

- ③ <mark>运行方式：增量、绝对、往复（增量：相对于当前位置移动的偏移量，绝对：运动 到绝对的位置点，往复：当前位置与目标位置之间往返运动）；</mark>

- <mark>Running mode: Incremental, Absolute, or Repetitive (Incremental: Movement offset relative to the current position, Absolute: Move to an absolute position, Repetitive:</mark>

<mark>Back-and-forth motion between current and target positions);</mark>

- ④ <mark>移动距离：脉冲数；</mark>

<mark>Distance: Pulse count;</mark>

- ⑤ <mark>速度与加速度：给定允许的速度与加速度；</mark>

   - <mark>Speed and acceleration: Specify the allowed speed and acceleration;</mark>

- ⑥ <mark>运行与停止：点击运行即可运动，停止则会停止运行。</mark>

   - <mark>Run and Stop: Click run to move, click stop to halt movement.</mark>

---

**PDF page 97**

![figure, page 97](user-manual-v1.27-figures/p097-1.png)

图 6-1 位置模式

Figure 6-1 Position Mode

##### 6.1.2 速度模式

Speed Mode

- ① <mark>点击使能；</mark>

<mark>Click enable;</mark>

- ② <mark>运动控制选项卡：运行模式选择速度模式；</mark>

   - <mark>Motion control tab: Select speed mode for the operating mode;</mark>

- ③ <mark>运行方式：单次、往复；</mark>

<mark>Running mode: Single, Repetitive;</mark>

- ④ <mark>目标速度：目标速度 1、持续时间 1（0 为一直运行），目标速度 2、持续时间 2； Target speed: Target speed 1, Duration 1 (0 for continuous operation), Target speed 2, Duration 2;</mark>

- ⑤ <mark>速度与加速度：给定允许的速度与加速度；</mark>

   - <mark>Speed and acceleration: Specify the allowed speed and acceleration;</mark>

- ⑥ <mark>运行与停止：点击运行即可运动，停止则会停止运行。</mark>

---

**PDF page 98**

<mark>Run and Stop: Click run to move, click stop to halt movement.</mark>

![figure, page 98](user-manual-v1.27-figures/p098-1.png)

图 6-2 速度模式

Figure 6-2 Speed Mode

##### 6.1.3 电流模式

Current Mode

- ① <mark>点击使能；</mark>

   - <mark>Click enable;</mark>

- ② <mark>运动控制选项卡：运行模式选择电流模式；</mark>

   - <mark>Motion control tab: Select current mode for the operating mode;</mark>

- ③ <mark>运行方式：阶跃、脉冲；</mark>

   - <mark>Running mode: Step, Pulse;</mark>

- ④ <mark>电流指令：给定 Iq 电流；</mark>

   - <mark>Current command: Specify the Iq current;</mark>

- ⑤ <mark>持续时间：脉冲模式生效；</mark>

<mark>Duration: Pulse mode active;</mark>

- ⑥ <mark>运行与停止：点击运行即可运动，停止则会停止运行。</mark>

   - <mark>Run and Stop: Click run to move, click stop to halt movement.</mark>

      - 第 83 页

---

**PDF page 99**

![figure, page 99](user-manual-v1.27-figures/p099-1.png)

图 6-3 电流模式

Figure 6-3 Current Mode

##### 6.1.4 力矩模式(力控版本)

Torque Mode

- ① <mark>写入扭矩偏移量：空载状态将扭矩反馈（P07BD/0x27BD）写入扭矩偏移量</mark>

   - <mark>（P0452/0x2452）；</mark>

<mark>Write torque offset: In no-load condition, write the torque feedback (P07BD/0x27BD) into the torque offset (P0452/0x2452);</mark>

② <mark>点击使能；</mark>

<mark>Click to enable;</mark>

- ③ <mark>关节在外力为 0，扭矩反馈为 0 状态不会运动，当扭矩反馈与给定不一致时关节会 运动；</mark>

<mark>The joint will not move when external force is zero and torque feedback is zero. The joint will move when the torque feedback does not match the set value;</mark>

- ④ <mark>力矩控制环参数：额定扭矩（P0087/0x2087）、扭矩环比例增益（P0450/0x2450）、</mark>

   - <mark>扭矩环积分增益（P0451/0x2451）、扭矩反馈低通滤波器频率（P0453/0x2453）； Torque control loop parameters: rated torque (P0087/0x2087), torque loop proportional</mark>

      - 第 84 页

---

**PDF page 100**

<mark>gain (P0450/0x2450), torque loop integral gain (P0451/0x2451), torque feedback</mark>

<mark>low-pass filter frequency (P0453/0x2453);</mark>

![figure, page 100](user-manual-v1.27-figures/p100-1.png)

图 6-4 力控模式

Figure 6-4 Current Mode

##### 6.1.5 力矩位置混合模式(MIT)

Mixed Integrated Torque Mode (MIT Mode)

##### 注：此模式目前仅支持 **CAN** 协议，详见通信手册

Note: This mode currently supports only CAN，Refer to the Communication Manual.

- ① <mark>运动控制选项卡：运行模式选择力矩位置混合模式；</mark>

<mark>Motion control tab: Select MIT Mode；</mark>

- ② <mark>加减速模式：单点规划、梯形规划；</mark>

<mark>Supported Acc/Dec Profiles: Single Point, Trapezoidal；</mark>

- ③ <mark>运行方式：单次、往复；</mark>

<mark>Running mode: Step, Pulse;</mark>

- ④ <mark>往复运动等待时间：两次运动之间等待时间；</mark>

---

**PDF page 101**

<mark>Reciprocating Dwell Time: The waiting interval between two consecutive movements.</mark>

- ⑤ <mark>目标位置：绝对位置;</mark>

<mark>Target Position: Adopts absolute position addressing mode；</mark>

- ⑥ <mark>速度与加速度：给定允许的速度与加速度；</mark>

<mark>Speed and acceleration: Specify the allowed speed and acceleration;</mark>

- ⑦ <mark>控制环参数：Kp(位置环增益)、Kd(速度环微分)、T_ff(扭矩前馈)。</mark>

<mark>Control loop parameters:Kp(Position Loop Proportional Gain)、Kd(Velocity Loop</mark>

<mark>Differential Gain)、T_ff(Torque Feedforward)</mark>

![figure, page 101](user-manual-v1.27-figures/p101-1.png)

图 6-5 MIT 模式

Figure 6-5 MIT Mode

#### 6.2 状态监控与数据读取

Status Monitoring and Data Collection

6.2.1 状态监控

Status Monitoring

选项窗口有个状态显示，可以显示关节的报警、位置、速度、电流、模式。

The options window has a status display that shows joint alarms, position, speed, current, and mode.

---

**PDF page 102**

![figure, page 102](user-manual-v1.27-figures/p102-1.png)

图 6-6 状态显示

Figure 6-6 Status Display

##### 6.2.2 数据采集

Data Collection

- ① <mark>通道配置：配置需要采集的数据；</mark>

   - <mark>Channel configuration: Configure the data to be collected;</mark>

- ② <mark>选择数据采集模式：触发、连续；</mark>

<mark>Select the data collection mode: Triggered, Continuous;</mark>

- ③ <mark>采集频率：最快 200HZ；</mark>

<mark>Collection frequency: Up to 200Hz;</mark>

- ④ <mark>点击采集：即可显示波形。</mark>

<mark>Click collect: The waveform will be displayed.</mark>

---

**PDF page 103**

![figure, page 103](user-manual-v1.27-figures/p103-1.png)

图 6-7 数据采集

Figure 6-7 Data Collection

##### 6.2.3 数据保存

Data Saving

- ① <mark>停止采集：点击停止采集数据；</mark>

<mark>Stop collection: Click to stop data collection;</mark>

- ② <mark>保存数据：保存为图片或者文件 CSV。</mark>

<mark>Save data: Save as an image or CSV file.</mark>

![figure, page 103](user-manual-v1.27-figures/p103-2.png)

图 6-8 数据保存

Figure 6-8 Data Saving

---

**PDF page 104**

#### 6.3 异常状态处理与复位

#### Abnormal Status Handling and Reset

若关节出现报警，可以尝试清除故障，在故障与报警栏可以显示故障原因。

If an alarm occurs in the joint, you can attempt to clear the fault. The fault cause will be

displayed in the fault and alarm section.

![figure, page 104](user-manual-v1.27-figures/p104-1.png)

图 6-9 异常报警

Figure 6-9 Abnormal Alarm

#### 6.4 PID 参数调节

PID Parameter tuning

6.4.1 速度环调节

Speed Loop Tuning

- 1） <mark>速度环带宽调节（串口地址 P03.03，总线地址 0X2303）</mark>

<mark>Speed Loop Bandwidth Tuning (Serial Address P03.03, Bus Address 0x2303)</mark>

- 参数说明：速度环带宽用于设定速度环的整体响应频率范围，等效于提高速度环比例增

- 益（KP）的作用效果。

Parameter Description: The speed loop bandwidth sets the overall response frequency range

of the speed loop, producing an effect equivalent to increasing the speed loop proportional gain

---

**PDF page 105**

(KP).

调大 ：速度环响应加快，指令跟随能力增强；若取值过大，易引起速度震荡、机械共振 及噪声增大。

**Increasing:** Speeds up speed loop response and enhances command tracking capability. Excessive values may cause speed oscillation, mechanical resonance, and increased noise.

调小 ：运行更平稳，抗负载扰动能力增强；若取值过小，速度响应迟缓，动态跟随误差 增大。

**Decreasing:** Results in smoother operation and stronger resistance to load disturbances.

Excessive reduction leads to sluggish speed response and increased tracking error.

![figure, page 105](user-manual-v1.27-figures/p105-1.png)

图 6-10 速度环带宽调节

Figure 6-10 Speed Loop Bandwidth Tuning

- 2） <mark>速度环积分时间常</mark> 数 <mark>调节（串口地址 P03.05，总线地址 0x2305）</mark>

<mark>Speed Loop Integral Time Constant Tuning (Serial Address P03.05, Bus Address 0x2305)</mark> 参数说明：速度环积分时间常数决定积分作用强弱，与理论积分增益 KI 呈反比关系（积 分时间越大 ≈ KI 越小）。

Parameter Description: The speed loop integral time constant determines the strength of the integral action, which is inversely proportional to the theoretical integral gain KI (larger integral time ≈ smaller KI).

---

**PDF page 106**

调大 ：积分作用减弱，速度波动减小，运行更平稳；若过大，消除稳态误差缓慢，低速 偏置难以修正。

**Increasing:** Weakens integral action, reduces speed fluctuation, and promotes smoother operation. If set too high, steady-state error elimination becomes slow, and low-speed bias is difficult to correct.

调小 ：积分收敛加快，可快速消除速度静差；若过小，易引发速度震荡、低频抖动。 **Decreasing:** Accelerates integral convergence, enabling faster elimination of speed static

error. If set too low, it may cause speed oscillation and low-frequency jitter.

![figure, page 106](user-manual-v1.27-figures/p106-1.png)

图 6-11 速度环积分时间常数调节

Figure 6-11 Speed Loop Integral Time Constant Tuning

##### 6.4.1 位置环调节

Position Loop Tuning

- 1） <mark>位置环带宽调节（串口地址 P02.29，总线地址 0x2229）</mark>

<mark>Position Loop Bandwidth Tuning (Serial Address P02.29, Bus Address 0x2229)</mark>

参数说明：位置环带宽用于设定位置环的整体响应频率范围，等效于提高位置环比例增 益（KP）的作用效果。

Parameter Description: The position loop bandwidth sets the overall response frequency

---

**PDF page 107**

range of the position loop, producing an effect equivalent to increasing the position loop proportional gain (KP).

调大 ：位置响应加快，跟随误差减小，轨迹贴合度提升；若过大，易引发机械高频抖动、 电机啸叫。

**Increasing:** Speeds up position response, reduces tracking error, and improves trajectory adherence. Excessive values may trigger high-frequency mechanical vibration and motor audible noise.

调小 ：位置运行更平稳，抗干扰能力增强；若过小，位置响应迟钝，轨迹滞后，跟随偏 差增大。

**Decreasing:** Results in smoother position control and enhanced disturbance rejection. Excessive reduction leads to sluggish position response, trajectory lag, and increased tracking

deviation.

![figure, page 107](user-manual-v1.27-figures/p107-1.png)

```text
图 6-12  速度环带宽调节
```

Figure 6-12Position Loop Bandwidth Tuning

---

**PDF page 108**

#### 6.5 常用功能

Common Parameter Functions

##### 6.5.1 重力补偿

Gravity Compensation

表 6-1 重力补偿参数

Table 6-1 Gravity Compensation Parameters

|参数串口地址**/**总线地址<br>**Parameter Serial**<br>**Address / Bus Address**|参数名称<br>**Parameter Name**|功能<br>**Function**|
|---|---|---|
|P05.2A/0x252A|重力补偿自适应使能<br>Gravity Compensation<br>Adaptive Enable|0- 禁止；1-使能;<br>0 - Disable; 1 - Enable<br>在“自调节补偿”模式下，系统会自动<br>学习和更新重力补偿所需的电流值。在<br>“固定值补偿”模式下，此功能通常不<br>激活。<br>In the "Self-tuning Compensation" mode,<br>the system will automatically learn and<br>update the current value required for<br>gravity compensation. In the "Fixed Value<br>Compensation" mode, this function is<br>typically not activated.|
|P05.2B/0x252B|重力补偿值<br>Gravity Compensation<br>Value|这是一个基准值。在“固定值补偿”模<br>式下，驱动器会持续输出这个电流。<br>This is a base value. In the "Fixed Value<br>Compensation" mode, the drive will<br>continuously output this current.|
|P05.2C/0x252C|重力补偿系数<br>Gravity Compensation|一个比例系数，用于微调“重力补偿值”<br>的实际输出效果。|

---

**PDF page 109**

||Coefficient|A proportional coefficient used to<br>fine-tune the actual output effect of the<br>"Gravity Compensation Value".|
|---|---|---|
|P05.2D/0x252D|重力补偿退出时间<br>Gravity Compensation<br>Ramp-down Time|当重力补偿需要停止时（例如切换到非<br>重力补偿模式，或收到停止命令），补<br>偿电流逐渐减小到零所用的时间。<br>The time it takes for the compensation<br>current to gradually decrease to zero when<br>gravity compensation needs to stop (e.g.,<br>when switching to a non-gravity<br>compensation mode, or upon receiving a<br>stop command).|
|P05.2E/0x252E|重力补偿模式选择<br>Gravity Compensation<br>Mode Selection|用法（各模式详解）：<br>Usage (Explanation of Each Mode):<br>0 -固定值补偿：最简单。驱动器持续<br>输出设定的“重力补偿值”。适用于负载<br>恒定、重力力矩不变的场景。<br>0 - Fixed Value Compensation: The<br>simplest. The drive continuously outputs<br>the set "Gravity Compensation Value".<br>Suitable for scenarios with constant load<br>and unchanging gravitational torque.<br>1 -自调节补偿：系统（通常在使能时）<br>自动运行一小段距离，通过检测维持速<br>度/位置所需的电流，自动计算并更新<br>“重力补偿值”。适用于负载会变化，或<br>每次安装负载不同的场合。|

---

**PDF page 110**

![figure, page 110](user-manual-v1.27-figures/p110-1.png)

```text
1 - Self-tuning Compensation: The system
(usually upon enabling) automatically
moves a small distance, detects the
current required to maintain
speed/position, and automatically
calculates and updates the "Gravity
Compensation Value". Suitable for
situations where the load may change, or
the installed load differs each time.
这是一个只读的监视参数，显示当前重
重力补偿实际值 力补偿实际输出的电流值。
P05.2F/0x252F  Gravity Compensation  This is a read-only monitoring parameter,
Actual Value  displaying the current actual output
current value of the gravity compensation.
```

![figure, page 110](user-manual-v1.27-figures/p110-2.png)

图 6-10 重力补偿

Figure 6-10 Gravity Compensation

---

**PDF page 111**

![figure, page 111](user-manual-v1.27-figures/p111-1.png)

图 6-11 重力补偿效果

Figure 6-11 Gravity Compensation Effect

##### 6.5.2 摩擦力补偿

Friction Compensation

功能说明：根据电机运行速度方向，补偿正反向摩擦力转矩，直接作用于速度环输出， 有效消除低速换向时的力矩突变和爬行现象。

Function Description：Compensates for positive and negative frictional torque based on the motor's speed direction. Applied directly to the output of the speed loop, this function effectively

eliminates torque spikes and stick-slip phenomena during low-speed direction changes.

P06.3A 正方向摩擦力补偿电流：字典 0x263A:00 (int32) 默认 0，取值范围-100～100。

- P06.3A Positive Friction Compensation Current：Object Dictionary: 0x263A:00(int32)

Default: 0 | Range: -100 to 100

- P06.3B 负方向摩擦力补偿电流：字典 0x263B:00 (int32) 默认 0，取值范围-100～100。 P06.3B Negative Friction Compensation Current：Object Dictionary: 0x263B:00(int32)

Default: 0 | Range: -100 to 100

P06.3C 正方向摩擦力补偿速度滞环：字典 0x263C:00 (int16) 默认 0，取值范围-1000～

1000。

---

**PDF page 112**

P06.3C Positive Friction Compensation Velocity Hysteresis ： Object Dictionary: 0x263C:00(int16)Default: 0 | Range: -1000 to 1000

P06.3D 负方向摩擦力补偿速度滞环：字典 0x263D:00 (int16) 默认 0，取值范围-1000～ 1000。

P06.3D Negative Friction Compensation Velocity Hysteresis ： Object Dictionary: 0x263D:00(int16)Default: 0 | Range: -1000 to 1000

保存：字典 0x2130:00 (uint8) 写入 1，即可保存。

Save Configuration：Write 1to Object Dictionary 0x2130:00(uint8) to save settings.

![figure, page 112](user-manual-v1.27-figures/p112-1.png)

图 6-12 摩擦力补偿

Figure 6-12 Friction Compensation

##### 6.5.3 位置环速度前馈

Position Loop Velocity Feedforward

功能说明：根据位置输入指令，计算出理论速度，直接作用于速度环输入，能有效提升 位置跟踪响应。通过 P02.2B（0x222B）调整速度前馈增益，内部前馈由位置指令自动微分 计算，外部前馈则通过 P02.22（0x2222）选择外部源后经 EtherCAT 对象 0x60B1 输入速 度值。

Function Description：Calculates the theoretical velocity based on the position command and applies it directly to the input of the speed loop, effectively improving position tracking response. The internal feedforward value is automatically derived by differentiating the position command. The external feedforward is selected via parameter P02.22 (0x2222) and inputs the velocity value

---

**PDF page 113**

via the EtherCAT object 0x60B1.

P02.22 速度前馈选择：字典 0x2222:00 (uint8) 默认 0，0=内部计算，1=外部输入。 P02.22 Velocity Feedforward Select：Object Dictionary: 0x2222:00(uint8)Default: 0

- 0 = Internal calculation, 1 = External input

P02.2B 速度前馈增益系数：字典 0x222B:00 (int32) 默认 0，取值范围 0～10000，单位 是 1/10000。

P02.2B Velocity Feedforward Gain Coefficient：Object Dictionary: 0x222B:00(int32) Default:

- 0 | Range: 0 to 10000，Unit: 1/10000

   - P02.2C 速度前馈滤波频率：字典 0x222C:00 (uint32) 默认 1000，取值范围 100～8000。 P02.2C Velocity Feedforward Filter Frequency ： Object Dictionary: 0x222C:00(uint32)

Default: 1000 | Range: 100 to 8000

P02.23 速度前馈外部输入：字典 0x60B1:00 (int32) 。

P02.23 Velocity Feedforward External Input：Object Dictionary: 0x60B1:00(int32)

保存：字典 0x2130:00 (uint8) 写入 1，即可保存。

Save Configuration：Write 1to Object Dictionary 0x2130:00(uint8) to save settings.

![figure, page 113](user-manual-v1.27-figures/p113-1.png)

图 6-13 位置速度前馈

Figure 6-13 Position and Velocity Feedforward

---

**PDF page 114**

##### 6.5.4 转矩前馈

Torque Feedforward

功能说明：转矩前馈用于提高伺服系统的动态响应性能，通过前馈补偿方式提前将转矩 指令叠加到电流环，减小位置/速度跟随误差。

Function Description：Torque feedforward enhances the dynamic response performance of the servo system. By superimposing the torque command onto the current loop in advance via feedforward compensation, it reduces position and speed following errors.

P03.0A 转矩前馈选择：字典 0x230A:00 (uint8) 默认 0，0-内部转矩前馈，1-外部输入 转矩前馈。

P03.0A Torque Feedforward Select：Object Dictionary: 0x230A:00(uint8)Default: 0，0 = Internal torque feedforward, 1 = External input torque feedforward.

P02.2D 转矩前馈增益系数：字典 0x222D:00 (uint32) 默认 0，取值范围 0～20000，单 位是 1/10000。

P02.2D Torque Feedforward Gain Coefficient：Object Dictionary: 0x222D:00(uint32)Default: 0 | Range: 0 to 20000，Unit: 1/10000.

P02.2E 转矩前馈滤波频率：字典 0x222E:00 (uint32) 默认 1000，取值范围 100～8000。 P02.2E Torque Feedforward Filter Frequency：Object Dictionary: 0x222E:00(uint32)

Default: 1000 | Range: 100 to 8000.

P03.0B 转矩前馈外部输入：字典 0x60B2:00 (int16) 。

P03.0B Torque Feedforward External Input: Object Dictionary: 0x60B2:00(int16) 保存：字典 0x2130:00 (uint8) 写入 1，即可保存。

Save Configuration：Write 1to Object Dictionary 0x2130:00(uint8) to save settings.

---

**PDF page 115**

![figure, page 115](user-manual-v1.27-figures/p115-1.png)

![figure, page 115](user-manual-v1.27-figures/p115-2.png)

图 6-14 转矩前馈

Figure 6-14 Torque Feedforward

##### 6.5.5 停机模式

Shutdown mode

关节内部支持停机模式选择（仅支持模式 0 和 3），默认模式 3（减速关闭抱闸停机）， 模式 0（直接关闭抱闸停机）

Internal joints support shutdown mode selection (only modes 0 and 3 are supported), with mode 3 as default (deceleration with brake release shutdown), and mode 0 (direct brake closure shutdown)

---

**PDF page 116**

![figure, page 116](user-manual-v1.27-figures/p116-1.png)

图 6-15 停机模式选择

Figure 6-15 Shutdown Mode Selection

##### 6.5.6 历史故障查询

Historical fault enquiry

历史故障可通过串口上位机查询，也可通过 0x2542 读取。

![figure, page 116](user-manual-v1.27-figures/p116-2.png)

图 6-16 历史故障

Figure 6-16 Historical Faults

---

**PDF page 117**

##### 6.5.7 软复位

Soft reset

软件复位：①通过串口上位机；②0x2600 写入 0x54534552 即可。

Software reset: ① via the serial port host computer, ② write 0x54534552 to 0x2600.

![figure, page 117](user-manual-v1.27-figures/p117-1.png)

图 6-17 软复位

Figure 6-17 Soft Reset

---

**PDF page 118**

## 七、维护与保养

## Maintenance and Care

#### 7.1 日常检查项目

Daily Inspection Items

日常检查旨在通过感官和简单工具发现潜在问题，防患于未然。

Daily inspections aim to detect potential problems through sensory checks and simple tools

to prevent issues before they arise.

表 7-1 日常检查项目

Table 7-1 Routine Inspection Items

|检查项目<br>**Inspection Item**|方法<br>**Method**|正常<br>**Normal**<br>**Condition**|异常<br>**Abnormal Condition**|
|---|---|---|---|
|异响与振动检查<br>Abnormal Noise<br>& Vibration<br>Check|在空载和负载低速运<br>行状态下，仔细听运行<br>声音<br>Listen carefully during<br>low-speed operation<br>under both no-load and<br>loaded conditions.|平稳、均匀的齿<br>轮啮合声<br>Smooth,<br>uniform gear<br>meshing sound.|尖锐的嘎吱声、周期性的撞击<br>声、不规则的咔哒声或异常振<br>动。这通常是润滑不良、齿轮<br>磨损或轴承损坏的早期迹象<br>Sharp screeching, periodic<br>knocking, irregular clicking, or<br>abnormal vibration. These are<br>often early signs of poor<br>lubrication, gear wear, or<br>bearing damage.|
|温升检查<br>Temperature Rise<br>Check|运行停止后（或在安全<br>条件下通过红外测温<br>枪），触摸或测量模组<br>外壳温度<br>Touch or measure the|温升在合理范<br>围内（通常外壳<br>温度不超过环<br>境温度+60°C）<br>Temperature rise|局部或整体过热、烫手。表明<br>可能存在过载、润滑不足或装<br>配不当等问题<br>Localized or overall<br>overheating, too hot to touch.|

---

**PDF page 119**

||module housing<br>temperature after<br>operation stops (or<br>safely with an infrared<br>thermometer).|is within a<br>reasonable range<br>(typically,<br>housing<br>temperature<br>does not exceed<br>ambient<br>temperature<br>+60°C).|Indicates potential issues like<br>overloading, insufficient<br>lubrication, or improper<br>assembly.|
|---|---|---|---|
|泄漏检查<br>Leakage Check|目视检查减速器密封<br>处（输出壳体外圈）是<br>否有油渍或油脂渗出<br>Visually inspect the<br>reducer seals (around<br>the output shaft<br>housing) for any oil<br>stains or grease<br>seepage.|完全干燥，无任<br>何油渍<br>Completely dry,<br>no signs of oil<br>or grease.|有明显的油脂泄漏。表明密封<br>圈可能老化或损坏，需要关注<br>Visible grease leakage.<br>Indicates that seals may be aged<br>or damaged and requires<br>attention.|
|外观与清洁检查<br>Appearance &<br>Cleanliness<br>Check|检查模组表面是否有<br>磕碰、划伤、锈蚀，并<br>清除表面的灰尘、油<br>污、切削液等污染物<br>Check the module<br>surface for bumps,<br>scratches, corrosion,<br>and remove<br>contaminants like dust,|外观干净<br>Clean<br>appearance.|外观有异常锈蚀或污染物<br>Presence of abnormal corrosion<br>or contaminants.|

---

**PDF page 120**

||oil, or cutting fluid.|||
|---|---|---|---|
|运行性能<br>Operational<br>Performance|观察运行是否平稳，有<br>无卡顿、抖动或定位精<br>度下降现象<br>Observe operation for<br>smoothness, checking<br>for jitter, stuttering, or<br>degradation in<br>positioning accuracy.|运行正常<br>Normal<br>operation.|任何性能下降都可能是内部<br>故障的前兆<br>Any performance degradation<br>could be a precursor to internal<br>failure.|

#### 7.2 定期维护

#### Periodic Maintenance

定期维护是计划性的、更深入的保养工作，需根据运行时间或使用周期严格执行。

Periodic maintenance is planned and more in-depth maintenance that must be performed

strictly according to operating time or usage cycles.

表 7-2 日常检查项目

Table 7-2 Routine Maintenance Items

|维护项目|周期|内容与步骤|
|---|---|---|
|**Maintenance Item**|**Frequency**|**Procedure and Details**|
|紧固件检查<br>Fastener Inspection|每月或每运行500小时<br>Monthly or every 500<br>operating hours|检查并重新紧固模组与机器<br>人结构之间的安装螺栓、电机<br>连接螺栓等所有紧固件。<br>Inspect and re-tighten all<br>fasteners, including the<br>mounting bolts between the|
|||module and the robot<br>structure, as well as the motor<br>connection bolts.|

---

**PDF page 121**

||每次更换润滑脂时或发现泄|检查输入轴和输出端的密封<br>圈（油封），如有老化、硬化、<br>裂纹或磨损，必须更换。|
|---|---|---|
|密封件更换|漏时|Inspect the sealing rings (oil|
|Seal Replacement|When replacing grease or if<br>leakage is detected|seals) on the input shaft and<br>output side. They must be<br>replaced if aging, hardening,<br>cracking, or wear is found.|
|润滑脂更换<br>Grease Replacement|/|/|

#### 7.3 存储条件与期限

Storage Conditions and Period

- 1） <mark>存储环境：</mark>

Storage Environment:

- ① <mark>温度与湿度：应存储在干燥、无冷凝的环境中。理想温度为 5°C ~ 35°C，相对湿度 应低于 70%。</mark>

<mark>Temperature and Humidity: Store in a dry, non-condensing environment. The ideal</mark>

<mark>temperature is 5°C ~ 35°C, and relative humidity should be below 70%.</mark>

- ② <mark>环境：远离腐蚀性化学品、酸、碱及盐分。防止灰尘和金属粉末侵入。</mark>

   - <mark>Environment: Keep away from corrosive chemicals, acids, bases, and salts. Prevent dust and metal powders from entering.</mark>

- ③ <mark>振动：存放地点应无强烈振动或冲击。</mark>

<mark>Vibration: The storage location should be free from strong vibrations or shocks.</mark>

- 2） <mark>存储姿态：以正常工作姿态放置于货架或垫板上，避免不必要的受力。</mark>

Storage Orientation: Store in the normal operating orientation on shelves or pads to avoid

unnecessary stress.

---

**PDF page 122**

- 3） <mark>防护措施：</mark>

Protective Measures:

   - ① <mark>所有外露加工面（如法兰面、轴端）应涂抹防锈油（如薄层凡士林或专用防锈剂）。 Apply anti-rust oil (such as a thin layer of petroleum jelly or special anti-rust agent) to all exposed processed surfaces (e.g., flange faces, shaft ends).</mark>

   - ② <mark>用防锈纸、塑料罩或防护帽覆盖接口和开口，防止灰尘和湿气进入。 Cover interfaces and openings with anti-rust paper, plastic covers, or protective caps to prevent dust and moisture from entering.</mark>

   - ③ <mark>对于全新未使用模组：内部已注有适量润滑脂，无需特殊处理。但长期存储需定期 运行（建议每 3-6 个月空载运行），使润滑脂均匀分布，防止轴承和齿轮工作表面 锈蚀。</mark>

      - <mark>For new, unused modules: An appropriate amount of grease is pre-lubricated internally, requiring no special initial handling. However, for long-term storage, it is recommended to perform periodic no-load operation (suggested every 3-6 months) to redistribute the grease evenly, preventing corrosion on the bearing and gear working surfaces.</mark>

- 4）存储期限：通常不超过 1 年，如果超过 1 年，在使用前，必须进行全面的检查，特别是 密封件是否老化。

Storage Period: Typically, do not exceed 1 year. If stored for longer than 1 year, a comprehensive inspection must be carried out before use, especially for sealing components that may have aged.

#### 7.4 维修与更换建议

#### Repair and Replacement Recommendations

维修注意事项：

Repair Notes:

- ① <mark>不可维修性：谐波减速器（柔轮、刚轮、波发生器）是高度精密的部件。严禁用户 或现场工程师自行拆解维修。任何非授权的拆装都可能导致永久性损坏和精度完全</mark>

---

**PDF page 123**

<mark>丧失；</mark>

<mark>Irreparability: The harmonic reducer (flexible wheel, rigid wheel, and wave generator) is a highly precise component. Users or on-site engineers must not attempt disassembly or</mark>

<mark>repair. Unauthorized disassembly may result in permanent damage and loss of precision.</mark>

- ② <mark>故障判断：如果日常和定期维护中发现严重异常（如持续异响、严重过热、巨大背 隙、卡死），应立即停机；</mark>

<mark>Fault Diagnosis: If serious abnormalities (e.g., continuous abnormal sounds, severe overheating, large backlash, or jamming) are found during daily or periodic maintenance, stop the machine immediately.</mark>

- ③ <mark>专业返厂：唯一的维修途径是将其返回给原制造商或授权维修中心。</mark>

   - <mark>Professional Return-to-Factory Service: The only authorized repair method is to return the module to the original manufacturer or an authorized service center.</mark>

寿命与更换建议：

Service Life and Replacement Recommendations:

谐波减速器的寿命通常以额定负载和转速下的运行小时数定义。即使保养得当，它也是 一个磨损件。当出现以下情况时，应计划更换：

The service life of a harmonic reducer is typically defined by its operating hours under rated load and speed. Even with proper maintenance, it is a wear part. Replacement should be planned when any of the following conditions occur:

- ① <mark>精度下降，无法通过控制系统补偿；</mark>

<mark>Positioning accuracy degrades beyond the compensation capability of the control system.</mark>

- ② <mark>背隙超过允许值，影响机器人绝对精度；</mark>

   - <mark>Backlash exceeds the allowable tolerance, adversely affecting the robot's absolute accuracy.</mark>

- ③ <mark>运行噪音和振动显著增大，经检查确认为内部损坏。</mark>

   - <mark>Operational noise and vibration increase significantly, and internal damage is confirmed through inspection.</mark>

---

**PDF page 124**

## 八、故障诊断与排除

## Fault Diagnosis and Troubleshooting

#### 8.1 故障代码

Fault Codes

故障及警告：关节的故障和警告按严重程度分级，可分为三级，第一类故障（I）、第 二类故障（II）、警告（III），严重程度：第一类故障 > 第二类故障 > 警告。

Faults and Warnings: The faults and warnings of the joint are classified into three levels based on severity: Class I faults (I), Class II faults (II), and warnings (III), with severity ranked as: Class I faults > Class II faults > warnings.

故障记录：EYouDrive 可记录最近 40 次的故障码以及故障发生时的时间等信息，可以通 过故障记录回溯功能查询过往故障记录清单。

Fault Records: EYouDrive can record the last 40 fault codes along with the time of occurrence. The fault record trace-back function allows you to query past fault records.

故障清除：在关节使能命令撤销，同时故障条件不再存在时，通过外部指令清除故障， 使得驱动器恢复到正常工作状态。若同一故障反复出现，请立即停止操作，并联系技术支 持，以免造成设备进一步损坏。清除故障的方法包括：

Fault Clearing: Faults are cleared through external instructions when the joint enable command is canceled and the fault condition no longer exists, allowing the driver to return to normal operation. If the same fault repeatedly occurs, stop operations immediately and contact technical support to prevent further damage to the equipment. Methods of clearing faults include:

通过 EYouStudio 软件工具栏的“故障清除”按键；

Using the "Fault Clear" button on the EYouStudio software toolbar; 通过 EtherCAT 上位机设置控制字 0x6040 的 bit7 产生上升沿；

Using the EtherCAT upper computer to set the control word 0x6040 bit7 to trigger a rising edge;

- 对于警告，当警告源消除后，警告自动清除。

---

**PDF page 125**

Using the EtherCAT upper computer to set the control word 0x6040 bit7 to trigger a rising

edge;

表 8-1 故障与警告码

Table 8-1 Fault and Warning Codes

|故障码<br>**Code**|故障名称<br>**Description**|故障类型<br>**Type**|故障<br>等级<br>**Level**|故障恢复<br>**Auto Reset**|
|---|---|---|---|---|
|E103|电流传感器异常|驱动器故障|I|否|
|（0x5210）|Current Sensor Error|Drive Fault||No|
|E107|写EEPROM失败|驱动器故障|II|是|
|（0x6321）|EEPROM Write Failure|Drive Fault||YES|
|E120|硬件过流|驱动器故障|I|否|
|（0x2222）|Hardware Over-Current|Drive Fault||No|
|E121|软件过流|驱动器故障|I|是|
|（0x2221）|Software Over-Current|Drive Fault||YES|
|E123|电机过温|驱动器故障|II|是|
|（0x4210）|Motor Over-Temperature|Drive Fault||YES|
|E124|驱动MOS过温|驱动器故障|II|是|
|（0x4310）|DriveMOSFETOver-Temperature|Drive Fault||YES|
|E125|驱动过载|驱动器故障|I|是|
|（0x2350）|Drive Overload|Drive Fault||YES|
|E126|堵转故障|驱动器故障|II|是|
|（0x7121）|Motor Stall|Drive Fault||YES|
|E127|电机过载|驱动器故障|II|是|
|（0x2351）|Motor Overload|Drive Fault||YES|
|E129|电机缺相|驱动器故障|II|是|
|（0x7122）|Motor Phase Loss|Drive Fault||YES|
|E130|直流母线过压|驱动器故障|II|是|

---

**PDF page 126**

|（0x3210） <br>E131<br>（0x3220）|DC Bus Over-Voltage<br>直流母线欠压<br>DC Bus Under-Voltage|Drive Fault<br>驱动器故障<br>Drive Fault|II|YES<br>是<br>YES|
|---|---|---|---|---|
|E139|内部错误|驱动器故障|I|否|
|（0xFF04）|Internal Error|Drive Fault||No|
|E140<br>（0xFF10）|驱动器参数初始化出错<br>Drive Parameter Initialization Error|驱动器故障<br>Drive Fault|II|否<br>No|
|E141<br>（0x6322）|MCU参数初始化校验错误<br>MCU Parameter Verification Error|驱动器故障<br>Drive Fault|II|否<br>No|
|E146<br>（0xFF06）|固件与驱动型号不兼容<br>The firmware is not compatible with<br>the driver model|驱动器故障<br>Drive Fault|II|否<br>No|
|E158<br>（0x6320）|参数EEPROM错误<br>Parameter EEPROM Error|驱动器故障<br>Drive Fault|II|否<br>No|
|E160<br>（0xFF24）|请执行保存和断电重启动作<br>Please Save Parameters and Power<br>Cycle|驱动器故障<br>Drive Fault|II|否<br>No|
|E161<br>（0xFF03）|请执行配置动作<br>Please Perform Configuration|驱动器故障<br>Drive Fault|II|是<br>YES|
|E203<br>（0x7510）|第一编码器通讯断线<br>Primary Encoder Communication<br>Loss|电机编码器故障<br>Motor/Encoder<br>Fault|I|是<br>YES|
|E204<br>（0x7511）|第二编码器通讯断线Secondary<br>Encoder Communication Loss|电机编码器故障<br>Motor/Encoder<br>Fault|II|是<br>YES|
|E206<br>（0x7521）|编码器型号初始化失败<br>Encoder Model Initialization Failure|电机编码器故障<br>Motor/Encoder|II|是<br>YES|

---

**PDF page 127**

|E209<br>（0x7515）|第一编码器CRC异常<br>Primary Encoder CRC Error|Fault<br>电机编码器故障<br>Motor/Encoder<br>Fault|I|是<br>YES|
|---|---|---|---|---|
|E210<br>（0x7513）|第二编码器CRC异常<br>Secondary Encoder CRC Error|电机编码器故障<br>Motor/Encoder<br>Fault|II|是<br>YES|
|E212<br>（0x7514）|双编码器位置偏差过大<br>Dual Encoder Position Mismatch|电机编码器故障<br>Motor/Encoder<br>Fault|II|是<br>YES|
|E213<br>（0x7512）|扭矩传感器通讯错误<br>Torque sensor communication error|电机编码器故障<br>Motor/Encoder<br>Fault|I|是<br>YES|
|E230<br>（0xFF11）|加载电机参数出错<br>Motor Parameter Loading Error|电机编码器故障<br>Motor/Encoder<br>Fault|II|是<br>YES|
|E301<br>（0x5454）|驱动禁止输入保护（STO）<br>Drive Safe Torque Off (STO)|应用故障<br>Application Fault|I|否<br>No|
|E302<br>（0x8611）|位置偏差过大<br>Position Error Excess|应用故障<br>Application Fault|I|是<br>YES|
|E303<br>（0x8400）|速度偏差过大<br>Velocity Error Excess|应用故障<br>Application Fault|II|是<br>YES|
|E304<br>（0x8401）|过速故障<br>Over-Speed Fault|应用故障<br>Application Fault|II|是<br>YES|
|E308<br>（0xFF35）|电子齿轮比计算溢出<br>Electronic Gear Ratio Calculation<br>Overflow|应用故障<br>Application Fault|II|是<br>YES|

---

**PDF page 128**

|E309<br>（0xFF36）|电子齿轮比超范围<br>Electronic Gear Ratio Out of Range|应用故障<br>Application Fault|II|是<br>YES|
|---|---|---|---|---|
|E323<br>（0xFF20）|急停触发<br>Emergency stop activated|应用故障<br>Application Fault|II|是<br>YES|
|E326<br>（0x8613）|回零失败<br>Homing Failure|应用故障<br>Application Fault|II|是<br>YES|
|E401<br>（0xFF31）|EtherCAT丢包<br>EtherCAT Packet Loss|现场总线故障<br>Fieldbus Fault|II|是<br>YES|
|E402<br>（0xFF32）|EtherCAT通讯状态未进OP<br>EtherCAT State Not Operational<br>(OP)|现场总线故障<br>Fieldbus Fault|II|是<br>YES|
|E403<br>（0xFF30）|EtherCAT网线未接<br>EtherCAT Cable Disconnected|现场总线故障<br>Fieldbus Fault|II|是<br>YES|
|E404<br>（0xFF34）|指令插补周期不支持<br>Command Interpolation Cycle Not<br>Supported|现场总线故障<br>Fieldbus Fault|II|是<br>YES|
|E405<br>（0xFF33）|PDO配置超出数量限制<br>PDO Configuration Count Exceeded|现场总线故障<br>Fieldbus Fault|II|是<br>YES|
|E406<br>（0x8130）|心跳丢失<br>Lost heartbeat|现场总线故障<br>Fieldbus Fault|II|是<br>YES|
|警告码<br>**Warning**<br>**Codes**|警告名称<br>**Warning Name**|警告类型<br>**Warning Type**|||
|A102|电机过载警告<br>Motor Overload Warning|驱动器警告<br>Drive Warning|||
|A104|母线欠压警告<br>Bus Under-Voltage Warning|驱动器警告<br>Drive Warning|||

---

**PDF page 129**

|A105|驱动过载警告<br>Drive Overload Warning|驱动器警告<br>Drive Warning|
|---|---|---|
|A126|软正限位开关有效<br>Soft Positive Limit Switch Active|驱动器警告<br>Drive Warning|
|A127|软负限位开关有效<br>Soft Negative Limit Switch Active|驱动器警告<br>Drive Warning|
|A128|软正负限位开关有效<br>Soft Positive/Negative Limit Switch<br>Active|驱动器警告<br>Drive Warning|
|A130|恢复出厂设置失败<br>Restore Factory Defaults Failed|驱动器警告<br>Drive Warning|
|A131|清除故障历史失败<br>Clear Fault History Failed|驱动器警告<br>Drive Warning|
|A132|参数超范围<br>Parameter Out of Range|驱动器警告<br>Drive Warning|
|A134|读参数EEPROM失败<br>Failed to read parameter EEPROM|驱动器警告<br>Drive Warning|
|A401|SYNC0同步与插补时间不一致<br>SYNC0 Mismatch|现场总线警告<br>Drive Warning|

---

**PDF page 130**

#### 8.2 异常现象排查

#### Troubleshooting for Abnormal Phenomena

![figure, page 130](user-manual-v1.27-figures/p130-1.png)

图 8-1 问题排查流程

Figure 8-1 Troubleshooting Flowchart

- 1) <mark>基础检查</mark>

Basic Checks

- ① <mark>现象：完全无反应，指示灯不亮。</mark>

Phenomenon: No response, indicator light is off.

- ② <mark>可能原因：</mark>

<mark>Possible Causes:</mark>

- <mark>外部电源未供电或电源损坏；</mark>

   - <mark>External power is not supplied or the power supply is damaged;</mark>

- <mark>电源线（XT30）松动、接触不良或损坏；</mark>

<mark>Power cable (XT30) is loose, has poor contact, or is damaged;</mark>

- <mark>关节模组内部严重短路（此情况较少见）。</mark>

<mark>Serious internal short circuit in the joint module (rare case).</mark>

---

**PDF page 131**

- ③ <mark>解决措施：</mark>

<mark>Solution:</mark>

- <mark>使用万用表检测电源空载输出电压，确认是否为 48V±10%；</mark>

<mark>Use a multimeter to check the unloaded output voltage of the power supply to confirm whether it is 48V±10%;</mark>

- <mark>检查电源线两端（电源端和关节端）是否接插牢靠；</mark>

<mark>Check if the power cable is securely connected at both ends (power side and joint side);</mark>

- <mark>尝试更换完好确认无异常的电源线；</mark>

<mark>Try replacing the power cable with a confirmed working one.</mark>

- <mark>检查电源接口定义，确保正负极没有接反。</mark>

<mark>Check the power interface definition to ensure that the positive and negative terminals are not reversed.</mark>

- 2) <mark>机械类异常</mark>

Mechanical Abnormalities

- ① <mark>现象：运行中有异响、抖动、卡顿，或者无法达到预期扭矩、速度。</mark>

<mark>Phenomenon: No response, indicator light is off.</mark>

- ② <mark>可能原因：</mark>

<mark>Possible Causes:</mark>

- <mark>负载过载：超过关节额定或者峰值扭矩；</mark>

<mark>Overload: Exceeding the joint's rated or peak torque.</mark>

- <mark>安装不当：连接法兰的止口配合过紧、不同心、端面不平，导致输出轴承受额外弯 矩；</mark>

<mark>Improper Installation: Excessive bending moment on the output shaft due to an overly tight spigot fit, misalignment, or non-flat end surface of the connecting flange.</mark>

- <mark>紧固不当：安装螺丝未按要求的扭矩和对角顺序拧紧，或者未加螺纹紧固剂； Incorrect Fastening: Mounting screws not tightened according to the specified torque and diagonal sequence, or lack of thread-locking adhesive.</mark>

---

**PDF page 132**

- <mark>内部损坏：谐波减速器因冲击负载等原因导致柔轮或钢轮损坏。</mark>

<mark>Internal damage: The harmonic reducer experiences damage to the flexible wheel or steel wheel due to impact loads and other reasons.</mark>

- ③ <mark>解决措施：</mark>

<mark>Solutions:</mark>

- <mark>空载测试：将关节与负载分离，进行空载运行，如果空载正常，问题可能出在负载 端或者安装上；</mark>

<mark>No-load Test: Disconnect the joint from the load and run it under no-load conditions. If it operates normally, the issue may lie with the load or the installation.</mark>

- <mark>检查负载：重新核算负载的惯量和扭矩需求，确保在模组能力范围内；</mark>

   - <mark>Check the Load: Recalculate the load's inertia and torque requirements to ensure they are within the module's capabilities.</mark>

- <mark>重新安装：参照手册 3.3 机械安装步骤，确保连接法兰的加工精度（止口圆度、平 面度）、同心度符合要求，并使用扭矩扳手严格按照标准重新安装；</mark>

<mark>Reinstall: Refer to section 3.3 of the manual for mechanical installation steps. Ensure the machining accuracy of the connecting flange (spigot roundness, flatness) and alignment meet the requirements, and reinstall strictly using a torque wrench according to the standard.</mark>

   - <mark>联系技术支持：如果空载时仍有异响或者卡滞，可能为内部损伤，需返厂检测。 Contact Technical Support: If abnormal noise or sticking persists during no-load operation, there may be internal damage, and the unit should be returned to the factory for inspection.</mark>

- 3) <mark>通信类异常</mark>

<mark>Communication Abnormalities</mark>

- ① <mark>现象：软件无法连接、时报时通、或者控制器报警通信中断。</mark>

<mark>Phenomenon: Software fails to connect, intermittent communication, or controller alarms indicating communication interruption.</mark>

---

**PDF page 133**

- ② <mark>可能原因：</mark>

<mark>Possible Causes:</mark>

- <mark>接线错误：CAN 总线未使用双绞线或者线序错误（CAN_H/L 接反），EtherCAT 总 线线序异常；</mark>

<mark>Wiring errors: CAN bus not using twisted pair or wire order is wrong (CAN_H/L</mark>

<mark>reversed), EtherCAT bus wire order incorrect ; Power cable (XT30) is loose, has poor</mark>

<mark>contact, or is damaged;</mark>

- <mark>终端电阻缺失：CAN 总线网络两端未安装 120Ω 终端电阻；</mark>

<mark>Missing terminal resistors: 120Ω terminal resistors not installed at both ends of the CAN bus network;</mark>

- <mark>节点 ID 冲突：网络中多个设备设置相同的节点 ID；</mark>

<mark>Node ID conflict: Multiple devices in the network are set to the same node ID;</mark>

- <mark>波特率不匹配：主站与关节的 CAN 通信波特率设置不一致;</mark>

<mark>Baud rate mismatch: The CAN communication baud rate between the master station and the joint is mismatched;</mark>

- <mark>电磁干扰：通信线缆未采用屏蔽线，或屏蔽层未接地。 Electromagnetic interference: Communication cables are not shielded, or the shielding layer is not grounded.</mark>

- ③ <mark>解决措施：</mark>

<mark>Solution:</mark>

- <mark>核对接线，确保 CAN 或者 EtherCAT 线序没有接反；</mark>

<mark>Check wiring and ensure CAN or EtherCAT wire order is correct; Check if the power cable is securely connected at both ends (power side and joint side);</mark>

- <mark>检查并确定 CAN 总线两端有 120Ω 终端电阻；</mark>

<mark>Check and confirm that 120Ω terminal resistors are installed at both ends of the CAN bus;</mark>

- <mark>通过上位机为每个关节节点设置唯一节点 ID；</mark>

<mark>Set a unique node ID for each joint node via the upper computer;</mark>

---

**PDF page 134**

- <mark>确认主站与关节通信波特率一致（通常为 1Mbps）。</mark>

<mark>Ensure the baud rate of communication between the master station and joint is consistent (typically 1Mbps).</mark>

#### 8.3 详细故障代码及原因

Detailed Fault Codes and Causes

详见《CANopen 与 EtherCAT 通信手册》。

For details, please refer to the 《 _CANopen and EtherCAT Communication Manual_ 》.

---

**PDF page 135**

## 九、附录

## Appendix

#### 9.1 外形尺寸图

Outline Dimensions Diagram

##### 9.1.1 详细尺寸图

Detailed Dimensional Drawing

详见相关 2D/3D 总成图。

Refer to the relevant 2D/3D assembly drawing(s).

##### 9.1.2 尾部接插件示意图

Schematic Diagram of Rear Connector(s)

#### 9.2 保修政策与期限

Warranty Policy and Duration

##### 1） <mark>总则</mark>

General Provisions

感谢您选用本公司生产的谐波关节模组（以下简称“产品”）。本公司承诺，产品在材料 和制造工艺上均符合严格的质量标准。本章节详细说明了产品享有的保修服务、期限、范 围以及相关责任限制，请您在使用前仔细阅读。

Thank you for choosing the harmonic joint module (hereinafter referred to as "the product") produced by our company. We guarantee that the product meets strict quality standards in materials and manufacturing processes. This section provides detailed information about the warranty service, duration, scope, and related liability limitations. Please read this section carefully before use.

##### 2） <mark>保修期限</mark>

Warranty Duration

本产品享有自客户收货之日起 12 个月的有限保修服务。

---

**PDF page 136**

This product comes with a limited warranty service of 12 months from the date the customer receives it.

- 3） <mark>保修范围</mark>

Warranty Scope

在保修期内，在正常安装、使用和维护的前提下，产品如发生由于材料缺陷或制造工艺 问题导致的故障，本公司将提供免费的维修或更换服务。包括但不限于：

Within the warranty period, under the conditions of normal installation, use, and maintenance, if the product experiences failure due to material defects or manufacturing issues, our company will provide free repair or replacement services. This includes, but is not limited to:

- ① <mark>谐波减速器（柔轮、刚轮、波发生器）的断裂。</mark>

<mark>Cracks in the harmonic reducer (flexible wheel, rigid wheel, and wave generator).</mark>

- ② <mark>集成电机绕组短路、磁钢脱落。</mark>

<mark>Short circuit in the integrated motor windings, magnetic steel detachment.</mark>

- ③ <mark>绝对值编码器、制动器等功能性失效。</mark>

<mark>Functional failure of the absolute encoder, brake, etc.</mark>

- ④ <mark>轴承的非正常磨损或损坏。</mark>

<mark>Abnormal wear or damage of the bearings.</mark>

- 4） <mark>非保修范围</mark>

   - Non-Warranty Scope

下述情况导致的故障或损坏不在免费保修范围之内，本公司可提供有偿维修服务： The following situations that cause faults or damage are not covered by the free warranty. Our company can provide paid repair services:

- ① <mark>超限使用：超出产品手册中规定的额定扭矩、转速、惯量匹配或过载能力运行。 Overuse: Operating beyond the rated torque, speed, inertia matching, or overload capacity specified in the product manual.</mark>

- ② <mark>错误安装与操作：未遵循手册要求进行安装（如不对中、过紧的配合）、接线（如 电源反接、电压不符）、参数配置或操作。</mark>

---

**PDF page 137**

<mark>Incorrect Installation and Operation: Installation (e.g., misalignment, overly tight mating), wiring (e.g., reversed polarity, incorrect voltage), parameter configuration, or operation that does not follow the manual's instructions.</mark>

   - ③ <mark>外部环境与灾害：在不符合要求的环境（如多粉尘、潮湿、腐蚀性气体、高温、低 温）中使用，或因火灾、水浸、地震、雷击、电压突变等不可抗力造成的损坏。 External Environment and Disasters: Damage caused by use in environments that do not meet the requirements (e.g., excessive dust, humidity, corrosive gases, high or low temperatures) or due to disasters such as fire, flooding, earthquakes, lightning, or voltage surges.</mark>

   - ④ <mark>外部因素：因运输磕碰、跌落、外部冲击或其他人为意外造成的物理损伤。 External Factors: Physical damage caused by shipping bumps, drops, external impacts, or other human accidents.</mark>

   - ⑤ <mark>未经授权的维修：用户或非本公司授权技术人员进行的拆卸、维修、改装。 Unauthorized Repairs: Disassembly, repair, or modification performed by the user or technicians not authorized by the company.</mark>

   - ⑥ <mark>正常磨损与消耗：属于正常的性能降低或磨损（如润滑脂随时间的自然损耗）。 Normal Wear and Tear: Normal performance degradation or wear (e.g., natural loss of lubricant over time).</mark>

   - ⑦ <mark>随附配件：随产品提供的标准电源线、信号线等标准件。</mark>

      - <mark>Accessories: Standard components such as power cords, signal cables, and other accessories provided with the product.</mark>

- 5） <mark>保修服务流程</mark>

Warranty Service Process

- ① <mark>如发现产品故障，请首先联系我公司技术支持部门进行远程诊断。</mark>

   - <mark>If a fault is detected in the product, please first contact our technical support department for remote diagnosis.</mark>

- ② <mark>如确需返厂检测或维修，请您提前与销售人员确认。未确认寄回的产品我司有权拒</mark>

---

**PDF page 138**

<mark>收。</mark>

<mark>If factory inspection or repair is required, please confirm with the sales staff in advance. Products returned without confirmation may be rejected by our company.</mark>

③ <mark>请将产品妥善包装（建议使用原包装），并附上详细的故障描述、联系方式，寄往 我公司指定的地址。运输途中产生的损坏由寄方承担。 Please package the product properly (preferably using the original packaging), and include a detailed fault description and contact information. Send it to the address designated by our company. Any damage during shipping will be the responsibility of the sender.</mark>

   - ④ <mark>我司收到产品后，将进行检测并判断故障原因是否属于保修范围。若属于保修范围： 我司将免费维修或更换，并承担修好产品寄回的费用。若不属保修范围：我司将出 具检测报告并提供付费维修报价，待您确认并付款后执行维修。 After receiving the product, our company will inspect it and determine whether the fault is covered under warranty. If it is within the warranty scope, we will repair or replace it free of charge and cover the cost of returning the repaired product. If it is outside the warranty scope, we will provide an inspection report and a paid repair quote. The repair will proceed after your confirmation and payment.</mark>

- 6） <mark>责任限制</mark>

   - Liability Limitations

   - ① <mark>本保修政策取代并排除所有其他明示或暗示的保修条款。</mark>

      - <mark>This warranty policy replaces and excludes all other express or implied warranty terms.</mark>

   - ② <mark>本保修政策是您享有的唯一且排他的救济方式。</mark>

      - <mark>This warranty policy is your sole and exclusive remedy.</mark>

   - ③ <mark>在任何情况下，我司均不对因产品使用或无法使用所引发的间接性、偶然性、特殊 性或后果性损失（包括但不限于数据丢失、生产停工、利润损失）承担赔偿责任。 Under no circumstances shall our company be liable for any indirect, incidental, special, or consequential damages arising from the use or inability to use the product (including, but not limited to, data loss, production downtime, or loss of profits).</mark>

---

**PDF page 139**

##### 7） <mark>其他</mark>

Others

本保修政策仅适用于从本公司官方渠道或授权经销商处购买的产品。

This warranty policy only applies to products purchased through official channels or authorized distributors of our company.

本公司保留对本保修政策的最终解释权，以及随时修订此政策的权利，恕不另行通知。 最新版本以公司官网公布为准。

Our company reserves the right to make the final interpretation of this warranty policy and to revise this policy at any time without prior notice. The latest version will be published on the company's official website.

温馨提示： 正确安装、规范操作和定期维护是延长产品寿命的关键。请务必仔细阅读本 手册的其他章节，确保产品在最佳状态下运行。请妥善保管您的购买凭证。

**Friendly Reminder:** Proper installation, standardized operation, and regular maintenance are key to extending the product's lifespan. Please be sure to read other sections of this manual carefully to ensure the product operates in optimal condition. Please keep your proof of purchase safe.

#### 9.3 联系方式与技术支持

Contact Information and Technical Support

- 1） <mark>重要提示</mark>

Important Notes

在联系我们之前，建议您：

Before contacting us, we recommend that you:

- ① <mark>查阅本手册：您遇到的问题，很可能已在手册的【操作、安装、故障排除】等相关 章节中有详细说明。</mark>

<mark>Review this manual: The problem you are facing may have detailed instructions in the manual's sections on [Operation, Installation, Fault Troubleshooting], etc.</mark>

---

**PDF page 140**

- ② <mark>准备产品信息：请将产品型号和机身序列号（S/N） 准备好，我们的技术支持人员 需要这些信息来为您服务。</mark>

<mark>Prepare product information: Please have the product model and serial number (S/N)</mark>

<mark>ready, as our technical support staff will need this information to assist you.</mark>

- ③ <mark>描述故障现象：请详细描述问题现象、出现频率以及您已尝试过的解决方法，这将 极大提高支持效率。</mark>

<mark>Describe the fault phenomenon: Please provide a detailed description of the issue, its frequency, and any solutions you have already tried, which will greatly improve the</mark>

<mark>efficiency of our support.</mark>

- 2） <mark>技术支持与服务</mark>

Technical Support and Services

我们为您提供多种技术支持渠道：

We offer multiple channels for technical support:

- ① <mark>技术支持联系方式：</mark>

Technical Support Contact Information:

表 9-1 技术支持联系方式

Table 9-1 Technical Support Contact Information

|工程师|电话|邮箱|
|---|---|---|
|**Engineer**|**Phone**|**Email**|
|沈工（华东地区）<br>Eng. Shen (East China Region)|15251673298|jun.shen@eyoubot.com|
|陆工（华东地区）<br>Eng. Lu (East China Region)|17851788985|congsheng.lu@eyoubot.com|
|陈工（华南地区）<br>Eng. Chen (South China Region)|18961828318|yin.chen@eyoubot.com|
|庹工（华南地区）<br>Eng. Tuo (South China Region)|18033095498|wenyu.tuo@eyoubot.com|
|李工（华北地区）|15833086282|jinzhao.li@eyoubot.com|

---

**PDF page 141**

|Eng. Li (North China Region)|||
|---|---|---|
|李工（淘宝）<br>Eng. Li (Taobao)|18362391134|xiaoen.li@eyoubot.com|

- ② <mark>服务时间：周一至周五，上午 9:00 - 12:00，下午 13:30 - 18:00 (北京时间，公共节 假日除外)；</mark>

   - Service Hours: Monday to Friday, 9:00 AM - 12:00 PM, 1:30 PM - 6:00 PM (Beijing Time, excluding public holidays).

- ③ <mark>技术支持邮箱：见表 9-1。发送邮件时，请在标题中注明产品型号和问题概要（例如：</mark>

   - <mark>“关于上电初始化报警的咨询”）。我们将在 1-3 个工作日内回复；</mark>

   - <mark>Technical support email: see Table 9-1. When sending an email, please indicate the product model and a brief description of the issue in the subject line (for example: 'Inquiry about power-on initialization alarm'). We will reply within 1-3 working days.</mark>

- ④ <mark>在线支持与文档中心：请访问我公司官方网站 www.eyoubot.com 并导航至【服务与 支持】板块，您可以找到：产品技术文档、手册及应用笔记。</mark>

<mark>Online Support and Documentation Center: Please visit our official website</mark>

<mark>www.eyoubot.com and navigate to the 'Service & Support' section, where you can find</mark>

<mark>product technical documents, manuals, and application notes.</mark>

- 3） <mark>售后服务与维修</mark>

After-Sales Service and Repairs

如果您需要返厂维修或检测，请务必先联系销售人员，获取寄送地址：

If you need to return the product for repairs or inspection, please contact the sales staff first to

obtain the shipping address:

江苏意优机器人科技有限公司

EYou Robot Technology Co., Ltd.

收件部门：售后服务部 Department: After-Sales Service 地址：与销售人员获取

---

**PDF page 142**

Address: To be provided by the sales staff 联系电话：与销售人员获取 Contact Number: To be provided by the sales staff

4） <mark>商务联系</mark>

Business Contact

销售咨询：

Sales Inquiry:

|地区|销售|电话|邮箱|
|---|---|---|---|
|**Region**|**Sales Manager**|**Phone**|**Email**|
|华东<br>East China|陈经理<br>Manager Chen|17508913141|csl@eyoubot.com|
|华北<br>North China|王经理<br>Manager Wang|18611151809|wx@eyoubot.com|
|华南<br>South China|彭经理<br>Manager Peng|17620316328|pj@eyoubot.com|
|西南<br>Southwest China|黄经理<br>Manager Huang|19822950310|hwn@eyoubot.com|

5） <mark>官方信息渠道</mark>

Official Information Channels

为确保您获得准确的产品信息和安全通知，请仅通过我公司官网和本手册提供的联系方 式进行咨询。本公司不对通过未经授权的第三方渠道提供的信息和服务承担任何责任。

To ensure you receive accurate product information and safety notifications, please contact us only through our official website and the contact information provided in this manual. Our company will not be responsible for information or services provided through unauthorized third-party channels.

#### 9.4 术语表

Glossary

---

**PDF page 143**

|名词<br>**Term**|定义<br>**Definition**|
|---|---|
|关节模组<br>Joint Module|一种高度集成的机电一体化单元，将驱动器、电机、减速器、编<br>码器、制动器等关键部件融合在一个紧凑的壳体内，直接输出旋<br>转运动，作为机器人的核心关节。<br>A highly integrated mechatronic unit that combines key components<br>such as the drive, motor, reducer, encoder, and brake within a<br>compact housing. It directly outputs rotational motion and serves as<br>the core joint of a robot.|
|谐波减速器<br>Harmonic Drive|一种利用柔性元件（柔轮）的弹性变形来传递运动和动力的精密<br>减速装置。由波发生器、柔轮和刚轮三部分组成。<br>A precision reduction device that transmits motion and power via the<br>elastic deformation of a flexible component (the Flexspline). It<br>consists of three parts: the wave generator, the flexspline, and the<br>circular spline.|
|无框力矩电机<br>Frameless Torque Motor|一种高性能直驱电机，通常由独立的转子和定子组成，无需额外<br>的轴承或外壳，可被直接集成到客户的机械结构中。<br>A precision speed reduction device that transmits motion and power<br>through the elastic deformation of a flexible element (flexspline). It<br>consists of three parts: a wave generator, a flexspline, and a circular<br>spline.|
|伺服驱动器<br>Servo Drive|关节模组的控制核心，接收上位机指令，并驱动电机运行。它集<br>成了控制算法、功率放大电路和通信接口。<br>The control core of the joint module. It receives commands from the<br>upper-level controller and drives the motor. It integrates control<br>algorithms, power amplification circuits, and communication<br>interfaces.|

---

**PDF page 144**

|绝对值编码器<br>Absolute Encoder|一种能够记录并反馈当前位置信息（绝对坐标）的传感器，即使<br>断电后位置信息也不会丢失，无需回零即可重新获得准确位置。<br>A sensor capable of recording and feeding back the current position<br>information (absolute coordinates). The position data is retained even<br>after a power loss, allowing the accurate position to be known<br>immediately upon restart without a homing procedure.|
|---|---|
|制动器<br>Brake|一种安全装置，通常为断电抱闸（常闭型）。在伺服下使能、断<br>电或故障时自动闭合，锁住输出轴，防止负载下滑。<br>A safety device, typically a fail-safe (normally closed) brake. It<br>engages automatically when the servo is disabled, during a power<br>failure, or upon a fault, locking the output shaft to prevent load drop.|
|额定转矩<br>Rated Torque|在额定输入转速（2000r/min）下，减速器输出端允许连续施加的<br>负载转矩。<br>The continuous load torque permitted at the output side of the reducer<br>when operating at the rated input speed (2000 rpm).|
|峰值转矩<br>Peak Torque|关节在启动、停止或短时过载时能够承受的最大转矩。超过此值<br>可能导致损坏。<br>The maximum torque the joint can withstand during startup,<br>stoppage, or short-term overload. Exceeding this value may cause<br>damage.|
|瞬间容许最大转矩<br>Maximum Instantaneous<br>Allowable Torque|减速器能够承受的、来自外部的不可预期的短暂冲击转矩的最大<br>值。<br>The maximum value of short-duration, unexpected impact torque<br>from external sources that the reducer can endure.|
|回零/零点标定<br>Homing / Zero Point<br>Calibration|确定关节机械零点的过程。通过此操作，将编码器的计数值与机<br>械位置对应起来，是保证绝对定位精度的基础。<br>The process of determining the mechanical zero point of the joint.|

---

**PDF page 145**

||This operation aligns the encoder count value with the mechanical<br>position and is fundamental for ensuring absolute positioning<br>accuracy.|
|---|---|
|位置模式<br>Position Mode|控制器向关节发送目标位置指令，关节内部闭环控制以实现精确<br>位置跟踪。<br>The controller sends target position commands to the joint, which<br>uses internal closed-loop control to achieve precise position tracking.|
|速度模式<br>Velocity Mode|控制器向关节发送目标速度指令，关节维持给定速度运行。<br>The controller sends target velocity commands to the joint, which<br>maintains the given speed.|
|电流/扭矩模式|控制器向关节发送目标电流（Iq）指令，直接控制电机的输出扭<br>矩。|
|Current / Torque Mode|The controller sends target current (Iq) commands to the joint to<br>directly control the motor's output torque.|
|使能<br>Enable|一种控制信号，用于激活伺服驱动器。上使能后，驱动器准备接<br>收指令并驱动电机；下使能后，驱动器停止输出，制动器通常会<br>抱闸。<br>A control signal used to activate the servo drive. When enabled, the<br>drive is ready to receive commands and power the motor. When<br>disabled, the drive ceases output, and the brake is typically engaged.|
|EtherCAT|一种基于以太网的高性能实时工业通信协议。以其高带宽、低延<br>迟和精确的同步能力而著称，是工业自动化领域的先进总线标准。<br>A high-performance real-time industrial communication protocol<br>based on Ethernet. Renowned for its high bandwidth, low latency,<br>and precise synchronization capabilities, it is an advanced bus<br>standard in industrial automation.|
|CANopen|建立在CAN总线基础上的高层通信协议，定义了标准的通信对|

---

**PDF page 146**

||象和设备配置文件，广泛应用于嵌入式控制网络。<br>A higher-layer communication protocol built upon the CAN bus. It<br>defines standard communication objects and device profiles and is<br>widely used in embedded control networks.|
|---|---|
|UART|一种异步串行通信协议，常用于设备间的点对点通信，在PHU系<br>列中主要用于本地调试和固件升级。<br>An asynchronous serial communication protocol often used for<br>point-to-point communication between devices. In the PHU series, it<br>is primarily used for local debugging and firmware updates.|
|过压保护<br>Overvoltage Protection|当检测到母线电压超过安全阈值（如60V）时，驱动器自动触发<br>的保护功能，会报错停机以防止设备损坏。<br>A protection function automatically triggered by the drive when the<br>DC bus voltage exceeds a safe threshold (e.g., 60V). It reports an<br>error and shuts down to prevent equipment damage.|
|欠压保护<br>Undervoltage Protection|当检测到母线电压低于最低工作电压（如24V）时，驱动器自动<br>触发的保护功能，可能导致制动器无法正常打开。<br>A protection function automatically triggered by the drive when the<br>DC bus voltage falls below the minimum operating voltage (e.g.,<br>24V). This may prevent the brake from releasing properly.|
|螺纹紧固剂<br>Thread locker|一种涂在螺纹上，防止螺丝因振动而松动的化学制剂。在安装关<br>节法兰螺丝时必须使用，以确保连接可靠性。<br>A chemical adhesive applied to threads to prevent screws from<br>loosening due to vibration. It must be used when installing joint<br>flange screws to ensure connection reliability.|

*注：随着产品迭代，部分术语定义或功能可能更新，请以最新版官方文档为准。

Note: Definitions and functionalities are subject to change with product iterations. Please refer to the latest official documentation for the most current information.
