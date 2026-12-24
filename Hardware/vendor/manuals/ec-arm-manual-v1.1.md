# EYOU's own EC arms: user manual v1.1

Made from [`ec-arm-manual-v1.1.pdf`](ec-arm-manual-v1.1.pdf) by `to_markdown.py`. Where a table or figure is unclear here, the PDF decides. Page numbers are the PDF's own, not the printed ones.

---

**PDF page 1**

EC 系列协作机械臂用户手册 EC Series Collaborative Robotic Arm User Manual V1.1

![figure, page 1](ec-arm-manual-v1.1-figures/p001-1.png)

---

**PDF page 2**

## 版本变更说明

## **Version Change Description**

||**Vers**<br>|**EC** 协<br>**ion Change **<br>|作机械臂用户手册版本变更说明<br>**Description for EC Collaborative Robotic Arm**<br>||
|---|---|---|---|---|
||版本号|变更日期|修订内容|变更人|
|1|v1.0|20261104|初版发布<br>First Edition Released|--|
||||更新机械臂参数表，IO口变更为COM口，更<br>新引脚定义，新增FOE升级，新增保存电源选<br>择值||
|2|v1.1|20261208|Update the robotic arm parameter table, change the<br>IO port to a COM port, update the pin definitions,<br>add FOE upgrade, and add saving the power supply<br>selection value.|--|
|3<br>4|v1.11<br>v1.12||||

---

**PDF page 3**

## 安全警告与重要须知

## **Safety Warnings and Important Notes**

在进行本产品的安装、操作、维护或检查之前，请务必仔细阅读本用户手册及所有附录。 错误操作机械臂可能导致人员受伤或财产损失。因此，操作人员必须确保已充分阅读并理解 本手册全部内容，严格遵守其中所列的所有安全注意事项。

Before installing, operating, maintaining, or inspecting this product, be sure to read this user manual and all appendices carefully. Improper operation of the robotic arm may result in personal injury or property damage. Therefore, operators must ensure that they have full y read and understood the entire contents of this manual and strictly comply with all safety precautions listed herein.

下文所示标志用于定义本手册中所涉及的危险等级及相关说明，请在使用前予以关注。 The following symbols are used to define the hazard levels and related descriptions inv olved in this manual. Please pay attention to them before use.

###  警告标志

### **Warning Symbols**

#### 危险 **:**

![figure, page 3](ec-arm-manual-v1.1-figures/p003-1.png)

这指的是即将引发危险的情况，如果不避免，可导致人员伤亡或设 备严重损坏。

This refers to an imminent hazard that, if not avoided, could lea d to personal injury, death or serious equipment damage.

#### 警告 **:**

![figure, page 3](ec-arm-manual-v1.1-figures/p003-2.png)

这指的是即将引发危险的情况，如果不避免，可导致人员伤害或 设备严重损坏。

This refers to an imminent hazardous situation which, if not a voided, may result in personal injury or serious equipment da mage.

---

**PDF page 4**

警告 **:**

![figure, page 4](ec-arm-manual-v1.1-figures/p004-1.png)

该标志提醒注意如果不按照规定操作，可能会导致人员受伤或设备受损 。

This symbol warns that failure to operate in accordance with regulatio ns may result in personal injury or equipment damage.

###  请务必遵守以下事项，以避免造成人员伤害和机械臂损害

**Please strictly follow the following precautions to prevent personal injury and damage to the robotic arm:**

|警告标志<br>**Warning**<br>**Symbols**|警告说明<br>**Warning Explanation**|
|---|---|
||1、请务必按照本说明书中的要求和规范安装机械臂及所有相关电<br>气设备。<br>Please install the robotic arm and all relevant electrical equipment<br>strictly in accordance with the requirements and specifications specified<br>in this manual.|
||2、在首次使用机械臂及对配备该机械臂的设备进行调试之前，应<br>对机械臂及其防护系统进行测试和检查。<br>Before the first use of the robotic arm and the commissioning of<br>equipment equipped with the robotic arm, test and inspect the robotic<br>arm as well as its protection system.|
||3、设备首次启动前，必须检查设备完整性及操作安全性。验证是<br>否符合现行国家或地区安全生产法规，并提前测试所有安全功能。<br>Before the initial startup of the equipment, it is mandatory to check the<br>integrity of the equipment and the safety of operations. Verify<br>compliance with effective national or regional safety production<br>regulations, and test all safety functions in advance.|
||4、用户应检查并确认所有安全参数和用户程序正确无误，且所有|

---

**PDF page 5**

安全功能生效。具备机械臂操作资质的人员应逐项检查并验证各项 对应的安全功能。只有在经过全面细致的安全测试并满足安全等级 要求后，方可启动机械臂。 The user shall check and confirm that all safety parameters and user programs are correct, and all safety functions are effective. Personnel qualified for robotic arm operation shall inspect and verify each corresponding safety function item by item. The robotic arm can only be started after comprehensive and careful safety testing with the safety level met.

![figure, page 5](ec-arm-manual-v1.1-figures/p005-1.png)

5、需要有专业人员按照安装标准对机械臂进行安装和调试。 The robotic arm shall be installed and commissioned by professional personnel in accordance with installation standards. 6、当机械臂安装完成或系统设备构建完成后，需再次进行全面的 风险评估。 A comprehensive risk assessment shall be carried out again after the robotic arm installation or system equipment construction is completed. 7、由具有授权许可的人员来设置和更改安全参数，使用密码或者 隔离措施防止未被授权的人员更改或设置安全参数。安全参数修改 后，需要重新分析定义相关的安全功能。 Safety parameters shall be set and modified only by authorized personnel. Passwords or isolation measures shall be adopted to prevent unauthorized personnel from altering or configuring safety parameters. Relevant safety functions shall be re-analyzed and defined after any modification to safety parameters.

8、机械臂发生意外或者运行异常时，可以按下急停开关，立刻停 止机械臂动作。 In case of accidents or abnormal operation of the robotic arm , press the

---

**PDF page 6**

![figure, page 6](ec-arm-manual-v1.1-figures/p006-1.png)

![figure, page 6](ec-arm-manual-v1.1-figures/p006-2.png)

emergency stop switch to halt the movement of the robotic arm immediately. 9、机械臂关节模块内安装有刹车，断电时保持机械臂姿态，切勿 人为频繁开断供电系统，建议每次开关机时间间隔大于 10s。 Brake units are built into the joint modules of the robotic arm to maintain the robotic arm posture when power is cut off. Do not manually switch the power supply system on and off frequently. It is recommended that the interval between power-on and power-off operations be more than 10 seconds. 1、上电前确保机械臂固定牢靠，工具安全安装到位。 Secure the robotic arm firmly and install the tool safely in place before powering on. 2、上电前确保机械臂有足够的空间活动，谨防碰撞外部设备。 Ensure there is sufficient moving space for the robotic arm before powering on to avoid collision with external equipment. 3、如果机械臂已损坏，请勿继续上电，请立刻联系原制造商或授 权维修中心。 Do not apply power if the robotic arm is damaged. Immediately contact the original manufacturer or authorized service center. 4、确保对安装设置项进行正确配置（如机械臂安装角度、TCP 末 端工具重量、TCP 偏移量等）。 Ensure that the installation settings are correctly configured (e.g., robotic arm mounting angle, TCP end tool weight, TCP offset, etc.). 5、工具及障碍物不得有尖锐凸角，确保人的头和脸不能被机械臂 或其末端工具触及。 Tools and obstacles shall be free of sharp protrusions to prevent the robotic arm or its end tool from striking people’s heads and faces.

---

**PDF page 7**

6、将不同的机械连接起来可能加重危险或引发新的危险，始终保 持对全部作业环境进行全面的风险评估。

Connecting different mechanical assemblies may exacerbate existing hazards or create new risks. Always conduct a comprehensive risk assessment covering the entire working environment.

7、切勿自行改动机械臂。对机械臂的任何改动可能会造成无法预 测的危险，意优科技拒绝承担由此带来的一切责任。

![figure, page 7](ec-arm-manual-v1.1-figures/p007-1.png)

Do not modify the robotic arm without authorization. Any unauthorized modification to the robotic arm may lead to unpredictable hazards, and EYOU Technology shall not be liable for any consequences arising therefrom.

8、在运输机械臂之前，用户需要检查绝缘情况及防护措施。 Users shall inspect insulation conditions and protective measures prior to transporting the robotic arm.

9、搬运机械臂时要遵守运输要求，小心搬运，避免磕碰。 Comply with transportation requirements when moving the robotic arm; handle it with care to prevent bumps and impacts.

10、只有通过风险评估，才允许在安装过程中使用自由拖动功能。 The free drive function may only be used during installation upon completion of a risk assessment.

![figure, page 7](ec-arm-manual-v1.1-figures/p007-2.png)

1、当机械臂与能够造成机械臂损坏的机械设备连接在一起或是在一 起工作时，强烈推荐在单独的工作区域对机械臂的所有功能以及运 行程序进行检查测试。

If the robotic arm is connected to or operates alongside mechanical equipment that may damage the robotic arm, it is highly recommended to inspect and test all functions and running programs of the robotic arm in a separate working area.

---

**PDF page 8**

![figure, page 8](ec-arm-manual-v1.1-figures/p008-1.png)

2、对由于程序出错或不当操作而对机械臂造成的损坏或人员伤害本 公司概不承担责任。 Our company shall not be liable for any damage to the robotic arm or personal injury resulting from program errors or improper operation. 3、不要将机械臂一直暴露在永久性磁场中，强磁场可能会损坏机械 臂。 Do not expose the robotic arm to permanent magnetic fields for extended periods, as strong magnetic fields may damage the robotic arm.

###  注意：首次启动前，请务必遵守以下事项，以避免造成人员伤害和机

### 械臂损害

**Please strictly follow the following precautions to prevent personal in jury and damage to the robotic arm:**

|警告标志<br>**Warning**<br>**Sign**|警告说明<br>**Warning Explanation**|
|---|---|
||1、操作机械臂的作业人员，需确保能充分掌握安全规范的操作流<br>程，具备机械臂操作资格。<br>Operators of the robotic arm shall fully master the standard safe<br>operating procedures and hold valid robotic arm operation qualifications.|
||2、操作机械臂的作业人员，请不要穿宽松的衣服，不要佩戴首饰，<br>长头发束在脑后或戴工作安全帽。<br>Operators operating the robotic arm shall not wear loose clothing or<br>jewelry. Long hair must be tied back or covered with a safety helmet.|
||3、机械臂工作时有时会处于停止姿态，此时可能在等待外设信号，<br>一旦接收到外设信号，会即刻转入运动状态。这种在机械臂目视处<br>于停止状态，但实际是处于运动中的暂停等待状态，此期间用户切<br>忌摸碰。|
||The robotic arm may remain stationary during operation while waiting<br>for external device signals. It will start moving immediately once|

---

**PDF page 9**

![figure, page 9](ec-arm-manual-v1.1-figures/p009-1.png)

|relevant signals are received. Do not touch the robotic arm at any time|
|---|
|during this standby state, in which the arm appears static visually but is|
|in a pending operational status.|
|4、必要时在地板上画上线条来标识机械臂和末端工具的工作空间区<br>域。|
|Mark the working area of the robotic arm and its end effector with|
|boundary lines on the floor when necessary.|
|5、确保在机械臂操作区域附近建立安全防护设施（例如护栏、绳|
|索、或防护光栅等），保护操作者及周边人群。|
|Install safety protection facilities (such as guardrails, safety ropes, or<br>safety light curtains) around the robotic arm operating area to protect<br>operators and nearby personnel.|
|6、当人被机械臂或机械臂关节夹住，紧急情况下通过外力（至少|
|700N）推动或拉动机械臂手臂，迫使关节移动。仅限于紧急情况在<br>无电力驱动下手动移动机械臂手臂，此情况可能会损坏机械臂的关<br>节。|
|If a person is pinched by the robotic arm or its joints in an emergency,<br>manually push or pull the arm with an external force of at least 700N to|
|force the joints to move. Manual movement of the robotic arm is only<br>permitted in power-off emergency scenarios and may cause damage to|
|the robotic arm joints.|

---

**PDF page 10**

## 责任范围与风险评估

## **Scope of Liability and Risk Assessment**

用户在使用机械臂或在方案设计前，首先要做风险评估，以确保应用安全可靠。用户需 要全方位评估实际应用场景对安全的要求，包括但不仅限于机械臂，部分场合可以通过整体 方案的风险防护设计，规避使用场景的安全需求，尤其是人机协作的场合，可以通过合理使 用机械臂的安全配置功能，有效规避应用风险。

机械臂可以和其他装置组成完整的设备系统，但该设备系统本身可能并不完整，因此本 手册中并不包含如何全面设计、安装和操作一个完整的设备系统。用户需要遵循所在国的法 律法规及安全规范和标准对该完整的设备系统从设计和安装两方面进行全面的风险评估。

建议用户在机械臂使用和集成方案设计中，充分参考 ISO 12100 F1、ISO 10218 F2、RIAT R R15.306 F3、ANSI B11.0 F4 标准中对应的相关安全要求措施。

Users shall first perform a risk assessment before using the robotic arm or designing ap plication solutions to ensure safe and reliable application. Users shall fully evaluate the safe ty requirements of actual application scenarios, including but not limited to the robotic arm. In some cases, the safety requirements of the use scenario can be avoided through the risk protection design of the overall solution. Especially in human-robot collaboration environme nts, application risks can be effectively avoided by properly using the safety configuration f unctions of the robotic arm.

A robotic arm can be integrated with other devices to form a complete equipment syste m; however, the equipment system itself may not be complete. Therefore, this manual does not cover how to comprehensively design, install, and operate a complete equipment syste m. Users shall conduct a full risk assessment on the design and installation of the entire eq uipment system in accordance with local laws, regulations, and applicable safety standards.

> 1 .ISO 12100：2010 机械安全-设计通则-风险评估与风险降低

> 2 . ISO 10218 - 1：2011 机械臂与机械臂设备-安全要求-第二部分：工业机械臂系统与集成

> 3 .RIATR R15.306 - 2014 工业机械臂与机械臂系统的技术报告-安全要求、任务型风险评估方法

> 4 .ANSI B11.0 - 2010 机械安全：一般要求与风险评估

The same page, laid out as printed:

```text
责任范围与风险评估
Scope of Liability and Risk Assessment
     用户在使用机械臂或在方案设计前，首先要做风险评估，以确保应用安全可靠。用户需
要全方位评估实际应用场景对安全的要求，包括但不仅限于机械臂，部分场合可以通过整体
方案的风险防护设计，规避使用场景的安全需求，尤其是人机协作的场合，可以通过合理使
用机械臂的安全配置功能，有效规避应用风险。
     机械臂可以和其他装置组成完整的设备系统，但该设备系统本身可能并不完整，因此本
手册中并不包含如何全面设计、安装和操作一个完整的设备系统。用户需要遵循所在国的法
律法规及安全规范和标准对该完整的设备系统从设计和安装两方面进行全面的风险评估。
     建议用户在机械臂使用和集成方案设计中，充分参考 ISO 121000F1、ISO 102181F2、RIAT
R R15.3062F3、ANSI B11.03F4 标准中对应的相关安全要求措施。
     Users shall first perform a risk assessment before using the robotic arm or designing ap
plication solutions to ensure safe and reliable application. Users shall fully evaluate the safe
ty requirements of actual application scenarios, including but not limited to the robotic arm.
 In some cases, the safety requirements of the use scenario can be avoided through the risk
 protection design of the overall solution. Especially in human-robot collaboration environme
nts, application risks can be effectively avoided by properly using the safety configuration f
unctions of the robotic arm.
     A robotic arm can be integrated with other devices to form a complete equipment syste
m; however, the equipment system itself may not be complete. Therefore, this manual does
 not cover how to comprehensively design, install, and operate a complete equipment syste
m. Users shall conduct a full risk assessment on the design and installation of the entire eq
uipment system in accordance with local laws, regulations, and applicable safety standards.
1 .ISO 12100：2010 机械安全-设计通则-风险评估与风险降低
2 . ISO 10218 - 1：2011 机械臂与机械臂设备-安全要求-第二部分：工业机械臂系统与集成
3 .RIATR R15.306 - 2014 工业机械臂与机械臂系统的技术报告-安全要求、任务型风险评估方法
4 .ANSI B11.0 - 2010 机械安全：一般要求与风险评估
```

---

**PDF page 11**

Users are advised to fully refer to the relevant safety requirements and measures in the following standards when using the robotic arm and designing integrated application solutio

ns: ISO 12100, ISO 10218, RIA TR R15.306, and ANSI B11.0. F<sup>5</sup>

> 1. ISO 12100:2010 Safety of machinery — General principles for design — Risk assessment and risk reduction

> 2. ISO 10218-1:2011 Robots and robotic devices — Safety requirements — Part 1: Robot systems and integration

> 3. RIA TR R15.306-2014 Technical Report for Industrial Robots and Robot Systems — Safety Requirements and Task-Based Risk Assessment Methodology

> 4. ANSI B11.0-2010 Safety of Machinery — General Requirements and Risk Assessment

---

**PDF page 12**

机械臂在具体应用中，存在但不仅限于有如下风险：

In the practical applications of the robotic arm, there are risks including but not limited to the following:

