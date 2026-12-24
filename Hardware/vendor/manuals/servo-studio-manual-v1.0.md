# EYouServoStudio, EYOU's set-up program: manual v1.0

Made from [`servo-studio-manual-v1.0.pdf`](servo-studio-manual-v1.0.pdf) by `to_markdown.py`. Where a table or figure is unclear here, the PDF decides. Page numbers are the PDF's own, not the printed ones.

---

**PDF page 1**

# EYouServoStudio 上位机用户手册 EYouServoStudio Host User Manual V1.0

![figure, page 1](servo-studio-manual-v1.0-figures/p001-1.png)

---

**PDF page 2**

### 版本变更说明

### **Version Change Description**

||EYo|uServoStu|dio 上位机用户手册版本变更说明||
|---|---|---|---|---|
||**EYou**|**ServoStudio**|**Host User Manual Version Update Notice**||
|序号|版本号|变更日期|修订内容|变更人|
|1|v1.0|20260228|初版发布<br>First Edition Released|--|

---

**PDF page 3**

## 目录 **Table of Contents**

|版本变更说明................................................................................................................ 2|
|---|
|Version Change Description .......................................................................................... 2|
|一、 上位机使用概述.................................................................................................. 6|
|Overview of Host Computer Usage ............................................................................... 6|
|1.1上位机简介...................................................................................................... 6|
|Overview of Host Computer Usage ....................................................................... 6|
|1.2上位机安装方法.............................................................................................. 6|
|Installation Method of Host Computer .................................................................. 6|
|1.3帮助文档的使用说明...................................................................................... 8|
|Help document usage instructions ......................................................................... 8|
|二、 上位机功能介绍.................................................................................................. 9|
|Host Project Bar Introduction ........................................................................................ 9|
|2.1上位机项目栏目介绍...................................................................................... 9|
|Introduction to the Host Computer Project Section ............................................... 9|
|2.1.1参数配置............................................................................................... 9|
|Parameter configuration ................................................................................. 9|
|2.1.2调试诊断............................................................................................. 10|
|Debug ........................................................................................................... 10|
|2.1.3总线配置............................................................................................. 11|
|Bus configuration ......................................................................................... 11|
|2.1.4程序位置............................................................................................. 11|
|Program location .......................................................................................... 11|
|三、上位机的使用...................................................................................................... 13|
|The use of the host computer ....................................................................................... 13|
|3.1上位机连接.................................................................................................... 13|
|Upper computer connection ................................................................................. 13|
|3.2零点标定与回零流程.................................................................................... 13|

---

**PDF page 4**

|Zero Calibration and Zeroing Process ................................................................. 13|
|---|
|3.3关节调试诊断................................................................................................ 15|
|Joint adjustment and diagnosis ............................................................................ 15|
|3.3.1运动控制模块介绍............................................................................. 15|
|Introduction to Motion Control Module ...................................................... 15|
|3.3.1.1位置模式.................................................................................. 15|
|Position mode....................................................................................... 15|
|3.3.1.2速度模式.................................................................................. 17|
|Speed Mode ......................................................................................... 17|
|3.3.1.3电流模式.................................................................................. 18|
|Current Mode ....................................................................................... 18|
|3.3.1.4力矩模式（力控版本特有）.................................................. 20|
|Torque Mode (Force control version only) .......................................... 20|
|3.3.1.5状态栏...................................................................................... 21|
|Status Bar ............................................................................................. 21|
|3.3.2整定参数模块介绍............................................................................. 22|
|Introduction to the Tuning Parameter Module ............................................. 22|
|3.3.2.1重力补偿.................................................................................. 22|
|gravity compensation ........................................................................... 22|
|3.3.3数据采集步骤介绍............................................................................. 27|
|Introduction to Data Collection Steps .......................................................... 27|
|3.3.3.1通道配置.................................................................................. 27|
|Channel Configuration ......................................................................... 27|
|3.3.3.2采样设置.................................................................................. 29|
|Data settings ......................................................................................... 29|
|3.3.3.3采样曲线说明.......................................................................... 30|
|Sampling curve description.................................................................. 30|
|3.3.3.4其余参数说明.......................................................................... 31|
|Other parameter descriptions ............................................................... 31|

---

**PDF page 5**

|3.3.3.5整体使用步骤.......................................................................... 33|
|---|
|Overall usage steps .............................................................................. 33|
|3.3.4软件上方按钮功能介绍..................................................................... 33|
|Introduction to the button function above the software ............................... 33|
|3.3.4.1基础功能介绍.......................................................................... 33|
|Introduction to the software's top features ........................................... 33|
|3.3.4.2固件升级.................................................................................. 36|
|Firmware Upgrade ............................................................................... 36|

---

**PDF page 6**

### 一、 上位机使用概述

### Overview of Host Computer Usage

#### 1.1 上位机简介

#### Overview of Host Computer Usage

EYouServoStudio 是意优关节串口调试上位机，是一款专为关节设计的调试 与控制软件。该软件通过串口通信协议与谐波关节硬件连接，为用户提供直观的 设备状态监控、参数配置和运动控制功能。

EYouServoStudio is the upper computer serial debugging tool developed by EYou for joint modules. It is a debugging and control software specifically designed for the joints. This software connects with the harmonic joint hardware through the serial communication protocol, providing users with intuitive device status monitoring, parameter configuration, and motion control functions.

#### 1.2 上位机安装方法

#### Installation Method of Host Computer

点击安装包进行安装，允许其对计算机的更改，如果在浏览器中无法安装， 点击保留文件即可，安装过程按下图操作。

Click the installation package to proceed. Allow changes to your computer. If the installation fails in the browser, click Keep files. Follow the steps below during installation.

![figure, page 6](servo-studio-manual-v1.0-figures/p006-1.png)

图 1-1 上位机的安装步骤 1

Figure 1-1:Installation Step 1 for the Host Computer

---

**PDF page 7**

![figure, page 7](servo-studio-manual-v1.0-figures/p007-1.png)

```text
图 1-2  上位机安装步骤 2
```

Figure 1-2:Installation Step 2 for the Host Computer

![figure, page 7](servo-studio-manual-v1.0-figures/p007-2.png)

图 1-3 上位机的安装步骤 3

Figure 1-3: Installation Step 3 for the Host Computer

---

**PDF page 8**

#### 1.3 帮助文档的使用说明

Help document usage instructions

您可以通过阅读帮助文档获取有关上位机的相关信息，文档中包含软件使用 说明、驱动安装、主界面、参数、调试、故障等信息，使用手册也将对相关信息 进行详细说明。

You can read the help documentation for information about the host computer. The document includes software usage instructions, driver installation, main interface, parameters, debugging, and troubleshooting. The user manual also provides detailed explanations of these topics.

![figure, page 8](servo-studio-manual-v1.0-figures/p008-1.png)

图 1-4 帮助文档的使用说明

Figure 1-4 Help Document Usage Instructions

---

**PDF page 9**

### 二、上位机功能介绍

### Host Project Bar Introduction

#### 2.1 上位机项目栏目介绍

Introduction to the Host Computer Project Section

上位机的项目栏目共包括四项，分别是参数配置，调试诊断，总线配置，程 序位置。

The project column of the host computer includes four items, namely parameter configuration, debugging and diagnosis, bus configuration, and program location.

![figure, page 9](servo-studio-manual-v1.0-figures/p009-1.png)

图 2-1 上位机项目栏目介绍

Figure 2-1: Introduction to the Host Project Column

#### 2.1.1 参数配置

#### Parameter configuration

参数配置：是关节使用到的参数列表，部分参数可以进行直接修改即生效， 示例见下图所示，新参数设置完成后，按回车键，参数即写入成功，参数分为 P00-P07 八个分组,出厂默认参数：P00（伺服电机参数）、P01（基本控制参数）、 P02（位置控制参数）、P03（速度控制参数）、P04（电流控制参数）、P05（故

---

**PDF page 10**

障与保护）、P06（辅助功能参数）、P07（监控参数）。

Parameter configuration: This is the list of parameters used by the joint. Some parameters can be modified directly and take effect immediately, as shown in the figure below. After completing the new parameter settings, press Enter to save the parameters successfully. The parameters are divided into eight groups:

P00-P07.Factory Default Parameters: P00 (Servo Motor Parameters), P01 (Basic Control Parameters), P02 (Position Control Parameters), P03 (Speed Control

Parameters), P04 (Current Control Parameters), P05 (Faults and Protection), P06 (Auxiliary Functions), P07 (Monitoring Parameters).

![figure, page 10](servo-studio-manual-v1.0-figures/p010-1.png)

图 2-2 参数配置

Figure 2-2-Parameter Configuration

#### 2.1.2 调试诊断

#### Debug

调试诊断：包含运动、通道配置、测量、数据点。这部分是主要控制电机的 功能，通过控制电机的运动模式数据，对运动进行实时检测，详细使用方法见后 续章节，功能部分见下图所示。