- 1 机械臂第一关节和安装基座之间可能存在夹手或者卡住的风险； Risk of hand pinching or jamming between the first joint and the mounting base of the robotic arm;

- 2 机械臂四关节、五关节存在潜在的夹手风险；

Potential hand pinching risks at the fourth and fifth joints of the robotic arm;

- 3 如果工具有锋利的毛边或者尖刺，有刺伤协同工作人员的风险； Risk of puncture injury to cooperating personnel caused by sharp burrs or spurs on end tools;

- 4 在人机协作过程中发生防碰撞停止，如果碰撞位置发生在人体的非脆弱部位，如 手、腿等，有致痛风险；如果碰撞位置发生在人体的脆弱部位，如颈部、眼睛、后 脑等，有致伤甚至致命风险；

   - In the event of collision-induced emergency stop during human-robot collaboration, collisions with non-vulnerable human body parts such as hands and legs may cause pain, while collisions with vulnerable parts including the neck, eyes and occiput may lead to serious injury or even fatal consequences;

- 5 因各类安装螺丝松动或者脱落导致物品从工具上掉落，或者如因夹持不到位或断 电，导致的各类使用风险；

   - Operational risks caused by falling workpieces from end tools due to loose or detached mounting screws, as well as inadequate clamping or unexpected power failure;

- 6 因人工操作失误、方案设计漏洞以及编程错误而导致的风险。

   - Risks arising from manual operational errors, scheme design defects and programming errors.

---

**PDF page 13**

## 紧急情况处理

## **Emergency Handling**

###  注意：如果实际使用中出现突发情况，可采取相应的紧急处理措施， 如按下急停按钮

Note: In case of emergencies during actual operation, take corresponding emergency measures such as pressing the emergency stop button.

当机械臂出现紧急情况时，可以第一时间按下紧急停机按钮，立刻切断机械臂的驱动源， 停止机械臂的一切活动。紧急停止不可用作风险降低措施，但可作为次级保护装置。保证出 现故障或危害时，第一时间切除危险源，消除可由机械臂带来的任何其他危险。

紧急停止也可通过使用控制柜面板上的急停按钮、示教器顶部的急停按钮，或者通过安 全 I/O 外部接入控制急停的设备来实现。

When an emergency occurs with the robotic arm, press the emergency stop button immediately to cut off the drive source of the robotic arm and halt all movements of the robotic arm. Emergency stop shall not be used as a risk reduction measure; it serves only as a secondary protective device. It ensures that the hazard source is disconnected promptly upon fault or dangerous occurrence to eliminate any further risks originating from the robotic arm.

Emergency stop can also be activated via the emergency stop button on the control cabinet panel, the emergency stop button on the top of the teach pendant, or external equipment connected through safety I/O for emergency stop control.

---

**PDF page 14**

# 目录 **Table of Contents**

|版本变更说明......................................................................................................................................I|
|---|
|Version Change Description................................................................................................................... I|
|安全警告与重要须知..........................................................................................................................II|
|Safety Warnings and Important Notes.....................................................................................................II|
|责任范围与风险评估.........................................................................................................................IX|
|Scope of Liability and Risk Assessment................................................................................................ IX|
|紧急情况处理..................................................................................................................................XII|
|Emergency Handling.........................................................................................................................XII|
|一、产品概述.....................................................................................................................................1|
|Product Overview.................................................................................................................................1|
|1.1产品简介与特点............................................................................................................ 1|
|Product Introduction and Features.......................................................................................... 1|
|1.2型号说明与命名规则..................................................................................................... 2|
|Model Designation and Naming Convention............................................................................2|
|1.3技术规格与性能参数表..................................................................................................4|
|Technical Specifications and Performance Parameter Table........................................................4|
|1.4规格参数名词解释.........................................................................................................7|
|Specification Parameter Terminology Explanation....................................................................7|
|1.5拟定用途.......................................................................................................................7|
|Intended Use........................................................................................................................7|
|二、结构介绍与工作原理............................................................................................................9|
|Structure Introduction and Working Principle...................................................................................9|
|2.1结构组成.......................................................................................................................9|
|Structural Explosion Diagram................................................................................................9|
|三、电气通信接口....................................................................................................................10|

---

**PDF page 15**

|Electrical and Communication Interfaces.......................................................................................10|
|---|
|3.1简介............................................................................................................................10|
|Introduction.......................................................................................................................10|
|3.2供电要求.....................................................................................................................11|
|Power Supply Requirements................................................................................................ 11|
|3.3工具端电气接口.......................................................................................................... 12|
|Tool-side Electrical Interface............................................................................................... 12|
|3.4底座电气接口..............................................................................................................17|
|Base Electrical Interface......................................................................................................17|
|3.5回收动能方法建议.......................................................................................................20|
|Energy Recovery Methods Recommendations........................................................................20|
|四、安装与机械集成.................................................................................................................23|
|Installation and Mechanical Integration.........................................................................................23|
|4.1开箱检查与内容清单................................................................................................... 23|
|Unpacking Inspection and Contents Checklist........................................................................23|
|4.2安装前准备................................................................................................................. 26|
|Pre-installation Preparation..................................................................................................26|
|4.3 机械臂本体安装......................................................................................................... 30|
|Mechanical Installation Steps and Guidance.......................................................................... 30|
|4.4工具端安装................................................................................................................. 39|
|Tool-end Installation...........................................................................................................39|
|五、机械臂控制配置与现场调试指南........................................................................................43|
|Robotic Arm Control Configuration and On-site Debugging Guide...................................................43|
|5.1机械臂的系统组成.......................................................................................................43|
|Robotic Arm System Components........................................................................................ 43|
|5.2机械臂硬件介绍.......................................................................................................... 43|
|Overview of Robotic Arm Hardware.....................................................................................43|

---

**PDF page 16**

|5.3硬件连接与上电调试................................................................................................... 54|
|---|
|Hardware Connection and Power-on Commissioning..............................................................54|
|六、维护与保养........................................................................................................................65|
|Maintenance and Care.................................................................................................................65|
|6.1机械臂检修项目.......................................................................................................... 65|
|Robotic arm Maintenance Items...........................................................................................65|
|6.2定期维护.....................................................................................................................69|
|Periodic Maintenance......................................................................................................... 69|
|6.3存储条件与期限.......................................................................................................... 70|
|Storage Conditions and Period............................................................................................. 70|
|6.4维修与更换建议.......................................................................................................... 71|
|Repair and Replacement Recommendations...........................................................................71|
|七、故障诊断与排除.................................................................................................................73|
|Fault Diagnosis and Troubleshooting............................................................................................ 73|
|7.1故障代码.....................................................................................................................73|
|Fault Codes....................................................................................................................... 73|
|7.2异常现象排查..............................................................................................................79|
|Troubleshooting for Abnormal Phenomena............................................................................79|
|7.3详细故障代码及原因................................................................................................... 83|
|Detailed Fault Codes and Causes..........................................................................................83|
|八、附录..................................................................................................................................84|
|Appendix.................................................................................................................................. 84|
|8.1外形尺寸图................................................................................................................. 84|
|Outline Dimensions Diagram...............................................................................................84|
|8.2保修政策与期限.......................................................................................................... 84|
|Warranty Policy and Duration..............................................................................................84|
|8.3联系方式与技术支持................................................................................................... 88|

---

**PDF page 17**

|Contact Information and Technical Support........................................................................... 88|
|---|
|8.4术语表........................................................................................................................ 91|
|Glossary............................................................................................................................91|

---

**PDF page 18**

## 一、产品概述

## Product Overview

### 1.1 产品简介与特点

### Product Introduction and Features

EC 系列协作机械臂采用自研一体化伺服关节模组，内置双编码器，为更高的精度要求 提供保障。机械臂性能稳定，成本低，已实现规模量产，在工业、农业、医疗、教育、服务、 娱乐等各种协作机械臂应用场景有着不可取代的地位。

该系列涵盖 EC02、EC03、EC05、EC07 等多款型号，机械臂本体主要由 6 个模块化关 节、大臂管、小臂管、底座、工具法兰组成。每个关节模块集成了高功率密度伺服电机、伺 服驱动器、双编码器、谐波减速机等。机械臂通过连接在 1 关节的底座固定在外部底座上， 通过工具法兰在末端固定执行工具。其 6 个关节可以旋转，工具法兰端可以在工作空间内 做曲线或者直线运动。

The EC series collaborative robotic arm adopts self-developed integrated servo joint modules with built-in dual encoders to meet higher precision requirements. It features stable performance and low cost, and has achieved large-scale mass production, occupying an irreplaceable position in various cobot application scenarios including industry, agriculture, medical care, education, service and entertainment.

This series includes multiple models such as EC02, EC03, EC05 and EC07. The main body of the collaborative robotic arm consists of six modular joints, upper arm tubes, forearm tubes, a base and a tool flange. Each joint module integrates high power density servo motors, servo drivers, dual encoders, harmonic reducers and other components. The robotic arm is mounted to an external base via the base of Joint 1, and end effector tools are fixed at the distal end through the tool flange. Its six joints are rotatable, enabling the tool flange to perform linear or curvilinear movements within the working space.

---

**PDF page 19**

![figure, page 19](ec-arm-manual-v1.1-figures/p019-1.png)

图 1-1 机械臂外形示意图

Figure 1-1 Outline Drawing of the Robotic Arm

### 1.2 型号说明与命名规则

Model Designation and Naming Convention

![figure, page 19](ec-arm-manual-v1.1-figures/p019-2.png)

图 1-2 协作机械臂型号说明

Figure 1-2 Collaborative Robotic Arm Model Designation

---

**PDF page 20**

#### 表 1-1 产品型号详细说明

Table 1-1 Detailed Product Model Explanation

|参数|基本说明|
|---|---|
|Parameter|Basic Explanation|
|EC|协作机械臂<br>Robotic Arm|
|02|机械臂型号以及负载重量。<br>Robotic arm model and load capacity|
|490|机械臂臂展，单位mm。<br>Robotic arm reach (mm)|
|C|通信协议C：CANopen，E：EtherCAT<br>Communication ProtocolC: CANopen，E: EtherCAT|
|I|末端I：带I/O板子，末端N：不带I/O板子<br>End Effector I: With on-board I/O module,End Effector N: Without on-<br>board I/O module|
|F|指力控传感器版本。<br>Force-sensing control sensor version.|

---

**PDF page 21**

### 1.3 技术规格与性能参数表

Technical Specifications and Performance Parameter Table

表 1-2 EC 机械臂参数表 A

Table 1-2 EC Robotic Arm Parameter Table A

![figure, page 21](ec-arm-manual-v1.1-figures/p021-1.png)

---

**PDF page 22**

#### 表 1-3 EC 机械臂参数表 B

Table 1-3 EC Robotic Arm Parameter Table B

![figure, page 22](ec-arm-manual-v1.1-figures/p022-1.png)

---

**PDF page 23**

#### 表 1-4 EC-F 机械臂参数表

Table 1-4 EC-F Robotic Arm Parameter Table

![figure, page 23](ec-arm-manual-v1.1-figures/p023-1.png)

---

**PDF page 24**

### 1.4 规格参数名词解释

Specification Parameter Terminology Explanation

有效载荷： 指机械臂末端法兰（工具安装位）能够持续安全承载的 最大总质量 。

**Payload** : refers to the maximum total mass that the end flange (tool mounting position) of the robotic arm can safely and continuously carry.

### 1.5 拟定用途

### Intended Use

EC 系列协作机械臂适用于功能需求和安全要求一般的工业场合，或者是经过谨慎评估 的商业场合。一般工业场合包括产品的分拣、上下料、螺丝锁紧、装箱码垛等；商业场合包 括经过安全功能评估的产品自动售卖等。

EC 系列协作机械臂为人机协作型设备，可实现人机协同作业，无需布设安全防护围栏。 本机搭载多项人机协作安全配置，但无法完全规避所有作业风险，例如因 TCP 装配危险工 具引发的安全隐患等。

The EC series collaborative robotic arms are suitable for industrial scenarios with general functional and safety requirements, or commercial scenarios that have undergone careful assessment. General industrial applications include product sorting, loading and unloading, screw tightening, case packing, and palletizing, etc. Commercial scenarios include automated product vending that has undergone safety function assessment, etc.

The EC series collaborative robotic arms are human-robot collaboration devices that support human-robot cooperative operation without the need for safety fences. This robotic arm is equipped with multiple human-robot collaboration safety features, but it cannot completely eliminate all operational risks, such as hazards caused by mounting dangerous tools on the TCP.

设备超出额定拟定用途的任何应用场景均存在安全风险，主要包括但不限于以下应用 场所：

Any application beyond the rated intended use of the equipment poses potential safety risks, including but not limited to the following application scenarios:

---

**PDF page 25**

- 1 潜在的易燃易爆场所；

Potentially flammable and explosive areas

- 2 医疗以及其它服务于人体作业的应用场所；

Medical sites and other workplaces involving operations on human bodies

- 3 末端工具对人体有严重威胁且需要人机协作的场所；

Workplaces requiring human-robot collaboration where the end tool poses a serious

hazard to personnel

- 4 没有经过风险评估和测试的应用场所；

Application sites without prior risk assessment and testing

- 5 安全功能评估不合格的任何场所；

Any site that fails the safety function evaluation

- 6 医疗生命体搬运的场所等。

Sites for transporting living organisms in medical applications

---

**PDF page 26**

## 二、结构介绍与工作原理

## Structure Introduction and Working Principle

### 2.1 结构组成

Structural Explosion Diagram

![figure, page 26](ec-arm-manual-v1.1-figures/p026-1.png)

```text
工具法兰
关节 6（Joint 6）
Tool Flange
关节 4（Joint 4）
关节 5（Joint 5）
关节 3（Joint 3）
关节 2（Joint 2） 关节 1（Joint 1）
```

图 2-1 协作机械臂结构组成示意图

Figure 2-1 Collaborative Robotic Arm Structure Schematic

---

**PDF page 27**

## 三、电气通信接口

Electrical and Communication Interfaces

### 3.1 简介

### Introduction

协作机械臂本体的电气通信接口分为两大核心区域：末端工具端电气接口（含操作按钮）、 底座整机电气接口。所有外部设备联动、多机械臂协同、信号交互均通过这两处物理接口布 线实现。

The electrical communication interfaces of the collaborative robotic arm are divided into two core areas: the electrical interfaces at the tool-end (including operating buttons) and the integrated electrical interfaces on the base. All coordination with external equipment, multi-robotic-arm collaboration, and signal interaction are realized through physical wiring connected to these two interfaces.

警告：

#### **Warning**

- 1 所有的电气接口均需保持干燥，否则会导致机械臂损坏甚至危及人员生命。若不慎 沾水，请马上关闭所有电源，快速联系原制造商或授权维修中心；

   - All electrical interfaces shall be kept dry. Otherwise, it may cause damage to the robotic arm or even endanger human life. In case of accidental water contact, cut off all power supplies immediately and contact the original manufacturer or authorized service center without delay.

- 2 请使用原装电缆连接电气接口，并且避免折弯电缆，若需加购电缆，请联系原制造 商。

Use original cables for connecting electrical interfaces and avoid bending the cables. Contact the original manufacturer if additional cables are required.

---

**PDF page 28**

### 3.2 供电要求

### Power Supply Requirements

#### 3.2.1 额定电压电流

Rated Voltage and Current

本设备采用 DC 48V 电源供电（电源允许波动范围±10%），母线电压允许范围为 24V 至 60V。当检测到母线电压超过 60V 时，驱动器将触发过压报警；当电压低于 24V 时，则 会出现欠压报警。机械臂额定电压电流如下表 3-1 所示。

This equipment uses a DC 48V power supply (with an allowable fluctuation range of ±10%), and the bus voltage range is 24 V to 60 V. If the bus voltage exceeds 60 V, the driver will trigger an overvoltage alarm; if the voltage is below 24 V, an undervoltage alarm will be triggered. The rated voltage and current of the robotic arm are shown in Table 3-1 below.

表 3-1 额定电压电流

Table 3-1 Rated Voltage and Current

|型号|额定电压|电流|
|---|---|---|
|**Model**|**Voltage (V)**|**Current (A)**|
|EC02|48±10%|4.1|
|EC03|48±10%|5.5|
|EC05|48±10%|7.3|
|EC07|48±10%|21.6|

#### 3.2.2 正常运行最高电压

Maximum Operating Voltage

机械臂正常运行的最高电压为 DC 60V，输入超过 60V 将导致内部关节无法正常运行， 报警过压。

使用电池（常见锂电池或其他种类蓄电池）供电时，再生能量可回灌至电池，因此通常 不需要外接额外的泄放电阻来抑制母线电压升高，但需注意电池的充电接受能力，并且还 需修改机械臂的最高容许与最低容许电压设定。

---

**PDF page 29**

The maximum operating voltage for the robotic arm is DC 60V. If the input voltage exceeds 60V, the joint will not operate normally, and an overvoltage alarm will be triggered.

When powered by a battery (commonly lithium batteries or other types of rechargeable batteries), regenerative energy can be returned to the battery. Therefore, it is generally not necessary to connect external discharge resistors to suppress the bus voltage rise. However, attention should be paid to the battery's charging capacity, and the robotic arm's maximum and minimum allowable voltage settings should be modified.