Debugging and Diagnosis: Includes motion, channel configuration, measurement, and data points. This section controls the motor's primary functions by monitoring real-time motion through motor movement mode data. For detailed usage, refer to subsequent chapters. The functional section is shown in the figure below.

---

**PDF page 11**

![figure, page 11](servo-studio-manual-v1.0-figures/p011-1.png)

图 2-3 调试诊断

Figure 2-3 Debugging and Diagnosis

#### 2.1.3 总线配置

#### Bus configuration

总线配置：控制权切换成EtherCAT，由主站控制器控制运行，从站可进行 SDO 参数配置与读写，详细使用方法见下图所示。

Bus configuration: The control authority is transferred to EtherCAT, with the master station controller managing operations. Slave stations can configure and read/write SDO parameters, as detailed in the diagram below.

![figure, page 11](servo-studio-manual-v1.0-figures/p011-2.png)

图 2-4 总线配置

Figure 2-4 Bus Configuration

#### 2.1.4 程序位置

Program location

程序位置：控制电机的往复运动，详细使用方法见下图程序位置介绍示意：

---

**PDF page 12**

Program position: controls the motor's reciprocating motion. For detailed usage, see the schematic diagram below.

![figure, page 12](servo-studio-manual-v1.0-figures/p012-1.png)

图 2-5 程序位置

Figure 2-5 Program Location

---

**PDF page 13**

### 三、上位机的使用

The use of the host computer

#### 3.1 上位机连接

Upper computer connection

打开上位机配置端口，点击连接，控制权选择 PC，连接完成后会在信息框 进一步显示。

Open the host computer's configuration port, click Connect, select PC as the control device, and the connection status will be displayed in the information box.

![figure, page 13](servo-studio-manual-v1.0-figures/p013-1.png)

图 3-1 上位机连接

Figure 3-1 PC connection

#### 3.2 零点标定与回零流程

Zero Calibration and Zeroing Process

串口上位机零点标定是确保关节当前位置为零点。请按照指示操作：

Zero calibration ensures the current position of the joint is set to zero. Please follow the instructions:

<mark>①位置控制参数 P02.62（回零模式）默认 35 设置当前位置为零位；</mark>

---

**PDF page 14**

<mark>Position control parameter P02.62 (zeroing mode) default setting 35 will set the current position to zero.</mark>

<mark>②位置控制参数 P02.63（回零启动），双击即可设置当前位置为零位。 Position control parameter P02.63 (zeroing start) allows you to set the current</mark>

<mark>position to zero with a double-click.</mark>

<mark>③点击上方的保存按钮即可保存设置。</mark>

<mark>Click the Save button above to save your settings.</mark>

**<mark>SDO</mark>** <mark>控制： 设置模式 0x6060=6，0x6040=0x10，然后当前位置就是 0 点了， 保存指令 0x2130=1。</mark>

**<mark>SDO control:</mark>** <mark>set mode 0x6060=6, 0x6040=0x10, then the current position will</mark>

<mark>be zero, and save the command 0x2130=1.</mark>

![figure, page 14](servo-studio-manual-v1.0-figures/p014-1.png)

图 3-2 零点标定与回零流程

Figure 3-2: Zero Point Calibration and Reset Procedure

---

**PDF page 15**

#### 3.3 关节调试诊断

Joint adjustment and diagnosis

![figure, page 15](servo-studio-manual-v1.0-figures/p015-1.png)

图 3-3 关节调试与诊断

Figure 3-3 Joint Adjustment and Diagnosis

#### 3.3.1 运动控制模块介绍

#### Introduction to Motion Control Module

在运动中选择运动模式，运动模式分为位置、速度、电流、力控（力控传感 器版本可用）模式，各模式使用方法如下。所有的模式都要在控制端的PC 模式 下运行。

Select the motion mode during operation. The modes include position, speed, current, and force control (force sensor version available). The usage instructions for each mode are as follows. All modes must be operated in PC mode on the control terminal.

#### 3.3.1.1 位置模式

#### Position mode

位置模式控制关节运动的绝对位置，即通过控制具体的位移量来控制电机的 运动，可以调整达到目标速度的加速度与减速度的参数来控制运动状态。指令 FIR 滤波是专门对上位机下发的位置/速度指令进行平滑处理的数字滤波器。

---

**PDF page 16**

The absolute position of the joint is controlled by the position mode, that is, the movement of the motor is controlled by the specific displacement, and the acceleration and deceleration parameters to reach the target speed can be adjusted to control the motion state. FIR filter is a digital filter which is specially used to smooth the position and speed command issued by the host computer.