#### 3.2.3 正常运行最低电压

Minimum Operating Voltage

机械臂正常运行的最低电压为 DC24V，低于 24V 将导致制动器无法正常打开。当输入 电压低于额定电压时将会降低实际最高转速，但不会降低转矩性能。

The minimum operating voltage for the robotic arm is DC 24V. If the voltage drops below 24V, the brake will fail to release properly. When the input voltage is below the rated voltage, the actual maximum speed will decrease, but the torque performance will not be affected.

### 3.3 工具端电气接口

Tool-side Electrical Interface

机械臂的工具端电气集成包含：2 个 I/O 口、1 个示教按钮、环形三色指示灯。其中 2 个 I/O 口每个端口都有独立的+24V 供电电源输出，提供负载电流高达 1A。

The electrical integration at the tool-end of the robotic arm includes: 2 I/O ports, 1 teach button, and an annular three-color indicator light. Each of the two I/O ports has an independent +24V power supply output, capable of providing a load current of up to 1 A.

---

**PDF page 30**

![figure, page 30](ec-arm-manual-v1.1-figures/p030-1.png)

#### 图 3-1 工具端实物图

Figure 3-1 Actual View of the Tool-End

表 3-2 工具端按钮及接口说明

Table 3-2 Description of Tool-End Buttons and Interfaces

|编号|按钮**/**接口|说明|
|---|---|---|
|**No.**|**Buttons/Interfaces**|**Description**|
|A|Teach按钮<br>Teach button|示教按钮|
|B|I/O口<br>I/O Ports|I /O 信号接口，8 引脚，电气接<br>口参照3.3工具端|
|C|COM口<br>COM Ports|串行通讯接口，8 引脚，电气接<br>口参照3.3工具端|
|D|环形三色指示灯<br>Annular Tri-color<br>Indicator Light|红色常亮：错误<br>Solid red light: Fault status<br>绿色常亮：正常<br>Solid green light: Normal<br>operation<br>蓝色常亮：手动拖动示教模式<br>Solid blue light: Manual drag<br>teaching mode|

---

**PDF page 31**

#### 3.3.1 工具端 I/O 接口与引脚定义

Tool-End I/O Interface and Pin Assignment

#### 表 3-3 工具端 I/O 接口与引脚定义说明

Table 3-3 Description of Tool-End I/O Interface and Pin Assignment

|**Pin**|**IO** 口引脚定义<br>**IO Port Pin Assignment**|功能<br>**Function**|
|---|---|---|
|1|VOUT|12/24V|
|2|GND|GND|
|3|DO0|DO0|
|4|RS485A|RS485A|
|5|DO1|DO1|
|6|RS485B|RS485B|
|7|DI0|DI0|
|8|DI1|DI1|
|**IO**|口引脚位置示意图|接线端子|
|**IO Port**|**Pin Location Diagram**|**Terminal Block**|
|**Int**|接口信息<br>**erface Information**|配线端子信息<br>**Terminal Block Information**|
|型号：M<br>Model|8-S8A-GWFM11（母）<br>：M8-S8A-GWFM11<br>（Female）|型号：M8-P8A-GWFM11（公）<br>Model：M8-P8A-GWFM11（Male）|

---

**PDF page 32**

|规格：8pin，A编码|规格：8pin，A编码|
|---|---|
|Specification: 8 Pin A-code|Specification：8 Pin A-code|

工具 I/O 外供电源输出电压+24 V，最大输出电流 1 A，当负载电流超过 1 A 时会自 动切断+24V 电源输出，进入电流过载保护状态。

The auxiliary power supply for tool I/O provides an output voltage of +24 V with a

maximum output current of 1 A. When the load current exceeds 1A, the +24 V power output will be automatically cut off, and the system will enter an overcurrent protection state.

---

**PDF page 33**

#### 3.3.2 工具端 COM 接口与引脚定义

Tool-End COM Interface and Pin Assignment

#### 表 3-4 工具端 COM 接口与引脚定义说明

Table 3-4 Description of Tool-End COM Interface and Pin Assignment

|**Pin**|**COM** 口引脚定义<br>**COM Port Pin**<br>**Assignment**|功能<br>**Function**|
|---|---|---|
|1|VOUT|12/24V|
|2|Ether CAT_TX+|Ether CAT_TX+|
|3|CAN_H|CAN_H|
|4|Ether CAT_TX-|Ether CAT_TX-|
|5|CAN_L|CAN_L|
|6|Ether CAT_RX+|Ether CAT_RX+|
|7|GND|GND|
|8|Ether CAT_RX-|Ether CAT_RX-|
|**COM**|口引脚位置示意图|接线端子|
|**COM Po**|**rt Pin Location Diagram**|**Terminal Block**|
|**Int**|接口信息<br>**erface Information**|配线端子信息<br>**Terminal Block Information**|
|型号：M<br>Mode|8-S8A-GWFM11（母）<br>l：M8-S8A-GWFM11|型号：M8-P8A-GWFM11（公）<br>Model：M8-P8A-GWFM11（Male）|

---

**PDF page 34**

|（Female）||
|---|---|
|规格：8pin，A编码|规格：8pin，A编码|
|Specification: 8 Pin A-code|Specification：8 Pin A-code|

注意：

#### **Notes**

- 1 接插头之间的连接采用防呆设计，要小心谨慎插拔；

   - The connectors feature a foolproof design. Please handle plugging and unplugging with care.

- 2 若需要连接工具 I/O 口的接线缆，请联系您的机械臂供应商；

   - If you need cables for connecting the tool I/O port, please contact your robotic arm supplier.

- 3 若自购线缆，请注意连接线序和线材品质。

   - If you purchase cables yourself, pay close attention to the wiring sequence and cable quality.

### 3.4 底座电气接口

Base Electrical Interface

#### 3.4.1 EC02 底座接口与引脚定义说明

Description of EC02 Base Interface and Pin Assignment

---

**PDF page 35**

#### 表 3-5 EC02 底座接口与引脚定义说明

Table 3-5 Description of EC02 Base Interface and Pin Assignment

|适用产<br>**Applicable P**|品<br>**roducts**|
|---|---|
|**EC 02**||
|**Pin**<br>底座接口引脚定义<br>**Base Interface Pin**<br>**Assignment**|功能<br>**Function**|
|1<br>DC+|DC+|
|2<br>DC-|DC-|
|3<br>CAN_H|CAN_H|
|4<br>CAN_L|CAN_L|
|底座接口引脚位置示意图|接线端子|
|**Base Interface Pin Location Diagram**|**Terminal Block**|
|接口信息|配线端子信息|
|**Interface Information**|**Terminal Block Information**|
|型号：WS16K-4B Z方座|型号：WS16-4B TQ|
|Model：WS16K-4B Z Receptacle|Model：WS16-4B TQ|
|规格：4芯|规格：4芯|
|Specification：4-pin|Specification：4-pin|

3.4.2 EC03/05/07 底座接口与引脚定义说明

---

**PDF page 36**

Description of EC03/05/07 Base Interface and Pin Assignment

#### 表 3-6EC03/05/07 底座接口与引脚定义说明

Table 3-6 Description of EC03/05/07 Base Interface and Pin Assignment

||适用产品<br>**Applicable Products**||
|---|---|---|
||**EC 03/05/07**||
|**Pin**|底座接口引脚定义<br>**Base Interface Pin**<br>**Assignment**|功能<br>**Function**|
|1|EtherCAT-TX+|EtherCAT-TX+|
|2|/|/|
|3|EtherCAT-TX-|EtherCAT-TX-|
|4|DC+|DC+|
|5|/|/|
|6|DC-|DC-|
|7|EtherCAT-RX-|EtherCAT-RX-|
|8|GND|GND|
|9|EtherCAT-RX+|EtherCAT-RX+|
|底座接|口引脚位置示意图|接线端子|
|**Base Interfac**|**e Pin Location Diagram**|**Terminal Block**|

---

**PDF page 37**

![figure, page 37](ec-arm-manual-v1.1-figures/p037-1.png)

```text
接口信息 配线端子信息
Interface Information Terminal Block Information
型号： SA2413-P9（公） 型号：SA2410-S9（母）
Model：SA2410-S9（Male） Model：SA2410-S9 (Female)
规格：9 芯 规格：9 芯
Specification: 9-pin Specification: 9-pin
```

### 3.5 回收动能方法建议

### Energy Recovery Methods Recommendations

在 48V 开关电源供电的模组系统中，电机在正常工作状态下由电源提供电能，驱动负 载运转。但在减速或制动过程中，电机转变为发电机状态，将机械动能转化为电能，回馈至 电源端。这一过程会导致电源母线电容电压上升，其回馈功率与负载扭矩及电机转速成正 比。若回馈能量过大，母线电压超过驱动器所设定的最高允许值（如 60V），系统将触发过 压保护并报错停机。表 3-7 提供了 3 种动能回收方式。

In a module system powered by a 48V switch power supply, the motor is powered by the supply and drives the load during normal operation. However, during deceleration or braking, the motor switches to generator mode, converting mechanical energy into electrical energy and feeding it back to the power supply. This process causes the bus capacitor voltage to rise, and the recovery power is proportional to the load torque and motor speed. If the recovered energy is too high and the bus voltage exceeds the maximum allowable value set by the driver (e.g., 60V), the system will trigger

---

**PDF page 38**

overvoltage protection and shut down. Table 3-7 provides three energy recovery methods.

推荐采用泄放电阻方式进行放电，这是一种成本低、结构简单且可靠性高的解决方案。 建议使用本公司 PD50 专用放电模块，该模块内置 50W 标准放电能力，并支持并联外接扩 展电阻，最大可将泄放功率提升至 550W，满足不同应用场景下的放电需求。

The use of a bleeder resistor (dump resistor)​ for discharge is recommended, as it is a lowcost, simple, and highly reliable solution. We recommend using our company's dedicated PD50 discharge module. This module has a built-in standard 50W discharge capability and supports connecting an external parallel expansion resistor, allowing the maximum bleed power to be increased up to 550W to meet the discharge requirements of different application scenarios.

表 3-7 动能回收方式

Table 3-7 Energy Recovery Methods

|方法<br>**Method**|能量处理方式<br>**Energy**<br>**Handling**|适用场景<br>**Applicable Scenarios**|关键特点<br>**Key Characteristics**|
|---|---|---|---|
|泄放电阻|消耗为热能|小功率、间歇性制动|成本低，简单可靠效率低|
|Bleeder|Dissipated as|Low power, intermittent|Low cost, simple, reliable,|
|Resistor|heat|braking|low efficiency|
|超级电容<br>Supercapacitor|暂存并复用<br>Temporarily<br>stored and reused|频繁启停、短时大功率回<br>馈<br>Frequent start-stop, short-<br>term high-power<br>regeneration|响应快，循环寿命长<br>Fast response, long cycle<br>life|
|蓄电池<br>Battery|储存并复用<br>Stored and<br>reused|需要能量回收的长期运行<br>系统<br>Long-term operating<br>systems requiring energy<br>recovery|能效高，系统复杂<br>High energy efficiency,<br>complex system|

---

**PDF page 39**

使用 PD50 泄放模块，各型号关节推荐并联外接扩展电阻规格如表 3-8 所示。

Table 3-8 Recommended Parallel Expansion Resistors for the PD50 Module

表 3-8 PD50 并联扩展电阻推荐

Table 3-8 Recommended Parallel Expansion Resistors for the PD50 Module

|机械臂型号<br>**Robotic Arm**<br>**Model**|直流电源规格<br>**DC Power Supply Specification**|外接并联扩展电阻规格<br>**Recommended External Parallel**<br>**Expansion Resistor**|
|---|---|---|
|EC02|500W 48V|300W 10Ω|
|EC03|600W 48V|300W 10Ω|
|EC05|800W 48V|300W 10Ω|
|EC07|2200W 48V|300W 10Ω|

---

**PDF page 40**

## 四、安装与机械集成

## Installation and Mechanical Integration

### 4.1 开箱检查与内容清单

Unpacking Inspection and Contents Checklist

1）内容清单

Contents Checklist

开箱后，请首先对照本清单清点所有物品。清单通常置于箱内最上层或粘贴于外箱内

侧。

After unpacking, please first check and count all items against this checklist. The checklist is

usually placed at the top of the box or pasted on the inside of the outer box.

表 4-1 开箱清单

Table 4-1 Unpacking Checklist

|序号|物品名称|型号**/**规格|数量|备注**/**序列号|
|---|---|---|---|---|
|**No.**|**Item Name**|**Model/Specification**|**Quantity**|**Remarks/Serial Number**|
||协作机械臂||||
|1|Collaborative|EC*|1|/|
||Robotic Arm||||
||出货检测报告||||
|2|Shipment<br>Inspection Report|*|1|/|

注意：

#### **Notes:**

- 1 以上清单为示例，请以实际收到的产品配置为准；

The above list is an example. Please refer to the actual product configuration you receive.

- 2 请核对产品型号和序列号是否与您的订单一致；

Please verify that the product model and serial number match your order.

---

**PDF page 41**

- 3 请妥善保管所有包装材料（内衬、泡沫等） ，以便在需要返厂维修或运输时使 用。

Please keep all packaging materials (inner liners, foam, etc.) properly for use in case factory return, repair, or transportation is needed.

- 2）开箱检查

Unpacking Inspection

清点完毕后，请立即对产品进行仔细的外观和初步功能检查。

After completing the inventory, please immediately conduct a careful visual and preliminary functional inspection of the product.

- 1 基本外观检查：仔细检查机械臂外壳、输出法兰端是否有任何 磕碰、划伤、凹陷或

#### 裂纹；

Basic Visual Inspection: Carefully check the robotic arm housing and the output flange end for any bumps, scratches, dents, or cracks.

- 2 机械接口检查：检查输出法兰的安装孔和端面是否有 损伤或变形 ；

   - Mechanical Interface Inspection: Check the mounting holes and end face of the output flange for damage or deformation.

- 3 电气接口检查：检查连接器的针脚是否平直、完好，有无弯曲或锈蚀。

   - Electrical Interface Inspection:​ Check the pins of the connectors to ensure they are straight, intact, and free from bending or corrosion.

#### 注意：

#### **Notes** ：

- 1 运输要求：运输时请使用意优科技提供的专用包装，将机械臂恢复到出厂打包姿 态。

Transportation requirements: Use the special packaging supplied by EYOU Technology and return the robotic arm to its factory shipping posture.

- 2 打包姿态：操作示教器界面，通过关节运动调整 6 个关节的旋转角度，按下图方 式打包。

---

**PDF page 42**

Packing pose: On the teach pendant interface, use joint motion to adjust the rotation

angles of the six joints, and pack the robotic arm as illustrated below.

![figure, page 42](ec-arm-manual-v1.1-figures/p042-1.png)

图 4-1 打包姿态实物图

Figure 4-1 Physical photo of packing posture

表 4-2 机械臂打包姿态角度

Table 4-2 Angles of Robotic arm Packaged Pose

|关节名称|关节**1**|关节**2**|关节**3**|关节**4**|关节**5**|关节**6**|
|---|---|---|---|---|---|---|
|**Joint Names**|**Joint 1**|**Joint 2**|**Joint 3**|**Joint 4**|**Joint 5**|**Joint 6**|
|关节角度<br>Joint Angles|0°|0°|130°|-50°|180°|0°|

3）问题处理流程

Problem Handling Procedure

如果在开箱检查中发现任何问题，请立即停止并按照以下流程处理：

If any issues are found during the unpacking inspection, please stop immediately and follow this procedure:

- 1 拍照取证：对问题部位（包装损坏、产品外观损伤、配件缺失等）进行多角度、清 晰地拍摄；

---

**PDF page 43**

Photograph for Evidence:​ Take clear, multi-angle photographs of the problematic areas (e.g., damaged packaging, product exterior damage, missing accessories).

- 2 联系我方：立即通过电话或邮件联系我们的客户服务部门（联系方式见附录 9.3 章 节）；

   - Contact Us:​ Immediately contact our customer service department via phone or email (refer to Appendix 9.3 for contact details).

- 3 切勿自行处理：请不要自行尝试拆卸、修理或安装存在问题的产品，以免造成进一 步损坏或影响保修权益。等待我司技术支持人员给出处理方案。

   - Do Not Attempt Self-Repair:​ Do not attempt to disassemble, repair, or install the faulty product yourself, as this may cause further damage or void the warranty. Wait for instructions from our technical support personnel.

### 4.2 安装前准备

Pre-installation Preparation

- 1）工具与材料准备

Tools and Materials Preparation:

请预先准备好以下工具和材料，以确保安装过程高效、准确。

Please prepare the following tools and materials in advance to ensure the installation process is efficient and accurate.

表 4-3 安装工具材料

Table 4-3 Installation Tools and Materials

|类别<br>**Category**|推荐工具**/**材料<br>**Recommended**<br>**Tools/Materials**|说明与要求<br>**Description and Requirements**|
|---|---|---|
|机械工具<br>**Mechanical**<br>**Tools**|扭矩扳手<br>Torque Wrench|【必备】量程需覆盖螺丝的紧固扭矩<br>范围<br>**Essential.**<br>The range must cover the|

---

**PDF page 44**

|||fastening torque specification of the<br>screws.|
|---|---|---|
||扳手组<br>Hex Wrench Set|必须为高质量产品，与螺丝头完美匹<br>配，防止拧圆。<br>Must be high-quality and perfectly match<br>the screw heads to prevent rounding.|
||无绒布（如拭镜纸）|【必备】用于清洁配合表面。|
||Lint-free<br>Cloth<br>(e.g.,<br>Lens<br>Paper)|Essential.​<br>For<br>cleaning<br>mating<br>surfaces.|
|||【必备】用于清洗螺丝孔和配合面，|
|清洁用品|高纯度异丙醇或专用清洗剂|禁止使用汽油等刺激性溶剂。|
|**Cleaning**<br>**supplies**|High-Purity Isopropyl Alcohol<br>or Dedicated Cleaner|**Essential.**<br>For cleaning screw holes<br>and mating surfaces. The use of irritating<br>solvents such as gasoline is prohibited.|
||不起毛的手套<br>Lint-free Gloves|防止手部油脂和汗液污染精密部件。<br>To prevent contamination of precision<br>components by skin oils and sweat.|
|材料<br>**Material**|螺纹锁固剂（中等强度）<br>Thread locker (Medium<br>Strength)|【必备】用于防止螺丝松动。<br>**Essential.**<br>Used to prevent screw<br>loosening.|

2）环境与人员准备

Environment and Personnel Preparation

环境要求：工作环境温度-10~50℃。

Environmental Requirements: Operating environment temperature: -10~50°C.

人员要求：操作人员需熟悉装配流程，理解扭矩控制的重要性，并能正确使用扭矩扳手。 Personnel Requirements: Operators must be familiar with the assembly process, understand the importance of torque control, and be able to correctly use the torque wrench.

---

**PDF page 45**

#### 3）工作空间的准备

Working Envelope Preparation

安装前请确认机械臂的工作空间，EC 系列协作机械臂的工作空间近似为 1 个球体。 工作空间的定义：协作机械臂的工作空间指的是机械臂末端执行器运动描述参考点所能 达到的空间点的集合。

最大工作空间的定义：协作机械臂的最大工作空间指工具中心点至少从一个方向上所能 达到的最大工作空间。实际应用中在底座正上方和正下方圆柱体区域内，容易产生奇异点 （逆运动学无解），不建议在此范围内使用。

Confirm the working space of the robotic arm before installation. The working space of the EC series collaborative robotic arms can be approximated as a sphere.

Definition of Working Space: The working space of a collaborative robotic arm refers to the set of spatial points that can be reached by the motion reference point on the end effector of the robotic arm.

Definition of Maximum Working Space: The maximum working space of a collaborative robotic arm refers to the maximum reachable space of the tool center point (TCP) in at least one direction. In practical applications, singular configurations (where no inverse kinematics solution exists) are likely to occur within the cylindrical areas directly above and below the robotic arm base. Operation within these areas is not recommended.

- 1 EC02 协作机械臂机械臂最大工作空间近似为半径 490 mm 的球体。

   - The maximum working space of the EC02 collaborative robotic arm can be approximated as a sphere with a radius of 490 mm.

- 2 EC03 协作机械臂最大工作空间近似为半径 680 mm 的球体。

   - The maximum working space of the EC03 collaborative robotic arm can be approximated as a sphere with a radius of 680 mm.

- 3 EC05 协作机械臂最大工作空间近似为半径 700 mm 的球体。

The maximum working space of the EC05 collaborative robotic arm can be approximated as a sphere with a radius of 700 mm.

---

**PDF page 46**

- 4 EC07 协作机械臂最大工作空间近似为半径 920 mm 的球体。

The maximum working space of the EC07 collaborative robotic arm can be approximated as a sphere with a radius of 920 mm.

警告：

#### **Warning**

- 1 不正确的安装和操作可能导致产品性能下降、损坏或人员伤害。

Incorrect installation and operation may result in performance degradation, damage, or personal injury.

   - 2 安装工作必须由经过培训的、了解机械和电气危险的专业技术人员进行。 Installation must be carried out by trained professionals familiar with mechanical and electrical hazards.

   - 3 在进行任何操作前，请务必阅读并理解本手册的全部相关内容。

      - Before performing any operations, please ensure that you read and understand all relevant sections of this manual.

- 4）关键数据确认与查阅

Confirmation and Review of Key Data

在开始安装前，请务必在本手册中查阅以下关键数据，并记录下来：

Before starting installation, please ensure to review the following key data in this manual and record them:

紧固扭矩值：查阅螺丝紧固扭矩表，确认输出法兰连接螺丝和输入轴锁紧螺钉的准确 扭矩值。该值取决于螺丝的规格、等级和螺纹锁固剂的使用情况；

Screw Tightening Torque Values: Refer to the screw tightening torque table to confirm the correct torque values for output flange screws and input shaft locking screws.

允许的负载：查阅“性能参数”章节，确认机械臂的最大有效载荷，确保您的设计负载 在此范围内；

Allowable Loads: Refer to the "Performance Parameters" section to confirm the maximum payload of the robotic arm. Ensure that your design load falls within this range.

---

**PDF page 47**

同心度与垂直度要求：查阅“安装指导”章节，确认对相连机械部件的径向跳动和端面 跳动的公差要求；

Concentricity and Verticality Requirements: Refer to the "Installation Guidelines" section to confirm the tolerance requirements for radial runout and end face runout of the connected mechanical components.

电气参数：查阅“规格表”额定电压等参数。

Electrical Parameters: Refer to the "Specification Table" for rated voltage and other parameters.

- 5）部件检查与安全准备

Component Check and Safety Preparation

部件准备：确保配合部件正常，螺丝长度合适。

Component Preparation: Ensure that the mating parts are in good condition, the screw lengths are appropriate.

安全准备：设备系统断电，穿戴防护手套。

Safety Preparation: Ensure the system is powered off and wear protective gloves.

### 4.3 机械臂本体安装

Mechanical Installation Steps and Guidance

#### 4.3.1 机械尺寸

Mechanical Dimensions

#### 1）机械臂的机械尺寸如下图所示

The mechanical dimensions of the robotic arm are shown in the figure below

---

**PDF page 48**

![figure, page 48](ec-arm-manual-v1.1-figures/p048-1.png)

图 4-2 EC02 机械臂机械尺寸图，单位 mm

Figure 4-2 EC02 Robotic Arm Dimensional Drawing (mm)

---

**PDF page 49**

![figure, page 49](ec-arm-manual-v1.1-figures/p049-1.png)

图 4-3 EC03 机械臂机械尺寸图，单位 mm

Figure 4-3 EC03 Robotic Arm Dimensional Drawing (mm)

---

**PDF page 50**

![figure, page 50](ec-arm-manual-v1.1-figures/p050-1.png)

图 4-4 EC05 机械臂机械尺寸图，单位 mm

Figure 4-4 EC05 Robotic Arm Dimensional Drawing (mm)

---

**PDF page 51**

![figure, page 51](ec-arm-manual-v1.1-figures/p051-1.png)

```text
图 4-5 EC07 机械臂机械尺寸图，单位 mm
```

Figure 4-5 EC07 Robotic Arm Dimensional Drawing (mm)

---

**PDF page 52**

#### 2）机械臂底座结构尺寸

Structural Dimensions of the Robotic Arm Base

![figure, page 52](ec-arm-manual-v1.1-figures/p052-1.png)

图 4-6 EC02 底座机械尺寸图，单位 mm

Figure 4-6 EC02 Base Dimensional Drawing (mm)

![figure, page 52](ec-arm-manual-v1.1-figures/p052-2.png)

图 4-7 EC03 底座机械尺寸图，单位 mm

Figure 4-7 EC03 Base Dimensional Drawing (mm)

---

**PDF page 53**

![figure, page 53](ec-arm-manual-v1.1-figures/p053-1.png)

图 4-8 EC05 底座机械尺寸图，单位 mm

Figure 4-8 EC05Base Dimensional Drawing (mm)

![figure, page 53](ec-arm-manual-v1.1-figures/p053-2.png)

图 4-9 EC07 底座机械尺寸图，单位 mm

Figure 4-9 EC07Base Dimensional Drawing (mm)

#### 4.3.2 机械臂底座安装方式

Installation Method of the Robotic Arm Base

机械臂可以任意角度安装，如图 4-10 所示。EC02、EC03 机械臂底座采用 4 个 12.9 等 级的 M6 螺栓固定，需用 17Nm 的扭矩拧紧，EC05、EC07 机械臂底座采用 4 个 12.9 等级 的 M8 螺栓固定，需用 40Nm 的扭矩拧紧。底座不仅设计有安装孔，EC03、EC05、EC07 还 设计有 2 个Ø6mm 的定位孔，以加强紧固。

---

**PDF page 54**

The robotic arm can be installed at any angle, as shown in Figure 4-10. The bases of the EC02 and EC03 robotic arms are secured with four grade 12.9 M6 bolts, which must be tightened to a torque of 17 Nm. The bases of the EC05 and EC07 robotic arms are secured with four grade 12.9 M8 bolts, which must be tightened to a torque of 40 Nm. In addition to the mounting holes, the bases of the EC03, EC05, and EC07 models are also provided with two Ø6 mm locating holes to enhance fixing.

![figure, page 54](ec-arm-manual-v1.1-figures/p054-1.png)

![figure, page 54](ec-arm-manual-v1.1-figures/p054-2.png)

```text
a）正装 b）倒装 c）侧装 d）斜装
图 4-10 机械臂各角度安装示意图
```

Figure 4-10 Installation Schematic of the Robotic Arm at Various Angles

#### 4.3.3 机械臂底座安装步骤

Robotic Arm Base Installation Steps

![figure, page 54](ec-arm-manual-v1.1-figures/p054-3.png)

图 4-11 安装步骤

Figure 4-11 Installation Steps

- 1）前期准备：确认安装场地环境条件、所需装配工具以及机械臂工作空间满足使用要 求。

Preliminary preparation: Confirm that the site environmental conditions, required assembly tools, and the robotic arm's working envelope meet the application requirements.

- 2）拆箱与转运：开启外包装箱，转运机械臂至安装工位。搬运过程中必须同时托举两段

---

**PDF page 55**

臂管进行受力支撑，全程手扶稳定机械臂，直至底座全部安装螺栓锁紧完毕方可松 手。转运完成后，将所有包装物料收纳至干燥区域妥善保存，做好防护，用于设备后 续二次装箱、返修运输。

Unpacking and transfer: Open the outer packaging and transfer the robotic arm to the installation station. During handling, both arm tubes must be lifted simultaneously for load support, and the robotic arm must be kept stable by hand throughout the process until all base mounting bolts are fully tightened. After transfer, store all packaging materials in a dry area for proper preservation and protection, to be used for future re-packing or return shipping for repair.

- 3）对位落放：将机械臂平稳抬放至固定安装底座，对齐机械臂底座与安装底座的螺栓安 装孔位。

Alignment and placement: Carefully lift and place the robotic arm onto the fixed mounting base, aligning the mounting holes of the robotic arm base with those of the installation base.

- 4）锁紧固定：使用配套底座安装螺钉，将机械臂牢靠紧固于安装底座之上，并按规定扭 矩锁紧所有紧固件。

Fastening and securing: Use the supplied base mounting screws to firmly secure the robotic arm to the installation base, and tighten all fasteners to the specified torque.

注意：

#### **Note:**

- 1 安装前必须确定机械臂的工作空间，以防碰撞造成安全风险。 The working space of the robotic arm must be confirmed before installation to eliminate safety risks caused by collisions.

- 2 抬升机械臂时，确保人员背部或其他身体部位不过分负重，也可使用适当的抬升设 备。

When lifting the robotic arm, ensure personnel avoid excessive strain on the back or other body parts. Suitable lifting equipment may also be used.

---

**PDF page 56**

### 4.4 工具端安装

### Tool-end Installation

#### 警告与原则：

#### **Warnings and Principles:**

严禁锤击：绝对禁止使用锤子或其他冲击工具将末端执行器敲击到位，否则工具端法 兰面会变形。

No Hammering: It is strictly forbidden to use a hammer or other impact tools to force the end effector into position; otherwise, the tool flange surface will be deformed.

精确对中：工具末端法兰与末端执行器必须完美对齐。任何强制性的偏心安装都会产 生巨大的附加弯矩。

Precise Alignment: The tool-end flange and the end effector must be perfectly aligned. Any forced eccentric installation will generate significant additional bending moments.

扭矩控制：必须使用扭矩扳手，并严格按照规定的扭矩值紧固螺栓。这是防止松动或 过紧导致失效的唯一方法。

Torque Control:​ A torque wrench must be used, and bolts must be tightened strictly according to the specified torque values. This is the only method to prevent failure caused by loosening or over-tightening.

清洁无尘：微小的颗粒物都会影响连接刚度和平行度，安装必须在清洁环境下进行。 Cleanliness:​ Minute particles can affect connection stiffness and parallelism. Installation must be performed in a clean environment.

1）常见错误与后果

Common Errors and Consequences

错误：使用锤子强行安装。后果：立即导致工具端法兰面变形，直接造成重复定位精 度超差

Error: Forcible installation with a hammer. Consequence: Immediate deformation of the toolend flange surface, resulting directly in out-of-tolerance repetitive positioning accuracy.

错误：螺栓未按顺序或扭矩拧紧。后果：结合面受力不均，连接刚度下降，运行时产

---

**PDF page 57**

生振动和异响，螺栓易松动脱落；

Error: ​ Bolts not tightened in sequence or to the proper torque. Consequence: Uneven stress on the joint surface, reduced connection stiffness, vibration, and abnormal noise during operation, with bolts prone to loosening and falling off.

错误：安装面有污物或毛刺。后果：末端执行器与工具端触不良，直接造成重复定位 精度超差。

Error: Contaminants or burrs exist on the mounting surface.Consequence: Poor contact between the end effector and the tool-end, directly leading to out-of-tolerance repetitive positioning accuracy.

#### 4.4.1 机械尺寸

#### Mechanical Dimensions

- 1）工具端法兰的机械尺寸如下图所示

The dimensions of the tool-end of the robotic arm are shown in the figure below.

![figure, page 57](ec-arm-manual-v1.1-figures/p057-1.png)

---

**PDF page 58**

图 4-12 EC02、EC03 工具端法兰尺寸图，单位 mm

Figure 4-12 EC02 and EC03 Tool-end flange dimensional drawing (mm)

![figure, page 58](ec-arm-manual-v1.1-figures/p058-1.png)

图 4-13 EC05、EC07 工具端法兰尺寸图，单位 mm

Figure 4-13 EC02 and EC03 Tool-end flange dimensional drawing (mm)

#### 4.4.2 工具端安装方式

Tool-end Installation Method

EC02、EC03、EC05、EC07 工具端有 4 个 M6 螺栓孔和一个Ø6mm 定位孔，通过该孔 安装固定执行工具。

The tool-ends of the EC02, EC03, EC05, and EC07 are provided with four M6 bolt holes and one Ø6mm locating hole, through which the end tool is mounted and secured. 注意：

**Notes** ：

- 1 建议固定在工具末端的固定板上设置沿径向的腰形定位孔，以避免过度约束；

---

**PDF page 59**

It is recommended to provide radial slotted locating holes on the fixing plate mounted at the tool end to avoid over-constraint.

- 2 固定末端工具的螺栓长度除去末端工具的厚度外，不能超过 7mm，防止对末端法兰 壳体造成损坏；

Excluding the thickness of the end tool, the length of the bolts used to secure the end tool

shall not exceed 7 mm, to prevent damage to the end flange housing.

- 3 确保末端执行机构安装可靠，谨防坠落造成危险；

Ensure the end effector is securely installed to avoid hazards caused by falling.

---

**PDF page 60**

## 五、机械臂控制配置与现场调试指南

Robotic Arm Control Configuration and On-site Debugging Guide

### 5.1 机械臂的系统组成

Robotic Arm System Components

协作机械臂的整套操控基础单元由机械臂本体、控制柜、手持示教器组成。

The complete basic control unit of the collaborative robotic arm consists of the robotic arm body, the control cabinet, and the hand-held teach pendant.

机械臂本体：执行所有关节运动、TCP 末端轨迹动作。

控制柜：供电、伺服驱动、运动主控、IO 信号处理；

示教器：人机操控终端，包含触摸屏、安全使能键、急停按键、方向摇杆、功能按键； Robotic arm body: Performs all joint motions and TCP (Tool Center Point) end trajectory movements.

Control cabinet: Provides power supply, servo drive, motion control, and I/O signal processing. Teach pendant: A human-machine control terminal that includes a touchscreen, safety enable button, emergency stop button, directional joystick, and function buttons.

### 5.2 机械臂硬件介绍

Overview of Robotic Arm Hardware

#### 5.2.1 机械臂本体

Robotic Arm Body

1）工具末端通信协议

Tool-End Communication Protocol

---

**PDF page 61**

#### 表 5-1 工具末端通信协议

Table 5-1 Tool-end communication protocol