使用方法：

usage method ：

- ① <mark>点击使能；</mark>

<mark>Click enable;</mark>

- ② <mark>运动控制选项卡：运行模式选择位置模式；</mark>

   - <mark>Motion control tab: Select position mode for the operating mode;</mark>

- ③ <mark>运行方式：增量、绝对、往复（增量：相对于当前位置移动的偏移量， 绝对：运动到绝对的位置点，往复：当前位置与目标位置之间往返运动）；</mark>

- <mark>Running mode: Incremental, Absolute, or Repetitive (Incremental: Movement offset relative to the current position, Absolute: Move to an absolute position, Repetitive: Back-and-forth motion between current and target positions);</mark>

- ④ <mark>移动距离：脉冲数；</mark>

<mark>Distance: Pulse count;</mark>

- ⑤ <mark>速度与加速度：给定允许的速度与加速度；</mark>

   - <mark>Speed and acceleration: Specify the allowed speed and acceleration;</mark>

- ⑥ <mark>运行与停止：点击运行即可运动，停止则会停止运行。 Run and Stop: Click run to move, click stop to halt movement.</mark>

---

**PDF page 17**

![figure, page 17](servo-studio-manual-v1.0-figures/p017-1.png)

图 3-4 位置模式

Figure 3-4Position Mode

#### 3.3.1.2 速度模式

#### Speed Mode

速度模式使用加速度与减速度参数来控制电机达到既定速度的时间，通过控 制在某一速度下的运行时间来控制电机的运动状态。

The speed mode utilizes acceleration and deceleration parameters to control the time required to reach a set speed, thereby regulating the motor's operational state by managing the duration at a specific speed.

使用方法：

usage method ：

- ① <mark>点击使能；</mark>

<mark>Click enable;</mark>

- ② <mark>运动控制选项卡：运行模式选择速度模式；</mark>

<mark>Motion control tab: Select speed mode for the operating mode;</mark>

- ③ <mark>运行方式：单次、往复；</mark>

<mark>Running mode: Single, Repetitive;</mark>

- ④ <mark>目标速度：目标速度 1、持续时间 1（0 为一直运行），目标速度 2、持</mark>

---

**PDF page 18**

<mark>续时间 2；</mark>

<mark>Target speed: Target speed 1, Duration 1 (0 for continuous operation), Target</mark>

<mark>speed 2, Duration 2;</mark>

- ⑤ <mark>速度与加速度：给定允许的速度与加速度；</mark>

<mark>Speed and acceleration: Specify the allowed speed and acceleration;</mark>

- ⑥ <mark>运行与停止：点击运行即可运动，停止则会停止运行。</mark>

<mark>Run and Stop: Click run to move, click stop to halt movement.</mark>

![figure, page 18](servo-studio-manual-v1.0-figures/p018-1.png)

图 3-5 速度模式

Figure 3-5 Speed Mode

#### 3.3.1.3 电流模式

#### Current Mode

阶跃：当触发运行后，驱动器会立即输出设定的恒定电流值（如 1.000 A）， 并持续保持该电流，直至主动停止或触发保护。脉冲：运行后驱动器输出一个短 暂的电流脉冲，其幅值为设定的电流指令，持续时间由参数（如 100 ms）精确 控制，时间到后电流自动归零。

Step mode: Upon activation, the driver immediately outputs a preset constant current (e.g., 1.000 A) and maintains it until manual shutdown or protection activation. Pulse mode: The driver generates a brief current pulse with the set current value,

---

**PDF page 19**

precisely timed by parameters (e.g., 100 ms), after which the current automatically resets to zero.

使用方法：

usage method ：

- ① <mark>点击使能；</mark>

<mark>Click enable;</mark>

- ② <mark>运动控制选项卡：运行模式选择电流模式；</mark>

<mark>Motion control tab: Select current mode for the operating mode;</mark>

- ③ <mark>运行方式：阶跃、脉冲；</mark>

<mark>Running mode: Step, Pulse;</mark>

- ④ <mark>电流指令：给定 Iq 电流；</mark>

<mark>Current command: Specify the Iq current;</mark>

- ⑤ <mark>持续时间：脉冲模式生效；</mark>

<mark>Duration: Pulse mode active;</mark>

- ⑥ <mark>运行与停止：点击运行即可运动，停止则会停止运行。</mark>

<mark>Run and Stop: Click run to move, click stop to halt movement.</mark>

![figure, page 19](servo-studio-manual-v1.0-figures/p019-1.png)

图 3-6 电流模式 Figure 3-6 Current Mode

---

**PDF page 20**

#### 3.3.1.4 力矩模式（力控版本特有）

Torque Mode (Force control version only)

在伺服驱动系统中，力控模式是一种以输出转矩为核心控制目标的运行方式。 转矩指令：定义电机期望输出的目标转矩值，是力控的核心设定量。转矩偏移： 用于补偿系统静态摩擦、重力负载或机械间隙的附加转矩，可在指令为零时提供 恒定的补偿力，提升力控精度与稳定性。持续时间：决定转矩输出的时间窗口。 当设置为 0ms 时，电机将持续输出设定转矩直至主动停止；当设置为非零值时， 输出为有限时长的转矩脉冲，适用于动态响应测试或瞬时力控场景。

In servo drive systems, force control mode is an operational approach that prioritizes output torque as the primary control objective. Torque command: Defines the target torque value the motor is expected to deliver, serving as the core parameter for force control. Torque offset: Compensates for additional torque caused by static friction, gravitational loads, or mechanical clearance, providing constant compensation when the command is zero to enhance control precision and stability. Duration: Determines the time window for torque output. When set to 0 ms, the motor continuously outputs the set torque until active stop; when set to a non-zero value, it delivers limited-duration torque pulses, ideal for dynamic response testing or instantaneous force control scenarios.

使用方法：

usage method ：

- ① <mark>写入扭矩偏移量：空载状态将扭矩反馈（P07BD/0x27BD）写入扭矩偏 移量（P0452/0x2452）； Write torque offset: In no-load condition, write the torque feedback (P07BD/0x27BD) into the torque offset (P0452/0x2452);</mark>

- ② <mark>点击使能；</mark>

<mark>Click to enable;</mark>

- ③ <mark>关节在外力为 0，扭矩反馈为 0 状态不会运动，当扭矩反馈与给定不一 致时关节会运动；</mark>

<mark>The joint will not move when external force is zero and torque feedback is</mark>

---

**PDF page 21**

<mark>zero. The joint will move when the torque feedback does not match the set value;</mark>

- ④ <mark>力矩控制环参数：额定扭矩（P0087/0x2087）、扭矩环比例增益</mark>

   - <mark>（P0450/0x2450）、扭矩环积分增益（P0451/0x2451）、扭矩反馈低通 滤波器频率（P0453/0x2453）；</mark>

<mark>Torque control loop parameters: rated torque (P0087/0x2087), torque loop proportional gain (P0450/0x2450), torque loop integral gain</mark>

<mark>(P0451/0x2451), torque feedback low-pass filter frequency</mark>

<mark>(P0453/0x2453);</mark>

![figure, page 21](servo-studio-manual-v1.0-figures/p021-1.png)

图 3-7 力控模式

Figure 3-7 Current Mode

#### 3.3.1.5 状态栏

Status Bar

状态栏：显示关节的运动状态，包括位置，速度，电流，模式等

Status bar: Displays the joint's motion status, including position, speed, current,

and mode.

---

**PDF page 22**

![figure, page 22](servo-studio-manual-v1.0-figures/p022-1.png)

图 3-8 状态栏

Figure 3-8 Status Bar

#### 3.3.2 整定参数模块介绍

#### Introduction to the Tuning Parameter Module

整定参数：包括增益调整、自适应陷波器、重力补偿、其他参数、编码器配置。 Parameter tuning: including gain adjustment, adaptive notch filter, gravity

compensation, other parameters, and encoder configuration.

![figure, page 22](servo-studio-manual-v1.0-figures/p022-2.png)

图 3-9 整定参数模块介绍

Figure 3-9 Introduction to the Calibration Parameter Module

#### 3.3.2.1 重力补偿

#### gravity compensation

重力补偿：通过控制电机输出一个特定的力矩，来抵消机械结构（如机器人 手臂）因自身重量而对关节电机产生的静态负载力矩。重力补偿有两种方式：1.

---

**PDF page 23**

固定值补偿；2.自调节补偿。

重力补偿里，固定值补偿是直接用一个恒定不变的数值抵消重力，算法简单、 计算量小，但只能用在负载和姿态基本不变的场景；自调节补偿则会根据实时姿 态、负载或传感器反馈动态计算并调整补偿量，精度更高、适应性更强，适合运 动多变、要求更高的控制场景。