||核心通信功能<br>**Core Communication Functions**|
|---|---|
|EtherCAT从站协议栈<br>EtherCAT Slave<br>Protocol Stack|实现符合ETG标准的EtherCAT从站（Slave）协议，包括邮箱通信<br>（Mailbox）和过程数据交换（PDO）。<br>Implement an EtherCAT Slave protocol stack compliant with ETG standards,<br>including mailbox communication and process data exchange (PDO).|
|CAN/CAN FD总线通<br>信<br>CAN/CAN FD Bus<br>Communication|定义应用层协议（如CANopen），用于连接末端板上的其他模块（如<br>传感器、小型IO模块）或与外部CAN设备通信。<br>Define application-layer protocols (e.g., CANopen) for connecting to other<br>modules on the end board (such as sensors and small I/O modules) or<br>communicating with external CAN devices.|
|串行通信（RS485）<br>Serial Communication<br>(RS485)|支持Modbus RTU等工业协议，用于连接传统或特定的串行设备<br>Support industrial protocols such as Modbus RTU for connecting to<br>conventional or specific serial devices.|
|支持FOE升级<br>FOE firmware update<br>supported|控制器固件通过Ether CAT 总线在线升级，升级时无需拆卸本体、无<br>需本地调试口，由Ether CAT 主站经标准网线完成。<br>The controller firmware can be updated in the field over the Ether CAT bus.<br>No disassembly of the manipulator and no local debug port are required —<br>the update is performed by the Ether CAT master over a standard Ethernet<br>cable.|
||输入**/**输出（**I/O**）控制与管理<br>**Input/Output (I/O) Control and Management**|
|数字输入（DI）处理<br>Digital Input (DI)<br>Processing|对DI0, DI1, DI2 实现硬件中断触发模式，将DI状态实时映射到<br>EtherCAT PDO中，供主站实时读取。<br>Implement hardware interrupt trigger mode for DI0, DI1, and DI2, and map|

---

**PDF page 62**

||the DI states to EtherCAT PDOs in real time for the master station to read in<br>real time.|
|---|---|
|数字输出（DO）控制<br>Digital Output (DO)<br>Control|对DO0, DO1​<br>提供软件API，可通过EtherCAT命令或内部逻辑进行<br>控制。<br>Provide software APIs for DO0 and DO1, which can be controlled via<br>EtherCAT commands or internal logic.|
|可配置电源管理|为两个8pin接口的12/24V​<br>输出提供软件可配置的使能/禁用控制。|
|Configurable Power<br>Management|Provide software-configurable enable/disable control for the 12/24V outputs<br>of the two 8-pin interfaces.<br>数据采集<br>**Data Acquisition**<br>|
|电压监控<br>Voltage Monitoring|实时采样母线电压，通过ADC模块进行监测。实现过压、欠压检测与<br>保护，触发阈值可配置，并产生报警事件。<br>Sample the bus voltage in real time and monitor it through the ADC module.<br>Implement overvoltage and undervoltage detection and protection, with<br>configurable trigger thresholds and alarm event generation.|
|三色LED|红色常亮（错误）、绿色常亮（正常）、蓝色常亮（拖动示教）|
|Tri-color LED|Solid red (error), solid green (normal), solid blue (drag teaching)|

2）SDO 相关字典

SDO Object Dictionary

表 5-2 SDO 相关字典说明

Table 5-2 Description of SDO-related Object Dictionary

|对象索引与子索引|数据类型|说明|
|---|---|---|
|**Object Index and Sub-Index**|**Data Type**|**Description**|
|0x6000 数字输入寄存器<br>0x6000 Digital Input Register|USINT (8)|8位寄存器，每位代表一个DI状态。<br>8-bit register, each bit represents the status of<br>one DI channel.|

---

**PDF page 63**

|0x6000 SubIndex 01: DI0|BOOL(位0)|1=高电平，0=低电平<br>1 = High level, 0 = Low level|
|---|---|---|
|0x6000 SubIndex 02: DI1|BOOL(位1)|1=高电平，0=低电平<br>1 = High level, 0 = Low level|
|0x6000 SubIndex 03: DI2|BOOL(位2)|1=高电平，0=低电平（示教按钮）<br>1 = High level, 0 = Low level (Teach Button)|
|0x6000 SubIndex 04~8|BOOL<br>(位3~7)|保留（置0）<br>Reserved (Set to 0)|
|0x6200 数字输出寄存器<br>0x6200 Digital Output Register|USINT (8)|8位寄存器，主站通过写此对象控制DO<br>8-bit register; the master controls DOs by<br>writing to this object.|
|0x6200 SubIndex 01: DO0|BOOL(位0)|1=高电平，0=低电平<br>1 = High level, 0 = Low level|
|0x6200 SubIndex 02: DO1|BOOL(位1)|1=高电平，0=低电平<br>1 = High level, 0 = Low level|
|0x6200 SubIndex 03-08|BOOL<br>(位2~7)|保留（置0）<br>Reserved (Set to 0)|
|0x6201: 输出错误寄存器<br>0x6201: Output Error Register|USINT (8)|如果输出通道短路等故障，相应位会被置1<br>Corresponding bit will be set to 1 in case of<br>faults such as output channel short circuit.|
|0x603F: 错误码<br>0x603F: Error Code|UINT (16)|错误码<br>Error Code|
|0x5000 SubIndex 00 串口波特率||设置RS485波特率，如9600、115200（默|
|0x5000 SubIndex 00: Serial Baud<br>Rate|UDINT (32)|认）<br>Set RS485 baud rate, e.g. 9600, 115200 (default)|
|0x5001 SubIndex 00 通信模式|USINT (8)|0（默认）、1（Modbus RTU）、2（串口自|

---

**PDF page 64**

|0x5001 SubIndex 00:<br>Communication Mode||定义）<br>0 (Default), 1 (Modbus RTU), 2 (Custom Serial)|
|---|---|---|
|0x5002 SubIndex 00 超时时间<br>0x5002 SubIndex 00: Timeout Period|UINT (16)|单位：ms<br>Unit: ms|
|0x5003 SubIndex 00 控制字<br>0x5003 SubIndex 00: Control Word|USINT (8)|Bit 0：0->1，上升沿触发发送。<br>Bit 0: Rising edge (0→1) triggers transmission.|
|0x5004 SubIndex 00 请求帧长度<br>0x5004 SubIndex 00: Request Frame<br>Length|USINT (8)|-|
|0x5005 SubIndex 00 请求缓冲区|ARRAY||
|0x5005 SubIndex 00: Request Buffer|(64Bytes)|-|
|0x5006 SubIndex 00 状态字<br>0x5006 SubIndex 00: Status Word|USINT (8)|Bit 0:就绪(Ready) - 转接板空闲，可接受新<br>指令。<br>Bit 0: Ready – Adapter board is idle and<br>ready to accept new commands.<br>Bit 1:发送完成(Tx_Done) - 485发送完毕。<br>Bit 1: Tx_Done – RS485 transmission<br>completed.<br>Bit 2:接收完成(Rx_Done) - 成功接收到从站<br>响应。<br>Bit 2: Rx_Done – Response from slave station<br>received successfully.<br>Bit 3:响应超时(Timeout) - 发出请求后在规<br>定时间内未收到回复。<br>Bit 3: Timeout – No reply received within<br>specified time after request sent.|

---

**PDF page 65**

|0x5007 SubIndex 00 响应帧长度|||
|---|---|---|
|0x5007 SubIndex 00: Response<br>Frame Length|USINT (8)|-|
|0x5008 SubIndex 00 响应缓冲区<br>0x5008 SubIndex 00: Response<br>Buffer|ARRAY<br>(64Bytes)|-|
|0x5100 SubIndex 00 输出电源选择|||
|0x5100 SubIndex 00: Output Power<br>Selection|USINT (8)|0（12V）、1（24V）|
|0x2100 SubIndex 00 控制权<br>0x2100 SubIndex 00: Control<br>Authority|USINT (8)|-|
|0x2777 SubIndex 00 母线电压监测<br>0x2777 SubIndex 00: Bus Voltage<br>Monitoring|DINT (32)|-|
|0x26A0 SubIndex 00 CANID|USINT (8)|-|
|0x26A1 SubIndex 00 CAN波特率<br>0x26A1 SubIndex 00: CAN Baud<br>Rate|UDINT (32)|-|
|其它设备名称与版本<br>Other Device Names and Versions|-|-|

#### 5.2.2 已适配控制柜 LS-C5

Compatible with LS-C5 Control Cabinet

1）控制柜主体展示及介绍

Control Cabinet Overview and Introduction

---

**PDF page 66**

![figure, page 66](ec-arm-manual-v1.1-figures/p066-1.png)

图 5-1 LS-C5 控制柜实物图

Figure 5-1 Physical View of the LS-C5 Control Cabinet 表 5-3 LS-C5 控制柜说明

Table 5-3 Description of LS-C5 Control Cabinet

|编号<br>**No.**|按钮和接口<br>**Buttons and**<br>**Interfaces**|说明<br>**Description**|
|---|---|---|
|||1、按下，断开机械臂供电电源，机械臂抱闸关闭且立刻停<br>机；|
|A|急停按钮<br>Emergency Stop<br>Button|Press it to cut off the power supply of the robotic arm; the brake<br>of the robotic arm engages and the robotic arm stops<br>immediately.<br>2、按下后向右旋转，按钮会自动弹出，退出急停状态。|
|||Rotate the button clockwise after pressing, the button will pop|
|||up automatically to exit the emergency stop state.|
|B|24V输出<br>24 V DC Output|给外部设备提供24V 直流供电<br>Provides 24 V DC power supply for external devices.|
|C|编码器接口A|连接机械臂本体的编码器,支持6 个绝对式编码器或3 个|

---

**PDF page 67**

|D|Encoder Port A<br>编码器接口B<br>Encoder Port B|增量式编码器<br>It connects to the encoders of the robotic arm body and supports<br>6 absolute encoders or 3 incremental encoders.<br>连接机械臂本体的编码器,支持6 个绝对式编码器或3 个<br>增量式编码器<br>It connects to the encoders of the robotic arm body and supports<br>6 absolute encoders or 3 incremental encoders.|
|---|---|---|
|E|LAN1网口<br>LAN1 Port|10/100/1000MHz 十百千兆网自适应<br>Auto-adaptive 10/100/1000 Mbps Ethernet|
|F|LAN2网口<br>LAN2 Port|10/100/1000MHz 十百千兆网自适应<br>Auto-adaptive 10/100/1000 Mbps Ethernet|
|G|MLAN网口<br>MLAN Port|10/100MHz 十百兆网自适应<br>10/100 Mbps auto-adaptive Ethernet|
|H|USB1<br>HDMI|USB1接口，支持全速、高速以及低速传输<br>USB1 port, supports low-speed, full-speed and high-speed<br>transmission<br>HDMI接口，最高支持1080/30fps输出显示<br>HDMI port, maximum display output of 1080@30 fps|
|||USB2接口，支持全速、高速以及低速传输|
|I|USB2|USB2 Port: Supports low-speed, full-speed and high-speed<br>transmission|
|||标准下行端口SDP，支持高速数据传输|
|J|SDP|Standard Downstream Port (SDP): Supports high-speed data<br>transmission|
|K|24V输出<br>24 V Output|给外部设备提供24V 直流供电<br>It provides 24 V DC power supply for external devices.|
|L|安全信号接口|连接急停按钮、安全门开关等安全装置，实现设备的紧急|

---

**PDF page 68**

||Safety Signal Port|停止<br>This port connects to safety devices such as the emergency stop<br>button and safety gate switch to realize emergency stop of the<br>equipment.|
|---|---|---|
|M|编码器接口<br>Encoder Port|C+、C-为编码器的差分信号输出线，E+、E-为编码器的电<br>源正负线<br>C+ and C- are differential signal output lines of the encoder; E+<br>and E- are the positive and negative power lines for the encoder.|
|||AIO（模拟量输入/ 输出），用于传输模拟信号<br>AIO (Analog Input / Output): Used for analog signal<br>transmission.<br>RT（实时功能模块），用于保障信号、数据的实时传输与<br>响应<br>RT (Real-time Module): Used to guarantee real-time|
|N|EXFUN I/O|transmission and response of signals and data.<br>HC（大电流接口），用于连接需要大电流供电或输出的元<br>件<br>HC (High-Current Interface): Used to connect components<br>requiring high-current power supply or output.<br>HIO（高速输入/ 输出），用于处理高速数字信号<br>HIO (High-speed Input / Output): Used for processing high-<br>speed digital signals.|
|O|SYS I/O|16 位系统专用IO 接口（8输入，8 输出）<br>16-bit system-dedicated IO interface (8 inputs, 8 outputs)|
|P|USER I/O-A|24 位用户通用IO 接口（12 输入，12 输出）<br>24-bit user general-purpose IO interface (12 inputs, 12 outputs)|
|Q|USER I/O-B|24 位用户通用IO 接口（12 输入，12 输出）|

---

**PDF page 69**

|||24-bit user general- purpose IO interface (12 inputs, 12 outputs)|
|---|---|---|
|R|主电源输入<br>Main Power Input|单相220VAC±10%<br>Single-phase 220 VAC ±10%|
|||通过接地线缆将控制器接地，保障设备稳定运行、人员安|
|S|控制器接地<br>Controller Grounding|全和抗干扰能力<br>Ground the controller via the grounding cable to ensure stable<br>equipment operation, personal safety and anti-interference<br>performance.|
||机械臂电源/通讯接|给机械臂本体供电并实现机械臂与控制器的通讯|
|T|口|It supplies power to the robotic arm body and realizes|
||Robotic Arm Power|communication between the robotic arm and the controller.|
|U|TP接口|用于连接示教器|
||TP Port|For connecting the teach pendant|
|V|TP开关<br>TP Switch|示教器供电旋钮<br>Teach Pendant Power Knob|

注意：

#### **Notes:**

- 1 禁止在上电状态搬运控制柜，以免造成风扇的扇叶断裂。

Do not transport the control cabinet while it is powered on, as this may cause the fan blades to break.

- 2 控制柜的柜门要处于关闭的状态，以免有异物掉入导致设备损坏。

The cabinet door must be kept closed at all times to prevent foreign objects from falling in and causing equipment damage.

#### 5.2.3 已适配示教器 LP-U1000

Compatible with LP-U1000 Teach Pendant

- 1）示教器展示及介绍

---

**PDF page 70**

Teach Pendant Overview and Introduction

![figure, page 70](ec-arm-manual-v1.1-figures/p070-1.png)

图 5-2 LP-U1000 示教器实物图

Figure 5-2 Physical View of the LP-U1000 Teach Pendant 表 5-4 LP-U1000 示教器外观说明

Table 5-4 Description of LP-U1000 Teach Pendant Appearance

|产品参数|说明|
|---|---|
|**Product Parameters**|**Description**|
|屏幕方向|横屏|
|Screen Orientation|Landscape|
|液晶屏|电阻屏/电容屏|
|LCD Screen|Resistive / Capacitive Touchscreen|
||功能按键：8 个|
|面板|Function buttons: 8|
|Panel|轴按键：12 个|
||Axis buttons: 12|
|USB端口|USB2.0：1个|
|USB Port|USB 2.0: 1 port|
|接口通信<br>Interface Communication|RS485, CAN, Ethernet|
|功能部件|急停开关：1个；选择开关：1个|

---

**PDF page 71**

|Functional Components|Emergency stop switch: 1; selector switch: 1|
|---|---|
||电子手轮：1 个；触摸笔：1 支|
||Electronic handwheel: 1; stylus: 1|
|输入电压<br>Input Voltage|DC 24V|
|工作环境温度<br>Operating Ambient Temperature|-40~85℃|
|工作环境湿度<br>Operating Ambient Humidity|≤90%|

注意： 戴手套操作示教器触摸屏时可能会出现操作上的失误，务必摘下手套后进行操作。 **Note** ： Wearing gloves while operating the teach pendant touchscreen may cause operational errors. Always remove gloves before operating the teach pendant.

### 5.3 硬件连接与上电调试

Hardware Connection and Power-on Commissioning

#### 5.3.1 连接机械臂本体与控制器

Connecting the Robotic Arm Body to the Controller

---

**PDF page 72**

![figure, page 72](ec-arm-manual-v1.1-figures/p072-1.png)

#### 图 5-3 全部线束

Figure 5-3 All Wiring

表 5-5 线束说明

Table 5-5 Cable Description

|编号|说明|
|---|---|
|**No.**|**Description**|
|A|控制器电源线|
||Controller Power Cable|
|B|示教器电源线|
||Teach Pendant Power Cable|
|C|示教器|
||Teach Pendant|
|D|机械臂电缆|
||Robotic Arm Cable|

1）线缆连接操作步骤

Cable Connection Steps

控制柜为示教器提供电源，示教器必须通过电缆连接到控制柜上的对应接口。请按如下

---

**PDF page 73**

#### 步骤操作：

The control cabinet supplies power to the teach pendant. The teach pendant must be connected to the corresponding interface on the control cabinet via a cable. Follow the steps below:

第一步：将示教器电缆连接到控制柜

Step 1: Connect the teach pendant cable to the control cabinet.

![figure, page 73](ec-arm-manual-v1.1-figures/p073-1.png)

![figure, page 73](ec-arm-manual-v1.1-figures/p073-2.png)

图 5-4 示教器电缆连接图

Figure 5-4 Teach Pendant Cable Connection Diagram

第二步：将机械臂电缆连接到控制柜

Step 2: Connect the robotic arm cable to the control cabinet.

如图 5-5 所示，连接机械臂电源线缆和机械臂通讯线缆。图中黑红线缆为机械臂电源 线，插入快插接口；黄绿两线为通讯线，连接到控制器的 RT 接口。

As shown in Figure 5-5, connect the robotic arm power cable and robotic arm communication cable. The black-and-red cable in the figure is the robotic arm power cable, which shall be plugged into the quick connector. The yellow-green wires are communication wires and shall be connected to the RT interface of the controller.

---

**PDF page 74**

![figure, page 74](ec-arm-manual-v1.1-figures/p074-1.png)

图 5-5 机械臂电缆连接图

Figure 5-5 Robotic Arm Cable Connection Diagram

第三步：连接市电电源到控制柜

Step 3: Connect the mains power supply to the control cabinet.

如下图 5-6 所示，连接市电电源到控制柜电源接口。

As shown in Figure 5-6, connect the mains power supply to the power interface on the control cabinet.

![figure, page 74](ec-arm-manual-v1.1-figures/p074-2.png)

图 5-6 市电电源连接图

Figure 5-6 Mains Power Connection Diagram

注意：

#### **Notes:**

1 航插在连接时动作要轻柔，遇到阻力时应检查插针是否有歪斜情况，如有则需纠正 后再进行插入，以免损坏插针；

---

**PDF page 75**

Handle the aviation plug gently during connection. If resistance is felt, check whether the pins are bent. Straighten any bent pins before insertion to prevent pin damage.

- 2 将航空插头如上图所示对齐，向下轻轻按压，无法再下压后，缓慢转动中间固定旋 钮（若无法转动可左右轻微晃动上方插头），转至肉眼观察上下贴合且无法继续转 动后停止。连接过程要特别注意，防止松动导致接触不良而不能开机；

   - Align the aviation plug as shown in the figure above, then press it down gently. When it cannot be pressed further, slowly turn the central locking knob (slightly shake the upper plug left and right if it cannot rotate). Stop turning when visual inspection confirms the two parts fit tightly and the knob can no longer rotate. Special attention shall be paid during connection to avoid loose contact which may prevent startup.

- 3 将电源插头（母头）对准控制柜电源品字插座（公头）后，按压图红色圈两侧插 入。

Align the power plug (female) with the IEC C13 inlet (male) on the control cabinet, then push it in from both sides of the red circled area shown in the figure.

- 4 完成机械臂电缆连接

Complete the robotic arm cable connection.

---

**PDF page 76**

![figure, page 76](ec-arm-manual-v1.1-figures/p076-1.png)

图 5-7 机械臂硬件连线图

Figure 5-7 Robotic Arm Hardware Wiring Diagram

#### 5.3.2 上电调试

Power-on Commissioning

- 1 开启电源：将所有线束连接完毕后将控制器电源线另一端插到插排并将电源线插口 旁红色按钮开启即可完成控制器通电。

Power on: After all cables are connected, plug the other end of the controller power cable into the power strip and turn on the red switch next to the power inlet to energize the controller.

---

**PDF page 77**

![figure, page 77](ec-arm-manual-v1.1-figures/p077-1.png)

![figure, page 77](ec-arm-manual-v1.1-figures/p077-2.png)

```text
图 5-8 控制器接口
```

图 5-9 示教器面板

Figure 5-8 Controller Interface

Figure 5-9 Teach Pendant Panel

如图 5-8 和图 5-9 所示，需将红圈所圈出的急停按钮按照标注方向旋出，否则示教器 会报警；并且需要将蓝圈所标注的旋钮旋到 on（即示教器电源旋钮）否则示教器将不会点 亮。

As shown in Figure 5-8 and Figure 5-9, the emergency stop button (marked in red) must be rotated out in the direction indicated; otherwise, the teach pendant will trigger an alarm. In addition, the power switch (marked in blue) must be turned to the ON position; otherwise, the teach pendant will not power on.

- 2 确认通讯是否正常

Verify that the communication is normal.

![figure, page 77](ec-arm-manual-v1.1-figures/p077-3.png)

图 5-10 示教器主页面

Figure 5-10 Teach Pendant Main Page

开启电源后示教器屏幕会亮并显示加载，加载完毕后的主页面如上图 5-10 所示，【信 号连接】如果显示绿色且控制器并未报伺服通讯断开则代表机械臂与控制器连接成功。 第 60 页

---

**PDF page 78**

可以通过按下示教器背部所示按钮来验证是否正常连接，如果有机械臂发出“咔哒咔哒” 的声响且【信号连接】图标变绿则表示机械臂可以正常运动。

After power-on, the teach pendant screen lights up and shows loading. Once loading is finished, the main page is as shown in Figure 5-10 above. If **Signal Connection** is displayed in green and the controller does not report servo communication disconnection, the robotic arm is successfully connected to the controller.

You can press the button on the back of the teach pendant as illustrated to verify the connection. If the robotic arm emits a clicking sound and the **Signal Connection** icon turns green, the robotic arm can move normally.

注意： 如图 5-10 所示当控制模式显示为手动时按下背面按钮才有反应，若为自动，按 下按钮将无事发生，且示教器背面按钮行程为两段，按下第一段为上使能即上文所描述的 咔哒声响，按到第二段为下使能，即和没按同种效果。

**Note** : As shown in Figure 5-10, when the icon marked by the red square displays "Manual", pressing the back button will respond; if it displays "Auto", pressing the button will have no effect. Additionally, the back button on the teach pendant has a two-stage travel: pressing to the first stage enables the drive (which produces the clicking sound described above), and pressing to the second stage disables the drive, which has the same effect as not pressing the button.

3 标零：点击图 5-10 所示点击“管理员”按钮进入登录界面。

Zero calibration: Click the "Admin" button shown in Figure 5-10 to enter the login screen.

进入登录界面后，选择图 5-11 中 “管理员”模式。输入密码 HSTP（大写），点击“登录” 切换至管理员模式。然后按最右下角的实体按钮返回图 5-10 界面。注意：每次重启后均需 重新进入管理员模式。

After entering the login interface, click the area marked by the red box in Figure 5-11 and select "Admin". Enter the password HSTP (uppercase), then click "Login" to switch to Admin mode. Next, press the physical button at the lower right corner to return to the interface shown in Figure 5-10. Note: After each restart, you need to re-enter Admin mode.

---

**PDF page 79**

![figure, page 79](ec-arm-manual-v1.1-figures/p079-1.png)

图 5-11 用户登录界面

Figure 5-11 User login interface

返回示教器主页面后，点击示教器主页面的【菜单】按钮，进入到图 5-12 菜单界面， 点击【投入运行】，选择【零点校准】。

After returning to the teach pendant home page, click the **Menu** button to enter the Menu

interface shown in Figure 5-12. Click **Commissioning** , then select **Zero Calibration** .

![figure, page 79](ec-arm-manual-v1.1-figures/p079-2.png)

图 5-12 菜单界面

Figure 5-12 Menu Interface

在零点校准界面，点击【开始校准】按钮，将机械臂切换到手动模式。手动点动将机械 臂移至零位，点击蓝框所标注按钮【校准零点】当左边黄框一栏数值从 J1 到 J6 依次显示为 0°、-90°、90°、-90°、90°、0°且机械臂本体为零位姿态则零点校准完毕，最后点击完成即 可。

On the zero calibration interface, click the **Start Calibration** button (marked by the red box

---

**PDF page 80**

in Figure 5-13) to switch the robotic arm to manual mode. Manually jog the robotic arm to the home position, then click the **Calibrate Zero Point** button (marked by the blue box). Zero calibration is finished when the values in the left panel (marked by the yellow box) sequentially show 0°, -90°, 90°, -90°, 90°, 0° from J1 to J6, and the robotic arm is in the zero pose. Finally, click Finish.

![figure, page 80](ec-arm-manual-v1.1-figures/p080-1.png)

图 5-13 零点校准界面

Figure 5-13 Zero Calibration Interface

4 机械臂本体零位姿态

Zero posture of the robotic arm body

由于使用的是华数的控制器，所以机械臂本体零位姿态为下图 5-14 所示，从底座航空 插头往前看大臂在右侧，小臂朝前 90°垂直于大臂，5 轴朝向与小臂朝向一致，6 轴向下且 与 5 轴垂直。

Since the Huashu controller is used, the zero posture of the robotic arm body is as shown in Figure 5-14 below. Viewed from the base aviation plug forward, the upper arm is on the right side, the forearm is oriented 90° forward and perpendicular to the upper arm, the 5th axis is aligned with the forearm, and the 6th axis points downward and is perpendicular to the 5th axis.

---

**PDF page 81**

![figure, page 81](ec-arm-manual-v1.1-figures/p081-1.png)

图 5-14 机械臂本体零位姿态

Figure 5-14 Zero posture of the Robotic Arm Body

---

**PDF page 82**

## 六、维护与保养

## Maintenance and Care

协作机械臂维护维修工作由意优科技或其指定的服务商进行，且严格遵守本手册所有的 安全指示。

为了使机械臂能够长期保持较高的性能，必须进行维修检查。负责检修的人员必须编制 检修计划，并切实进行检修。检修项目请参照表 6-1 所列项目。

Maintenance and repair work of the collaborative robotic arm shall be performed by EYOU Technology or its designated service providers, and all safety instructions in this manual shall be strictly observed.

Maintenance inspections are mandatory to maintain the robotic arm's high performance over the long term. Personnel responsible for maintenance shall prepare maintenance plans and carry out maintenance effectively. For maintenance items, refer to those listed in Table 6-1.

### 6.1 机械臂检修项目

Robotic arm Maintenance Items

警告与原则：

Warnings and Principles:

如果在检修过程中发现异常且无法现场解决，请及时联系意优科技售后服务部门或其指 定的服务商。

If any abnormality is detected during maintenance and cannot be resolved on-site, please promptly contact the after-sales service department of EYOU Technology or its designated service provider.

---

**PDF page 83**

#### 6.1.1 机械臂本体检修

Robotic arm Body Maintenance

#### 表 6-1 机械臂本体检查项目

Table 6-1 Robotic Arm Body Inspection Items

|检修项目<br>**Maintenance**<br>**Items**|检修周期<br>**Maintenance**<br>**Cycle**|检修内容<br>**Maintenance Content**|
|---|---|---|
|||使用干净的抹布、无尘纸等，蘸水、10%乙醇等擦拭|
|机械臂清洁<br>Robotic Arm<br>Cleaning|日常检修<br>Daily Inspection|机械臂上可见的灰尘、污垢、油等。<br>Wipe visible dust, dirt, grease and other contaminants<br>on the collaborative arm with clean rags or lint-free<br>paper dampened with water or 10% ethanol solution.|
|电机<br>Motor|日常检修<br>Daily Inspection|电机无发热异常、异响等情况。<br>No abnormal overheating, abnormal noise or other<br>faults shall occur on the motor.|
|减速机<br>Reducer|每3 个月定期检<br>修Quarterly<br>Maintenance|减速机无异响、振动、漏油等情况。<br>The reducer shall be free of abnormal noise, vibration,<br>oil leakage and other abnormalities.|
|制动器<br>Brake|日常检修<br>Daily Inspection|下电时，机械臂各关节或工具端不发生掉落。<br>No dropping shall occur at each joint or tool flange of<br>the robotic arm when power is cut off.|
|本体线缆<br>Robotic Arm<br>Body Cables|日常检修<br>Daily Inspection|检查本体线缆与控制器连接处是否稳固，线缆表皮<br>是否有磨损。<br>Check whether the connection between the robotic arm<br>body cable and the controller is secure, and whether the<br>cable sheath has any abrasion.|

---

**PDF page 84**

本体安装螺钉 使用相对应的内六角扳手重新拧紧安装螺钉。 Robotic Aarm 日常检修 Retighten the mounting screws with the corresponding Body Mounting Daily Inspection hexagon socket wrench. Screws

#### 6.1.2 控制器检修

Controller Maintenance

#### 表 6-2 控制器检修项目

Table 6-2 Controller Maintenance Items

|检修项目<br>**Maintenance**<br>**Items**|检修周期<br>**Maintenance**<br>**Cycle**|检修内容<br>**Maintenance Content**|
|---|---|---|
|||使用干净的抹布、无尘纸等，蘸水、10%乙|
|控制器清洁<br>Control Cabinet<br>Cleaning|日常检修<br>Daily Inspection|醇等擦拭控制器上可见的灰尘、污垢、油<br>等；<br>在切断电源的情况下检查控制器是否有异物<br>并清除。<br>Wipe visible dust, dirt, grease and other<br>contaminants on the controller with clean cloths<br>or lint-free paper dampened with water or 10%<br>ethanol solution.<br>With the power off, inspect the controller for<br>foreign objects and remove them.|

---

**PDF page 85**

|急停按钮<br>Emergency Stop<br>Button|每6 个月定期<br>检修Semi-<br>annual<br>Maintenance|在上电使能状态下，按下急停按钮，机械臂<br>是否断电切示教器界面是否弹出报警信息。<br>When the robotic arm is powered on and<br>enabled, press the emergency stop button, then<br>check whether the robotic arm power cuts off<br>and whether an alarm message pops up on the<br>teach pendant interface.|
|---|---|---|
|POWER IN 接口<br>POWER IN Port|日常检修<br>Daily Inspection|检查接口是否连接可靠。<br>Check whether all interfaces are reliably<br>connected.|
||每3 个月定期|通过断电和上电检查开关功能是否正常。|
|电源开关|检修|Check whether the switch functions properly by|
|Power Switch|Quarterly<br>Maintenance|powering off and powering on the equipment.|

#### 6.1.3 示教器检修

Teach Pendant Maintenance

表 6-3 示教器检修项目

Table 6-3 Teach Pendant Maintenance Items

|检修项目<br>**Maintenance**<br>**Items**|检修周期<br>**Maintenance**<br>**Cycle**|检修内容<br>**Maintenance Content**|
|---|---|---|
|||使用干净的抹布、无尘纸等，蘸水、10%乙醇等擦|
|示教器清洁<br>Teach Pendant<br>Cleaning|日常检修<br>Daily Inspection|拭示教器上可见的灰尘、污垢、油等。<br>Wipe visible dust, dirt, grease and other contaminants on<br>the teach pendant with clean cloths or lint-free paper|
|||dampened with water or 10% ethanol solution.|

---

**PDF page 86**

|||在上电使能状态下，按下急停按钮，机械臂是否断|
|---|---|---|
|急停按钮<br>Emergency<br>Stop Button|每6 个月<br>定期检修Semi-<br>annual<br>Maintenance|电且示教器界面是否弹出报警信息。<br>With the robotic arm powered on and enabled, press the<br>emergency stop button, and check if the robotic arm cuts<br>off power and if an alarm message pops up on the teach<br>pendant interface.|
|示教器线缆<br>Teach Pendant<br>Cable|日常检修<br>Daily Inspection|检查示教器线缆与控制器连接处是否稳固，线缆表<br>皮是否有磨损。<br>Check whether the connection between the teach<br>pendant cable and the control cabinet is secure, and<br>inspect the cable sheath for abrasion.|
|屏幕校准<br>Screen<br>Calibration|每6 个月<br>定期检修<br>Semi-annual<br>Maintenance|示教器在上电状态下，在屏幕上点击按钮，指令响<br>应正常且位置准确。<br>When the teach pendant is powered on, tap the on-<br>screen buttons to confirm that commands respond<br>normally with accurate positioning.|

注意： 如果在检修过程中发现异常且无法现场解决，请及时联系意优科技售后服务部门。

**Note:** If any abnormality is found during maintenance and cannot be resolved on site, please contact the after-sales service department of EYOU Technology in a timely manner.

### 6.2 定期维护

### Periodic Maintenance

定期维护是计划性的、更深入的保养工作，需根据运行时间或使用周期严格执行。

Periodic maintenance is planned and more in-depth maintenance that must be performed strictly according to operating time or usage cycles.

---

**PDF page 87**

#### 表 6-4 日常检查项目

Table 6-4 Routine Inspection Items

|维护项目|周期|内容与步骤|
|---|---|---|
|**Maintenance Item**|**Frequency**|**Procedure and Details**|
|紧固件检查<br>Fastener Inspection|每月或每运行500小时<br>Monthly or every 500<br>operating hours|检查并重新紧固模组与机械<br>臂结构之间的安装螺栓、电<br>机连接螺栓等所有紧固件。<br>Inspect and re-tighten all<br>fasteners, including the<br>mounting bolts between the<br>module and the robotic arm<br>structure, as well as the motor<br>connection bolts.|

### 6.3 存储条件与期限

Storage Conditions and Period

- 1）存储环境：

Storage Environment:

- 1 温度与湿度：应存储在干燥、无冷凝的环境中。理想温度为 5°C ~ 35°C，相对湿 度应低于 70%。

Temperature and Humidity: Store in a dry, non-condensing environment. The ideal temperature is 5°C ~ 35°C, and relative humidity should be below 70%.

- 2 环境：远离腐蚀性化学品、酸、碱及盐分。防止灰尘和金属粉末侵入。

   - Environment: Keep away from corrosive chemicals, acids, bases, and salts. Prevent dust and metal powders from entering.

- 3 振动：存放地点应无强烈振动或冲击。

Vibration: The storage location should be free from strong vibrations or shocks.

---

**PDF page 88**

- 2）存储期限：通常不超过 1 年，如果超过 1 年，在使用前，必须进行全面的检查。 Storage period: Normally no more than 1 year. A comprehensive inspection must be carried out

- before use if the storage period exceeds 1 year.

### 6.4 维修与更换建议

Repair and Replacement Recommendations

维修注意事项：

Repair Notes:

- 1 不可维修性：严禁用户或现场工程师自行拆解维修。任何非授权的拆装都可能导 致永久性损坏和精度完全丧失；

   - Non-repairability: Users or on-site engineers must not attempt disassembly or repair. Unauthorized disassembly may result in permanent damage and loss of precision.

- 2 故障判断：如果日常和定期维护中发现严重异常（如持续异响、严重过热、巨大背 隙、卡死），应立即停机；

   - Fault Identification: If serious abnormalities (e.g., continuous abnormal sounds, severe overheating, large backlash, or jamming) are found during daily or periodic maintenance, stop the robotic arm immediately.

- 3 专业返厂：唯一的维修途径是将其返回给原制造商或授权维修中心。

   - Professional Return-to-Factory Service: The only repair option is to return the unit to the original manufacturer or an authorized service center.

寿命与更换建议：

Service Life and Replacement Recommendations:

机械臂的寿命通常以额定负载和转速下的运行小时数定义。即使保养得当，它也是一个 磨损件。当出现以下情况时，应计划更换：

The service life of the robotic arm is typically defined by its operating hours under rated load and speed. Even with proper maintenance, it is a wear part. Replacement should be planned when any of the following conditions occur:

---

**PDF page 89**

- 1 精度下降，无法通过控制系统补偿；

   - Positioning accuracy degrades beyond the compensation capability of the control system.

- 2 背隙超过允许值，影响机械臂绝对精度；

Backlash exceeds the allowable value, affecting the absolute accuracy of the robotic arm.

- 3 运行噪音和振动显著增大，经检查确认为内部损坏。

Operational noise and vibration increase significantly, and internal damage is confirmed through inspection.

---

**PDF page 90**

## 七、故障诊断与排除

Fault Diagnosis and Troubleshooting

### 7.1 故障代码

Fault Codes

故障及警告：关节的故障和警告按严重程度分级，可分为三级，第一类故障（I）、第二 类故障（II）、警告（III），严重程度：第一类故障 > 第二类故障 > 警告。

Faults and Warnings: The faults and warnings of the joint are classified into three levels based on severity: Class I faults (I), Class II faults (II), and warnings (III), with severity ranked as: Class I faults > Class II faults > warnings.

故障记录：EYouDrive 可记录最近 40 次的故障码以及故障发生时的时间等信息，可以通 过故障记录回溯功能查询过往故障记录清单。

Fault Records: EYouDrive can record the last 40 fault codes along with the time of occurrence. The fault record trace-back function allows you to query past fault records.

故障清除：在关节使能命令撤销，同时故障条件不再存在时，通过外部指令清除故障， 使得驱动器恢复到正常工作状态。若同一故障反复出现，请立即停止操作，并联系技术支 持，以免造成设备进一步损坏。清除故障的方法包括：

Fault Clearing: Faults are cleared through external instructions when the joint enable command is canceled and the fault condition no longer exists, allowing the driver to return to normal operation. If the same fault repeatedly occurs, stop operations immediately and contact technical support to prevent further damage to the equipment. Methods of clearing faults include:

通过 EYouStudio 软件工具栏的“故障清除”按键；

Using the "Fault Clear" button on the EYouStudio software toolbar;

通过 EtherCAT 上位机设置控制字 0x6040 的 bit7 产生上升沿；

Using the EtherCAT upper computer to set the control word 0x6040 bit7 to trigger a rising edge; 对于警告，当警告源消除后，警告自动清除。

For warnings, the warning is automatically cleared once the warning source is eliminated.

---

**PDF page 91**

#### 表 7-1 故障与警告码

Table 7-1 Fault and Warning Codes

|故障码<br>**Code**|故障名称<br>**Description**|故障类型<br>**Type**|故障<br>等级<br>**Level**|故障恢复<br>**Auto Reset**|
|---|---|---|---|---|
|E103<br>（0x5210）|电流传感器异常<br>Current Sensor Error|驱动器故障<br>Drive Fault|I|是<br>YES|
|E107<br>（0x6321）|写EEPROM失败<br>EEPROM Write Failure|驱动器故障<br>Drive Fault|II|否<br>No|
|E120|硬件过流|驱动器故障|I|否|
|（0x2222）|Hardware Over-Current|Drive Fault||No|
|E121<br>（0x2221）|软件过流<br>Software Over-Current|驱动器故障<br>Drive Fault|I|是<br>YES|
|E123<br>（0x4210）|电机过温<br>Motor Over-Temperature|驱动器故障<br>Drive Fault|II|是<br>YES|
|E124<br>（0x4310）|驱动MOS过温<br>Drive MOSFET Over-<br>Temperature|驱动器故障<br>Drive Fault|II|是<br>YES|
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

**PDF page 92**

|（0x3210）|DC Bus Over-Voltage|Drive Fault||YES|
|---|---|---|---|---|
|E131<br>（0x3220）|直流母线欠压<br>DC Bus Under-Voltage|驱动器故障<br>Drive Fault|II|是<br>YES|
|E139|内部错误|驱动器故障|I|否|
|（0xFF04）|Internal Error|Drive Fault||No|
|E140<br>（0xFF10）|驱动器参数初始化出错<br>Drive Parameter Initialization<br>Error|驱动器故障<br>Drive Fault|II|否<br>No|
|E141<br>（0x6322）|MCU参数初始化校验错误<br>MCU Parameter Verification<br>Error|驱动器故障<br>Drive Fault|II|否<br>No|
|E146<br>（0xFF06）|固件与驱动型号不兼容<br>Firmware is incompatible with the<br>drive model|驱动器故障<br>Drive Fault|II|否<br>No|
|E158<br>（0x6320）|参数EEPROM错误<br>Parameter EEPROM Error|驱动器故障<br>Drive Fault|II|否<br>No|
|E160<br>（0xFF24）|请执行保存和断电重启动作<br>Please Save Parameters and<br>Power Cycle|驱动器故障<br>Drive Fault|II|是<br>YES|
|E161|请执行配置动作|驱动器故障|II|是|
|（0xFF03）|Please Perform Configuration|Drive Fault||YES|
|E203<br>（0x7510）|第一编码器通讯断线<br>Primary Encoder Communication<br>Loss|电机编码器故障<br>Motor/Encoder Fault|I|是<br>YES|
|E204<br>（0x7511）|第二编码器通讯断线<br>Secondary Encoder|电机编码器故障<br>Motor/Encoder Fault|II|是<br>YES|

---

**PDF page 93**

|E206<br>（0x7521）|Communication Loss<br>编码器型号初始化失败<br>Encoder<br>Model<br>Initialization<br>Failure|电机编码器故障<br>Motor/Encoder Fault|II|是<br>YES|
|---|---|---|---|---|
|E209|第一编码器CRC异常|电机编码器故障|I|是|
|（0x7515）|Primary Encoder CRC Error|Motor/Encoder Fault||YES|
|E210<br>（0x7513）|第二编码器CRC异常<br>Secondary Encoder CRC Error|电机编码器故障<br>Motor/Encoder Fault|II|是<br>YES|
|E212<br>（0x7514）|双编码器位置偏差过大<br>Dual Encoder Position Mismatch|电机编码器故障<br>Motor/Encoder Fault|II|是<br>YES|
|E213<br>（0x7512）|扭矩传感器通讯错误<br>Torque<br>sensor<br>communication<br>error|电机编码器故障<br>Motor/Encoder Fault|I|是<br>YES|
|E230<br>（0xFF11）|加载电机参数出错<br>Motor Parameter Loading Error|电机编码器故障<br>Motor/Encoder Fault|II|否<br>No|
|E301<br>（0x5454）|STO故障<br>STO fault|应用故障<br>Application Fault|I|是<br>YES|
|E302|位置偏差过大|应用故障|I|是|
|（0x8611）|Position Error Excess|Application Fault||YES|
|E303<br>（0x8400）|速度偏差过大<br>Velocity Error Excess|应用故障<br>Application Fault|II|是<br>YES|
|E304|过速故障|应用故障|II|是|
|（0x8401）|Over-Speed Fault|Application Fault||YES|
|E308<br>（0xFF35）|电子齿轮比计算溢出<br>Electronic Gear Ratio<br>Calculation Overflow|应用故障<br>Application Fault|II|是<br>YES|

---

**PDF page 94**

|E309<br>（0xFF36）|电子齿轮比超范围<br>Electronic Gear Ratio Out of<br>Range|应用故障<br>Application Fault|II|是<br>YES|
|---|---|---|---|---|
|E323<br>（0xFF20）|急停触发<br>Emergency stop triggered|应用故障<br>Application Fault|II|是<br>YES|
|E326<br>（0x8613）|回零失败<br>Homing Failure|应用故障<br>Application Fault|II|是<br>YES|
|E401|Ether CAT丢包|现场总线故障|II|是|
|（0xFF31）|Ether CAT Packet Loss|Fieldbus Fault||YES|
|E402<br>（0xFF32）|Ether CAT 通讯状态未进OP<br>Ether CAT State Not Operational<br>(OP)|现场总线故障<br>Fieldbus Fault|II|是<br>YES|
|E403<br>（0xFF30）|Ether CAT网线未接<br>Ether CAT Cable Disconnected|现场总线故障<br>Fieldbus Fault|II|是<br>YES|
|E404<br>（0xFF34）|指令插补周期不支持<br>Command Interpolation Cycle<br>Not Supported|现场总线故障<br>Fieldbus Fault|II|是<br>YES|
|E405<br>（0xFF33）|PDO配置超出数量限制<br>PDO Configuration Count<br>Exceeded|现场总线故障<br>Fieldbus Fault|II|是<br>YES|
|E406|心跳丢失（0x1016消费者心跳<br>超时）|现场总线故障|II|是|
|（0x8130）|Heartbeat lost (0x1016 consumer<br>heartbeat timeout)|Fieldbus Fault||YES|
|警告码|警告名称|警告类型|||
|**Warning**|**Warning Name**|**Warning Type**|||

---

**PDF page 95**

|**Codes**|||
|---|---|---|
|A102|电机过载警告<br>Motor Overload Warning|驱动器警告<br>Drive Warning|
|A104|母线欠压警告<br>Bus Under-Voltage Warning|驱动器警告<br>Drive Warning|
|A105|驱动过载警告<br>Drive Overload Warning|驱动器警告<br>Drive Warning|
|A126|软正限位开关有效<br>Soft Positive Limit Switch Active|驱动器警告<br>Drive Warning|
|A127|软负限位开关有效<br>Soft<br>Negative<br>Limit<br>Switch<br>Active|驱动器警告<br>Drive Warning|
|A128|软正负限位开关有效<br>Soft<br>Positive/Negative<br>Limit<br>Switch Active|驱动器警告<br>Drive Warning|
|A130|恢复出厂设置失败<br>Restore Factory Defaults Failed|驱动器警告<br>Drive Warning|
|A131|清除故障历史失败<br>Clear Fault History Failed|驱动器警告<br>Drive Warning|
|A132|参数超范围<br>Parameter Out of Range|驱动器警告<br>Drive Warning|
|A134|读参数EEPROM失败<br>Failed to read parameters from<br>EEPROM|驱动器警告<br>Drive Warning|
|A401|SYNC0同步时间与插补时间不<br>一致|现场总线警告<br>Fieldbus warning|

---

**PDF page 96**

|SYNC0 synchronization time is|
|---|
|inconsistent with the interpolation|
|time|

### 7.2 异常现象排查

### Troubleshooting for Abnormal Phenomena

![figure, page 96](ec-arm-manual-v1.1-figures/p096-1.png)

图 7-1 问题排查流程

Figure 7-1 Troubleshooting Flowchart

- 1) 基础检查

Basic Checks

- 1 现象：完全无反应，指示灯不亮。

Phenomenon: No response, indicator light is off.

- 2 可能原因：

   - Possible Causes:

- 外部电源未供电或电源损坏；

---

**PDF page 97**

External power is not supplied or the power supply is damaged;

- 电源线（XT30）松动、接触不良或损坏；

Power cable (XT30) is loose, has poor contact, or is damaged;

- 关节模组内部严重短路（此情况较少见）。

Serious internal short circuit in the joint module (rare case).

- 3 解决措施：

Solution:

- 使用万用表检测电源空载输出电压，确认是否为 48V±10%；

   - Use a multimeter to check the unloaded output voltage of the power supply to confirm whether it is 48V±10%;

- 检查电源线两端（电源端和关节端）是否接插牢靠；

   - Check if the power cable is securely connected at both ends (power side and joint side);

- 尝试更换完好确认无异常的电源线；

Try replacing the power cable with a confirmed working one.

   - 检查电源接口定义，确保正负极没有接反。

      - Check the power interface definition to ensure that the positive and negative terminals are not reversed.

- 2) 机械类异常

Mechanical Abnormalities

- 1 现象：运行中有异响、抖动、卡顿，或者无法达到预期扭矩、速度。

   - Phenomenon: No response, indicator light is off.

- 2 可能原因：

   - Possible Causes:

- 负载过载：超过关节额定或者峰值扭矩；

   - Overload:​ Exceeding the joint's rated or peak torque.

- 安装不当：连接法兰的止口配合过紧、不同心、端面不平，导致输出轴承受额外 弯矩；

---

**PDF page 98**

Improper Installation:​ Excessive bending moment on the output shaft due to an overly tight spigot fit, misalignment, or non-flat end surface of the connecting flange.

   - 紧固不当：安装螺丝未按要求的扭矩和对角顺序拧紧，或者未加螺纹紧固剂；

   - Incorrect Fastening:​ Mounting screws not tightened according to the specified torque and diagonal sequence, or lack of thread-locking adhesive.

   - 内部损坏：因冲击负载等原因导致关节模组损坏。

   - Internal damage: The harmonic reducer experiences damage to the flexible wheel or steel wheel due to impact loads and other reasons.

   - 3 解决措施：

      - Solutions:

   - 空载测试：将机械臂与负载分离，进行空载运行，如果空载正常，问题可能出在 负载端或者安装上；

      - No-load Test:​ Disconnect the joint from the load and run it under no-load conditions. If it operates normally, the issue may lie with the load or the installation.

   - 检查负载：重新核算负载的惯量和扭矩需求，确保在模组能力范围内；

   - Check the Load:​ Recalculate the load's inertia and torque requirements to ensure they are within the module's capabilities.

   - 重新安装：参照手册 3.3 机械安装步骤，确保连接法兰的加工精度（止口圆度、平 面度）、同心度符合要求，并使用扭矩扳手严格按照标准重新安装；

      - Reinstall:​ Refer to section 3.3 of the manual for mechanical installation steps. Ensure the machining accuracy of the connecting flange (spigot roundness, flatness) and alignment meet the requirements, and reinstall strictly using a torque wrench according to the standard.

   - 联系技术支持：如果空载时仍有异响或者卡滞，可能为内部损伤，需返厂检测。

   - Contact Technical Support:​ If abnormal noise or sticking persists during no-load operation, there may be internal damage, and the unit should be returned to the factory for inspection.

- 3) 通信类异常

---

**PDF page 99**

Communication Abnormalities

- 1 现象：软件无法连接、时报时通、或者控制器报警通信中断。

Phenomenon: Software fails to connect, intermittent communication, or controller alarms indicating communication interruption.

- 2 可能原因：

Possible Causes:

- 接线错误：CAN 总线未使用双绞线或者线序错误（CAN_H/L 接反），EtherCAT 总线线序异常；

Wiring errors: CAN bus not using twisted pair or wire order is wrong (CAN_H/L reversed), EtherCAT bus wire order incorrect ; Power cable (XT30) is loose, has poor contact, or is

damaged;

- 终端电阻缺失：CAN 总线网络两端未安装 120Ω终端电阻；

Missing terminal resistors: 120Ω terminal resistors not installed at both ends of the CAN bus network;

- 节点 ID 冲突：网络中多个设备设置相同的节点 ID；

Node ID conflict: Multiple devices in the network are set to the same node ID;

- 波特率不匹配：主站与关节的 CAN 通信波特率设置不一致;

   - Baud rate mismatch: The CAN communication baud rate between the master station and the joint is mismatched;

- 电磁干扰：通信线缆未采用屏蔽线，或屏蔽层未接地。

   - Electromagnetic interference: Communication cables are not shielded, or the shielding layer is not grounded.

- 3 解决措施：

Solution:

- 核对接线，确保 CAN 或者 EtherCAT 线序没有接反；

Check wiring and ensure CAN or EtherCAT wire order is correct; Check if the power cable is securely connected at both ends (power side and joint side);

---

**PDF page 100**

- 检查并确定 CAN 总线两端有 120Ω终端电阻；

   - Check and confirm that 120Ω terminal resistors are installed at both ends of the CAN bus;

- 通过上位机为每个关节节点设置唯一节点 ID；

Set a unique node ID for each joint node via the upper computer;

- 确认主站与关节通信波特率一致（通常为 1Mbps）。

Ensure the baud rate of communication between the master station and joint is consistent (typically 1Mbps).

### 7.3 详细故障代码及原因

Detailed Fault Codes and Causes

详见《CANopen 与 EtherCAT 通信手册》。

For details, please refer to the 《 _CANopen and EtherCAT Communication Manual_ 》.

---

**PDF page 101**

## 八、附录

## Appendix

### 8.1 外形尺寸图

Outline Dimensions Diagram

详见相关 2D/3D 总成图。

Refer to the relevant 2D/3D assembly drawing(s).

### 8.2 保修政策与期限

Warranty Policy and Duration

#### 1）总则

General Provisions

感谢您选用本公司生产的协作机械臂（以下简称“产品”）。本公司承诺，产品在材料和 制造工艺上均符合严格的质量标准。本章节详细说明了产品享有的保修服务、期限、范围以 及相关责任限制，请您在使用前仔细阅读。

Thank you for choosing our collaborative robotic arm (hereinafter referred to as "the product") produced by our company. We guarantee that the product meets strict quality standards in materials and manufacturing processes. This section provides detailed information about the warranty service, duration, scope, and related liability limitations. Please read this section carefully before use.

2）保修期限

Warranty Duration

本产品享有自客户收货之日起 12 个月的有限保修服务。

This product comes with a limited warranty service of 12 months from the date the customer receives it.

#### 3）保修范围

Warranty Scope

在保修期内，在正常安装、使用和维护的前提下，产品如发生由于材料缺陷或制造工艺

---

**PDF page 102**

问题导致的故障，本公司将提供免费的维修或更换服务。包括但不限于：

Within the warranty period, under the conditions of normal installation, use, and maintenance, if the product experiences failure due to material defects or manufacturing issues, our company will provide free repair or replacement services. This includes, but is not limited to:

- 1 谐波减速器（柔轮、刚轮、波发生器）的断裂。

Cracks in the harmonic reducer (flexible wheel, rigid wheel, and wave generator).

- 2 集成电机绕组短路、磁钢脱落。

Short circuit in the integrated motor windings, magnetic steel detachment.

- 3 绝对值编码器、制动器等功能性失效。

Functional failure of the absolute encoder, brake, etc.

- 4 轴承的非正常磨损或损坏。

Abnormal wear or damage of the bearings.

- 4）非保修范围

Non-Warranty Scope

- 下述情况导致的故障或损坏不在免费保修范围之内，本公司可提供有偿维修服务： The following situations that cause faults or damage are not covered by the free warranty. Our company can provide paid repair services:

- 1 超限使用：超出产品手册中规定的额定扭矩、转速、惯量匹配或过载能力运行。

- Overuse: Operating beyond the rated torque, speed, inertia matching, or overload capacity specified in the product manual.2

- 2 错误安装与操作：未遵循手册要求进行安装（如不对中、过紧的配合）、接线（如 电源反接、电压不符）、参数配置或操作。1.

Incorrect Installation and Operation: Installation (e.g., misalignment, overly tight mating), wiring (e.g., reversed polarity, incorrect voltage), parameter configuration, or operation that does not follow the manual's instructions.

- 3 外部环境与灾害：在不符合要求的环境（如多粉尘、潮湿、腐蚀性气体、高温、低 温）中使用，或因火灾、水浸、地震、雷击、电压突变等不可抗力造成的损坏。7 第 85 页

---

**PDF page 103**

External Environment and Disasters: Damage caused by use in environments that do not meet the requirements (e.g., excessive dust, humidity, corrosive gases, high or low temperatures) or due to disasters such as fire, flooding, earthquakes, lightning, or voltage surges.

4 外部因素 ：因运输磕碰、跌落、外部冲击或其他人为意外造成的物理损伤。5 External Factors: Physical damage caused by shipping bumps, drops, external impacts, or other human accidents.

- 5 未经授权的维修 ：用户或非本公司授权技术人员进行的拆卸、维修、改装。6

- Unauthorized Repairs: Disassembly, repair, or modification performed by the user or technicians not authorized by the company.

- 6 正常磨损与消耗 ：属于正常的性能降低或磨损（如润滑脂随时间的自然损耗）。

Normal Wear and Tear: Normal performance degradation or wear (e.g., natural loss of lubricant over time).

- 7 随附配件 ：随产品提供的标准电源线、信号线等标准件。

Accessories: Standard components such as power cords, signal cables, and other accessories provided with the product.

- 5） 保修服务流程

Warranty Service Process

- 1 如发现产品故障，请首先联系我公司技术支持部门进行远程诊断。

   - If a fault is detected in the product, please first contact our technical support department for remote diagnosis.

- 2 如确需返厂检测或维修，请您提前与销售人员确认。未确认寄回的产品我司有权拒 收。

If factory inspection or repair is required, please confirm with the sales staff in advance. Products returned without confirmation may be rejected by our company.

- 3 请将产品妥善包装（建议使用原包装），并附上详细的故障描述、联系方式，寄往 我公司指定的地址。运输途中产生的损坏由寄方承担。

Please package the product properly (preferably using the original packaging), and include

---

**PDF page 104**

a detailed fault description and contact information. Send it to the address designated by our company. Any damage during shipping will be the responsibility of the sender.

- 4 我司收到产品后，将进行检测并判断故障原因是否属于保修范围。若属于保修范围 ：我司将免费维修或更换，并承担修好产品寄回的费用。若不属保修范围 ：我

- 司将出具检测报告并提供付费维修报价，待您确认并付款后执行维修。

After receiving the product, our company will inspect it and determine whether the fault is covered under warranty. If it is within the warranty scope, we will repair or replace it free of charge and cover the cost of returning the repaired product. If it is outside the warranty scope, we will provide an inspection report and a paid repair quote. The repair will proceed after your confirmation and payment.​

- 6）责任限制

Liability Limitations

- 1 本保修政策取代并排除所有其他明示或暗示的保修条款。

This warranty policy replaces and excludes all other express or implied warranty terms.

- 2 本保修政策是您享有的唯一且排他的救济方式。

This warranty policy is your sole and exclusive remedy.

- 3 在任何情况下，我司均不对因产品使用或无法使用所引发的间接性、偶然性、特殊 性或后果性损失 （包括但不限于数据丢失、生产停工、利润损失）承担赔偿责 任。

Under no circumstances shall our company be liable for any indirect, incidental, special, or consequential damages arising from the use or inability to use the product (including, but not limited to, data loss, production downtime, or loss of profits).

- 7） 其他

Others

本保修政策仅适用于从本公司官方渠道或授权经销商处购买的产品。

This warranty policy only applies to products purchased through official channels or authorized distributors of our company.

---

**PDF page 105**

本公司保留对本保修政策的最终解释权，以及随时修订此政策的权利，恕不另行通知。 最新版本以公司官网公布为准。

Our company reserves the right to make the final interpretation of this warranty policy and to revise this policy at any time without prior notice. The latest version will be published on the company's official website.

温馨提示 ： 正确安装、规范操作和定期维护是延长产品寿命的关键。请务必仔细阅读 本手册的其他章节，确保产品在最佳状态下运行。请妥善保管您的购买凭证。

**Friendly Reminder:** Proper installation, standardized operation, and regular maintenance are key to extending the product's lifespan. Please be sure to read other sections of this manual carefully to ensure the product operates in optimal condition. Please keep your proof of purchase safe.

### 8.3 联系方式与技术支持

Contact Information and Technical Support

#### 1）重要提示

Important Notes

在联系我们之前，建议您：

Before contacting us, we recommend that you:

- 1 查阅本手册 ：您遇到的问题，很可能已在手册的【操作、安装、故障排除】等相关 章节中有详细说明。

Review this manual: The problem you are facing may have detailed instructions in the manual's sections on [Operation, Installation, Fault Troubleshooting], etc.

- 2 准备产品信息 ：请将产品型号和机身序列号（S/N）准备好，我们的技术支持人员需 要这些信息来为您服务。

   - Prepare product information: Please have the product model and serial number (S/N) ready, as our technical support staff will need this information to assist you.

- 3 描述故障现象 ：请详细描述问题现象、出现频率以及您已尝试过的解决方法，这将 极大提高支持效率。

---

**PDF page 106**

Describe the fault phenomenon: Please provide a detailed description of the issue, its frequency, and any solutions you have already tried, which will greatly improve the efficiency of our support.

- 2）技术支持与服务

Technical Support and Services 我们为您提供多种技术支持渠道：

We offer multiple channels for technical support:

- 1 技术支持联系方式：

Technical Support Contact Information:

表 8-1 技术支持联系方式

Table 8-1 Technical Support Contact Information

|工程师<br>**Engineer**|电话<br>**Phone**|邮箱<br>**Email**|
|---|---|---|
|沈工（华东地区）<br>Eng. Shen (East China Region)|15251673298|jun.shen@eyoubot.com|
|陆工（华东地区）<br>Eng. Lu (East China Region)|17851788985|congsheng.lu@eyoubot.com|
|陈工（华南地区）<br>Eng. Chen (South China<br>Region)|18961828318|yin.chen@eyoubot.com|
|庹工（华南地区）<br>Eng. Tuo (South China Region)|18033095498|wenyu.tuo@eyoubot.com|
|李工（华北地区）<br>Eng. Li (North China Region)|15833086282|jinzhao.li@eyoubot.com|
|李工（淘宝）<br>Eng. Li (Taobao)|18362391134|xiaoen.li@eyoubot.com|

2 服务时间：周一至周五，上午 9:00 - 12:00，下午 13:30 - 18:00 (北京时间，公共节假

---

**PDF page 107**

日除外)；

Service Hours: Monday to Friday, 9:00 AM - 12:00 PM, 1:30 PM - 6:00 PM (Beijing Time, excluding public holidays).

- 3 技术支持邮箱：见表 8-1。发送邮件时，请在标题中注明产品型号和问题概要（例如： “关于上电初始化报警的咨询”）。我们将在 1-3 个工作日内回复；

   - Technical support email: see Table 8-1. When sending an email, please indicate the product model and a brief description of the issue in the subject line (for example: 'Inquiry about poweron initialization alarm'). We will reply within 1-3 working days.

- 4 在线支持与文档中心：请访问我公司官方网站 www.eyoubot.com 并导航至【服务与支 持】板块，您可以找到：产品技术文档、手册及应用笔记。

Online Support and Documentation Center: Please visit our official website www.eyoubot.com and navigate to the 'Service & Support' section, where you can find product technical documents, manuals, and application notes.

- 3） 售后服务与维修

After-Sales Service and Repairs

如果您需要返厂维修或检测，请务必先联系销售人员，获取寄送地址：

If you need to return the product for repairs or inspection, please contact the sales staff first to obtain the shipping address:

江苏意优机器人科技有限公司 EYou Robot Technology Co., Ltd. 收件部门：售后服务部 Department: After-Sales Service 地址：与销售人员获取 Address: To be provided by the sales staff 联系电话：与销售人员获取 Contact Number: To be provided by the sales staff

4）商务联系

---

**PDF page 108**

#### Business Contact

销售咨询：

Sales Inquiry:

|地区|销售|电话|邮箱|
|---|---|---|---|
|**Region**|**Sales Manager**|**Phone**|**Email**|
|华东<br>East China|陈经理<br>Manager Chen|17508913141|csl@eyoubot.com|
|华北<br>North China|王经理<br>Manager Wang|18611151809|wx@eyoubot.com|
|华南<br>South China|彭经理<br>Manager Peng|17620316328|pj@eyoubot.com|
|西南<br>Southwest China|黄经理<br>Manager Huang|19822950310|hwn@eyoubot.com|

5）官方信息渠道

Official Information Channels

为确保您获得准确的产品信息和安全通知，请仅通过我公司官网和本手册提供的联系方 式进行咨询。本公司不对通过未经授权的第三方渠道提供的信息和服务承担任何责任。

To ensure you receive accurate product information and safety notifications, please contact us only through our official website and the contact information provided in this manual. Our company will not be responsible for information or services provided through unauthorized third-party channels.

### 8.4 术语表

### Glossary

|名词|定义|
|---|---|
|**Term**|**Definition**|
|关节模组|一种高度集成的机电一体化单元，将驱动器、电机、减速器、|

---

**PDF page 109**

|Joint Module|编码器、制动器等关键部件融合在一个紧凑的壳体内，直接输<br>出旋转运动，作为机器人的核心关节。<br>A highly integrated mechatronic unit that combines key components<br>such as the drive, motor, reducer, encoder, and brake within a<br>compact housing. It directly outputs rotational motion and serves as<br>the core joint of a robot.|
|---|---|
|示教器<br>Teach Pendant|示教器为机械臂手持操作终端，用于手动操控机械臂、示教目<br>标点位、编写运动程序，并实时查看设备运行状态，是设备调<br>试与现场编程的核心操作装置。<br>The teach pendant is a handheld operation terminal for the robotic<br>arm. It is used to manually control the robotic arm , teach target<br>positions, program motion sequences, and monitor the equipment<br>operating status in real time. It serves as the core operating device<br>for equipment commissioning and on-site programming.|
|控制柜|控制柜是机械臂的核心控制单元，集成主控、伺服驱动及电源<br>组件。外部市电、机械臂本体线缆、示教器均连接至控制柜。<br>控制柜负责运动轨迹运算、动力分配、信号通讯及整机安全状<br>态监控。<br>The control cabinet serves as the core control unit of the robotic<br>arm, integrating the main controller, servo drives and power supply<br>assemblies. Mains power, robotic arm body cables and the teach<br>pendant are all connected to the control cabinet. It is responsible for<br>motion trajectory calculation, power distribution, signal<br>communication and system-wide safety status monitoring.|
|伺服驱动器<br>Servo Drive|关节模组的控制核心，接收上位机指令，并驱动电机运行。它<br>集成了控制算法、功率放大电路和通信接口。<br>The control core of the joint module. It receives commands from the|

---

**PDF page 110**

||upper-level controller and drives the motor. It integrates control<br>algorithms, power amplification circuits, and communication<br>interfaces.|
|---|---|
|绝对值编码器<br>Absolute Encoder|一种能够记录并反馈当前位置信息（绝对坐标）的传感器，即<br>使断电后位置信息也不会丢失，无需回零即可重新获得准确位<br>置。<br>A sensor capable of recording and feeding back the current position<br>information (absolute coordinates). The position data is retained<br>even after a power loss, allowing the accurate position to be known<br>immediately upon restart without a homing procedure.|
|制动器<br>Brake|一种安全装置，通常为断电抱闸（常闭型）。在伺服下使能、<br>断电或故障时自动闭合，锁住输出轴，防止负载下滑。<br>A safety device, typically a fail-safe (normally closed) brake. It<br>engages automatically when the servo is disabled, during a power<br>failure, or upon a fault, locking the output shaft to prevent load<br>drop.|
|使能|一种控制信号，用于激活伺服驱动器。上使能后，驱动器准备<br>接收指令并驱动电机；下使能后，驱动器停止输出，制动器通<br>常会抱闸。|
|Enable|A control signal used to activate the servo drive. When enabled, the<br>drive is ready to receive commands and power the motor. When<br>disabled, the drive ceases output, and the brake is typically engaged.|
||一种基于以太网的高性能实时工业通信协议。以其高带宽、低<br>延迟和精确的同步能力而著称，是工业自动化领域的先进总线|
|EtherCAT|标准。<br>A high-performance real-time industrial communication protocol<br>based on Ethernet. Renowned for its high bandwidth, low latency,|

---

**PDF page 111**

||and precise synchronization capabilities, it is an advanced bus<br>standard in industrial automation.|
|---|---|
|CANopen|建立在CAN总线基础上的高层通信协议，定义了标准的通信<br>对象和设备配置文件，广泛应用于嵌入式控制网络。<br>A higher-layer communication protocol built upon the CAN bus. It<br>defines standard communication objects and device profiles and is<br>widely used in embedded control networks.|
|UART|一种异步串行通信协议，常用于设备间的点对点通信，在PHU<br>系列中主要用于本地调试和固件升级。<br>An asynchronous serial communication protocol often used for<br>point-to-point communication between devices. In the PHU series,<br>it is primarily used for local debugging and firmware updates.|
|过压保护<br>Overvoltage Protection|当检测到母线电压超过安全阈值（如60V）时，驱动器自动触<br>发的保护功能，会报错停机以防止设备损坏。<br>A protection function automatically triggered by the drive when the<br>DC bus voltage exceeds a safe threshold (e.g., 60V). It reports an<br>error and shuts down to prevent equipment damage.|
|欠压保护<br>Undervoltage Protection|当检测到母线电压低于最低工作电压（如24V）时，驱动器自<br>动触发的保护功能，可能导致制动器无法正常打开。<br>A protection function automatically triggered by the drive when the<br>DC bus voltage falls below the minimum operating voltage (e.g.,<br>24V). This may prevent the brake from releasing properly.|
|螺纹紧固剂<br>Thread locker|一种涂在螺纹上，防止螺丝因振动而松动的化学制剂。在安装<br>关节法兰螺丝时必须使用，以确保连接可靠性。<br>A chemical adhesive applied to threads to prevent screws from<br>loosening due to vibration. It must be used when installing joint<br>flange screws to ensure connection reliability.|

---

**PDF page 112**

*注：随着产品迭代，部分术语定义或功能可能更新，请以最新版官方文档为准。 Note: Definitions and functionalities are subject to change with product iterations. Please refer to the latest official documentation for the most current information.