Gravity compensation: By controlling the motor output to generate a specific torque, it counteracts the static load torque exerted by the mechanical structure (e.g., robotic arm) on the joint motor due to its own weight. There are two methods for gravity compensation: 1. Fixed-value compensation; 2. Self-adjusting compensation.

In gravity compensation, fixed-value compensation directly counteracts gravity with a constant value, offering a simple algorithm and low computational load. However, it is only applicable in scenarios where the load and attitude remain largely unchanged. In contrast, self-adjusting compensation dynamically calculates and adjusts the compensation amount based on real-time attitude, load, or sensor feedback. This approach provides higher precision and greater adaptability, making it ideal for dynamic motion scenarios requiring more stringent control.

![figure, page 23](servo-studio-manual-v1.0-figures/p023-1.png)

图 3-10 重力补偿 1

Figure 3-10 Gravity Compensation 1

表 3-1 重力补偿参数

Table 3-1 Gravity Compensation Parameters

|参数串口地址**/**总线地|参数名称|功能|
|---|---|---|
|址|**Parameter Name**|**Function**|
|**Parameter Serial**|||

---

**PDF page 24**

|**Address / Bus Address**|||
|---|---|---|
|P05.2A/0x252A|重力补偿自适应使<br>能<br>Gravity<br>Compensation<br>Adaptive Enable|0- 禁止；1-使能;<br>0 - Disable; 1 - Enable<br>在“自调节补偿”模式下，系统<br>会自动学习和更新重力补偿所需<br>的电流值。在“固定值补偿”模<br>式下，此功能通常不激活。<br>In the "Self-tuning Compensation"<br>mode, the system will<br>automatically learn and update the<br>current value required for gravity<br>compensation. In the "Fixed Value<br>Compensation" mode, this function<br>is typically not activated.|
|P05.2B/0x252B|重力补偿值<br>Gravity<br>Compensation Value|这是一个基准值。在“固定值补<br>偿”模式下，驱动器会持续输出<br>这个电流。<br>This is a base value. In the "Fixed<br>Value Compensation" mode, the<br>drive will continuously output this<br>current.|
|P05.2C/0x252C|重力补偿系数<br>Gravity<br>Compensation<br>Coefficient|一个比例系数，用于微调“重力<br>补偿值”的实际输出效果。<br>A proportional coefficient used to<br>fine-tune the actual output effect of<br>the "Gravity Compensation Value".|
||重力补偿退出时间|当重力补偿需要停止时（例如切|
|P05.2D/0x252D|Gravity<br>Compensation<br>Ramp-down Time|换到非重力补偿模式，或收到停<br>止命令），补偿电流逐渐减小到<br>零所用的时间。|

---

**PDF page 25**

|||The time it takes for the<br>compensation current to gradually<br>decrease to zero when gravity<br>compensation needs to stop (e.g.,<br>when switching to a non-gravity<br>compensation mode, or upon<br>receiving a stop command).|
|---|---|---|
||重力补偿模式选择|用法（各模式详解）：<br>Usage (Explanation of Each<br>Mode):<br>0 -固定值补偿：最简单。驱动器<br>持续输出设定的“重力补偿值”。适<br>用于负载恒定、重力力矩不变的<br>场景。<br>0 - Fixed Value Compensation: The<br>simplest. The drive continuously<br>outputs the set "Gravity|
|P05.2E/0x252E|Gravity<br>Compensation Mode<br>Selection|Compensation Value". Suitable for<br>scenarios with constant load and<br>unchanging gravitational torque.<br>1 -自调节补偿：系统（通常在使<br>能时）自动运行一小段距离，通<br>过检测维持速度/位置所需的电<br>流，自动计算并更新“重力补偿<br>值”。适用于负载会变化，或每次<br>安装负载不同的场合。<br>1 - Self-tuning Compensation: The<br>system (usually upon enabling)<br>automatically moves a small|

---

**PDF page 26**

![figure, page 26](servo-studio-manual-v1.0-figures/p026-1.png)

```text
distance, detects the current
required to maintain speed/position,
and automatically calculates and
updates the "Gravity Compensation
Value". Suitable for situations
where the load may change, or the
installed load differs each time.
这是一个只读的监视参数，显示
当前重力补偿实际输出的电流
重力补偿实际值
值。
Gravity
P05.2F/0x252F  This is a read-only monitoring
Compensation Actual
parameter, displaying the current
Value
actual output current value of the
gravity compensation.
```

![figure, page 26](servo-studio-manual-v1.0-figures/p026-2.png)

图 3-11 重力补偿 2

Figure 3-11 Gravity Compensation 2

---

**PDF page 27**

![figure, page 27](servo-studio-manual-v1.0-figures/p027-1.png)

图 3-12 重力补偿效果

Figure 3-12 Gravity Compensation Effect

#### 3.3.3 数据采集步骤介绍

Introduction to Data Collection Steps

#### 3.3.3.1 通道配置

#### Channel Configuration

通道配置：在参数框搜索想采集曲线的参数，选择完毕后，勾选选定参数通 道的“采集”与“显示”，在曲线图例会显示要采集曲线的参数及通道；采集过 程中，如需要暂停可以点击暂停键，再次点击则继续采集；对曲线做出修改，点 击恢复可以显示初始曲线；点击分离窗口，曲线采集会单独分离成第二窗口，再 次点击恢复原状。窗口位置如图所示：

Channel Configuration: In the parameter box, search for the parameters of the curve you want to collect. After selection, check both the "Collect" and "Display" options for the selected parameter channel. The curve legend will display the parameters and channels of the curve to be collected. During collection, click the pause button to stop, and click again to resume. To modify the curve, click "Restore" to show the original curve. Click the separate window to isolate the curve collection into a second window, and click "Restore" again to return to the original state. The

---

**PDF page 28**

window location is shown in the figure:

![figure, page 28](servo-studio-manual-v1.0-figures/p028-1.png)

图 3-13 通道配置

Figure 3-13 Channel Configuration

测量：测量功能是显示变量的数值，可以通过光标显示变量在示波器中数据 的大小。具体操作见示意图:

Measurement: The measurement function displays the numerical value of a variable. You can view the variable's data size on the oscilloscope using the cursor. See the schematic diagram for details.

![figure, page 28](servo-studio-manual-v1.0-figures/p028-2.png)

图 3-14 测量

Figure 3-14 Measurement

---

**PDF page 29**

#### 3.3.3.2 采样设置

#### Data settings

![figure, page 29](servo-studio-manual-v1.0-figures/p029-1.png)

图 3-15 采样设置

Figure 3-15 Sampling Settings

- ① 设置采样模式为触发，设置采样间隔，采样点数（最高为2000），触发 采集最快 8000HZ，分别设置触发源、触发方式、触发电平、提前点，设置 完成之后点击确定；

Set the sampling mode to trigger, configure the sampling interval and sampling points (up to 2000), with trigger sampling speed up to 8000Hz. Then set the trigger source, trigger method, trigger level, and advance points. After completing the settings, click OK.

设置采样模式为连续，设置采样间隔，连续采集最高 200Hz，采样模式为连 续时触发源、触发方式、触发电平、提前点不可设置，设置完成之后点击确定。

Set the sampling mode to continuous and specify the sampling interval. Continuous sampling at up to 200Hz. When the sampling mode is continuous, trigger source, trigger method, trigger level, and advance point cannot be set. Click OK after completing the settings.

---

**PDF page 30**

#### 3.3.3.3 采样曲线说明

#### Sampling curve description

设置好采样方式和采样参数后，点击采集，采集结束后则有曲线生成。

After setting the sampling method and parameters, click Collect. The curve will be generated after collection.

①点击采集，若采集模式为触发，则采样点数采集完成后，会自动停止，生成曲 线；若采集模式为连续，停止的时候需手动点击停止；

Click to start sampling. If the mode is triggered, the system will automatically stop after sampling is complete and generate a curve. If the mode is continuous, you must manually click to stop.

②运动并采集，仅在采集模式为触发时生效，连续模式下不可用，若运行模式的 持续时间大于采样时间，则在采样时间到达后，电机会停止运行。

Motion and data acquisition, active only when acquisition mode is triggered, not available in continuous mode. If the runtime exceeds the sampling time, the motor

will stop after the sampling time expires.

![figure, page 30](servo-studio-manual-v1.0-figures/p030-1.png)

图 3-16 采样曲线说明

Figure 3-16 Explanation of Sampling Curve

---

**PDF page 31**

#### 3.3.3.4 其余参数说明

Other parameter descriptions

![figure, page 31](servo-studio-manual-v1.0-figures/p031-1.png)

图 3-17 其余参数说明

Figure 3-17 Explanation of Other Parameters

这里将按照红框标注的顺序逐一介绍:

We will introduce them in the order marked by red boxes:

①清空轨迹：清除当前曲线；

Clear Trajectory: Delete the current curve.

②曲线加粗；

Curves in bold

③保存曲线：可选择保存为图片和文件；

Save as: You can save as an image or a file.

④导入文件：导入保存的图片和文件；

Import files: Import saved images and files.

⑤仅示波器：点击则调试运行窗口隐藏；

Oscilloscope only: Click to hide the debug window;

⑥调节表格坐标系大小；

Adjust the table coordinate system size;

⑦放大和缩小曲线的尺寸。

Zoom the curve size.

⑧测量：测量功能是显示变量的数值，可以通过光标显示变量在示波器中数

---

**PDF page 32**

据的大小。具体操作见示意图:

Measurement: The measurement function displays the numerical value of a variable. You can view the variable's data size on the oscilloscope using the cursor. See the schematic diagram for details.

![figure, page 32](servo-studio-manual-v1.0-figures/p032-1.png)

图 3-18 测量

Figure 3-18 Measurement

⑨数据点：数据点是在示波器停止后可以查看到变量的数据，详见数据点示 意图。

Data points: These are the variable data that can be viewed after the oscilloscope

stops, as shown in Figure (Data Point Schematic).

![figure, page 32](servo-studio-manual-v1.0-figures/p032-2.png)

图3-19 数据点

---

**PDF page 33**

Figure 3-19 Data Points

#### 3.3.3.5 整体使用步骤

Overall usage steps

- ① <mark>通道配置：配置需要采集的数据；</mark>

<mark>Channel configuration: Configure the data to be collected;</mark>

- ② <mark>选择数据采集模式：触发、连续；</mark>

<mark>Select the data collection mode: Triggered, Continuous;</mark>

- ③ <mark>采集频率：触发采集最快 8000HZ，连续采集最高 200HZ； Collection frequency: Capture up to 8000Hz with continuous capture up to 200Hz;</mark>

- ④ <mark>点击采集：即可显示波形。</mark>

<mark>Click collect: The waveform will be displayed.</mark>

#### 3.3.4 软件上方按钮功能介绍

Introduction to the button function above the software

#### 3.3.4.1 基础功能介绍

Introduction to the software's top features

①使能：电机进入使能状态。禁止：电机进入未使能状态。软复位：MCU 软重启。 Enable: The motor enters the enabled state. Disable: The motor enters the disabled state. Soft reset: Close the serial port and reconnect the host computer.

②故障：记录电机在一定条件发生的警告和故障信息。

Fault: Records warnings and fault information generated by the motor under specific conditions.

---

**PDF page 34**

![figure, page 34](servo-studio-manual-v1.0-figures/p034-1.png)

图 3-20 故障及报警

Figure 3-20 Fault and Alarm

③故障清除：清除电机故障。

Troubleshooting: Resolve motor issues.

④故障查询：各种故障的介绍、产生原因、确认方法、处理措施。

Fault Inquiry: Introduces various faults, their causes, confirmation methods, and handling measures.

---

**PDF page 35**

![figure, page 35](servo-studio-manual-v1.0-figures/p035-1.png)

```text
图 3-21  故障及报警总表
```

Figure 3-21 General Table of Faults and Alarms

⑤保存：使用上位机更改变量参数，保存到下位机的EEPROM 中。

Save: Modify variable parameters on the host computer and save them to the EEPROM of the slave computer.

⑥恢复出厂：若上位机设置参数过多，需要恢复原始参数，可点击恢复出场。 Restore factory settings: If the host computer has too many parameters, click to restore the original settings.

⑦硬件信息：介绍驱动版相关信息。

Hardware information: Provides driver information.

---

**PDF page 36**

![figure, page 36](servo-studio-manual-v1.0-figures/p036-1.png)

图 3-22 硬件信息

Figure 3-22 Hardware Information

点动：点击正向和反向按钮控制电机运动，具体操作见图：

Intermittent operation: Use the forward and reverse buttons to control the motor

movement. The specific operation is shown in the figure.

![figure, page 36](servo-studio-manual-v1.0-figures/p036-2.png)

图3-23 点动操作

Figure 3-23 Spot Operation

#### 3.3.4.2 固件升级

Firmware Upgrade

串口升级方法

<mark>Serial Port Upgrade Method</mark>

- ① <mark>选择固件升级，选择.yam 文件；</mark>

<mark>Select firmware upgrade. Select the .yam firmware file.</mark>

---

**PDF page 37**

- ② <mark>确定使用串口，点击升级。</mark>

<mark>Confirm using the serial port. Click Upgrade.</mark>

![figure, page 37](servo-studio-manual-v1.0-figures/p037-1.png)

图3-24 串口升级方法

Figure 3-24 Serial Port Upgrade Method
