# EYOU PHU and RHU joints: CANopen and EtherCAT communication manual v1.12

Made from [`communication-manual-v1.12.pdf`](communication-manual-v1.12.pdf) by `to_markdown.py`. Where a table or figure is unclear here, the PDF decides. Page numbers are the PDF's own, not the printed ones.

---

**PDF page 1**

PHU&RHU 系列 CANopen 与 EtherCAT 通信手册 PHU&RHU Series CANopen and EtherCAT Communication Manual

V1.12

![figure, page 1](communication-manual-v1.12-figures/p001-1.png)

---

**PDF page 2**

## 版本变更说明

## **Version Change Description**

#### **CANopen** 与 **EtherCAT** 通信手册版本变更说明

|**C**|**ANopen &**|**EtherCAT Com**|**munication Manual Version Change Descrip**|**tion**|
|---|---|---|---|---|
|序号<br>**No.**|版本号<br>**Version**|变更日期<br>**Change Date**|修订内容<br>**Revision Details**|变更人<br>**Author**|
|1|v1.0|20251129|初版发布<br>Initial Release|--|
|2|v1.01|20251203|新增英语翻译<br>Added English Translation|--|
|3|v1.02|20251210|新增STO功能<br>Added STO function|--|
|4|v1.03|20251222|新增减速比、CANID、CAN波特率参数<br>Added parameters for reduction ratio, CAN<br>ID, and CAN baud rate|--|
|5|v1.04|20260105|新增力控关节参数（0x2087、0x2450、<br>0x2451、0x2452、0x2453、0x27BC、<br>0x27BD）<br>Added force control joint parameters<br>(0x2087, 0x2450, 0x2451, 0x2452, 0x2453,<br>0x27BC, 0x27BD)|--|
|6|v1.05|20260313|修正部分错误描述<br>Correct some erroneous descriptions||
|7|v1.06|20260430|更正状态字描述、部分字典描述<br>Correct status word descriptions and partial<br>dictionary entries.||

---

**PDF page 3**

|8|V1.07|20260717|新增CANFD、MIT相关字典及说明<br>Added CANFD and MIT related dictionaries<br>and explanations|
|---|---|---|---|
|9|V1.08|20260822|新增编码器、UID相关字典及说明<br>Added Encoder and UID Dictionary and<br>Descriptions|
|10|V1.09|20260902|优化文字描述<br>Optimize the textual description|
|11|V1.1|20260920|完善CSF模式和部分字典描述<br>Enhanced Parameter Descriptions|
|12|V1.11|20261009|修改部分字典单位、完善字典描述<br>Enhanced Parameter Descriptions|
|13|V1.12|20261105|增加新故障代码<br>Add new fault codes|

---

**PDF page 4**

# 目录 **Table of Contents**

|版本变更说明................................................................................................................................... I|
|---|
|Version Change Description .............................................................................................................. I|
|目录Table of Contents................................................................................................................... III|
|一、引言.................................................................................................................................. 1|
|Introduction .............................................................................................................................. 1|
|1.1手册目的和范围........................................................................................................ 1|
|Purpose and Scope of the Manual .................................................................................... 1|
|1.2 CANopen和EtherCAT协议概述............................................................................ 1|
|Overview of CANopen and EtherCAT Protocols............................................................. 1|
|1.3术语与缩写................................................................................................................ 2|
|Terminology and Abbreviations ....................................................................................... 2|
|1.4适用产品版本............................................................................................................ 6|
|Applicable Product Versions ............................................................................................ 6|
|二、CANopen通信协议详解................................................................................................. 8|
|Detailed Explanation of the CANopen Communication Protocol ........................................... 8|
|2.1对象字典（OD）..................................................................................................... 8|
|Object Dictionary ............................................................................................................. 8|
|2.2 NMT状态机与网络管理........................................................................................ 10|
|NMT State Machine and Network Management ........................................................... 10|
|2.3服务数据对象（SDO）......................................................................................... 13|
|Service Data Object ........................................................................................................ 13|
|2.4过程数据对象（PDO）......................................................................................... 17|
|Process Data Object ....................................................................................................... 17|
|2.5同步对象（SYNC）.............................................................................................. 23|
|Synchronization Object .................................................................................................. 23|
|2.6紧急对象（EMCY）............................................................................................. 25|

---

**PDF page 5**

|Emergency Object .......................................................................................................... 25|
|---|
|2.7网络守护（心跳与节点保护）............................................................................. 26|
|Network Guard (Heartbeat and Node Protection) .......................................................... 26|
|三、EtherCAT通信协议详解............................................................................................... 31|
|Detailed Explanation of the EtherCAT Communication Protocol ......................................... 31|
|3.1 EtherCAT系统组成与工作原理............................................................................. 31|
|EtherCAT System Composition and Operating Principle .............................................. 31|
|3.2 EtherCAT状态机（ESM）.................................................................................... 33|
|EtherCAT State Machine (ESM) .................................................................................... 33|
|3.3邮箱通信（Mailbox）........................................................................................... 35|
|Mailbox Communication ................................................................................................ 35|
|3.4过程数据（Process Data）与FMMU/SM ......................................................... 37|
|Process Data and FMMU/SM ........................................................................................ 37|
|3.5分布式时钟（DC）模式与同步........................................................................... 38|
|Distributed Clock (DC) Mode and Synchronization ...................................................... 38|
|四、运动控制........................................................................................................................ 40|
|Motion Control ....................................................................................................................... 40|
|4.1操作时序................................................................................................................. 40|
|Operating Timing ........................................................................................................... 40|
|4.2控制环路................................................................................................................. 41|
|Control Loop .................................................................................................................. 41|
|4.3运行模式................................................................................................................. 42|
|Operating Modes ............................................................................................................ 42|
|4.4状态机..................................................................................................................... 43|
|State Machine ................................................................................................................. 43|
|4.5控制字与状态字..................................................................................................... 48|
|Control Word and Status Word ....................................................................................... 48|

---

**PDF page 6**

|4.6循环同步操作模式................................................................................................. 52|
|---|
|Cyclic Synchronous Operation Mode ............................................................................ 52|
|4.7轮廓操作模式......................................................................................................... 67|
|Profile Operation Mode .................................................................................................. 67|
|4.8混合集成扭矩控制模式(MIT) ............................................................................... 79|
|Mixed Integrated Torque ................................................................................................ 79|
|五、错误诊断与处理............................................................................................................ 84|
|Error Diagnosis and Handling ................................................................................................ 84|
|5.1 CANopen通信错误................................................................................................. 84|
|CANopen Communication Errors .................................................................................. 84|
|5.2设备报错................................................................................................................. 86|
|Device Errors .................................................................................................................. 86|
|六、TwinCAT主站控制..................................................................................................... 135|
|TwinCAT Master Control ..................................................................................................... 135|
|6.1软件安装............................................................................................................... 135|
|Software Installation .................................................................................................... 135|
|6.2 ESI文件放置......................................................................................................... 135|
|ESI File Placement ....................................................................................................... 135|
|6.3新建工程............................................................................................................... 136|
|Creating a New Project ................................................................................................ 136|
|6.4 PDO配置............................................................................................................... 139|
|PDO Configuration ...................................................................................................... 139|
|6.5运动控制............................................................................................................... 145|
|Motion Control ............................................................................................................. 145|
|七、附录.............................................................................................................................. 146|
|Appendix .............................................................................................................................. 146|

---

**PDF page 7**

|7.1对象字典详解....................................................................................................... 146|
|---|
|Object Dictionary Detailed Explanation ...................................................................... 146|
|7.2 CANopen通信报文示例（PDO配置示例）...................................................... 247|
|CANopen Communication Message Examples (PDO Configuration Examples) ....... 247|

---

**PDF page 8**

### 一、引言

### Introduction

#### 1.1 手册目的和范围

#### Purpose and Scope of the Manual

本手册旨在为用户提供基于 CANopen 和 EtherCAT 通信协议的产品的全面指导。内容 涵盖协议基础、软件配置、运动控制功能应用，以及故障诊断与排除的完整流程。本手册是 用户进行设备集成、调试和维护的核心技术文档。

This manual is intended to provide users with comprehensive guidance for products based on CANopen and EtherCAT communication protocols. It covers the fundamentals of the protocols, software configuration, motion control function applications, as well as the complete process of troubleshooting and fault diagnosis. This manual serves as the core technical document for users to integrate, debug, and maintain the equipment.

#### 1.2 CANopen 和 EtherCAT 协议概述

#### Overview of CANopen and EtherCAT Protocols

CANopen：一种基于 CAN 总线的高层应用协议和通信配置文件。它以其坚固性、灵活 性和相对简单性著称，广泛应用于实时性要求并非极端严苛的工业现场。

EtherCAT：一种高性能的工业以太网技术，采用“飞读飞写”的处理机制，实现了极高的 数据刷新率和极低的通信抖动。它特别适用于需要高同步精度的复杂多轴运动控制应用。

关系：在 EtherCAT 中，可以通过 CoE（CANopen over EtherCAT）方式，使用熟悉的 CANopen 对象字典模型来配置设备，有效结合了 EtherCAT 的高性能和 CANopen 的配置便 利性。

CANopen: A high-level application protocol and communication profile based on the CAN bus. It is known for its robustness, flexibility, and relative simplicity, and is widely used in industrial environments where real-time requirements are not extremely strict.

EtherCAT: A high-performance industrial Ethernet technology. It utilizes an "on-the-fly"

---

**PDF page 9**

processing mechanism for data frames, achieving extremely high data refresh rates and very low communication jitter. It is particularly suited for complex multi-axis motion control applications requiring high synchronization precision.

Relationship: In EtherCAT, devices can be configured using the CoE (CANopen over EtherCAT) method, which employs the familiar CANopen object dictionary model, effectively combining the high performance of EtherCAT with the configuration convenience of CANopen.

#### 1.3 术语与缩写

#### Terminology and Abbreviations

表 1-1 术语缩写

Table 1-1 Terminology Abbreviations

|**Abbreviation**|**Full Form**|**Explanation**|
|---|---|---|
|NMT|Network Management|CANopen协议中用于网络管理的服务，负责<br>网络的初始化、配置和错误控制。<br>In the CANopen protocol, it is a service used for<br>network management, responsible for network<br>initialization, configuration, and error control.|
|COB-ID|Communication Object<br>Identifier|一个标识符字段，定义了CAN帧的优先级和<br>功能，包含主站与之通信的从站ID和COB<br>类型。<br>An identifier field that defines the priority and<br>function of a CAN frame, including the ID of the<br>slave station communicating with the master and<br>the COB type.|
|SDO|Service Data Object|CANopen中一种用于主从设备间可靠、点对<br>点的参数配置与数据传输的通信机制。<br>A communication mechanism used for reliable,<br>point-to-point parameter configuration and data|

---

**PDF page 10**

|**Abbreviation**|**Full Form**|**Explanation**|
|---|---|---|
|||transfer between master and slave devices in<br>CANopen.|
|PDO|Process Data Object|CANopen中一种用于高效、实时数据传输的<br>关键通信机制。<br>A key communication mechanism for high-<br>efficiency, real-time data transmission in<br>CANopen.|
|OD|Object Dictionary|对象字典是设备所有可配置和可监测参数的<br>集中列表。<br>A centralized list of all configurable and<br>monitorable parameters of a device.|
|COE|CANopen over<br>EtherCAT|EtherCAT上一种广泛应用的应用层协议，它<br>将CANopen设备配置文件、对象字典和通信<br>机制（SDO, PDO）移植到高性能的<br>EtherCAT网络上。<br>A widely used application layer protocol on<br>EtherCAT, it migrates CANopen device profiles,<br>object dictionaries, and communication<br>mechanisms (SDO, PDO) to the high-<br>performance EtherCAT network.|
|FOE|File Access over<br>EtherCAT|基于EtherCAT的文件传输协议，常用于从站<br>设备的固件更新、参数文件或配置文件的传<br>输。<br>A file transfer protocol based on EtherCAT,<br>commonly used for firmware updates, and the<br>transfer of parameter or configuration files on|

---

**PDF page 11**

|**Abbreviation**|**Full Form**|**Explanation**|
|---|---|---|
|||slave devices.|
|SM|SyncManager|EtherCAT从站控制器（ESC）内的硬件单<br>元，用于管理主站和从站之间的数据交换缓<br>冲区，确保过程数据（PDO）的同步和一致<br>性。通常每个从站有最多4个<br>SyncManager。<br>A hardware unit within the EtherCAT Slave<br>Controller (ESC) used to manage the data<br>exchange buffer between the master and slave,<br>ensuring the synchronization and consistency of<br>process data (PDO). Typically, each slave has up<br>to 4 SyncManager.|
|ESC|EtherCAT Slave Controller|EtherCAT从站控制器，是每个EtherCAT从<br>站设备的核心芯片，处理EtherCAT协议，管<br>理数据通信和分布式时钟。<br>The core chip of each EtherCAT slave device,<br>which processes the EtherCAT protocol and<br>manages data communication and distributed<br>clocks.|
|FMMU|Fieldbus Memory<br>Management Unit|现场总线内存管理单元。是ESC内部的关键<br>硬件模块，用于将网络上的数据帧地址映射<br>到从站设备的本地物理地址（如寄存器、<br>RAM），是实现EtherCAT“飞驰”式数据帧处<br>理的核心。<br>Fieldbus Memory Management Unit. It is a<br>critical hardware module within the ESC, used to|

---

**PDF page 12**

|**Abbreviation**|**Full Form**|**Explanation**<br>map the addresses of data frames on the network<br>to the local physical addresses of the slave<br>devices (such as registers and RAM). It is the<br>core component for achieving EtherCAT's high-<br>speed data frame processing.|
|---|---|---|
|TxPDO|Transmit Process Data<br>Object|从站向主站发送的过程数据对象。代表了从<br>站的输出数据（从从站的角度看是“发送”）。<br>A Process Data Object sent from the slave to the<br>master. It represents the output data of the slave<br>(from the slave's perspective, it is "transmitted").|
|RxPDO|Receive Process Data<br>Object|主站向从站发送的过程数据对象。代表了从<br>站的输入数据（从从站的角度看是“接收”）。<br>A Process Data Object sent from the master to<br>the slave. It represents the input data of the slave<br>(from the slave's perspective, it is "received").|
|CSP|Cyclic Synchronous<br>Position|循环同步位置模式。一种高性能的伺服驱动<br>操作模式，主站周期性地发送目标位置、速<br>度、扭矩等指令。<br>A high-performance servo drive operation mode<br>where the master cyclically sends target position,<br>velocity, torque and other commands.|
|CSV|Cyclic Synchronous<br>Velocity|循环同步速度模式。伺服驱动操作模式，主<br>站周期性地发送目标速度和扭矩指令。<br>A servo drive operation mode where the master<br>cyclically sends target velocity and torque<br>commands.|

---

**PDF page 13**

|**Abbreviation**|**Full Form**|**Explanation**|
|---|---|---|
|CST|Cyclic Synchronous<br>Torque|循环同步电流模式。伺服驱动操作模式，主<br>站周期性地发送目标扭矩指令。<br>A servo drive operation mode where the master<br>cyclically sends target torque commands.|
|CSF|Cyclic Synchronous Force|循环同步力矩模式。伺服驱动操作模式，主<br>站周期性地发送目标传感器力矩指令。<br>A servo drive operation mode where the master<br>cyclically sends target sensor torque command.|
|PP|Profile Position|轮廓位置模式。一种非周期同步的模式，主<br>站发送一个位置目标，驱动器按照预设的轮<br>廓（加速度、速度）自行完成运动。<br>A non-cyclical synchronous mode where the<br>master sends a position target, and the drive<br>completes the motion autonomously according to<br>preset profiles (acceleration, velocity).|
|PV|Profile Velocity|轮廓速度模式。类似PP模式，但用于速度控<br>制。<br>Similar to PP mode, but used for velocity<br>control.|
|PT|Profile Torque|轮廓扭矩模式。类似PP模式，但用于扭矩控<br>制。<br>Similar to PP mode, but used for torque control.|

#### 1.4 适用产品版本

#### Applicable Product Versions

本手册适用于本系列产品固件版本 V0.37 及以上。

---

**PDF page 14**

This manual applies to firmware versions V0.37 and above for this series of products.

---

**PDF page 15**

### 二、CANopen 通信协议详解

Detailed Explanation of the CANopen Communication Protocol

#### 2.1 对象字典（OD）

#### Object Dictionary

对象字典（Object Dictionary, OD）是 CANopen 协议的核心概念，它定义了设备中所有 可访问数据的结构化集合。每个 CANopen 设备都必须包含一个对象字典，它充当了设备功 能参数与外部网络通信之间的桥梁，是设备自我描述和自我配置的基础。

The Object Dictionary (OD) is a core concept in the CANopen protocol. It defines a structured collection of all accessible data in a device. Every CANopen device must contain an object dictionary, which serves as the bridge between the device’s functional parameters and external network communication. It is the foundation for self-description and self-configuration of the device.

对象字典是一个有序的对象组，每个对象采用一个 16 位的索引（Index）进行寻址，索 引范围从 0x0000 到 0xFFFF。为了进一步访问索引对象内的单个元素，每个索引下还可定 义一个 8 位的子索引（Sub-index）。

The object dictionary is an ordered group of objects, with each object being addressed by a 16bit index (Index), with a range from 0x0000 to 0xFFFF. For further access to individual elements within an index object, an 8-bit sub-index (Sub-index) can be defined under each index.

可以将对象字典想象为一本有多章节（索引）的书，每个章节下可能有多个小节（子索 引）。这种结构使得我们可以精确地访问设备中的任何一个参数，无论是简单的布尔变量还 是复杂的数组成员。对象字典中的每个条目都通过特定的属性来描述，包括对象名称、数据 类型（如 UNSIGNED32、VISIBLE_STRING 等）、访问属性（只读、只写、可读可写）以及 是强制性的（Mandatory）还是可选的（Optional）。

Think of the object dictionary as a book with many chapters (indexed by the 16-bit index), where each chapter may contain several subsections (sub-indexes). This structure allows for precise access to any parameter within the device, whether a simple Boolean variable or a complex array

---

**PDF page 16**

member. Each entry in the object dictionary is described by specific attributes, including the object name, data type (e.g., UNSIGNED32, VISIBLE_STRING), access attributes (read-only, write-only, read-write), and whether it is mandatory or optional.

为了便于设备之间的互操作性，对象字典的内容通常由电子数据表（EDS）文件或设备 配置文件（DCF）来定义。EDS 文件是设备对象字典的模板，由设备制造商提供；而 DCF 则是针对特定应用实例配置后的文件，包含了具体的参数值。

To ensure interoperability between devices, the contents of the object dictionary are often defined by an Electronic Data Sheet (EDS) file or a Device Configuration File (DCF). An EDS file is a template for the device’s object dictionary provided by the manufacturer, while the DCF is a file configured after specific application instances, containing concrete parameter values.

不同数据类型索引分区配置表如 2-1 所示。

Table 2-1 shows the index partition configuration for different data types.

表 2-1 CANopen 对象字典索引分区定义

Table 2-1 Definition of CANopen Object Dictionary Index Partitions

|**Index Range**|**Description**|
|---|---|
|0000h|Reserved|
|0001h~ 025Fh|数据类型<br>Data Types|
|0260h ~ 0FFFh|Reserved|
|1000h~1FFFh|通讯对象子协议区<br>Communication Profile Area|
|2000h ~5FFFh|制造商特定子协议区<br>Manufacturer-Specific Profile Area|
|6000h ~9FFFh|标准化设备子协议区<br>Standardized Device Profile Area|
|A000h~AFFFh|网络变量（符合IEC61131-3）|
||Network Variables (compliant with IEC 61131-3)|
|B000h ~ BFFFh|用于路由网关的系统变量|

---

**PDF page 17**

||System Variables for Routing Gateways|
|---|---|
|C000h ~ FFFFh|Reserved|

#### 2.2 NMT 状态机与网络管理

NMT State Machine and Network Management

##### 2.2.1 NMT 状态机

NMT State Machine

网络管理（NMT）是 CANopen 协议中用于监控和控制网络节点状态的机制。它基于主 从（Master/Slave）模型，由 NMT 主站负责管理网络中的一个或多个 NMT 从站。每个 CANopen 设备内部都有一个 NMT 状态机，它定义了设备的四种基本运行状态。

Network Management (NMT) is the mechanism in CANopen for monitoring and controlling the status of network nodes. It is based on a master-slave model, with the NMT master managing one or more NMT slaves in the network. Each CANopen device contains an NMT state machine, which defines four basic operating states of the device.

![figure, page 17](communication-manual-v1.12-figures/p017-1.png)

图 2-1 NMT 状态机

Figure 2-1 NMT State Machine

---

**PDF page 18**

NMT 状态机决定通信状态所能使用的通信对象，具体如表 2-2 所示。

The NMT state machine determines the communication objects that can be used in each communication state, as shown in Table 2-2.

表 2-2 NMT 状态与通信对象

Table 2-2 NMT States and Communication Objects

|**State**|**Description**|**Allowed Communication Objects**|
|---|---|---|
|Initialization|设备上电或复位后的自检和初<br>始化状态。<br>Self-check and initialization state<br>after power-up or reset.|Boot-UP|
||设备已就绪，可以进行配置，<br>但不能进行过程数据（PDO）<br>的实时传输。||
|Pre-Operational|The device is ready for<br>configuration, but real-time<br>transfer of process data (PDO) is<br>not possible.|SDO、SYNC、EMCY、NMT|
|Operational|设备完全运行状态，允许所有<br>通信。<br>Device is fully operational, and all<br>communications are allowed.|PDO、SDO、SYNC、EMCY、NMT|
|Stopped|设备应用功能被暂停，但基本<br>的网络管理通信仍可能进行。<br>Device's application function is<br>paused, but basic network<br>management communication may<br>still occur.|NMT|

---

**PDF page 19**

##### 2.2.2 NMT 模块控制报文

NMT Module Control Message

NMT 模块控制报文的 COB-ID 为 0x000，其数据报文长度始终为 2 个字节，其具体格 式如下：

The COB-ID of the NMT module control message is 0x000, and its data message length is

always 2 bytes. The specific format is as follows:

表 2-3 NMT 模块控制报文格式

Table 2-3 NMT Module Control Message Format

||**NMT** 模块控制报文格式||
|---|---|---|
||NMT Module Control Message Format||
|COB-ID|Data||
||Byte0|Byte1|
|0x000|CMD|Node ID|

表 2-4 NMT 命令

Table 2-4 NMT Commands

|**Command (CMD)**|**Description**|
|---|---|
|0x01|命令节点变更为“operational”<br>Command node to change to "operational"|
|0x02|命令节点变更为“stopped”<br>Command node to change to "stopped"|
|0x80|命令节点变更为“pre-operational ”<br>Command node to change to "pre-operational"|
|0x81|相当于硬件复位，节点参数恢复为功率上电默认值<br>Equivalent to hardware reset, restoring node parameters to the<br>default power-up values|
|0x82|复位节点的通信参数，重新初始化CANopen协议栈<br>Reset the node's communication parameters and re-initialize the<br>CANopen protocol stack|

---

**PDF page 20**

##### 2.2.3 NMT 节点监控报文

NMT Node Monitoring Message

NMT 节点监控报文的 COB-ID 为 0x700+Node ID，其数据报文长度始终为 1 个字节， 其具体格式如下：

The COB-ID of the NMT node monitoring message is 0x700+Node ID, and its data message

length is always 1 byte. The specific format is as follows:

表 2-5 NMT 节点监控报文格式

Table 2-5 NMT Node Guarding Message Format

||**NMT** 节点监控报文格式|
|---|---|
||**NMT Node Guarding Message Format**|
|COB-ID|Data|
||Byte0|
|0x700+ Node ID|00|

表 2-6 NMT 状态码

Table 2-6 NMT State Codes

|**Status Code**|**Description**|
|---|---|
|0x00|初始化状态<br>boot up/initialization|
|0x04|停止状态<br>stopped|
|0x05|操作状态<br>Operational|
|0x7F|预操作状态<br>pre-operational|

#### 2.3 服务数据对象（SDO）

Service Data Object

服务数据对象（SDO）是 CANopen 协议中用于主从设备间进行可靠、点对点参数配置

---

**PDF page 21**

和数据传输的通信机制。其主要目的是访问 CANopen 节点的对象字典（Object Dictionary）， 从而实现对节点参数的读取、写入和控制。

The Service Data Object (SDO) is a communication mechanism in the CANopen protocol used for reliable, point-to-point parameter configuration and data transfer between master and slave devices. Its primary purpose is to access the Object Dictionary (OD) of the CANopen node, enabling reading, writing, and control of node parameters.

SDO 最大可发送 4 个字节数据，当数据长度超过 4 个字节时就拆分成多个报文来传输， 这种模式称为分段传输，而 4 字节及以下的传输称为加速传输。SDO 报文的标准长度为 8 个字节，其通用格式如下：

An SDO can transmit up to 4 bytes of data. When the data length exceeds 4 bytes, it is divided into multiple messages for transmission; this mode is called segmented transfer. Transmission of 4 bytes or less is referred to as expedited transfer. The standard length of an SDO message is 8 bytes, and its general format is as follows:

表 2-7 SDO 数据报文说明

Table 2-7 SDO Data Message Description

|**Byte**|**Definition**|**Description**|
|---|---|---|
|Byte0|命令码<br>Command code|决定SDO的类型和行为<br>Determines the type and behavior of the<br>SDO|
|Byte1-Byte2|索引<br>Object index|对象字典的16位索引<br>The 16-bit index of the object in the object<br>dictionary|
|Byte3|子索引<br>Object sub-index|对象字典的8位子索引<br>The 8-bit sub-index of the object in the<br>object dictionary|
|Byte4-Byte7|数据<br>Data|传输的数据或控制信息<br>The data or control information<br>transmitted|

---

**PDF page 22**

##### 2.3.1 写入 SDO 数据

Writing SDO Data

当主站需要向从站节点写入参数时，必须严格遵循 SDO 协议帧格式构建请求报文。该 报文应依次包含以下关键字段：命令说明符（用于指示写入操作和传输模式）、目标索引与 子索引（用于定位对象字典中的具体条目），以及待写入的数据。

When the master needs to write parameters to the slave node, it must strictly follow the SDO protocol frame format to construct the request message. This message should sequentially contain the following key fields: command specifier (used to indicate the write operation and transfer mode), target index and sub-index (used to locate specific entries in the object dictionary), and the data to be written.

表 2-8 写 SDO 报文格式

Table 2-8 SDO Write Message Format

|**Operation**|**COB-ID**|||**Da**|**ta**||||
|---|---|---|---|---|---|---|---|---|
|||Byte0|Byte1Byte2|Byte3|Byte4|Byte5|Byte6|Byte7|
|||23h||||Da|ta||
|Mt Wit|0x600+|27h|Id|Sub-||Data||-|
|aser re|Node ID|2Bh|nex|Index|D|ata|-|-|
|||2Fh|||Data|-|-|-|
|Slave Normal<br>Response|0x580+|60h||Sub-|-|-|-|-|
|Slave Error<br>Response|Node ID|80h|Index|Index||Abort|codes||

注：返回 0x80 时，表示 SDO 操作失败，Abort codes 详情参考 5.1 章 SDO 中止码。

Note: A return value of 0x80 indicates that the SDO operation failed. For details on abort codes, refer to Chapter 5.1 SDO Abort Codes.

例子：以伺服 ID=1 为例

Example: Using a servo with ID=1

---

**PDF page 23**

表 2-9 写 SDO 示例

Table 2-9 Write SDO Example

|**Operation**|**COB-ID**|**Message Data (Hex)**|
|---|---|---|
|设置运行模式为轮廓位置模式<br>（0x6060写入1）|601|2F 60 60 00 01 00 00 00|
|Set the operation mode to Profile|||
|Position mode<br>(Write 1 to object 6060h)|581|60 60 60 00 00 00 00 00|
|控制字设置为6<br>（0x6040写入6）|601|2B 40 60 00 06 00 00 00|
|Set the Control word to 6<br>(Write 6 to object 6040h)|581|60 40 60 00 00 00 00 00|

##### 2.3.2 读取 SDO 数据

Reading SDO Data

当主站需要读取关节模组的参数时，必须首先构建一个 SDO 读取请求帧。该请求帧需 包含指定的指令码（标识读取操作）、目标对象的索引与子索引。关节在接收到该请求后， 将访问其内部对象字典，并将指定对象的数据通过一条 SDO 上传响应帧返回给主站。

When the master needs to read parameters from the joint module, it must first construct an SDO read request frame. This request frame should include the specified command code (indicating the read operation), and the target object’s index and sub-index. After receiving the request, the joint module will access its internal object dictionary and return the specified object's data to the master via an SDO upload response frame.

表 2-10 读 SDO 报文格式

Table 2-10 SDO Read Message Format

|**Operation**|**COB-ID**|Byte0|Byte1|Byte2|**D**<br>Byte3|**ata**<br>Byte4|Byte5|Byte6|Byte7|
|---|---|---|---|---|---|---|---|---|---|
|Master Read|0x600+|40h|Ind|ex|Sub-|-|-|-|-|

---

**PDF page 24**

||Node ID|||Index|||||
|---|---|---|---|---|---|---|---|---|
|||43h||||Da|ta||
|Slave Normal||47h||||Data||-|
|Response|0x580+|4Bh|Id|Sub-|Da|ta|-|-|
||Node ID|4Fh|nex|Index|Data|-|-|-|
|Slave Error<br>Response||80h||||Abort|codes||

注：返回 0x80 时，表示 SDO 操作失败，Abort codes 详情参考 5.1 章 SDO 中止码。

**Note:** A return value of 0x80 indicates that the SDO operation failed. For details on abort codes, refer to Chapter 5.1 SDO Abort Codes.

例子：以伺服 ID=1 为例

**Example:** Using a servo with ID=1

表 2-11 读 SDO 示例

Table 2-11 Read SDO Example

|**Operation**|**COB-ID**|**Message Data (Hex)**|
|---|---|---|
|读取当前运行模式<br>（读取0x6061地址数据）|601|40 61 60 00 00 00 00 00|
|Read Current Operation Mode<br>(Read data from object 6061h)|581|4F 61 60 00 01 00 00 00|
|读取状态字反馈<br>（读取0x6041地址数据）|601|40 41 60 00 00 00 00 00|
|Read Status word Feedback|581|4B 41 60 00 31 01 00 00|
|(Read data from object 6041h)|||

#### 2.4 过程数据对象（PDO）

#### Process Data Object

过程数据对象（PDO）是 CANopen 协议中实现高效率、实时数据传输的关键机制，其 通信方向以从站设备为视角进行定义：发送 PDO（TxPDO）指关节模组向主站发送数据（如

---

**PDF page 25**

状态信息），接收 PDO（RxPDO）指模组从主站接收数据（如控制指令）。使用 PDO 前需配 置其通信参数与映射参数，本系列模组支持 4 个 RxPDO 和 4 个 TxPDO，每个 PDO 最多可 映射 8 字节数据，以满足实时控制需求。

Process Data Objects (PDOs) are a key mechanism in the CANopen protocol for efficient, realtime data transmission. The communication direction is defined from the perspective of the slave device: Transmit PDO (TxPDO) refers to the joint module sending data to the master (such as status information), and Receive PDO (RxPDO) refers to the module receiving data from the master (such as control commands). Before using PDOs, their communication parameters and mapping parameters need to be configured. This series of modules supports 4 RxPDOs and 4 TxPDOs, with each PDO capable of mapping up to 8 bytes of data to meet real-time control requirements.

表 2-12 PDO 通信与映射对象

Table 2-12 PDO Communication and Mapping Objects

|**PDOs**|**Communication**<br>**Object**|**Communication**<br>**Object Index**|**Mapping**<br>**Object Index**|**COB-ID**|
|---|---|---|---|---|
||RxPDO1|0x1400|0x1600|0x200+NodeID|
||RxPDO2|0x1401|0x1601|0x300+NodeID|
|RxPDOs|RxPDO3|0x1402|0x1602|0x400+NodeID|
||RxPDO4|0x1403|0x1603|0x500+NodeID|
||TxPDO1|0x1800|0x1A00|0x180+NodeID|
||TxPDO2|0x1801|0x1A01|0x280+NodeID|
|TxPDOs|TxPDO3|0x1802|0x1A02|0x380+NodeID|
||TxPDO4|0x1803|0x1A03|0x480+NodeID|

表 2-13 PDO 映射参数格式

Table 2-13 PDO Mapping Parameter Format

|**Bit0-Bit7**|**Bit8-Bit15**|**Bit17-Bit31**|
|---|---|---|
|对象数据长度|对象子索引|对象索引|
|Object Data Length (in bits)|Object Sub-index|Object Index|
||表2-14 PDO数据报文格式||

Table 2-14 PDO Data Message Format

---

**PDF page 26**

|**Communication Object**|**COB-ID**|**Number of Bytes**|**Data**|
|---|---|---|---|
|RxPDO1|0x200+NodeID|Up to 8 bytes|Up to 8 bytes|
|RxPDO2|0x300+NodeID|Up to 8 bytes|Up to 8 bytes|
|RxPDO3|0x400+NodeID|Up to 8 bytes|Up to 8 bytes|
|RxPDO4|0x500+NodeID|Up to 8 bytes|Up to 8 bytes|
|TxPDO1|0x180+NodeID|Up to 8 bytes|Up to 8 bytes|
|TxPDO2|0x280+NodeID|Up to 8 bytes|Up to 8 bytes|
|TxPDO3|0x380+NodeID|Up to 8 bytes|Up to 8 bytes|
|TxPDO4|0x480+NodeID|Up to 8 bytes|Up to 8 bytes|

##### 2.4.1 PDO 传输类型

PDO Transmission Types

PDO 的传输行为（如何及何时发送/接收）由其传输类型参数精确控制。该参数在对象 字典中的定义如下： **TxPDO** ：在索引 0x1800 至 0x1803（分别对应 TxPDO1 至 TxPDO4） 的子索引 0x02 中设置。 **RxPDO** ：在索引 0x1400 至 0x1403（分别对应 RxPDO1 至 RxPDO4） 的子索引 0x02 中设置。传输类型的值决定了 PDO 的触发机制，具体分类如下：

The transmission behavior of a PDO (how and when it is sent/received) is precisely controlled by its transmission type parameter. This parameter is defined in the object dictionary as follows: **TxPDO** ：Set in the sub-index 0x02 of index 0x1800 to 0x1803 (corresponding to TxPDO1 to TxPDO4 respectively). **RxPDO** ： Set in the sub-index 0x02 of index 0x1400 to 0x1403 (corresponding to RxPDO1 to RxPDO4 respectively). The value of the transmission type determines the triggering mechanism of the PDO, specifically categorized as follows:

表 2-15 TXPDO 传输类型

Table 2-15 TxPDO Transmission Types

|传输类型值（十进制）<br>**Transmission Type Value**<br>**(Decimal)**|传输机制与描述<br>**Transmission Mechanism and Description**|
|---|---|
|0|同步非周期：该PDO可通过远程帧或设备子协议中定义|

---

**PDF page 27**

||的事件（如设备启动）来触发传输。<br>**Synchronous Aperiodic:** This PDO can be triggered for<br>transmission by a Remote Frame or by an event defined in the<br>device profile (e.g., device start-up).|
|---|---|
||同步周期：PDO将在每接收到 **N**个同步（SYNC）报文<br>后传输一次。例如，设置为1时，每收到一个SYNC帧发<br>送一次；设置为5时，每收到5个SYNC帧发送一次。数<br>值越小，实时性越高。|
|1~240|**Synchronous Cyclic:** The PDO will be transmitted each time<br>after receiving N SYNC messages. For example, if set to 1, it<br>is sent upon every SYNC frame; if set to 5, it is sent upon<br>every 5th SYNC frame. A smaller value indicates higher real-<br>time performance.|
|254|异步，设备协议事件驱动：当在设备子协议中预定义的特<br>定事件（如错误状态改变、特定状态达到）发生时触发传<br>输。<br>**Asynchronous, Device Profile Event-driven:** Transmission is<br>triggered when a specific pre-defined event in the device<br>profile occurs (e.g., error status change, reaching a specific<br>state).|
|255|异步，生产商特定事件驱动：传输由设备生产商定义的内<br>部事件（如定时器超时、输入信号变化等）触发。<br>**Asynchronous, Manufacturer-Specific Event-driven:**<br>Transmission is triggered by internal events defined by the<br>device manufacturer (e.g., timer timeout, input signal change).|

---

**PDF page 28**

###### 表 2-16 RXPDO 传输类型

Table 2-16 RxPDO Transmission Types

|传输类型值（十进制）<br>**Transmission Type Value**<br>**(Decimal)**|传输机制与描述<br>**Transmission Mechanism and Description**|
|---|---|
|255|异步（由设备特定事件触发）：该PDO可通过远程帧或设<br>备子协议中定义的事件（如设备启动）来触发传输。<br>**Asynchronous (triggered by device-specific event):** This PDO<br>can be triggered for transmission by a Remote Frame or by an<br>event defined in the device profile (e.g., device start-up).|
|0~240|同步周期：PDO将在每接收到N个同步（SYNC）报文后<br>传输一次。例如，设置为1时，每收到一个SYNC帧发送<br>一次；设置为5时，每收到5个SYNC帧发送一次。数值<br>越小，实时性越高。<br>**Synchronous Cyclic:** The PDO will be transmitted each time<br>after receiving N SYNC messages. For example, if set to 1, it is<br>sent upon every SYNC frame; if set to 5, it is sent upon every<br>5th SYNC frame. A smaller value indicates higher real-time<br>performance.|

---

**PDF page 29**

##### 2.4.2 PDO 配置参数与配置流程

Configuring PDO Transmission Types

![figure, page 29](communication-manual-v1.12-figures/p029-1.png)

```text
图 2-2 PDO 配置流程
```

Figure 2-2 PDO Configuration Flowchart

例 1：以伺服 ID=1 为例，将控制字（6040）映射到 RXPDO1

Example 1: Mapping the Control word (6040h) to RPDO1 for a Servo with ID=1

表 2-17 RXPDO1 映射控制字

Table 2-17 RPDO1 Mapping for Control word

|**Step**|**COB-ID**|**Message Data (Hex)**|
|---|---|---|
|禁用 RxPDO1|601|23 00 14 01 01 02 00 80|
|Disable RPDO1|581|60 00 14 01 00 00 00 00|
|设置传输类型|601|2F 00 14 02 01 00 00 00|
|Set Transmission Type|581|60 00 14 02 00 00 00 00|
|清除原有映射|601|2F 00 16 00 00 00 00 00|
|Clear Existing Mappings|581|60 00 16 00 00 00 00 00|
|映射控制字（6040）|601|23 00 16 01 10 00 40 60|

---

**PDF page 30**

|Map Control word (6040h)|581|60 00 16 01 00 00 00 00|
|---|---|---|
|写映射对象个数（1）|601|2F 00 16 00 02 00 00 00|
|Write Number of Mapped<br>Objects (1)|581|60 00 16 00 00 00 00 00|
|启用RxPDO1|601|23 00 14 01 01 02 00 00|
|Enable RPDO1|581|60 00 14 01 01 00 00 00|

例 2：以伺服 ID=1 为例，将状态字（6041）映射到 TXPDO1

Example 2: Taking servo ID=1 as an example, map the status word (6041) to TXPDO1.

表 2-18 TXPDO1 映射状态字

Table 2-18 TPDO1 Mapping for Status word

|**Step**|**COB-ID**|**Message Data (Hex)**|
|---|---|---|
|禁用 TxPDO1|601|23 00 18 01 81 01 00 80|
|Disable TPDO1|581|60 00 18 01 00 00 00 00|
|设置传输类型|601|2F 00 18 02 01 00 00 00|
|Set Transmission Type|581|60 00 18 02 00 00 00 00|
|清除原有映射|601|2F 00 1A 00 00 00 00 00|
|Clear Existing Mappings|581|60 00 1A 00 00 00 00 00|
|映射状态字（6041）|601|23 00 1A 01 10 00 41 60|
|Map Status word (6041h)|581|60 00 1A 01 00 00 00 00|
|写映射对象个数（1）|601|2F 00 1A 00 02 00 00 00|
|Write Number of Mapped|||
|Objects (1)|581|60 00 1A 00 00 00 00 00|
|启用TXPDO1|601|23 00 18 01 81 01 00 00|
|Enable TPDO1|581|60 00 18 01 00 00 00 00|

#### 2.5 同步对象（SYNC）

#### Synchronization Object

SYNC 对象是 CANopen 协议中用于实现网络节点时间同步的广播通信对象。它由网络

---

**PDF page 31**

中的 SYNC 生产者（通常是 NMT 主站）周期性地发送，而其他作为 SYNC 消费者的从站 节点在接收到该报文后，同步执行预定的周期性任务，如同步采样输入、更新输出或触发 PDO 的发送。

The SYNC object is a broadcast communication object in the CANopen protocol used to achieve time synchronization among network nodes. It is periodically sent by the SYNC producer in the network (usually the NMT master). Other slave nodes, acting as SYNC consumers, synchronously execute predefined periodic tasks upon receiving this message, such as synchronized sampling of inputs, updating outputs, or triggering the transmission of PDOs.

SYNC 循环周期：主站连续发送两次 SYNC 报文之间的时间间隔。它决定了整个系统同 步的基本时间粒度。

SYNC Cycle Period: The time interval between two consecutive SYNC messages sent by the master. It determines the fundamental time granularity for the synchronization of the entire system. 同步窗口长度： 在 SYNC 报文发出后，为所有 SYNC 从站预留出的用于完成同步操作 的最大时间窗口。从站必须在此时间窗口内完成所有同步相关的任务。

Synchronization Window Length: The maximum time window reserved for all SYNC slave nodes to complete their synchronized operations after the SYNC message is issued. Slave nodes must complete all synchronization-related tasks within this time window.

可以通过以下字典：1006h（循环同步周期）、1007（同步窗口时间）、 1005h（同步对象） 进行配置。

These parameters can be configured via the following objects in the object dictionary: 1006h （Communication Cycle Period (SYNC cycle period)）、1007（Synchronization Window Length）、 1005h（SYNC COB-ID）

表 2-19 SYNC 配置报文

Table 2-19 SYNC Configuration Messages

|**Operation**|**COB-ID**|**Message Data (Hex)**|
|---|---|---|
|配置SYNC COB-ID|601|23 05 10 01 80 00 00 00|
|Configure SYNC COB-ID|||
|（Index 0x1005）|581|60 05 10 01 00 00 00 00|

---

**PDF page 32**

|配置循环同步周期为1000 us<br>Configure Communication Cycle|601|23 06 10 00 E8 03 00 00|
|---|---|---|
|Period as 1000 µs<br>（Index 0x1006）|581|60 06 10 00 00 00 00 00|
|配置同步窗口时间300 us|601|23 07 10 01 2C 01 00 00|
|Configure Synchronization|||
|Window Length as 300 µs<br>（Index 0x1007）|581|60 07 10 01 00 00 00 00|

表 2-20 SYNC 报文格式（无数据）

Table 2-20 SYNC Message Format (No Data)

|**COB-ID**|**Data**|
|---|---|
|0x80|0|

#### 2.6 紧急对象（EMCY）

#### Emergency Object

紧急报文是 CANopen 节点在检测到内部致命错误时，异步主动发送的一种告警报文。其 目的在于将设备的故障状态及时、快速地通知网络中的其他设备（如主站），以便系统采取相 应措施。

The Emergency Message is an alarm message that a CANopen node asynchronously and actively transmits upon detecting an internal fatal error. Its purpose is to promptly and rapidly notify other devices on the network (such as the master) of the device's fault condition, enabling the system to take appropriate measures.

表 2-21 紧急报文格式

Table 2-21 Emergency Message Format

|**COB-ID**|Byte0~Byte1|**Dat**<br>Byte2|**a**<br>Byte3|Byte4~Byte7|
|---|---|---|---|---|
|0x80 + Node ID|紧急错误代码<br>Emergency|错误寄存器<br>Error Register|-|-|

---

**PDF page 33**

|Error Code|
|---|

#### 2.7 网络守护（心跳与节点保护）

#### Network Guard (Heartbeat and Node Protection)

表 2-22 心跳与节点保护比较与选择

Table 2-22 Heartbeat vs. Node Guarding Comparison and Selection

|特性|心跳协议|节点保护协议|
|---|---|---|
|**Characteristic**|**Heartbeat Protocol**|**Node Guarding Protocol**|
|通信模型|生产者/消费者（广播/点对点）|主从式（请求-响应）|
|Communication<br>Model|Producer/Consumer (Broadcast/Point-to-<br>Point)|Master-Slave (Request-<br>Response)|
|网络负载|相对较低（节点周期性发送，与节点<br>数成正比）|相对较高（主站需轮询每个<br>节点）|
|Network Load|Relatively low (Nodes send periodically,<br>load proportional to node count)|Relatively high (Master must<br>poll each slave)|
|实现复杂度<br>Implementation<br>Complexity|从站实现简单，只需定时发送<br>Simple slave implementation, only<br>requires periodic sending|主站逻辑复杂，需管理所有<br>从站的轮询<br>Complex master logic, must<br>manage polling for all slaves|
|实时性|故障检测时间≤心跳生产时间|故障检测时间≤守护时间|
|Real-time|Fault detection time ≤ Heartbeat|Fault detection time ≤ Guard|
|Performance|producer time|time|
|推荐场景<br>Recommended<br>Scenario|现代CANopen系统的首选，尤其适<br>用于从站数量多或主站也需要被监控<br>的场景<br>Preferred for modern CANopen systems,<br>especially with many slaves or when the<br>master also needs monitoring|传统应用，或需要与旧版本<br>设备兼容时<br>Legacy applications, or when<br>compatibility with older<br>devices is required|

---

**PDF page 34**

##### 2.7.1 心跳保护机制

Heartbeat Protection Mechanism

心跳保护机制基于生产者-消费者模型。在此机制中，心跳生产者会周期性地向网络发送心 跳报文，而心跳消费者负责监听这些报文。心跳生产者可以是上位机（NMT 主站）或关节模 组（从站），相应地，消费者也可以是上位机或关节模组。

The Heartbeat protection mechanism is based on the producer-consumer model. In this mechanism, the Heartbeat Producer periodically sends Heartbeat messages to the network, and Heartbeat Consumers are responsible for monitoring these messages. The producer can be the host computer (NMT Master) or a joint module (slave), and similarly, the consumer can also be the host computer or a joint module.

![figure, page 34](communication-manual-v1.12-figures/p034-1.png)

图 2-3 心跳保护机制模型

Figure 2-3 Heartbeat Protection Mechanism Model

心跳保护配置流程如下：

The Heartbeat protection configuration process is as follows:

表 2-23 心跳保护配置流程

Table 2-23 Heartbeat Protection Configuration Process

|步骤|配置对象|参数索引|说明|
|---|---|---|---|
|**Step**|**Target**|**Parameter Index**|**Description**|
|1|关节模组（消费者）|0x1016|设定消费者心跳时间，需大于上位|

---

**PDF page 35**

|Joint Module (Consumer)||机的生产者心跳时间并包含容差<br>Set the consumer heartbeat time, which<br>must be greater than the producer's<br>heartbeat time plus a tolerance.|
|---|---|---|
|上位机/主站（生产者）||上位机自行设定其心跳发送周期|
|2<br>Host Computer/Master<br>(Producer)|0x1017|The host computer sets its own<br>heartbeat transmission period.|
|||上位机开始发送心跳报文，机制生<br>效|
|3<br>-|-|The host computer starts sending<br>heartbeat messages, activating the<br>mechanism.|

完成关节的消费者配置后，只需上位机开始周期性发送心跳报文，即可激活心跳保护机制。 After configuring the joint module as a consumer, the heartbeat protection mechanism is activated

once the host computer starts periodically sending heartbeat messages.

表 2-24 心跳报文格式

Table 2-24 Heartbeat Message Format

|**COB-ID**|**Data**|**State**|
|---|---|---|
||0|Boot-up|
|0700 + Nd ID|4|Stopped|
|x  oe|5|Operational|
||127|Pre-Operational|

##### 2.7.2 节点保护机制

Node Guarding Mechanism

节点保护是一种基于主从式双向问答的通信监护机制。它与心跳协议不同，并非单向广播， 而是由 NMT 主站主动发起，与每个从站建立一对一的监护对话。此机制确保主站能监控从站 状态，同时从站也能确认主站存活，实现了双向的通信健康检查。

---

**PDF page 36**

Node Guarding is a communication monitoring mechanism based on a master-slave, bidirectional question-answer model. Unlike the Heartbeat protocol, which is a one-way broadcast, Node Guarding is initiated actively by the NMT Master, establishing a one-to-one guarding dialogue with each slave. This mechanism ensures that the master can monitor the slave's status, while the slave can also confirm the master's presence, achieving bidirectional communication health checks.

![figure, page 36](communication-manual-v1.12-figures/p036-1.png)

```text
图 2-4  节点保护机制模型
```

Figure 2-4 Node Guarding Mechanism Model

节点保护配置流程如下：

The Node Guarding configuration process is as follows:

表 2-25 节点保护配置流程

Table 2-25 Node Guarding Configuration Process

|步骤|配置对象|参数索引|说明|
|---|---|---|---|
|**Step**|**Target**|**Parameter Index**|**Description**|
|1|主站配置<br>Master<br>Configuration|0x100C（Sub-<br>index 0x04）|通过SDO写入，设置节点的Guard Time<br>Set the node's Guard Time via an SDO write.|
||从站配置（关节）||模组内部设定Life Time Factor|
|2|Slave Configuration<br>(Joint)|0x100D|Set the Life Time Factor internally in the<br>module.|

---

**PDF page 37**

|运行与错误检测||①正常：主站发送请求，模组立即回应；<br>Master sends request, module responds<br>immediately.<br>②从站故障：若从站在Guard Time内未<br>回复主站，则判定失败；<br>If the slave does not respond to the master<br>within the Guard Time, it is deemed a failure.<br>③主站故障：若主站停止发送请求，模组<br>在持续Life Time（Guard Time*Life Time|
|---|---|---|
|3<br>Operation & Error<br>Detection<br>|-|Factor）内未收到请求后，判定主站通信<br>失败，并触发预定义的错误行为（如进入<br>安全状态）。<br>If the master stops sending requests, and the<br>module does not receive any request within<br>the Life Time (Guard Time * Life Time<br>Factor), it determines a master<br>communication failure and triggers a pre-<br>defined error behavior (e.g., entering a safe<br>state).|

表 2-26 节点保护报文格式

Table 2-26 Node Guarding Message Format

|**Operation**|**COB-ID**|**D**|**ata**|
|---|---|---|---|
|Master Request|0x700 + Node ID||-|
|||Bit0~ Bit6|Bit7|
|Slave Response|0x700 + Node ID|4=Stopped<br>5=Operational<br>127=Pro-Operational|**Toggle bit**(alternates<br>between 0 and 1 to<br>monitor communication<br>activity).|

---

**PDF page 38**

### 三、EtherCAT 通信协议详解

Detailed Explanation of the EtherCAT Communication Protocol

#### 3.1 EtherCAT 系统组成与工作原理

EtherCAT System Composition and Operating Principle

##### 3.1.1 系统组成

System Composition

主站：通常是工业 PC（IPC）或嵌入式控制器，需配备标准的以太网控制器（NIC）。 注 意： 为了实现精确的实时控制，主站通常使用专门的 EtherCAT 主站网卡，或通过在 IPC 上 安装实时操作系统（如 Windows 下的 TwinCAT RT 内核）将标准网卡驱动替换为 EtherCAT 主站协议栈。运行 EtherCAT 主站协议栈，例如 Beckhoff 的 TwinCAT、Codesys Runtime、 Acontis 的 EC-Master 等。主站软件负责网络初始化、配置、过程数据交换和整个网络的调 度与管理。

**Main Station** : The main station is typically an industrial PC (IPC) or embedded controller, and it must be equipped with a standard Ethernet controller (NIC). To achieve precise real-time control, the main station typically uses a dedicated EtherCAT master network card or replaces the standard NIC driver with an EtherCAT master protocol stack by installing a real-time operating system (such as the TwinCAT RT kernel on Windows). EtherCAT master protocol stacks like Beckhoff’s TwinCAT, Codesys Runtime, or Acontis EC-Master are commonly used. The master software is responsible for network initialization, configuration, process data exchange, and the scheduling and management of the entire network.

从站：任何 EtherCAT 从站设备，如伺服驱动器、IO 模块、传感器模块等。其核心是专 用的 EtherCAT 从站控制器（ESC），如 Beckhoff 的 ET1100、ET2000 系列，TI 的 AMIC110 等。ESC 内部有双端口内存、同步管理器（SM）和 FMMU 单元。

**Slave Station** : Any EtherCAT slave device, such as servo drives, I/O modules, sensor modules, etc. The core of the slave is a dedicated EtherCAT Slave Controller (ESC), such as Beckhoff’s ET1100 and ET2000 series, or TI’s AMIC110. The ESC contains dual-port memory, SyncManager

---

**PDF page 39**

(SM), and FMMU units.

关节模组即属于从站。

Joint modules are slaves.

##### 3.1.2 工作原理

Working Principle

![figure, page 39](communication-manual-v1.12-figures/p039-1.png)

图 3-1 EtherCAT 工作原理图

Figure 3-1 EtherCAT Working Principle Diagram

EtherCAT 的运行原理如图 3-1 所示。在一个通信周期内，主站将以太网数据帧依次发 送给各个从站。数据帧经过每个从站时，该从站会根据地址信息从帧中读取对应的输入数 据，并将需要反馈的数据写入帧中的相应位置。当数据帧抵达末端从站后，将沿原路返回， 经由首个从站送回主站。这种传输机制不仅能够在一个周期内完成所有数据通信，还显著 提高了带宽利用效率，数据有效利用率最高可达 90% 以上。

The operating principle of EtherCAT is shown in the diagram. In one communication cycle, the master sends Ethernet data frames to each slave sequentially. As the data frame passes through each slave, the slave reads the corresponding input data from the frame based on address information and writes the feedback data into the appropriate position in the frame. When the data frame reaches the last slave, it returns along the same path and is sent back to the master via the first slave. This transmission mechanism allows all data communication to be completed within a single cycle and significantly improves bandwidth utilization, with an effective data utilization rate of over 90%.

---

**PDF page 40**

#### 3.2 EtherCAT 状态机（ESM）

#### EtherCAT State Machine (ESM)

每个 EtherCAT 从站都遵循一个标准的状态机，确保网络有序地启动、运行和停止。

Each EtherCAT slave station follows a standard state machine to ensure the network starts,

operates, and stops in an orderly manner.

![figure, page 40](communication-manual-v1.12-figures/p040-1.png)

```text
图 3-2 EtherCAT 状态机
```

Figure 3-2 EtherCAT State Machine 表 3-1 ESM 状态

Table 3-1 ESM States

|**State**|**Description**|**Actions**|
|---|---|---|
|Init|上电或硬件复位后的初始<br>状态。仅允许访问ESC的<br>基本寄存器（如ESC类<br>型、版本号）。<br>The initial state after power-<br>on or hardware reset. Only<br>allows access to basic ESC<br>registers (e.g., ESC type,<br>version number).|硬件上电后的起点。主站配置从站<br>地址、初始化邮箱通信通道和分布<br>式时钟（DC）参数。<br>The starting point after hardware<br>powers on. The master configures<br>slave addresses, initializes mailbox<br>communication channels, and<br>Distributed Clock (DC) parameters.|
|Pre-Operational|邮箱通信通道已建立，但|主站通过邮箱通信（如CoE）配置|

---

**PDF page 41**

|**State**|**Description**|**Actions**|
|---|---|---|
||过程数据通信（PDO）尚<br>未开启。<br>The mailbox communication<br>channel is established, but<br>process data communication<br>(PDO) is not yet active.|从站的设备参数，如设置伺服驱动<br>器的运行模式、比例增益等。这是<br>非实时参数配置的阶段。<br>The master configures slave device<br>parameters via mailbox<br>communication (e.g., CoE), such as<br>setting the servo drive's operation<br>mode, proportional gain, etc. This is<br>the stage for non-real-time parameter<br>configuration.|
|Safe-Operational|邮箱通信和过程数据通信<br>均已使能。从站会接收并<br>验证输入过程数据，但输<br>出过程数据（如驱动器的<br>扭矩指令）被锁定在安全<br>状态（如0）。<br>Both mailbox<br>communication and process<br>data communication are<br>enabled. The slave receives<br>and validates input process<br>data, but output process data<br>(e.g., torque command to the<br>drive) is locked to a safe<br>state (e.g., 0).|主站开始发送和接收过程数据，并<br>验证数据一致性。此状态用于在完<br>全运行前进行最终检查，确保通信<br>链路和逻辑正确。<br>The master starts sending and<br>receiving process data and verifies data<br>consistency. This state is used for final<br>checks before full operation, ensuring<br>the communication link and logic are<br>correct.|
|Operational|完全运行状态。所有通信|设备进入实时控制循环。这是系统|

---

**PDF page 42**

|**State**|**Description**|**Actions**|
|---|---|---|
||（邮箱和过程数据）正常<br>进行，从站根据接收到的<br>输出数据正常工作。<br>Full operational state. All<br>communication (mailbox<br>and process data) proceeds<br>normally, and the slave<br>operates based on the<br>received output data.|执行正常任务（如多轴同步运动）<br>的状态。<br>The device enters the real-time control<br>loop. This is the state where the system<br>performs normal tasks (e.g., multi-axis<br>synchronous motion).|
|Bootstrap|一种特殊状态，用于通过<br>FoE更新从站固件。<br>A special state used for<br>updating slave firmware via<br>FoE.|更新固件。<br>Firmware update.|

#### 3.3 邮箱通信（Mailbox）

#### Mailbox Communication

邮箱通信是 EtherCAT 系统中用于处理非实时、但要求可靠传输的数据通道。它与高速 循环的过程数据通道分离，专门用于设备配置、文件传输、诊断信息读取等不需要在每个通 信周期内都发生的任务。

Mailbox communication is a data channel in the EtherCAT system used for processing nonreal-time but reliably transmitted data. It is separated from the high-speed cyclic process data channel and is specifically used for tasks such as device configuration, file transfers, and reading diagnostic information that do not need to occur in every communication cycle.

##### 3.3.1 CoE（CANopen over EtherCAT）

---

**PDF page 43**

它将 CANopen 标准引入 EtherCAT，使用对象字典（一个结构化的参数列表）来管理所 有设备参数。通过 SDO（服务数据对象）进行随机、可靠的参数读写。

It introduces the CANopen standard to EtherCAT, using an object dictionary (a structured list of parameters) to manage all device parameters. It performs random, reliable parameter read and write operations via SDO (Service Data Object).

##### 3.3.2 FoE（File Access over EtherCAT）

FoE 协议提供了一个非常简单的基于 TCP/IP TFTP（简单文件传输协议）模型的文件传 输服务。

主要功能：用于在从站和主站之间进行文件的上传（Upload，从从站读取文件）和下载 （Download，向从站写入文件）。

The FoE protocol provides a very simple file transfer service based on the TCP/IP TFTP (Trivial File Transfer Protocol) model.

Main functions: It is used for uploading (reading files from slaves) and downloading (writing files to slaves) files between the master and slave stations.

##### 3.3.3 SoE（Servo Drive over EtherCAT）

SoE 是针对伺服驱动器的一种特定配置文件（Profile），它定义了伺服驱动器中与运动控 制相关的标准对象字典、参数和行为。SoE 并不是一个与 CoE 并列的独立协议，而是基于 CoE 之上的。它规定了伺服驱动器必须实现哪些 CoE 对象、这些对象的含义以及如何通过 PDO 映射循环交换运动控制数据（如目标位置、实际位置、控制字、状态字等）。

SoE（通常遵循 IEC 61800-7 标准）确保了不同制造商生产的伺服驱动器在 EtherCAT 网 络上具有互操作性，简化了系统集成。

SoE is a specific configuration profile for servo drives that defines the standard object dictionary, parameters, and behaviors related to motion control in servo drives. SoE is not an independent protocol on par with CoE but is based on CoE. It specifies which CoE objects must be implemented by the servo drive, the meanings of these objects, and how motion control data (such

---

**PDF page 44**

as target position, actual position, control word, status word, etc.) is exchanged through PDO mapping.

SoE (typically following the IEC 61800-7 standard) ensures interoperability of servo drives from different manufacturers on the EtherCAT network, simplifying system integration.

#### 3.4 过程数据（Process Data）与 FMMU/SM

#### Process Data and FMMU/SM

过程数据是 EtherCAT 实现高速实时控制的基石，其交换机制依赖于两个核心硬件单元： FMMU 和 SM。

Process data is the cornerstone of EtherCAT’s high-speed real-time control, and its exchange mechanism relies on two core hardware units: FMMU and SM.

过程数据（Process Data）：在每个通信周期（通常为几十微秒到几毫秒）内，主站与所 有从站之间循环交换的数据。这些数据直接映射到主站控制器的内存中，称为“过程映像区”。 <mark>特点是极</mark> 低的延迟和极高的确定性，数据在 EtherCAT 帧“飞驰”过每个从站时被实时读写。

Process Data: Data that is cyclically exchanged between the master and all slaves during each communication cycle (typically ranging from tens of microseconds to several milliseconds). This data is directly mapped into the master controller’s memory, referred to as the "process image area." It is characterized by extremely low latency and high determinism, with the data being read and written in real-time as the EtherCAT frame “flies” through each slave.

FMMU（现场总线内存管理单元）：FMMU 是位于每个从站 ESC 内部的硬件逻辑单元， 其核心作用是地址翻译。它将主站逻辑地址空间中的一段连续地址，映射到本从站物理内 存中的特定地址区域。网络配置阶段，主站为每个从站的 FMMU 进行编程。例如，主站可 以配置：“逻辑地址 0x1000-0x1003 映射到从站 1 的物理地址 0x1500（输出数据区）；逻辑 地址 0x1004-0x1007 映射到从站 2 的物理地址 0x1600（输入数据区）”。主站只需向一段连 续的逻辑地址读写数据，FMMU 硬件会自动将访问重定向到正确的从站。这使得主站可以 像访问本地内存一样访问网络上所有从站的 I/O 数据，极大地简化了应用程序开发。

SM（同步管理器，SyncManager）：SM 是位于每个从站 ESC 内部的硬件单元，负责管

---

**PDF page 45**

理对双端口内存（用于邮箱和过程数据）的访问同步，防止主站和从站应用控制器同时读写 同一块内存区域造成数据冲突，确保数据一致性。

FMMU (Fieldbus Memory Management Unit): The FMMU is a hardware logic unit inside each slave’s ESC, and its core function is address translation. It maps a continuous address space in the master’s logic address space to a specific physical address area in the slave’s local memory. During the network configuration stage, the master programs the FMMU for each slave. For example, the master may configure: "Logical address 0x1000-0x1003 maps to slave 1’s physical address 0x1500 (output data area); logical address 0x1004-0x1007 maps to slave 2’s physical address 0x1600 (input data area)." The master only needs to read and write data to a continuous logical address range, and the FMMU hardware automatically redirects the access to the correct slave. This allows the master to access I/O data of all slaves on the network as if accessing local memory, greatly simplifying application development.

SM (Sync Manager): SM is a hardware unit inside each slave ESC, responsible for managing the synchronized access to dual-port memory (used for mailbox and process data) to prevent data conflicts caused by simultaneous read and write operations by the master and slave application controllers. It ensures data consistency.

#### 3.5 分布式时钟（DC）模式与同步

#### Distributed Clock (DC) Mode and Synchronization

在从站中，应用程序通过基于分布式时钟单元的 SYNC0 事件实现同步，以确保所有现 场总线设备的时间一致性。主站与从站的周期时间配置均以网络中的首个从站为基准，该 从站使用 SYNC0 信号作为参考时钟。随后，系统利用此时钟对其他设备及控制器中的从站 时钟进行同步。

In the slaves, synchronization is achieved through the SYNC0 event based on the distributed clock unit, ensuring time consistency across all fieldbus devices. The cycle time configuration between the master and slaves is based on the first slave in the network, which uses the SYNC0 signal as the reference clock. The system then uses this clock to synchronize the slave clocks in other devices and controllers.

---

**PDF page 46**

![figure, page 46](communication-manual-v1.12-figures/p046-1.png)

```text
图 3-3 DC 模式时序图
```

Figure 3-3 DC Mode Timing Diagram

图 3-3 详细展示了分布式时钟（DC）同步模式的时序关系。其中，“Min distance SM/SYNC0”表示 SM2 信号到达与 DC 时钟间的最短时间间隔，若未满足该时间要求，将导 致输出延迟。“Output Calc and Copy time”指从检测到 AL 事件到达至从 ESC 中获取数据所 需的时间；“Output delay”则定义为应用程序执行输出操作所需的时间。另一方面，“Input delay”是指从站接收 SYNC0 信号与实际输入 SYNC0 信号之间的时间差；“Inputs Calc and Copy time”为将输入数据复制到 ESC 所需的时间。

所有从站均可配置最大 500 µs（最高对应 2 kHz）的输入延时。主站周期时间应设置为 该值的整数倍（例如 1×500 µs、2×500 µs、3×500 µs…n×500 µs）。

Figure 3-3 illustrates the timing relationship of the distributed clock (DC) synchronization mode in detail. "Min distance SM/SYNC0" indicates the minimum time interval between the SM2 signal and the DC clock. If this time requirement is not met, it will result in output delay. "Output Calc and Copy time" refers to the time required to get data from the slave ESC after detecting the AL event. "Output delay" defines the time needed for the application to execute the output operation. On the other hand, "Input delay" refers to the time difference between receiving the SYNC0 signal and the actual input SYNC0 signal. "Inputs Calc and Copy time" is the time required to copy input data to the ESC.

All slaves can configure the maximum input delay of 500 µs (up to 2 kHz). The master cycle time should be set as an integer multiple of this value (e.g., 1×500 µs, 2×500 µs, 3×500 µs...n×500 µs).

---

**PDF page 47**

### 四、运动控制

### Motion Control

#### 4.1 操作时序

#### Operating Timing

电源打开到伺服使能操作时序（T1>2s，T2=500ms，T3>500ms）。

Power-on to servo enable operation timing (T1>2s, T2=500ms, T3>500ms).

![figure, page 47](communication-manual-v1.12-figures/p047-1.png)

图 4-1 伺服使能操作时序

Figure 4-1 Servo Enable Operating Timing

从伺服使能到伺服下使能操作时序（T1=100ms，T2>100ms）。

From servo enable to servo disable operation timing (T1=100ms, T2>100ms).

---

**PDF page 48**

![figure, page 48](communication-manual-v1.12-figures/p048-1.png)

图 4-2 伺服下使能操作时序

Figure 4-2 Servo Disable Operating Timing

#### 4.2 控制环路

Control Loop

- 1）半闭环控制（默认）：电机端编码器负责位置/速度/电流环相关运算，负载端编码器 记录负载端绝对位置。

Semi-closed loop control (default): The motor-side encoder is responsible for position/velocity/current loop related calculations, while the load-side encoder records the absolute position of the load side.

---

**PDF page 49**

![figure, page 49](communication-manual-v1.12-figures/p049-1.png)

图 4-3 半闭环位置控制

Figure 4-3 Semi-closed-loop position control

- 2）全闭环位置控制：电机端编码器负责速度/电流环相关运算，负载端编码器负责位置 环运算。

Full-Closed-Loop Position Control: The motor-side encoder handles calculations for the speed and current loops, while the load-side encoder manages the position loop.

![figure, page 49](communication-manual-v1.12-figures/p049-2.png)

图 4-4 全闭环位置控制

Figure 4-4 Full closed-loop position control

#### 4.3 运行模式

#### Operating Modes

使用运行模式对象（0x6060）来设置所需的运行模式，使用运行模式显示对象（0x6061） 读取当前的运行模式。

Use the operating mode object (0x6060) to set the desired operating mode, and use the operating mode display object (0x6061) to read the current operating mode.

关于运行模式切换，目前支持在使能静止状态下切换运行模式。从其他运行模式切换至

---

**PDF page 50**

位置模式（PP、CSP）之前，需将实际位置 0x6064 的值 赋予目标位置 0x607A。

Regarding mode switching, it is currently supported to switch the operating mode while in the enabled stationary state. Before switching to position mode (PP, CSP) from other operating modes, the actual position at 0x6064 must be assigned to the target position at 0x607A.

表 4-1 运行模式

Table 4-1 Operating Modes

|**Mode**|**Abbr.**|**0x6060/6061**|**Characteristics**|
|---|---|---|---|
|轮廓位置模式<br>Profile Position Mode|PP|1|主站规划轮廓，驱动器本地执行<br>Master plans the profile, drive executes<br>locally.|
|轮廓速度模式<br>Profile VelocityMode|PV|3|主站设定速度轮廓<br>Master sets the velocity profile.|
|轮廓扭矩模式<br>Profile Torque Mode|PT|4|主站设定扭矩轮廓<br>Master sets the torqueprofile.|
|回零模式<br>HomingMode|HM|6|寻找机械原点<br>Search for mechanical homeposition.|
|循环同步位置模式<br>Cyclic Synchronous P<br>osition Mode|CSP|8|主站周期发送位置指令，同步性最高<br>Master cyclically sends position comman<br>ds;highest synchronization.|
|循环同步速度模式|||主站周期发送速度指令|
|Cyclic Synchronous V<br>elocityMode|CSV|9|Master cyclically sends velocity comman<br>ds.|
|循环同步电流模式|||主站周期发送扭矩指令|
|Cyclic Synchronous T<br>orque Mode|CST|10|Master cyclically sends torque command<br>s.|
|循环同步力矩模式<br>Cyclic Synchronous F<br>orce|CSF|13|主站周期性地发送目标传感器力矩指<br>令。<br>Master cyclically sends target sensor tor<br>que command.|

#### 4.4 状态机

#### State Machine

伺服驱动器采用基于 CANopen 协议的状态机（Finite State Automaton, FSA）来定义其

---

**PDF page 51**

工作状态及相应的伺服控制功能。主站通过向控制字（对象字典索引 0x6040）写入特定指 令序列，控制从站状态机的状态转换；从站则通过状态字（对象字典索引 0x6041）实时反 馈当前状态，以响应主站指令。图 4-4 展示了该状态机的完整状态切换流程，具体各状态的 详细说明可参考表 4-2。

The servo drive uses a state machine (Finite State Automaton, FSA) based on the CANopen protocol to define its operational states and corresponding servo control functions. The master controls the slave state machine’s state transitions by writing specific command sequences to the control word (Object Dictionary Index 0x6040); the slave then provides real-time feedback of the current state through the status word (Object Dictionary Index 0x6041) in response to the master’s instructions. Figure 4-4 shows the complete state transition process of this state machine, with a detailed description of each state in Table 4-2.

![figure, page 51](communication-manual-v1.12-figures/p051-1.png)

图 4-5 设备状态机

Figure 4-5 Device State Machine 表 4-2 状态字说明

Table 4-2 Status Word Description

|**State**<br>**Bit15~7**<br>**Bit6**<br>**Bit5**|**Bit4**|**Bit3**|**Bit2**|**Bit1**|**Bit0**|**Description**|
|---|---|---|---|---|---|---|

---

**PDF page 52**

|初始化<br>Initialization|xxxx<br>xxxx|0|0|x|0|0|0|0|驱动功能已禁<br>用。<br>Drive function is<br>disabled.|
|---|---|---|---|---|---|---|---|---|---|
|伺服无故障<br>Servo No Fault|xxxx<br>xxxx|1|0|x|0|0|0|0|初始化完成，驱<br>动器参数可修<br>改，驱动功能已<br>禁用。<br>Initialization<br>complete. Drive<br>parameters can be<br>modified. Drive<br>function is<br>disabled.|
|伺服准备好<br>Servo Ready|xxxx<br>xxxx|0|1|x|0|0|0|1|驱动器参数可修<br>改，驱动功能已<br>禁用。<br>Drive parameters<br>can be modified.<br>Drive function is<br>disabled.|
|等待打开伺服<br>使能<br>Wait for Servo<br>Enable|xxxx<br>xxxx|0|1|x|0|0|1|1|驱动功能已禁<br>用，驱动器等待<br>打开伺服使能，<br>电流偏置校准完<br>成。<br>Drive function|

---

**PDF page 53**

||||||||||disabled. Drive is<br>waiting for servo<br>enable. Current<br>bias calibration is<br>complete.|
|---|---|---|---|---|---|---|---|---|---|
|伺服运行<br>Servo Operation|xxxx<br>xxxx|0|1|x|0|1|1|1|未检测到故障。<br>启用驱动功能，<br>电机使能。<br>No fault detected.<br>Drive function<br>enabled. Motor<br>enabled.|
|快速停机<br>Quick Stop|xxxx<br>xxxx|0|0|x|0|1|1|1|正在执行快速停<br>机功能，启用驱<br>动功能，电机使<br>能。<br>Quick stop function<br>is active. Drive<br>function enabled.<br>Motor enabled.|
|故障反应<br>Fault Reaction|xxxx<br>xxxx|0|0|x|1|1|1|1|驱动器出现故<br>障，正在执行故<br>障停机过程。<br>A fault has<br>occurred in the<br>drive. The fault<br>stop process is|

---

**PDF page 54**

![figure, page 54](communication-manual-v1.12-figures/p054-1.png)

```text
being executed.
驱动器出现故
障，驱动器参数
可能已修改，驱
动功能已禁用。
A fault has
故障 xxxx  occurred in the
0  0  x  1  0  0  0
Fault  xxxx  drive. Drive
parameters might
have been
modified. Drive
function is
disabled.
说明：
Notes:
Bit 4：Bit 4=1  表示母线电压正常。如果电压欠压或电压过高，不能从 Switched on  转换到
Operation enabled。
Bit 4=1 indicates the DC bus voltage is normal. If the voltage is under-voltage or over-voltage,
transition from 'Switched on' to 'Operation enabled' is not possible.
Bit 7：如果状态字的 Bit 7（警告）为 1，则表示存在警告事件。警告不是错误或故障，状
态机的状态不会改变。
If Bit 7 (Warning) of the Status Word is 1, it indicates a warning event exists. A warning is not an
error or fault and does not change the state machine's state.
Bit 9：如果设置了 Bit 9，设备执行现场总线命令。如果 Bit 9  被重置，则设备将通过不同
的接口进行控制。 在这种情况下，仍然可以通过现场总线读取或写入参数。
If Bit 9 is set, the device executes fieldbus commands. If Bit 9 is reset, the device is controlled via a
different interface. Parameters can still be read or written via the fieldbus in this case.
```

---

**PDF page 55**

Bit 10：到达目标：

1) 当状态字 Bit 10 置为 1 时，表示电机到达预设值。 2) 在运行模式修改时，Bit 10 置为 1。 Target Reached:

1) When Status Word Bit 10 is set to 1, it indicates the motor has reached the setpoint. 2) Bit 10 is also set to 1 when the operation mode is changed. Bit 12~15：详见 4.5 章节。 See Section 4.5 for details.

#### 4.5 控制字与状态字

Control Word and Status Word

##### 4.5.1 控制字

Control Word

控制字是一个 16 位的整数，其标准对象字典索引为 0x6040。控制字的核心作用是控 制驱动器的状态机转换。驱动器的运行遵循一个明确的状态机（例如 DS402 规范中定义的 状态机），主站需要通过发送特定的控制字序列来引导驱动器从一个状态切换到另一个状 态。

The control word is a 16-bit integer with the standard object dictionary index of 0x6040. The core function of the control word is to control the state machine transitions of the drive. The operation of the drive follows a defined state machine (such as the state machine defined in the DS402 specification), and the master needs to send a specific control word sequence to guide the drive from one state to another.

表 4-3 控制字

Table 4-3 Control Word

|**Bit**|**Name**|**Description**|
|---|---|---|
|0|伺服使能|1-有效, 0-无效|
||Servo enabled|1 - Valid, 0 - Invalid|

---

**PDF page 56**

|1|接通主回路电<br>Main circuit powered on|1-有效, 0-无效<br>1 - Valid, 0 - Invalid|
|---|---|---|
|2|快速停机<br>Quick stop|0-有效, 1-无效<br>0 - Valid, 1 - Invalid|
|3|伺服运行<br>Servo operation|1-有效, 0-无效<br>1 - Valid, 0 - Invalid|
|4~6|特定运行模式<br>Operation mode specific|与各伺服运行模式相关<br>Mode dependent|
|7|故障复位<br>Fault reset|Bit7：上升沿有效<br>Active on rising edge|
|8|停止<br>Halt|0：默认值(Default value 0)<br>1：使用停止选项代码（0x605D）停止移动<br>(Stop movement using halt option code 0x605D)|
|9|特定运行模式<br>Operation mode specific|与各伺服运行模式相关<br>Related to each servo operation mode|
|10|保留<br>Reserved|未定义<br>Undefined|
|11~15|厂家自定义<br>Manufacturer specific|厂家设定<br>Defined by manufacturer|

表 4-4 运行模式控制字

Table 4-4 Control Word by Operation Mode

|**Operation**<br>**mode**|**Bit4**|**Bit5**|**Bit6**|**Bit8**|**Bit9**|**Bit11~ Bit15**|
|---|---|---|---|---|---|---|
|PP|newset-<br>point|change set<br>immediately|0:absolute<br>1: relative|Halt|reserved|reserved|
|PV|reserved|reserved|reserved|Halt|reserved|reserved|
|PT|reserved|reserved|reserved|Halt|reserved|reserved|
|CSP|reserved|reserved|reserved|Halt|reserved|reserved|

---

**PDF page 57**

|CSV|reserved|reserved|reserved|Halt|reserved|reserved|
|---|---|---|---|---|---|---|
|CST|reserved|reserved|reserved|Halt|reserved|reserved|
|CSF|reserved|reserved|reserved|Halt|reserved|reserved|
|HM|reserved|reserved|reserved|Halt|reserved|reserved|
|IP|Activate|reserved|reserved|Halt|reserved|reserved|

##### 4.5.2 状态字

Status Word

表 4-5 状态字

Table 4-5 Status Word

|**Bits**|**Name**|**Description**|
|---|---|---|
|0|准备打开伺服使能<br>Ready to switch on|1-有效，0-无效<br>1-valid，0-invalid|
|1|伺服使能<br>Switched on|1-有效，0-无效<br>1-valid，0-invalid|
|2|伺服运行<br>Operation enabled|1-有效，0-无效<br>1-valid，0-invalid|
|3|故障|1-有效，0-无效|
||Fault|1-valid，0-invalid|
|4|接通主回路电|1-有效，0-无效|
||Voltage enabled|1-valid，0-invalid|
|5|快速停机|0-有效，1-无效|
||Quick stop|0-valid，1-invalid|
|6|伺服无故障<br>Switch on disabled|1-有效，0-无效<br>1-valid，0-invalid|
|7|警告|1-有效，0-无效|
||Warning|1-valid，0-invalid|
|8|厂家自定义|零速度状态|

---

**PDF page 58**

||Manufacturer-specific|Zero speed state|
|---|---|---|
|9|远程控制|1-有效（默认），0-无效|
||Remote|1-valid(Defaulted)，0-invalid|
|10|目标到达|1-有效，0-无效|
||Target reach|1-valid，0-invalid|
|11|软件内部位置超限|1-有效，0-无效|
||Internal limit active|1-valid，0-invalid|
|12|特定的运行模式<br>Operation mode specific|与各伺服运行模式相关<br>Related to each servo operation mode|
|13|跟随错误|1-有效，0-无效|
||Follow the wrong path|1-valid，0-invalid|
|1415|厂家自定义|未定义|
|~|Manufacturer-specific|No define|

###### 表 4-6 运行模式状态字

Table 4-6 Status Word by Operation Mode

|**Mode**|**Bit8**|**Bit10**|**Bit12**|**Bit13**|
|---|---|---|---|---|
|PP|Zero speed status|Target<br>reached|New set-point<br>capability|Following error|
|PV|Zero speed status|Target<br>reached|Reserved|Reserved|
|PT|Zero speed status|Target<br>reached|Reserved|Reserved|
|CSP|Zero speed status|Reserved|Set-point acknowledge|Following error|
|CSV|Zero speed status|Reserved|Set-point acknowledge|Following error|
|CST|Zero speed status|Reserved|Set-point acknowledge|Reserved|
|CSF|Zero speed status|Reserved|Set-point acknowledge|Reserved|
|HM|Reserved|Reserved|Reserved|Reserved|

---

**PDF page 59**

|IP<br>Reserved|Reserved|Reserved<br>Reserved|
|---|---|---|

#### 4.6 循环同步操作模式

#### Cyclic Synchronous Operation Mode

循环同步操作模式是高性能伺服驱动器中用于实现精确同步运动控制的一组高级模式。 这些模式严格依赖于网络通信系统的同步时钟（由周期性的同步报文，如 CANopen 中的 SYNC 或 EtherCAT 中的 SYNC 信号，来维持）。所有参与同步网络的设备共享一个统一的 时间基准，使得控制周期在驱动器间精确对齐，从而实现多轴之间严格的相位同步和低抖 动控制。

Cyclic synchronous operation modes are a set of advanced modes used in high-performance servo drives to achieve precise synchronized motion control. These modes rely strictly on the synchronized clock of the network communication system, which is maintained by periodic synchronization messages, such as SYNC signals in CANopen or EtherCAT. All devices participating in the synchronization network share a unified time reference, ensuring that control cycles are accurately aligned among drives, thereby achieving strict phase synchronization and low jitter control between multiple axes.

该类模式的核心特征是：控制器在每个预设的循环周期内，向驱动器发送新的设定值（目 标位置、速度或扭矩），同时驱动器在同一个周期内反馈实际值（实际位置、速度等）。这种 确定性通信机制为复杂的多轴协调应用奠定了基础。

The core feature of these modes is that the controller sends new set values (target position, speed, or torque) to the drive during each preset cycle, while the drive simultaneously provides feedback of the actual values (actual position, speed, etc.) within the same cycle. This deterministic communication mechanism lays the foundation for complex multi-axis coordinated applications.

##### 4.6.1 循环同步位置模式(CSP)

Cyclic Synchronous Position Mode (CSP)

---

**PDF page 60**

将对象字典 0x6060 的值设置为 8，即可使关节模组运行于循环同步位置模式。

Set the value of Object Dictionary 0x6060 to 8 to enable the joint module to operate in Cyclic Synchronous Position Mode (CSP).

在此模式下，主站控制器承担轨迹规划功能，并于每个 EtherCAT/CAN 通信周期将目标 位置指令发送至关节模组；关节则根据接收到的指令，在内部完成位置、速度与扭矩的三闭 环控制。

In this mode, the master controller takes on the trajectory planning function and sends target position instructions to the joint module during each EtherCAT/CAN communication cycle. The joint module then completes position, speed, and torque three-loop control internally based on the received instructions.

如图 4-4 所示，驱动器控制功能的输入包括由控制器提供的目标位置，以及可选的速度 前馈和扭矩前馈量，后者用于改善系统响应。位置限制功能可有效防止越位。目标位置被视 为绝对位置。实际位置值作为强制数据反馈至控制器，实际速度与实际扭矩值则为可选反 馈项。位置跟踪误差可作为附加监控参数使用。

As shown in Figure 4-4, the input to the drive control function includes the target position provided by the controller, as well as optional speed feedforward and torque feedforward, which are used to improve system response. The position limit function effectively prevents overshoot. The target position is treated as an absolute position. The actual position is forced feedback to the controller, while the actual speed and actual torque values are optional feedback items. Position tracking error can be used as an additional monitoring parameter.

---

**PDF page 61**

![figure, page 61](communication-manual-v1.12-figures/p061-1.png)

图 4-6 CSP 模式功能

Figure 4-6 CSP Mode Features

CSP 模式相关的对象字典如下表所示：

Object Dictionary for CSP (Cyclic Synchronous Position) Mode：

表 4-7 CSP 模式相关字典

Table 4-7 CSP Mode Related Dictionary

|**Index**|**S u b**<br>**-**<br>**Index**|<br>**Name**|**Unit**|**Data**<br>**type**|**Access**|**PDO**<br>**mapping**|
|---|---|---|---|---|---|---|
|0x603F|00h|Error Code|-|UINT|RO|TxPDO|
|0x6040|00h|Control word|-|UINT|RW|RxPDO|
|0x6041|00h|Status word|-|UINT|RO|TxPDO|
|0x6060|00h|Modes of operation|-|INT|RW|RxPDO|
|0x6061|00h|Modes of operation display|-|INT|RO|TxPDO|
|0x6062|00h|Position demand value|plus|INT|RO|NO|
|0x6064|00h|Position actual value|plus|INT|RO|TxPDO|

---

**PDF page 62**

|0x6065|00h|Following error window|plus|UINT|RW|NO|
|---|---|---|---|---|---|---|
|0x6067|00h|Position window|plus|UINT|RW|NO|
|0x6068|00h|Position window time|ms|UINT|RW|NO|
|0x6081|00h|Profile velocity|plus/s|UINT|RW|TxPDO|
|0x6083|00h|Profile acceleration|plus/s²|UINT|RW|TxPDO|
|0x6084|00h|Profile deceleration|plus/s²|UINT|RW|TxPDO|
|0x607A|00h|Target position|plus|INT|RW|RxPDO|
|0607D|01h|Software position limit:<br>Min position limit|plus|INT|RW|NO|
|x|02h|Software position limit:<br>Max position limit|plus|INT|RW|NO|
|0x60F4|00h|Following error actualvalue|plus|INT|RO|TxPDO|

基本操作步骤：

Basic Operational Steps:

- ① 设定模式为 8（0x6060=8），循环同步位置模式；

Set the operation mode to 8 (0x6060=8), Cyclic Synchronous Position mode.

- ② 读取实际位置 0x6064，设置目标位置 0x607A 等于当前实际位置值；

Read the actual position (0x6064) and set the target position (0x607A) equal to the current actual position value.

- ③ 设置控制命令 0x6040（0x06-0x07-0x0F），伺服进入使能状态；

   - Set the Control Word (0x6040) with the specific sequence (0x06 -> 0x07 -> 0x0F) to transition the servo drive into the enabled state.

- ④ 主站控制器将规划好的目标位置点通过 0x607A 这个对象字典周期性地发送给关 节模组。

The master controller cyclically sends the planned target position points to the joint module via object 0x607A.

表 4-8 CSP 状态字相关位

Table 4-8 CSP Status Word Related Bits

---

**PDF page 63**

|状态字定义<br>**Status Word Bit**|描述<br>**Description**|
|---|---|
|Bit10|目标到达：<br>指示电机是否已达到目标位置（0=未达到目标位置，1=达到目标位<br>置）<br>Target Reached:<br>Indicates whether the motor has reached the target position (0= Not<br>reached, 1= Reached).|
|Bit11|内部限制生效：<br>指示软件限制是否生效（最大电机速度0x6080限制速度需求值<br>0x606B和轮廓速度0x6081，软件位置限制值0x607D限制位置需求<br>值0x6062）<br>Internal Limit Active:<br>Indicates whether software limits are active (e.g., Max motor speed 0x6080<br>limits velocity demand 0x606B and profile velocity 0x6081; software<br>position limit 0x607D limits position demand 0x6062).|
|Bit12|目标位置确认：<br>0：驱动器准备就绪，可接收新的目标位置指令。<br>1：驱动器已接收并开始处理新指令。<br>Set-point Acknowledge:<br>0: Drive is ready to accept a new target position command.<br>1: Drive has accepted and started processing a new command.|
|Bit13~15|保留<br>Reserved|

##### 4.6.2 循环同步速度模式(CSV)

##### Cyclic Synchronous Velocity Mode (CSV)

将对象字典 0x6060 的值设为 9，即可激活关节模组的循环同步速度模式。

---

**PDF page 64**

Set the value of object dictionary 0x6060 to 9 to activate the Cyclic Synchronous Velocity mode in the joint module.

在此模式下，主站控制器负责进行速度轨迹规划，并周期性地发送目标速度指令；关节 模组则接收指令，并执行内部的速度环与扭矩环控制。此外，还可通过速度前馈和扭矩前馈 来优化动态控制效果。需要注意的是，轮廓加速度与轮廓减速度参数仅在停止或快速停止 功能被激活时才会起作用。

In this mode, the master controller is responsible for velocity trajectory planning and cyclically sends the target velocity command; the joint module receives the command and executes internal velocity loop and torque loop control. Furthermore, velocity feedforward and torque feedforward can be used to optimize dynamic control performance. Note that the Profile Acceleration and Profile

Deceleration parameters only take effect when the Halt or Quick Stop function is activated.

![figure, page 64](communication-manual-v1.12-figures/p064-1.png)

图 4-7 CSV 模式功能

Figure 4-7 CSV Mode Functionality

CSV 相关的对象字典如下表所示：

The object dictionaries related to CSV mode are shown in the table below:

表 4-9 CSV 模式相关字典

Table 4-9 CSV Mode Related Object Dictionary

|**Index**|**Sub**<br>**-**<br>**Index**|**Name**|**Unit**|**Data**<br>**type**|**Access**|**PDO**<br>**mapping**|
|---|---|---|---|---|---|---|

---

**PDF page 65**

|0x603F|00h|Error Code|-|UINT|RO|TxPDO|
|---|---|---|---|---|---|---|
|0x6040|00h|Control word|-|UINT|RW|RxPDO|
|0x6041|00h|Status word|-|UINT|RO|TxPDO|
|0x6060|00h|Modes of operation|-|INT|RW|RxPDO|
|0x6061|00h|Modes of operation<br>display|-|INT|RO|TxPDO|
|0x606C|00h|Velocity actual value|plus/s|INT|RW|RxPDO|
|0x6078|00h|Current actual value|per thousand<br>of rated current|INT|RO|TxPDO|
|0607D|01h|Software position limit:<br>Min position limit|plus|INT|RW|NO|
|x|02h|Software position limit:<br>Max position limit|plus|INT|RW|NO|
|0x607F|00h|Max profile velocity|plus/s|UINT|RW|RxPDO|
|0x60FF|00h|Target velocity|plus/s|INT|RW|RxPDO|

基本操作步骤：

Basic Operational Steps:

- 1 设定模式为 9（0x6060=9），循环同步速度模式；

Set the operation mode to 9 (0x6060=9), Cyclic Synchronous Velocity mode.

- 2 设置控制命令 0x6040（0x06-0x07-0x0F），伺服进入使能状态；

Set the Control Word (0x6040) with the specific sequence (0x06 -> 0x07 -> 0x0F) to transition the servo drive into the enabled state.

- 3 设置目标速度 0x60FF。

Set the Target Velocity (0x60FF).

表 4-10 CSV 状态字相关位

Table 4-10 CSV Status Word Related Bits

|状态字定义|描述|
|---|---|
|**Status Word Bit**|**Description**|

---

**PDF page 66**

|Bit10|目标到达：<br>实际速度在“速度窗口时间”内持续保持在（目标速度±速度窗口）的<br>范围内。（0：未到达，1：已到达）<br>Target Reached:<br>The actual velocity remains within (Target Velocity ± Velocity Window) for<br>the duration of the "velocity window time" (0: Not reached, 1: Reached).|
|---|---|
|Bit11|内部限制生效：<br>指示软件限制是否生效（最大电机速度0x6080限制速度需求值<br>0x60FF和速度偏移量0x60B1）<br>Internal Limit Active:<br>Indicates whether software limits are active (e.g., Max motor speed 0x6080<br>limits velocity demand 0x60FF and velocity offset 0x60B1).|
|Bit12|目标速度确认：<br>0：驱动器准备就绪，可接收新的目标速度指令。<br>1：驱动器已接收并开始处理新指令。<br>Set-point Acknowledge:<br>0: Drive is ready to accept a new target velocity command.<br>1: Drive has accepted and started processing a new command.|
|Bit13~15|保留<br>Reserved|

##### 4.6.3 循环同步电流模式(CST)

Cyclic Synchronous Torque Mode (CST)

将对象字典 0x6060 的值设为 10，即可使关节模组运行于循环同步电流模式。

Set the value of Object Dictionary 0x6060 to 10 to enable the joint module to operate in Cyclic Synchronous Torque Mode (CST).

在此模式下，主站控制器负责生成目标扭矩指令，而伺服驱动器则接收并执行该指令。

---

**PDF page 67**

主站在每个通信周期发送的 PDO 报文中，包含目标扭矩和控制字。扭矩偏移值可作为前 馈量输入，以提升系统动态响应。

In this mode, the master controller is responsible for generating target torque commands, while the servo drive receives and executes those commands. Each PDO message sent by the master in every communication cycle contains the target torque and control word. Torque offset values can be used as feedforward inputs to improve the system's dynamic response.

![figure, page 67](communication-manual-v1.12-figures/p067-1.png)

图 4-8 CST 模式功能

Figure 4-8 CST Mode Features

相关的对象字典如下表所示：

The related object dictionary is shown in the following table:

表 4-11 CST 模式相关字典

Table 4-11 CST Mode Related Dictionary

|**Index**|**Sub**<br>**-**<br>**Index**|**Name**|**Unit**|**Data**<br>**type**|**Access**|**PDO**<br>**mapping**|
|---|---|---|---|---|---|---|
|0x603F|00h|Error Code|-|UINT|RO|TxPDO|
|0x6040|00h|Control word|-|UINT|RW|RxPDO|
|0x6041|00h|Status word|-|UINT|RO|TxPDO|
|0x6060|00h|Modes of operation|-|INT|RW|RxPDO|
|0x6061|00h|Modes of operation|-|INT|RO|TxPDO|

---

**PDF page 68**

|||display|||||
|---|---|---|---|---|---|---|
|0x6071|00h|Target torque|per thousand of<br>rated current|INT|RW|RxPDO|
|0x6072|00h|Max torque|per thousand of<br>rated current|UINT|RW|NO|
|0x6073|00h|Max current|per thousand of<br>rated current|INT|RW|NO|
|0x6074|00h|Torque demand<br>value|per thousand of<br>rated current|INT|RO|NO|
|0x6075|00h|Motor rated current|mA|UINT|RW|NO|
|0x6076|00h|Motor rated torque|mNm|UINT|RW|NO|
|0x6077|00h|Motor actual torque|per thousand of<br>rated current|INT|RO|TxPDO|
|0x6078|00h|Motor actual current|per thousand of<br>rated current|INT|RO|TxPDO|
|0x6087|00h|Torque slop|per thousand of<br>rated current|UINT|RW|NO|
|0x60B2|00h|Torque offset|per thousand of<br>rated current|INT|RW|RxPDO|
|0x60E0|00h|Positive torque limit<br>value|mA|UINT|RW|RxPDO|
|0x60E0|00h|Negative torque<br>limit value|mA|UINT|RW|RxPDO|

基本操作步骤：

Basic Operational Steps:

4 设定模式为 10（0x6060=10），循环同步电流模式；

Set the operation mode to 10 (0x6060=10), Cyclic Synchronous Torque mode.

---

**PDF page 69**

- 5 设定目标扭矩，0x6071 =0。由于扭矩模式下，一旦使能，伺服目标扭矩即作用，因此先 设定为 0，以确保安全；

Set the target torque, 0x6071 = 0. Since in torque mode the target torque takes effect immediately upon enable, setting it to 0 first ensures safety.

- 6 设置控制命令 0x6040（0x06-0x07-0x0F），伺服进入使能状态；

Set the Control Word 0x6040 (0x06 -> 0x07 -> 0x0F) to transition the servo into the enabled state.

- 7 设置目标扭矩 0x6071。

Set the Target Torque 0x6071.

表 4-12 CST 状态字相关位

Table 4-12 CST Status Word Related Bits

|状态字定义<br>**Status Word Bit**|描述<br>**Description**|
|---|---|
|Bit10|目标到达：<br>实际扭矩在“扭矩窗口时间”内持续保持在（目标扭矩±扭矩窗口）的<br>范围内。（0：未到达，1：已到达）<br>Target Reached:<br>The actual torque remains within (Target Torque ± Torque Window) for the<br>duration of the "torque window time" (0: Not reached, 1: Reached).|
|Bit11|内部限制生效：<br>指示软件限制是否生效（最大电机扭矩0x6072限制扭矩需求值<br>0x6071和扭矩偏移0x60B2）<br>Internal Limit Active:<br>Indicates whether software limits are active (Max motor torque 0x6072<br>limits torque demand value 0x6071 and torque offset 0x60B2).|
|Bit12|目标扭矩被忽略：<br>0：驱动器准备就绪，可接收新的目标扭矩指令。<br>1：驱动器已接收并开始处理新指令。|

---

**PDF page 70**

||Set-point Acknowledge:|
|---|---|
||0: Drive is ready to accept a new target torque command.|
||1: Drive has accepted and started processing a new command.|
|Bit13~15|保留<br>Reserved|

##### 4.6.4 循环同步力控模式(*力控关节特有）

Cyclic Synchronous Cyclic Force Control Mode (CSF)*Unique to force-controlled joints

将对象字典 0x6060 的值设为 13，即可使关节模组运行于循环同步力控模式。

Set the value of Object Dictionary 0x6060 to 13 to enable the joint module to operate in Cyclic Synchronous T Cyclic Force Control Mode (CSF).

在此模式下，主站控制器负责生成目标力矩指令，而伺服驱动器则接收并执行该指令。 主站在每个通信周期发送的 PDO 报文中，包含目标力矩和控制字。力矩偏移值可作为前 馈量输入，以提升系统动态响应。

In this mode, the master controller is responsible for generating target torque commands, while the servo drive receives and executes those commands. Each PDO message sent by the master in every communication cycle contains the target torque and control word. Torque offset values can be used as feedforward inputs to improve the system's dynamic response.

---

**PDF page 71**

![figure, page 71](communication-manual-v1.12-figures/p071-1.png)

图 4-9 CSF 模式功能

Figure 4-9 CSF Mode Features

相关的对象字典如下表所示：

The related object dictionary is shown in the following table:

表 4-11 CSF 模式相关字典

Table 4-11 CSF Mode Related Dictionary

|**Index**|**Sub**<br>**-**<br>**Index**|**Name**|**Unit**|**Data type**|**Access**|**PDO**<br>**mapping**|
|---|---|---|---|---|---|---|
|0x27BD|00h|Torque Value|Nm|DINT(32)|RO|TxPDO|
|0x240D|00h|Torque Mode|RPM|DINT(32)|RW|RxPDO|
|||Velocity Limit|||||
|0x603F|00h|Error Code|-|UINT(16)|RO|TxPDO|
|0x6040|00h|Control word|-|UINT(16)|RW|RxPDO|
|0x6041|00h|Status word|-|UINT(16)|RO|TxPDO|
|0x6060|00h|Modes of<br>operation|-|SINT(8)|RW|RxPDO|
|0x6061|00h|Modes of<br>operation display|-|SINT(8)|RO|TxPDO|

---

**PDF page 72**

|0x6071|00h|Target torque|per thousand of<br>Rated Torque|INT(16)|RW|RxPDO|
|---|---|---|---|---|---|---|
|0x6072|00h|Max torque|per thousand of<br>Rated Torque|UINT(16)|RW|NO|
|0x6074|00h|Torque demand<br>value|per thousand of<br>Rated Torque|INT(16)|RO|NO|
|0x6075|00h|Motor rated<br>current|mA|UDINT(32)|RW|NO|
|0x6076|00h|Motor rated torque|mNm|UDINT(32)|RW|NO|
|0x6077|00h|Motor actual<br>torque|per thousand of<br>rated current|INT(16)|RO|TxPDO|
|0x6078|00h|Motor actual<br>current|per thousand of<br>rated current|INT(16)|RO|TxPDO|
|0x6087|00h|Torque slop|per thousand of<br>rated current|UDINT(32)|RW|NO|
|0x60B2|00h|Torque offset|per thousand of<br>rated current|INT(16)|RW|RxPDO|
|0x60E0|00h|Positive torque<br>limit value|mA|UINT(16)|RW|RxPDO|
|0x60E1|00h|Negative torque<br>limit value|mA|UINT(16)|RW|RxPDO|

基本操作步骤：

Basic Operational Steps:

- 1.设定模式为 13（0x6060=13），循环同步力控模式；

- 1.Set the operation mode to 13 (0x6060 = 13), which corresponds to the Cyclic Synchronous

- Torque Control mode.

- 2.设定目标扭矩，0x6071 =0。由于扭矩模式下，一旦使能，伺服目标扭矩即作用，因此先

---

**PDF page 73**

设定为 0，以确保安全；

2. Set the target torque to 0 by writing 0 to object 0x6071. In torque control mode, the servo applies the target torque immediately upon enabling, so it must be preset to 0 to ensure operational safety.

3.力控传感器反馈输出端的实际扭矩=0x27BD（单位 Nm）,确认下在空载状态下， 27BD=0,如不为 0，可通过 0x2452（力矩偏移量）输入当前力矩反馈值进行清零；

3. The actual torque fed back by the torque sensor at the output end corresponds to object 0x27BD (unit: Nm). Verify that the value of 0x27BD is 0 under no-load conditions; if it is not zero, input the current torque feedback value into object 0x2452 (Torque Offset) to perform zero calibration.

4.设置控制命令 0x6040（0x06-0x07-0x0F），伺服进入使能状态；

4. Send the control command sequence to object 0x6040 (0x06 → 0x07 → 0x0F) to transition the servo drive into the enabled state.

5.控制器下发目标扭矩=0x6071(目标力矩)/1000*0x2087(模组额定扭矩，单位 Nm)，设置限 速指令 0x240D,单位为 RPM。

5. The controller issues the target torque command, calculated as: Target Torque = 0x6071 (Target Torque Value) / 1000 × 0x2087 (Module Rated Torque, unit: Nm). Additionally, set the speed limit command via object 0x240D (unit: RPM).

6.力控传感器反馈输出端的实际扭矩=0x27BD（单位 Nm），模组反馈的电机实际扭矩 =0x6077（实际力矩值）/1000*0x6076(电机额定力矩)；

6. Monitor the torque feedback values: the actual torque fed back by the torque sensor at the output end is read from object 0x27BD (unit: Nm); the actual motor torque fed back by the module is calculated as: Actual Motor Torque = 0x6077 (Torque Actual Value) / 1000 × 0x6076 (Motor Rated Torque).

表 4-12 CST 状态字相关位

Table 4-12 CST Status Word Related Bits

---

**PDF page 74**

|状态字定义<br>**Status Word Bit**|描述<br>**Description**|
|---|---|
|Bit10|目标到达：<br>实际扭矩在“扭矩窗口时间”内持续保持在（目标扭矩±扭矩窗口）的<br>范围内。（0：未到达，1：已到达）<br>Target Reached:<br>The actual torque remains within (Target Torque ± Torque Window) for the<br>duration of the "torque window time" (0: Not reached, 1: Reached).|
|Bit11|内部限制生效：<br>指示软件限制是否生效（最大电机扭矩0x6072限制扭矩需求值<br>0x6071和扭矩偏移0x60B2）<br>Internal Limit Active:<br>Indicates whether software limits are active (Max motor torque 0x6072<br>limits torque demand value 0x6071 and torque offset 0x60B2).|
|Bit12|目标扭矩被忽略：<br>0：驱动器准备就绪，可接收新的目标扭矩指令。<br>1：驱动器已接收并开始处理新指令。<br>Set-point Acknowledge:<br>0: Drive is ready to accept a new target torque command.<br>1: Drive has accepted and started processing a new command.|
|Bit13~15|保留<br>Reserved|

#### 4.7 轮廓操作模式

#### Profile Operation Mode

轮廓操作模式是一组基于“目标点”的运动控制模式。与循环同步模式需要实时发送设 定值不同，在该类模式下，主站控制器通过对象字典设定目标位置、目标速度或目标扭 矩，以及相关的轮廓参数（如加速度、减速度等），然后通过控制字触发运动。驱动器在

---

**PDF page 75**

接收到触发信号后，将自动、独立地完成整个点到点的运动轮廓。这种模式降低了对通信 实时性的要求，简化了上位机的控制逻辑。

Profile operation modes are a set of motion control modes based on "target points". Unlike cyclic synchronous modes that require real-time set values to be sent, in these modes, the master controller sets the target position, target speed, or target torque, along with related profile parameters (such as acceleration, deceleration, etc.) through the object dictionary, and then triggers the movement through a control word. Once the drive receives the trigger signal, it will independently complete the entire point-to-point motion profile. This mode reduces the real-time communication requirements and simplifies the control logic of the upper-level machine.

##### 4.7.1 轮廓位置模式(PP)

Profile Position Mode (PP)

将对象字典 0x6060 的值设为 1，即可使关节模组运行于轮廓位置模式。

Set the value of Object Dictionary 0x6060 to 1 to enable the joint module to operate in Profile Position Mode (PP).

该模式下，主站控制器设定目标位置与轮廓参数，而驱动器则自主规划并执行完整的点 到点运动轨迹，无需控制器进行实时插补。

In this mode, the master controller sets the target position and profile parameters, while the drive autonomously plans and executes the full point-to-point motion trajectory without requiring real-time interpolation from the controller.

---

**PDF page 76**

![figure, page 76](communication-manual-v1.12-figures/p076-1.png)

```text
图 4-10 PP 模式功能
```

Figure 4-10 PP Mode Features

PP 模式相关的对象字典如下表所示：

The object dictionary related to the PP mode is shown in the table below:

表 4-13 PP 模式相关字典

Table 4-13 PP Mode Related Dictionary

|**Index**|**Sub**<br>**-**<br>**Index**|**Name**|**Unit**|**Data**<br>**type**|**Access**|**PDO**<br>**mapping**|
|---|---|---|---|---|---|---|
|0x603F|00h|Error Code|-|UINT|RO|TxPDO|
|0x6040|00h|Control word|-|UINT|RW|RxPDO|
|0x6041|00h|Status word|-|UINT|RO|TxPDO|
|0x6060|00h|Modes of operation|-|INT|RW|RxPDO|
|0x6061|00h|Modes of operation display|-|INT|RO|TxPDO|
|0x6062|00h|Position demand value|plus|INT|RO|NO|

---

**PDF page 77**

|0x6064|00h|Position actual value|plus|INT|RO|TxPDO|
|---|---|---|---|---|---|---|
|0x6065|00h|Following error window|plus|UINT|RW|NO|
|0x6067|00h|Position window|plus|UINT|RW|NO|
|0x6068|00h|Position window time|ms|UINT|RW|NO|
|0x6081|00h|Profile velocity|plus/s|UINT|RW|TxPDO|
|0x6083|00h|Profile acceleration|plus/s²|UINT|RW|TxPDO|
|0x6084|00h|Profile deceleration|plus/s²|UINT|RW|TxPDO|
|0x607A|00h|Target position|plus|INT|RW|RxPDO|
|0607D|01h|Software position limit: Min<br>position limit|plus|INT|RW|NO|
|x|02h|Software position limit:<br>Max position limit|plus|INT|RW|NO|
|0x60F4|00h|Following error actual value|plus|INT|RO|TxPDO|

基本操作步骤：

Basic Operational Steps:

- ① 设定模式为 1（0x6060=1），轮廓位置模式；

   - Set the operation mode to 1 (0x6060=1), Profile Position mode.

- ② 设置目标位置（0x607A）、轮廓速度（0x6081）、轮廓加速度（0x6083）、轮廓减速 度（0x6084）；

Set the Target Position (0x607A), Profile Velocity (0x6081), Profile Acceleration (0x6083), and Profile Deceleration (0x6084).

- ③ 设置控制命令 0x6040（0x06-0x07-0x0F），伺服进入使能状态；

   - Set the Control Word (0x6040) with the specific sequence (0x06 -> 0x07 -> 0x0F) to transition the servo drive into the enabled state.

- ④ 设置控制指令 0x6040（Bit4 从 0 到 1），命令触发，由于控制命令触发为上升沿触 发，因此必须将控制字 bit4 值切换为 off 再切至 on，伺服才会再次运动。 Set Bit4 (New set-point) of the Control Word 0x6040 to generate a rising edge (from 0 to

---

**PDF page 78**

1) to trigger the movement. Since this bit is rising-edge triggered, it must be toggled from

0 to 1 again to trigger a subsequent movement.

表 4-14 PP 模式控制位与状态位

Table 4-14 PP Mode Control and Status Bits

|**Con**<br>|字定义<br>**trol Word Bits**<br>||描述<br>**Description**|
|---|---|---|---|
|Bit6|Bit5|Bit4||
|0：绝对运动<br>Absolute<br>movement<br>1：相对运动<br>|0:不立即更新<br>Not immediate|0->1|开始向目标位置移动。<br>如果未启用立即生效指令，当前的运动命令正在<br>执行时（尚未完成），即使接收到新的触发命令（<br>Bit4:0->1），伺服也会继续执行当前的运动命令，<br>只有在当前运动令完成后(在当前目标位置停止)<br>，才会确认并执行新的运动命令。<br>Starts a movement to a target position. If the c<br>ommand is not enabled to take immediate effec<br>t, when the current motion command is in exec<br>ution (not yet complete), the servo continues to<br>execute the current motion command even if a<br>new command is triggered（Bit4:0=>1）. The<br>new command is acknowledged and executed o<br>nly after the current command is complete(The<br>movement is stopped at the current target positi<br>on）.|
|Relative<br>movement|1:立即更新<br>Immediate|0->1|开始向目标位置移动。<br>如果启用立即生效指令，当前的运动命令 正在<br>执行时（尚未完成），伺服一旦接收 到新的触发<br>命令（Bit4:0->1），就会立即 中断当前运动指令<br>并执行新的运动命令。<br>If the command is enabled to take immediate effect,<br>when the current motion command is in execution<br>(not yet complete), the servo immediately interrupts<br>the current command and executes the new<br>command once receiving the new triggered<br>command（Bit4:0=>1）.|

表 4-15 PP 模式状态字相关位

Table 4-15 PP Mode Status Word Related Bits

状态字定义 描述

---

**PDF page 79**

|**Status Word Bit**|**Description**|
|---|---|
|Bit10|目标到达：0：未到达，1：已到达<br>Target Reached: 0：Not reached，1：reached|
|Bit11|内部限制生效：<br>指示软件限制是否生效（最大电机速度 0x6080 限制速度需求值 0x606<br>B 和轮廓速度 0x6081。软件位置限制值 0x607D 限制位置需求值 0x6<br>062。）<br>Internal Limit Active:<br>Indicates whether software limits are active (e.g., Max motor speed<br>0x6080 limits velocity demand 0x606B and profile velocity 0x6081;<br>software position limit 0x607D limits position demand 0x6062).|
|Bit12|目标位置被忽略：<br>0：驱动器准备就绪，可接收新的目标位置指令。<br>1：驱动器已接收并开始处理新指令。<br>New set-point capability:<br>0: Drive is ready to accept a new target position command.<br>1: Drive has accepted and started processing a new command and is<br>temporarily unable to accept the next command.|
|Bit13~15|保留<br>Reserved|

##### 4.7.2 轮廓速度模式(PV)

Profile Velocity Mode (PV)

将对象字典 0x6060 的值设为 3，即可使关节模组运行于轮廓速度模式。

Set the value of Object Dictionary 0x6060 to 3 to enable the joint module to operate in Profile

Velocity Mode (PV).

该模式下，主站控制器设定目标速度与加减速度参数，模组则根据这些参数内部规划并 生成平滑的速度变化曲线。

In this mode, the master controller sets the target speed and acceleration/deceleration parameters, and the module internally plans and generates smooth speed change curves based on

---

**PDF page 80**

##### these parameters.

![figure, page 80](communication-manual-v1.12-figures/p080-1.png)

图 4-11 PV 模式功能

Figure 4-11 PV Mode Features

PV 模式相关的对象字典如下表所示：

The object dictionary related to PV mode is shown in the following table:

表 4-16 PV 模式相关字典

Table 4-16 PV Mode Related Dictionary

|**Index**|**Sub**<br>**-**<br>**Index**|**Name**|**Unit**|**Data**<br>**type**|**Access**|**PDO**<br>**mapping**|
|---|---|---|---|---|---|---|
|0x603F|00h|Error Code|-|UINT|RO|TxPDO|
|0x6040|00h|Control word|-|UINT|RW|RxPDO|
|0x6041|00h|Status word|-|UINT|RO|TxPDO|
|0x6060|00h|Modes of operation|-|INT|RW|RxPDO|
|0x6061|00h|Modes of operation<br>display|-|INT|RO|TxPDO|
|0x606C|00h|Velocity actualvalue|plus/s|INT|RW|RxPDO|
|0x6078|00h|Current actual value|per thousand<br>of rated<br>current|INT|RO|TxPDO|

---

**PDF page 81**

|0607D|01h|Software position limit:<br>Min position limit|plus|INT|RW|NO|
|---|---|---|---|---|---|---|
|x|02h|Software position limit:<br>Max position limit|plus|INT|RW|NO|
|0x607F|00h|Max profilevelocity|plus/s|UINT|RW|RxPDO|
|0x60FF|00h|Target velocity|plus/s|INT|RW|RxPDO|

基本操作步骤：

Basic Operational Steps:

- ① 设定模式为 3（0x6060=3），轮廓速度模式；

Set the operation mode to 3 (0x6060=3), Profile Velocity mode.

- ② 设置轮廓加速度（0x6083）、轮廓减速度（0x6084）、目标速度（0x60FF）； Set the Profile Acceleration (0x6083), Profile Deceleration (0x6084), and Target Velocity (0x60FF).

- ③ 设置控制命令 0x6040（0x06-0x07-0x0F），伺服进入使能状态。

   - Set the Control Word 0x6040 (0x06 -> 0x07 -> 0x0F) to transition the servo into the enabled state.

表 4-17 PV 模式控制字相关位

Table 4-17 PV Mode Control Word Related Bits

|字定义<br>**Control Word Bit**|描述<br>**Description**|
|---|---|
||控制运动停止：|
|Bit8|Controls movement execution：<br>值 0：执行运动，驱动器加速（使用指定的轮廓<br>加速度加速），直到达到速度或停止位设置为 1。<br>Execute movement. The drive accelerates (using<br>the specified Profile Acceleration) until the tar<br>get velocity is reached or the Halt bit is set to<br>1.<br>值 1：停止运动，驱动器减速（使用指定的轮廓<br>减速度减速），直到速度= 0或停止位重置为0<br>。|

---

**PDF page 82**

Halt movement. The drive decelerates (using th e specified Profile Deceleration) until the veloci ty reaches zero or the Halt bit is reset to 0.

表 4-18 PV 模式状态字相关位

Table 4-18 PV Mode Status Word Related Bits

|状态字定义<br>**Status Word Bit**|描述<br>**Description**|
|---|---|
|Bit10|目标到达：<br>实际速度在“速度窗口时间”内持续保持在（目标速度±速度窗口）的<br>范围内。（0：未到达，1：已到达）<br>Target Reached:<br>The actual velocity remains within (Target Velocity ± Velocity Window) for<br>the duration of the "velocity window time" (0: Not reached, 1: Reached).|
|Bit11|内部限制生效：<br>指示软件限制是否生效（最大电机速度0x6080限制速度需求值0x60<br>FF和速度偏移量0x60B1）<br>Internal Limit Active:<br>Indicates whether software limits are active (Max motor speed 0x608<br>0 limits velocity demand 0x60FF and velocity offset 0x60B1).|
|Bit12|目标速度被忽略：<br>0：驱动器准备就绪，可接收新的目标速度指令。<br>1：驱动器已接收并开始处理新指令。<br>Set-point Acknowledge:<br>0: Drive is ready to accept a new target velocity command.<br>1: Drive has accepted and started processing a new command.|
|Bit13~15|保留<br>Reserved|

##### 4.7.3 轮廓扭矩模式(PT)

Profile Torque Mode (PT)

---

**PDF page 83**

将对象字典 0x6060 的值设为 4，即可使关节模组运行于轮廓扭矩模式。

Set the value of Object Dictionary 0x6060 to 4 to enable the joint module to operate in Profile Torque Mode (PT).

该模式下，主站控制器设定目标扭矩，模组将维持该扭矩输出直至收到新指令。此模式 通常需要设置速度限制作为安全保护。

In this mode, the master controller sets the target torque, and the module maintains the output of this torque until new instructions are received. This mode typically requires setting speed limits

for safety protection.

![figure, page 83](communication-manual-v1.12-figures/p083-1.png)

图 4-12 PT 模式功能

Figure 4-12 PT Mode Features

PT 模式相关的对象字典如下表所示：

The object dictionary related to PT mode is shown in the following table:

表 4-19 PT 模式相关字典

Table 4-19 PT Mode Related Dictionary

|**Index**|**Sub**<br>**-**<br>**Index**|**Name**|**Unit**|**Data**<br>**type**|**Access**|**PDO**<br>**mapping**|
|---|---|---|---|---|---|---|
|0x603F|00h|Error Code|-|UINT|RO|TxPDO|
|0x6040|00h|Control word|-|UINT|RW|RxPDO|

---

**PDF page 84**

|0x6041|00h|Status word|-|UINT|RO|TxPDO|
|---|---|---|---|---|---|---|
|0x6060|00h|Modes of operation|-|INT|RW|RxPDO|
|0x6061|00h|Modes of operation<br>display|-|INT|RO|TxPDO|
|0x6071|00h|Target torque|per thousand of<br>rated current|INT|RW|RxPDO|
|0x6072|00h|Max torque|per thousand of<br>rated current|UINT|RW|NO|
||||per thousand<br>rated current||||
|0x6074|00h|Torque demand<br>value|per thousand of<br>rated current|INT|RO|NO|
|0x6075|00h|Motor rated current|mA|UINT|RW|NO|
|0x6076|00h|Motor rated torque|mNm|UINT|RW|NO|
|0x6077|00h|Motor actual torque|per thousand of<br>rated current|INT|RO|TxPDO|
|0x6078|00h|Motor actual current|per thousand of<br>rated current|INT|RO|TxPDO|
|0x6087|00h|Torque slop|per thousand of<br>rated current|UINT|RW|NO|
|0x60B2|00h|Torque offset|per thousand of<br>rated current|INT|RW|RxPDO|
|0x60E0|00h|Positive torque limit<br>value|mA|UINT|RW|RxPDO|
|0x60E1|00h|Negative torque limit<br>value|mA|UINT|RW|RxPDO|

基本操作步骤：

---

**PDF page 85**

Basic Operational Steps:

- ① 设定模式为 4（0x6060=4），轮廓扭矩模式；

Set the operation mode to 4 (0x6060=4), Profile Torque mode.

- ② 设置目标扭矩（0x6071）；

Set the Target Torque (0x6071).

- ③ 设置控制命令 0x6040（0x06-0x07-0x0F），伺服进入使能状态。

Set the Control Word 0x6040 (0x06 -> 0x07 -> 0x0F) to transition the servo into the enabled

state.

表 4-20 PT 模式控制字相关位

Table 4-20 PT Mode Control Word Related Bits

|字定义<br>**Control Word Bit**|描述<br>**Description**|
|---|---|
||控制扭矩输出：|
||启用停止位或将目标扭矩设置为零都将根据扭矩斜率对象|
||（0x6087） 逐渐降低施加到电机的扭矩。在斜坡的尽头，不会对|
||电机施加扭矩，从而使轴自由移动。|
|Bit8|Controls torque output：|
||Enabling the Halt bit or setting the target torque to zero will gradually|
||reduce the torque applied to the motor according to the Torque Slope|
||object (0x6087). At the end of the ramp-down, no torque is applied to|
||the motor, allowing the shaft to rotate freely.|

表 4-21 PT 模式状态字相关位

Table 4-21 PT Mode Status Word Related Bits

|状态字定义<br>**Status Word Bit**|描述<br>**Description**|
|---|---|
||目标到达：|
||实际扭矩在“扭矩窗口时间”内持续保持在（目标扭矩±扭矩窗口）的|
|Bit10|范围内。（0：未到达，1：已到达）|
||Target Reached:|
||The actual torque remains within (Target Torque ± Torque Window) for|

---

**PDF page 86**

||the duration of the "torque window time" (0: Not reached, 1: Reached).|
|---|---|
||内部限制生效：<br>指示软件限制是否生效（最大扭矩0x6072限制扭矩需求值<br>0x6074、目标扭矩0x6071和扭矩偏移0x60B2。）|
|Bit11|Internal Limit Active:<br>Indicates whether software limits are active (Max Torque 0x6072 limits<br>the Torque Demand Value 0x6074, Target Torque 0x6071, and Torque<br>Offset 0x60B2).|
||目标扭矩确认：<br>0：驱动器准备就绪，可接收新的目标扭矩指令。|
|Bit12|1：驱动器已接收并开始处理新指令。<br>Set-point Acknowledge:|
||0: Drive is ready to accept a new target torque command.|
||1: Drive has accepted and started processing a new command.|
|Bit13~15|保留<br>Reserved|

##### 4.7.4 回零模式(HM)

##### Homing Mode (HM)

目前仅支持回零方式 35（0x6098），以当前位置为机械零点。

<mark>设置模式 0x6060=6，0x6040=0x10，然后当前位置就是 0 点了，保存指令 0x2130=1。</mark> Currently, only the homing method 35 (0x6098) is supported, using the current position as the mechanical zero point. Set mode 0x6060=6, 0x6040=0x10, then the current position becomes zero, and save the command 0x2130=1.

#### 4.8 混合集成扭矩控制模式(MIT)

Mixed Integrated Torque

---

**PDF page 87**

将对象字典 0x6060 的值设为 11，即可使关节模组运行于 MIT 模式。

Set the value of Object Dictionary 0x6060 to 11 to enable the joint module to operate in Profile

Torque Mode (PT).

![figure, page 87](communication-manual-v1.12-figures/p087-1.png)

图 4-13 MIT 模式功能

Figure 4-13 MIT Mode Features

MIT 模式相关的对象字典如下表所示：

The object dictionary related to MIT mode is shown in the following table:

表 4-19 MIT 模式相关字典

Table 4-19 MIT Mode Related Dictionary

|**Index**|**Sub**<br>**-**<br>**Index**|**Name**|**Unit**|**Data**<br>**type**|**Access**|**PDO**<br>**mapping**|
|---|---|---|---|---|---|---|
|0x2150|00h|mit_ctrl_cobcmd1|-|UDINT|RW|RxPDO|
|0x2151|00h|mit_ctrl_cobcmd2|-|UDINT|RW|RxPDO|
|0x2152|00h|Mit_reply_cobdat1|-|UDINT|RO|TxPDO|
|0x2153|00h|Mit_reply_cobdat2|-|UDINT|RO|TxPDO|
|0x2160|00h|MIT_P_MIN|0.001rad|DINT|RW|RxPDO|
|0x2161|00h|MIT_P_MAX|0.001rad|DINT|RW|RxPDO|
|0x2162|00h|MIT_V_MIN|0.001Rad/s|DINT|RW|RxPDO|
|0x2163|00h|MIT_V_MAX|0.001Rad/s|DINT|RW|RxPDO|
|0x2164|00h|MIT_KP_MIN|0.001|DINT|RW|RxPDO|
|0x2165|00h|MIT_KP_MAX|0.001|DINT|RW|RxPDO|
|0x2166|00h|MIT_KD_MIN|0.001|DINT|RW|RxPDO|
|0x2167|00h|MIT_KD_MAX|0.001|DINT|RW|RxPDO|
|0x2168|00h|MIT_T_MIN|0.001nm|DINT|RW|RxPDO|

---

**PDF page 88**

|0x2169|00h|MIT_T_MAX|0.001nm|DINT|RW|RxPDO|
|---|---|---|---|---|---|---|

基本操作步骤：

Basic Operational Steps:

      - ① 设定模式为 11（0x6060=11），MIT 模式；

- 8 Set the mode to 11 (0x6060 = 11), Profile Torque Mode;

      - ② 下发 MIT 相关数据；

- 9 Transmit MIT-related control data;

      - ③ 设置控制命令 0x6040（0x06-0x07-0x0F），伺服进入使能状态。

- 10 Set the control word 0x6040 (transition: 0x06 → 0x07 → 0x0F) to enable the servo drive.

      - ④ 按照 CANFD 广播或 CANopen 字典方式周期下发 MIT 控制数据

- 11 Periodically transmit MIT control data via CAN FD broadcast or CANopen SDO/PDO.

   - 0x2150, uint32, Transmit Combined Data 1

|Byte0(Bit0-bit7)|Byte1(Bit8-bit15)|Byte2(Bit16-bit23)|Byte3(Bit24-bit31)|
|---|---|---|---|
|Pos_cmd[15:8]|Pos_cmd[7:0]|Vel_cmd[11:4]|Vel_cmd[3:0]|Kp[11:8]|
|位置指令高8bit|位置指令低8bit|速度指令高8bit|速度指令低4bit|Kp高4bit|

##### 0x2151, uint32, Transmit Combined Data 2

|Byte0(Bit0-bit7)|Byte1(Bit8-bit15)|Byte2(Bit16-bit23)|Byte3(Bit24-bit31)|
|---|---|---|---|
|Kp[7:0]|Kd[11:4]|Kd[3:0]|t_ff[11:8]|T_ff[7:0]|
|Kp低8bit|Kd高8bit|Kd低4bit|t_ff高4bit|扭矩前馈低8bit|

通过以上两个 uint32 字典，包含 mit 模式控制的基本数据，可充分利用经典 can 通信的

- 8 个字节数据长度，以下是各数据解释：

These two uint32 objects encapsulate the essential MIT control data, efficiently utilizing the 8- byte payload of Classic CAN frames. Data field descriptions:

Pos_Cmd:16bit，根据取值范围 MIT_P_MIN~ MIT_P_MAX 转化成浮点数，单位 rad。 Vel_Cmd:12bit，根据取值范围 MIT_V_MIN ~ MIT_V_MAX 转化成浮点数，单位 rad/s。 Kp:12bit，根据取值范围 MIT_KP_MIN ~ MIT_KP_MAX 转化成浮点数，单位：系数。 Kd:12bit，根据取值范围 MIT_KD_MIN ~ MIT_KD_MAX 转化成浮点数，单位：系数。

---

**PDF page 89**

T_ff:12bit，根据取值范围 MIT_T_MIN ~ MIT_T_MAX 转化成浮点数，单位：系数。 Pos_Cmd: 16-bit, scaled from range [MIT_P_MIN, MIT_P_MAX] to float, unit: rad. Vel_Cmd: 12-bit, scaled from range [MIT_V_MIN, MIT_V_MAX] to float, unit: rad/s.

Kp: 12-bit, scaled from range [MIT_KP_MIN, MIT_KP_MAX] to float, unit: dimensionless gain.

Kd: 12-bit, scaled from range [MIT_KD_MIN, MIT_KD_MAX] to float, unit: dimensionless gain.

T_ff: 12-bit, scaled from range [MIT_T_MIN, MIT_T_MAX] to float, unit: N·m (or applicable torque unit).

0x2152, Mit_reply_cobdat1, uint32, Feedback Combined Data 1

|Byte0(Bit0-bit7)|Byte1(Bit8-bit15)|Byte2(Bit16-bit23)|Byte3(Bit24-bit31)|
|---|---|---|---|
|Err|Pos[bit15:bit8]|Pos[7:0]|Vel[11:4]|
|错误码8bit|Pos高8bit|Pos低8bit|Vel高8bit|

0x2153, Mit_reply_cobdat2, uint32, Feedback Combined Data 2

|Byte0(Bit0-bit7)|Byte1(Bit8-bit15)|Byte2(Bit16-bit23)|Byte3(Bit24-bit31)|
|---|---|---|---|
|Vel[3:0]|T[11:8]|T[bit7:bit0]|Temp[7:0]|Reserve|
|速度低4bit|扭矩高4bit|扭矩低8bit|温度int8|保留|

通过以上两个 uint32 字典，包含 mit 模式反馈的基本数据，可充分利用经典 can 通信的

- 8 个字节数据长度，以下是各数据解释：

These two uint32 objects encapsulate the essential MIT feedback data, efficiently utilizing the

- 8-byte payload of Classic CAN frames. Data field descriptions:

Err:8bit 长度，详见电机错误码序号

Pos:16bit 长度，根据取值范围 MIT_P_MIN~ MIT_P_MAX 转化成浮点数，单位 rad。 Vel:12bit 长度，根据取值范围 MIT_V_MIN ~ MIT_V_MAX 转化成浮点数，单位 rad/s。 T:12bit 长度，根据取值范围 MI 氏度。

Err: 8-bit error code. Refer to the motor error code table for details.

---

**PDF page 90**

Pos: 16-bit, scaled from range [MIT_P_MIN, MIT_P_MAX] to float, unit: rad.

Vel: 12-bit, scaled from range [MIT_V_MIN, MIT_V_MAX] to float, unit: rad/s.

T: 12-bit, scaled from range [MIT_T_MIN, MIT_T_MAX] to float, unit: N·m (or applicable

torque unit).

Temp: 8-bit signed integer, unit: °C.

---

**PDF page 91**

### 五、错误诊断与处理

### Error Diagnosis and Handling

#### 5.1 CANopen 通信错误

CANopen Communication Errors

表 5-1 CANopen 通讯错误表 （ **Abort code** ）

Table 5-1 CANopen Communication Error Codes （ **Abort code** ）

|中止码<br>（**Abort code**）|名称<br>**Name**|解释<br>**Explanation**|
|---|---|---|
|0x00000000|无错误<br>No Error|通信成功<br>Communication successful.|
|0x05030000|切换错误<br>Toggle Bit Error|触发位没有切换<br>Toggle bit was not alternated.|
|0x05040000|SDO 超时<br>SDO Protocol Timeout|SDO协议超时<br>SDO protocol timed out.|
|0x05040001|未知命令<br>Unknown Command<br>Specifier|非法或未知的客户端/服务器命令字<br>Invalid or unknown client/server command<br>specifier.|
|0x05040004|CRC 校验错误<br>CRC Error|CRC 校验失败<br>CRC calculation error.|
|0x06010000|访问错误<br>Access Violation|对象不支持访问<br>Object does not support the requested access<br>type|
|0x06010001|只读错误<br>Read-Only Error|试图读只写对象<br>Attempt to write a read-only object.|
|0x06010002|只写错误<br>Write-Only Error|试图写只读对象<br>Attempt to read a write-only object.|
|0x06010003|子索引不能写入|无法写入子索引，子索引必须为“0”时才能写|

---

**PDF page 92**

||Sub-index Cannot Be<br>Written|入<br>Cannot write to sub-index, often because the<br>sub-index must be '0' to be writable.|
|---|---|---|
||不支持 SDO 访问|不能通过完全访问来访问该对象|
|0x06010004|SDO Access|Object cannot be accessed via SDO; it may be|
||Unsupported|PDO mapped only.|
|0x06020000|访问对象不存在<br>Object Does Not Exist|对象字典中对象不存在<br>Object does not exist in the object dictionary.|
|0x06040041|PDO映射错误<br>PDO Mapping Error|对象不能映射到 PDO<br>Object cannot be mapped to a PDO|
|0x06040042|PDO 长度错误<br>PDO Length Exceeded|映射的对象的数目和长度超出PDO长度<br>Total length of mapped objects exceeds the<br>maximum PDO data field length.|
|0x06040043|一般性参数错误<br>General Parameter<br>Incompatibility|一般性参数不兼容<br>General parameter incompatibility|
|0x06040047|一般性设备内部错误<br>General Device<br>Incompatibility|一般性设备内部不兼容<br>General device internal incompatibility|
|0x06060000|硬件错误<br>Hardware Error|硬件错误导致对象访问失败<br>Access failed due to a hardware error.|
||服务参数错误|数据类型不匹配，服务参数长度不匹配|
|0x06070010|Service Parameter<br>Mismatch|Data type mismatch or incorrect service<br>parameter length.|
|0x06070013|服务参数太短导致错误<br>Service Parameter Too<br>Short|服务参数长度太短<br>Service parameter too short.|

---

**PDF page 93**

|0x06090011|子索引错误<br>sub-indexerror|子索引不存在<br>sub-index does not exist|
|---|---|---|
|0x06090030|参数数值范围错误<br>Parameter value out of<br>range|超出参数数值的值范围<br>Parameter value exceeds the allowed range.|
|0x08000000|一般性错误<br>General Error|未指定的常规错误<br>Unspecified general error.|
|0x08000020|数据无法传输/保存<br>Data Transfer or Storage<br>Error|数据不能发送或保存到应用<br>Data cannot be transferred or stored to the<br>application|
|0x08000022|设备状态错误<br>Device State Error|当前设备状态导致数据无法发送或保存。<br>Current device state prevents data transfer or<br>storage|
|0x0F00FFBE|密码错误<br>Password Error|密码错误<br>Password Error|
|0x0F00FFBF|非法指令代码<br>Illegal Command Code|非法的（不存在的）指令代码。<br>Illegal (non-existent) command code|
|0x0F00FFC0|NMT状态错误<br>Invalid NMT State|设备处于错误的NMT状态，无法执行请求<br>的操作<br>Device is in an invalid NMT state to perform the<br>requested operation|

#### 5.2 设备报错与警告

Device Errors and Warnings

表 5-2 设备报错和警告表 第 86 页

---

**PDF page 94**

Table 5-2 Device Error and Warning Codes

|**Code**|**Fieldbus Fault Code**<br>（**0x603F**）|**Fault Name**|**Fault Type**|
|---|---|---|---|
|E103|0x5210|电流传感器异常<br>Current Sensor Error|驱动器故障<br>Drive Fault|
|E107|0x6321|写EEPROM失败<br>EEPROM Write Failure|驱动器故障<br>Drive Fault|
|E120|0x2222|硬件过流<br>Hardware Over-Current|驱动器故障<br>Drive Fault|
|E121|0x2221|软件过流<br>Software Over-Current|驱动器故障<br>Drive Fault|
|E123|0x4210|电机过温<br>Motor Over-Temperature|驱动器故障<br>Drive Fault|
|E124|0x4310|驱动MOS过温<br>Drive MOSFETOver-Temperature|驱动器故障<br>Drive Fault|
|E125|0x2350|驱动过载<br>Drive Overload|驱动器故障<br>Drive Fault|
|E126|0x7121|堵转故障<br>Motor Stall|驱动器故障<br>Drive Fault|
|E127|0x2351|电机过载<br>Motor Overload|驱动器故障<br>Drive Fault|
|E129|0x7122|电机缺相<br>Motor Phase Loss|驱动器故障<br>Drive Fault|
|E130|0x3210|直流母线过压<br>DC Bus Over-Voltage|驱动器故障<br>Drive Fault|
|E131|0x3220|直流母线欠压<br>DC Bus Under-Voltage|驱动器故障<br>Drive Fault|
|E139|0xFF04|内部错误|驱动器故障|

---

**PDF page 95**

|||Internal Error<br>驱动器参数初始化出错|Drive Fault<br>驱动器故障|
|---|---|---|---|
|E140|0xFF10|Drive<br>Parameter<br>Initialization<br>Error|Drive Fault|
|E141|0x6322|MCU参数初始化校验错误<br>MCU Parameter Verification Error|驱动器故障<br>Drive Fault|
|E146|0xFF06|固件与驱动型号不兼容<br>Firmware and Drive Model<br>Incompatible|驱动器故障<br>Drive Fault|
|E158|0x6320|参数EEPROM错误<br>Parameter EEPROM Error|驱动器故障<br>Drive Fault|
|E160|0xFF24|请执行保存和断电重启动作<br>Please Save Parameters and Power<br>Cycle|驱动器故障<br>Drive Fault|
|E161|0xFF03|请执行配置动作<br>Please Perform Configuration|驱动器故障<br>Drive Fault|
|||第一编码器通讯断线|电机编码器故障|
|E203|0x7510|Primary Encoder Communication<br>Loss|Motor/Encoder<br>Fault|
|E204|0x7511|第二编码器通讯断线Secondary<br>Encoder Communication Loss|电机编码器故障<br>Motor/Encoder<br>Fault|
|||编码器型号初始化失败|电机编码器故障|
|E206|0x7521|Encoder<br>Model<br>Initialization<br>Failure|Motor/Encoder<br>Fault|
|E209|0x7515|第一编码器CRC异常<br>Primary Encoder CRC Error|电机编码器故障<br>Motor/Encoder|

---

**PDF page 96**

||||Fault|
|---|---|---|---|
|E210|0x7513|第二编码器CRC异常<br>Secondary Encoder CRC Error|电机编码器故障<br>Motor/Encoder<br>Fault|
|E212|0x7514|双编码器位置偏差过大<br>Dual Encoder Position Mismatch|电机编码器故障<br>Motor/Encoder<br>Fault|
|E213|0x7512|扭矩传感器通讯异常|扭矩传感器故障|
|E230|0xFF11|加载电机参数出错<br>Motor Parameter Loading Error|电机编码器故障<br>Motor/Encoder<br>Fault|
|E301|0x5454|驱动禁止输入保护（STO）<br>Drive Safe Torque Off (STO)|应用故障<br>Application Fault|
|E302|0x8611|位置偏差过大<br>Position Error Excess|应用故障<br>Application Fault|
|E303|0x8400|速度偏差过大<br>Velocity Error Excess|应用故障<br>Application Fault|
|E304|0x8401|过速故障<br>Over-Speed Fault|应用故障<br>Application Fault|
|E308|0xFF35|电子齿轮比计算溢出<br>Electronic Gear Ratio Calculation<br>Overflow|应用故障<br>Application Fault|
|E309|0xFF36|电子齿轮比超范围<br>Electronic Gear Ratio Out of<br>Range|应用故障<br>Application Fault|
|E323|0xFF20|紧急停机<br>Emergency Stop|应用故障<br>Application Fault|

---

**PDF page 97**

|E326|0x8613|回零失败<br>Homing Failure|应用故障<br>Application Fault|
|---|---|---|---|
|E401|0xFF31|EtherCAT丢包<br>EtherCAT Packet Loss|现场总线故障<br>Fieldbus Fault|
|E402|0xFF32|EtherCAT通讯状态未进OP<br>EtherCAT State Not Operational<br>(OP)|现场总线故障<br>Fieldbus Fault|
|E403|0xFF30|EtherCAT网线未接<br>EtherCAT Cable Disconnected|现场总线故障<br>Fieldbus Fault|
|E404|0xFF34|指令插补周期不支持<br>Command Interpolation Cycle Not<br>Supported|现场总线故障<br>Fieldbus Fault|
|E405|0xFF33|PDO配置超出数量限制<br>PDO Configuration Count<br>Exceeded|现场总线故障<br>Fieldbus Fault|
|E406|0x8130|心跳丢失(0x1016 消费者心跳超<br>时)<br>Heartbeat Lost (0x1016 Consumer<br>Heartbeat Timeout)|现场总线故障<br>Fieldbus Fault|

|警告码<br>**Warning**<br>**Code**|警告名称<br>**Warning Name**|警告类型<br>**Warning Type**|
|---|---|---|
|A102|电机过载警告<br>Motor Overload<br>warning|驱动器警告<br>Drive Warning|
|A104|母线欠压警告<br>Bus Under-Voltage|驱动器警告<br>Drive Warning|

![figure, page 97](communication-manual-v1.12-figures/p097-1.png)

---

**PDF page 98**

||Warning||
|---|---|---|
|A105|驱动过载警告<br>Drive Overload<br>Warning|驱动器警告<br>Drive Warning|
|A126|软正限位开关有效<br>Soft Positive Limit<br>Switch Active|驱动器警告<br>Drive Warning|
|A127|软负限位开关有效<br>Soft Negative Limit<br>Switch Active|驱动器警告<br>Drive Warning|
|A128|软正负限位开关有效<br>Soft Positive/Negative<br>Limit Switch Active|驱动器警告<br>Drive Warning|
|A130|恢复出厂设置失败<br>Restore Factory<br>Defaults Failed|驱动器警告<br>Drive Warning|
|A131|清除故障历史失败<br>Clear Fault History<br>Failed|驱动器警告<br>Drive Warning|
|A132|参数超范围<br>Parameter Out of<br>Range|驱动器警告<br>Drive Warning|
|A401|SYNC0同步与插补<br>时间不一致<br>SYNC0 Mismatch|现场总线警告<br>Fieldbus Warning|

---

**PDF page 99**

||驱动与PLC单线缆||
|---|---|---|
|A402|断开|现场总线警告|
||Drive and PLC Single|Fieldbus Warning|
||Cable Disconnected||

##### **0x5210** （ **E-103** ）：电流传感器异常（ **Current Sensor Anomaly** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|电流采样异常<br>Abnormal current sampling|
|0x5210|可能原因<br>Possible Causes|① 硬件故障：电流传感器损坏、传感器供电异常；<br>Hardware fault: Current sensor damaged, sensor power<br>supply abnormal.<br>② 环境干扰：强电磁干扰导致传感器信号失真；<br>Environmental interference: Strong EMI causing sensor<br>signal distortion.<br>③ 驱动器内部损坏：负责处理传感器信号的运算放大<br>器或AD转换芯片损坏；<br>Internal drive damage: Op-amp or ADC chip processing<br>sensor signals is damaged.<br>④ 驱动器上电自检过程中，电机处于非静止状态。<br>Motor was not stationary during drive power-on self-<br>test.|
||确认方法<br>Verification<br>Method|① 检查现场是否有大型设备产生电磁干扰；<br>Check for large equipment causing EMI on site.<br>② 检查机柜中是否存在多种电源变频设备等干扰源<br>Check for interference sources like variable frequency<br>drives in the cabinet.|

---

**PDF page 100**

||③ 确认驱动器上电过程或使能时，电机是否有被拖动<br>进而有实际转速。<br>Confirm if the motor was being rotated (had actual<br>speed) during drive power-on or enable.|
|---|---|
||① 检查驱动器和电机接地、屏蔽等抗干扰措施是否良<br>好；<br>Check drive and motor grounding, shielding, and other|
|建议处理措施<br>Recommended<br>Actions|anti-interference measures.<br>② 确保驱动器上电或使能时，电机不要转动或降低电<br>机转速至非常低（<30rpm)；<br>Ensure the motor is not rotating or rotate at very low<br>speed (<30rpm) during drive power-on/enable.<br>③ 更换驱动器。<br>Replace the drive.|

##### **0x5211** （ **E105** ）：使能时电流传感器异常（ **Current Sensor Anomaly at Enable** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理|电流采样异常|
||Mechanism|Abnormal current sampling.|
|||① 硬件故障：电流传感器损坏、传感器供电异|
|||常；|
|0x5211|可能原因<br>Possible Causes|Hardware fault: Current sensor damaged, sensor<br>power supply abnormal.<br>② 环境干扰：强电磁干扰导致传感器信号失真；<br>Environmental interference: Strong EMI causing|
|||sensor signal distortion.<br>③ 驱动器内部损坏：负责处理传感器信号的运算<br>放大器或AD转换芯片损坏；|

---

**PDF page 101**

||Internal drive damage: Op-amp or ADC chip<br>processing sensor signals is damaged.<br>④ 驱动器上电自检过程中，电机处于非静止状<br>态。<br>Motor was not stationary during drive power-on<br>self-test.|
|---|---|
|确认方法|① 检查现场是否有大型设备产生电磁干扰；<br>Check for large equipment causing EMI on site.<br>② 检查机柜中是否存在多种电源变频设备等干扰<br>源；<br>Check for interference sources like variable|
|Verification Method|frequency drives in the cabinet.<br>③ 确认驱动器上电过程或使能时，电机是否有被<br>拖动进而有实际转速。<br>Confirm if the motor was being rotated (had actual<br>speed) during drive power-on or enable.|
|建议处理措施<br>Recommended<br>Actions|① 检查驱动器和电机接地、屏蔽等抗干扰措施是<br>否良好；<br>Check drive and motor grounding, shielding, and<br>other anti-interference measures.<br>② 确保驱动器上电或使能时，电机不要转动或降<br>低电机转速至非常低（<30rpm)；<br>Ensure the motor is not rotating or rotate at very<br>low speed (<30rpm) during drive power-<br>on/enable.<br>③ 更换驱动器。<br>Replace the drive.|

---

**PDF page 102**

##### **0x6321** （ **E107** ）：写 **EEPROM** 失败（ **EEPROM Write Failure** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|驱动器的微控制器（MCU）尝试向存储参数的<br>EEPROM芯片写入数据时失败。<br>Drive's MCU failed when attempting to write data to<br>the parameter storage EEPROM chip.|
|0x6321|可能原因<br>Possible Causes|① 硬件故障：写入过程中发生断电；<br>Hardware fault: Power loss during write<br>operation.<br>② 环境干扰：强电磁干扰导致传感器信号失真；<br>Environmental interference: Strong EMI causing<br>signal distortion.<br>③ 驱动器内部损坏：EEPROM存储芯片物理损坏<br>或达到读写寿命。<br>Internal drive damage: EEPROM memory chip<br>physically damaged or reached read/write<br>endurance limit.|
||确认方法<br>Verification Method|① 尝试修改一个参数并保存，看是否再次报警；<br>Try modifying a parameter and saving, check if<br>alarm recurs.<br>② 重启驱动器后观察故障是否重现。<br>Observe if fault reoccurs after drive restart.|
||建议处理措施<br>Recommended<br>Actions|① 确保电源稳定，重新上电后操作；<br>Ensure stable power supply, then operate after<br>repowering.<br>② 若故障持续，尝试恢复驱动器出厂设置（注意<br>备份参数）；|

---

**PDF page 103**

|If fault persists, try restoring drive factory settings|
|---|
|(note: back up parameters).|
|③ 更换驱动器。|
|Replace the drive.|

##### **0x2222** （ **E120** ）：硬件过流（ **Hardware Overcurrent** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|通过硬件电路（如采样电阻和比较器）直接检测<br>到逆变回路电流瞬间超过硬件设定的安全阈值，<br>响应速度极快，旨在保护功率管免于击穿。<br>Direct detection by hardware circuitry (e.g., shunt<br>resistor and comparator) that the current in the<br>inverter circuit instantaneously exceeds the hardware-<br>set safety threshold. Responds extremely fast to<br>protect the power transistors from breakdown.|
|0x2222|可能原因<br>Possible Causes|① 电机相线短路或对地短路；<br>Motor phase short-circuit or ground fault.<br>② 电机绝缘损坏；<br>Motor insulation damage.<br>③ 驱动器功率模块本身短路损坏；<br>Short-circuit damage in the drive's power module<br>itself.<br>④ 负载突然严重卡死。<br>Load suddenly and severely jammed.|
||确认方法<br>Verification Method|① 断电，用万用表测量电机三相间电阻及对地绝<br>缘电阻；<br>Power off, measure phase-to-phase resistance and<br>insulation resistance to ground of the motor with a|

---

**PDF page 104**

||multimeter.|
|---|---|
||② 脱开电机与负载，手动转动负载检查是否卡<br>死。<br>Disconnect motor from load, manually rotate the<br>load to check for jamming.|
|建议处理措施<br>Recommended<br>Actions|① 排除电机短路或接地故障；<br>Eliminate motor short-circuit or ground faults.<br>② 检查机械负载，消除卡死点；<br>Check the mechanical load, remove jam points.<br>③ 若电机和线路正常，则驱动器功率模块损坏可<br>能性极大，需维修。|
||If motor and wiring are normal, the drive power|
||module is likely damaged and requires repair.|

##### **0x2221** （ **E121** ）：软件过流（ **Software Overcurrent** ）

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|
|||通过软件计算电流采样值的有效值，判断其持续<br>超过驱动器额定电流的允许值。|
||产生机理|The RMS value of the sampled current is calculated|
||Mechanism|by software, and an alarm is triggered when it|
|||continuously exceeds the allowable limit of the drive's|
|02221||rated current.|
|x||① 负载过大或加减速过于频繁；|
|||Excessive load or overly frequent|
||可能原因|acceleration/deceleration.|
||Possible Causes|② 电机参数（如电阻、电感）设置错误；<br>Incorrect motor parameter settings (e.g.,|
|||resistance, inductance).|

---

**PDF page 105**

||③ 增益设置过高，导致系统振荡引起电流过大；<br>Gain set too high, causing system oscillation and<br>excessive current.<br>④ 机械传动部件卡滞或润滑不良。<br>Mechanical transmission parts are jammed or<br>poorly lubricated.|
|---|---|
|确认方法<br>Verification Method|① 检查负载是否超出电机额定扭矩；<br>Check if the load exceeds the motor's rated torque.<br>② 核对电机参数设置是否正确；<br>Verify if motor parameters are set correctly.<br>③ 观察驱动器电流实时曲线是否振荡。<br>Observe the drive's real-time current curve for<br>oscillation.|
|建议处理措施<br>Recommended<br>Actions|① 减轻负载，优化运行曲线（如延长加减速时<br>间）；<br>Reduce load, optimize motion profile (e.g., extend<br>acceleration/deceleration time).<br>② 重新恢复电机默认参数；<br>Restore the motor's default parameters.<br>③ 适当降低PID增益。<br>Appropriately reduce PID gains.|

##### **0x4210** （ **E123** ）：电机过温（ **Motor Overtemperature** ）

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|
|||驱动器接收到电机内置温度传感器的反馈，显示|
|0x4210|产生机理<br>Mechanism|电机绕组温度超过设定阈值。<br>The drive receives feedback from the motor's built-in|
|||temperature sensor, indicating the motor winding|

---

**PDF page 106**

||temperature has exceeded the set threshold.|
|---|---|
|可能原因<br>Possible Causes|① 电机长时间过载运行；<br>Motor operating under overload for an extended<br>period.<br>② 电机冷却不良，无足够散热条件；<br>Poor motor cooling, insufficient heat dissipation.<br>③ 环境温度过高；<br>Ambient temperature too high.<br>④ 温度传感器或其线路故障。<br>Temperature sensor or its wiring fault.|
|确认方法|① 触摸电机外壳感受温度（注意安全），建议用<br>红外测温枪；<br>Touch the motor casing to feel temperature (with<br>caution), an infrared thermometer is|
|Verification Method|recommended.<br>② 查看驱动器参数中的电机温度实时值。<br>Check the real-time motor temperature value in<br>the drive parameters.|
|建议处理措施|① 确保电机冷却系统正常工作；<br>Ensure the motor cooling system is functioning<br>properly.|
|Recommended<br>Actions|② 减轻负载，避免长期过载运行；<br>Reduce load, avoid prolonged overload operation.<br>③ 检查电机温度传感器线路。<br>Check the motor temperature sensor wiring.|

##### **0x4310** （ **E124** ）：驱动 **MOS** 过温（ **Drive MOSFET Overtemperature** ）

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|

---

**PDF page 107**

||产生机理<br>Mechanism|驱动器检测到内部功率MOSFET（金属-氧化物半<br>导体场效应晶体管）的温度过高。<br>The drive detects that the temperature of its internal<br>power MOSFETs (Metal-Oxide-Semiconductor Field-<br>Effect Transistors) is too high.|
|---|---|---|
|0x4310|可能原因<br>Possible Causes|① 环境温度过高，通风不畅；<br>Ambient temperature too high, poor ventilation.<br>② 过载运行导致管内耗散功率过大。<br>Overload operation causes excessive power<br>dissipation in the transistors.|
||确认方法<br>Verification Method|查看驱动器内部温度实时值。<br>Check the real-time internal temperature value of the<br>drive.|
||建议处理措施<br>Recommended<br>Actions|① 降低负载或改善工作周期；<br>Reduce load or improve the duty cycle.<br>② 增加风扇等散热措施。<br>Add cooling measures such as fans.|

##### **0x2350** （ **E125** ）： 驱动过载（ **Drive Overload** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
|||驱动器基于电流和时间的积分计算（I²t算法），模|
|||拟驱动器的热积累效应，当计算出的“热量”超过|
|0x2350|产生机理<br>Mechanism|预设水平时报警。<br>The drive calculates thermal accumulation based on<br>the integral of current squared over time (I²t|
|||algorithm). An alarm is triggered when the calculated|
|||"heat" exceeds the preset level.|
||可能原因|① 长期负载超过驱动器额定容量；|

---

**PDF page 108**

|Possible Causes|Sustained load exceeding the drive's rated<br>capacity.<br>② 过载保护参数设置过小。<br>Overload protection parameters set too low.|
|---|---|
|确认方法<br>Verification Method|监控驱动器的负载率或热容量参数。<br>Monitor the drive's load rate or thermal capacity<br>parameters.|
|建议处理措施|① 减轻负载，优化运行曲线（如延长加减速时<br>间）；<br>Reduce load, optimize motion profile (e.g., extend|
|Recommended<br>Actions|acceleration/deceleration time).<br>② 确认过载保护参数设置合理。<br>Confirm the overload protection parameters are<br>set appropriately.|

##### **0x7121** （ **E126** ）：堵转故障（ **Stall Fault** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
|||驱动器检测到电机指令位置与实际位置偏差（位|
|||置误差）超过设定允许值并持续一定时间，判断<br>电机处于堵转状态。|
||产生机理|The drive detects that the deviation between the|
||Mechanism|commanded position and the actual position (position|
|0x7121||error) exceeds the set allowable value and persists for<br>a certain duration, determining the motor is in a stall<br>condition.|
||可能原因<br>Possible Causes|① 机械负载卡死；<br>Mechanical load jam.<br>② 扭矩不足（驱动器输出限制过低或负载惯性过|

---

**PDF page 109**

||大）；<br>Insufficient torque (drive output limit set too low<br>or load inertia too high).<br>③ 使能时电机处于异常位置被机械限位卡住。<br>Motor was at an abnormal position and jammed<br>against a mechanical limit when enabled.|
|---|---|
|确认方法<br>Verification Method|① 脱开负载，检查机械结构是否顺畅；<br>Disconnect the load, check if the mechanical<br>structure moves smoothly.<br>② 检查驱动器扭矩限制参数是否设置过小。<br>Check if the drive's torque limit parameters are set<br>too low.|
|建议处理措施<br>Recommended<br>Actions|① 排除机械卡死故障；<br>Eliminate mechanical jamming fault.<br>② 适当提高扭矩限制值（在机械安全允许范围<br>内）；<br>Appropriately increase the torque limit value<br>(within safe mechanical limits).<br>③ 提高负载惯量比。<br>Increase the load inertia ratio setting.|

##### **0x2351** （ **E127** ）：电机过载（ **Motor Overload** ）

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|
|||类似E125，但保护对象是电机。驱动器根据电机|
|0x2351|产生机理<br>Mechanism|电流和模型计算电机温升，超过设定值后报警。<br>Similar to E125, but the protected object is the motor.<br>The drive calculates motor temperature rise based on|
|||motor current and a model, triggering an alarm when|

---

**PDF page 110**

||it exceeds the set value.|
|---|---|
|可能原因<br>Possible Causes|同E123（电机过温），但此报警是基于计算模<br>型，而非直接温度传感器。<br>Same as E123 (Motor Overtemperature), but this<br>alarm is based on a calculation model, not a direct<br>temperature sensor.|
|确认方法<br>Verification Method|监控驱动器的电机负载率或热容量参数。<br>Monitor the drive's motor load rate or thermal<br>capacity parameters.|
|建议处理措施<br>Recommended<br>Actions|① 减轻负载，避免过载运行；<br>Reduce load, avoid overload operation.<br>② 核对电机过载保护参数设置；<br>Verify the motor overload protection parameter<br>settings.<br>③ 确保电机冷却良好。<br>Ensure good motor cooling.|

##### **0x7122** （ **E129** ）：电机缺相（ **Motor Phase Loss** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
|||驱动器检测输出到电机的三相电流中有一相或两|
||产生机理|相没有电流。|
||Mechanism|The drive detects that one or two phases of the three-|
|||phase current output to the motor have no current.|
|0x7122||① 电机动力线有一相断路或连接器接触不良；|
||可能原因<br>Possible Causes|Motor power line has an open circuit in one phase<br>or poor connector contact.<br>② 驱动器内部逆变桥有一相桥臂损坏（如|
|||MOSFET开路）。|

---

**PDF page 111**

||One phase leg of the drive's internal inverter<br>bridge is damaged (e.g., MOSFET open circuit).|
|---|---|
|确认方法<br>Verification Method|① 断电，检查电机三相接线；<br>Power off, check the motor's three-phase wiring.<br>② 用万用表测量电机三相线间的导通性。<br>Measure the continuity between motor phases<br>with a multimeter.|
|建议处理措施<br>Recommended<br>Actions|① 检查并紧固所有电机接线端子；<br>Check and tighten all motor terminal connections.<br>② 若线路正常，则驱动器内部故障，需返厂维<br>修。<br>If wiring is normal, the drive has an internal fault<br>and requires factory repair.|

##### **0x3210** （ **E130** ）：直流母线过压（ **DC Bus Overvoltage** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理|驱动器内部直流母线电容上的电压超过安全阈<br>值。|
||Mechanism|The voltage on the drive's internal DC bus capacitor|
|||exceeds the safety threshold.|
|||① 输入电源电压过高；|
|0x3210||Input power supply voltage is too high.<br>② 电机减速过快，再生能量无法及时释放（制动|
||可能原因|电阻未接、损坏或容量不足）；|
||Possible Causes|Motor decelerates too rapidly, regenerative energy<br>cannot be dissipated in time (braking resistor not|
|||connected, damaged, or insufficient capacity).<br>③ 制动电阻回路断路。|

---

**PDF page 112**

||Open circuit in the braking resistor loop.|
|---|---|
|确认方法<br>Verification Method|查看驱动器参数中的母线电压实时值。<br>Check the real-time DC bus voltage value in the drive<br>parameters.|
|建议处理措施<br>Recommended<br>Actions|① 检查输入电源电压；<br>Check the input power supply voltage.<br>② 延长减速时间；<br>Extend the deceleration time.<br>③ 增加泄放装置，检查、安装或更换合适的制动<br>电阻。|
||Add a braking unit, check, install, or replace a<br>suitable braking resistor.|

##### **0x3220** （ **E131** ）：直流母线欠压（ **DC Bus Undervoltage** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|驱动器内部直流母线电容上的电压低于正常工作<br>所需的最低阈值。<br>The voltage on the drive's internal DC bus capacitor<br>falls below the minimum threshold required for<br>normal operation.|
|0x3220|可能原因<br>Possible Causes|① 输入电源电压过低；<br>Input power supply voltage is too low.<br>② 瞬时停电；<br>Momentary power loss.<br>③ 电源容量不足，导致大电流启动时电压骤降；<br>Insufficient power supply capacity, causing a<br>voltage dip during high current startup.<br>④ 重负载下启动加速度过大，瞬间启动电流大；|

---

**PDF page 113**

||Excessive starting acceleration under heavy loa<br>d, causing high inrush current.<br>⑤ 过载或结构卡滞，导致瞬间启动电流过大。<br>Overload or mechanical jamming causing exce<br>ssive inrush starting current.|
|---|---|
|确认方法<br>Verification Method|用万用表测量驱动器输入端子电压。<br>Measure the voltage at the drive input terminals with<br>a multimeter.|
|建议处理措施<br>Recommended<br>Actions|① 检查电源电压；<br>Check the power supply voltage.<br>② 增大电源容量。<br>Increase the power supply capacity.|

##### **0xFF04** （ **E139** ）：内部错误（ **Internal Error** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|驱动器CPU自检时发现内部程序运行、逻辑或硬<br>件状态出现严重异常。这是一个综合性的严重故<br>障码。<br>The drive's CPU detected a severe anomaly in internal<br>program execution, logic, or hardware state during<br>self-test. This is a comprehensive, serious fault code.|
|0xFF04|可能原因<br>Possible Causes|驱动器内部硬件故障，如主控芯片、存储器、电<br>源电路等关键元件异常。<br>Internal drive hardware failure, e.g., anomalies in key<br>components like the main control chip, memory, or<br>power circuit.|
||确认方法<br>Verification Method|断电后重新上电，若故障立即或频繁出现，可基<br>本判定。<br>Cycle power. If the fault appears immediately or|

---

**PDF page 114**

||frequently upon restart, it can be preliminarily|
|---|---|
||determined.|
|建议处理措施<br>|① 断电重启；<br>Power cycle.|
|Recommended<br>Actions|② 返厂维修。<br>Return to factory for repair.|

##### **0xFF10** （ **E140** ）：驱动器参数初始化出错（ **Drive Parameter Initialization Error** ）

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|
||产生机理<br>Mechanism|驱动器上电时，无法从存储器中正确读取参数进<br>行初始化。<br>When powering on, the drive cannot correctly read<br>parameters from memory for initialization.|
||可能原因<br>Possible Causes|① 参数存储器（如EEPROM）损坏；<br>Parameter memory (e.g., EEPROM) damaged.<br>② 参数因干扰等原因被破坏。<br>Parameters corrupted due to interference or other|
|0xFF10||reasons.|
||确认方法<br>Verification Method|重启后观察，尝试能否进入参数设置界面。<br>Restart and observe, try to see if you can enter the<br>parameter setting interface.|
||建议处理措施|① 尝试恢复出厂设置；<br>Try restoring factory settings.|
||Recommended|② 若无效，需送修。|
||Actions|If unsuccessful, the drive needs to be sent for<br>repair.|

**0x6322** （ **E141** ）： **MCU** 参数初始化校验错误（ **MCU Parameter Initialization Check Error** ）

|报警代码<br>提示|内容|
|---|---|

---

**PDF page 115**

|**Alarm Code**|**Hint**|**Content**|
|---|---|---|
||产生机理<br>Mechanism|驱动器主控芯片（MCU）在初始化后，对自身内<br>存或相关参数进行校验时发现错误。<br>After initialization, the drive's main control chip<br>(MCU) found an error when checking its own<br>memory or related parameters.|
|0x6322|可能原因<br>Possible Causes|与E140类似，可能指向更核心的MCU或固件问<br>题。<br>Similar to E140, may indicate a more core MCU or<br>firmware issue.|
||确认方法<br>Verification Method|重启后观察，尝试能否进入参数设置界面。<br>Restart and observe, try to see if you can enter the<br>parameter setting interface.|
||建议处理措施<br>Recommended|① 尝试恢复出厂设置；<br>Try restoring factory settings.<br>② 若无效，需送修。|
||Actions|If unsuccessful, the drive needs to be sent for<br>repair.|

##### **0Xff06** （ **E146** ）：固件与驱动型号不兼容（ **MCU Parameter Initialization Check Error** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|检测固件版本与当前驱动器型号不兼容。<br>The detected firmware version is incompatible with<br>the current drive model.|
|0x6322|可能原因<br>Possible Causes|更新固件时使用了不匹配的版本。<br>An incompatible version was used during the<br>firmware update.|
||确认方法|重启后观察，尝试能否进入参数设置界面。|

---

**PDF page 116**

|Verification Method|Restart and observe, try to see if you can enter the|
|---|---|
||parameter setting interface.|
|建议处理措施<br>Recommended<br>Actions|① 联系FAE远程处理；<br>1.Contact FAE for remote assistance.<br>② 返厂维修；<br>2. Return to factory for repair.|

##### **0x6320** （ **E158** ）：参数 **EEPROM** 错误（ **Parameter EEPROM Error** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|驱动器无法正确访问或识别存储参数的EEPROM<br>存储器。此故障比“写入失败”更底层，指向存储<br>器本身的存取功能异常。<br>The drive cannot correctly access or recognize the<br>EEPROM memory storing parameters. This fault is<br>lower-level than a "write failure" and points to an<br>access function abnormality of the memory itself.|
|||① EEPROM存储器芯片彻底损坏或与MCU的通<br>信中断；|
|0x6320|可能原因<br>Possible Causes|EEPROM memory chip completely damaged or<br>communication with the MCU is interrupted.<br>② 存储器供电电路异常。<br>Abnormality in the memory's power supply<br>circuit.|
||确认方法<br>Verification Method|任何对参数的操作（读取、写入）都可能失败或<br>引发此报警。<br>Any parameter operation (read, write) may fail or<br>trigger this alarm.|
||建议处理措施|① 断电重启；|

---

**PDF page 117**

|Recommended|Power cycle.|
|---|---|
|Actions|② 若故障持续，需送修驱动器，更换EEPROM|
||芯片或控制板。|
||If the fault persists, the drive needs repair,|
||possibly requiring replacement of the EEPROM|
||chip or control board.|

##### **0xFF24** （ **E160** ）：请执行保存和断电重启动作（ **Please Save Parameters and Power Cycle** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|这是一个操作提示性报警，而非故障。通常在执<br>行了某些关键参数修改后，驱动器提示用户必须<br>进行保存和重启才能使新参数生效。<br>This is an operational reminder alarm, not a fault. It<br>typically appears after modifying certain critical<br>parameters, prompting the user to save and restart for<br>the changes to take effect.|
|0x FF24|可能原因<br>Possible Causes|① 修改了某些需要重启才能生效的参数（如电机<br>型号、编码器类型等）；<br>Modified parameters that require a restart to take<br>effect (e.g., motor type, encoder type).<br>② 驱动器正常的工作流程提示。<br>It is a normal workflow prompt from the drive.|
||确认方法<br>Verification Method|确认近期是否修改过关键参数。<br>Confirm if any critical parameters have been modified<br>recently.|
||建议处理措施<br>Recommended<br>Actions|① 保存参数：在驱动器操作界面上执行“参数保<br>存”或“写入EEPROM”操作；<br>Save parameters: Execute the "Save Parameters"|
|||第110页|

---

**PDF page 118**

|or "Write to EEPROM" operation on the drive's<br>interface.|
|---|
|② 断电重启：将驱动器完全断电，等待数秒后重|
|新上电，报警即可清除。|
|Power cycle: Completely power off the drive, wait|
|a few seconds, then power it back on. The alarm|
|will clear.|

##### **0xFF03** （ **E161** ）：请执行配置动作（ **Please Perform Configuration** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|这是一个初始化设置提示。表明驱动器尚未完成<br>必要的配置，无法正常启动运行。<br>This is an initialization setup prompt. It indicates that<br>the drive has not completed the necessary<br>configuration and cannot start operating normally.|
|0x FF03|可能原因<br>Possible Causes|① 驱动器参数被初始化（恢复出厂设置）后；<br>After the drive parameters have been initialized<br>(factory reset).<br>② 驱动器检测到电机或编码器型号等关键参数未<br>设置。|
|||The drive has detected that key parameters such as<br>the motor or encoder type are not set.|
||确认方法<br>Verification Method|查看电机型号、编码器类型等基本参数是否为0<br>或空白。<br>Check if basic parameters like motor model, encoder<br>type, etc., are set to 0 or are blank.|
||建议处理措施<br>Recommended|① 执行配置：进入驱动器的配置向导（或快速调<br>试功能）；|
|||第111页|

---

**PDF page 119**

|Actions|Perform configuration: Enter the drive's|
|---|---|
||configuration wizard (or quick setup function).|
||② 输入参数：正确设置电机参数（型号、额定电|
||流、转速等）、编码器类型、控制模式等;|
||Enter parameters: Correctly set motor parameters|
||(model, rated current, speed, etc.), encoder type,|
||control mode, etc.|
||③ 保存重启：完成后保存参数并断电重启。|
||Save and restart: After completion, save the|
||parameters and power cycle.|

##### **0x7510** （ **E203** ）：第一编码器通讯断线（ **Primary Encoder Communication Break** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|驱动器与电机内置的第一编码器之间的通讯信号<br>完全中断，无法收到任何反馈数据。<br>The communication signal between the drive and the<br>primary (first) encoder is completely interrupted, and<br>no feedback data is received.|
|||① 编码器反馈电缆断路、短路或连接器松动、损<br>坏；|
|0x7510|可能原因<br>Possible Causes|Encoder feedback cable open circuit, short circuit,<br>or loose/damaged connector.<br>② 编码器供电电源异常（如5V或VCC线断<br>路）；|
|||Abnormal encoder power supply (e.g., 5V or VCC<br>line open circuit).<br>③ 编码器本身损坏；|
|||Encoder itself is damaged.|

---

**PDF page 120**

||④ 驱动器编码器接口电路故障。<br>Encoder interface circuit fault in the drive.|
|---|---|
|确认方法|断电重启后依然存在。|
|Verification Method|The alarm persists after a power cycle.|
|建议处理措施<br>Recommended<br>Actions|返厂维修。<br>Return to factory for repair.|

##### **0x7511** （ **E204** ）：第二编码器通讯断线（ **Secondary Encoder Communication Break** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|驱动器与电机内置的第二编码器之间的通讯信号<br>完全中断，无法收到任何反馈数据。<br>The communication signal between the drive and the<br>secondary encoder is completely interrupted, and no|
|||feedback data is received.|
|0x7511|可能原因|编码器损坏。|
||Possible Causes|Encoder damage.|
||确认方法|断电重启后依然存在。|
||Verification Method|The alarm persists after a power cycle.|
||建议处理措施<br>Recommended<br>Actions|返厂维修。<br>Return to factory for repair.|

##### **0x7521** （ **E206** ）：编码器型号初始化失败（ **Encoder Type Initialization Failure** ）

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|
||产生机理|编码器识别异常。|
|0x7521|Mechanism|Encoder identification anomaly.|
||可能原因|编码器损坏。|

---

**PDF page 121**

|Possible Causes|Encoder damage.|
|---|---|
|确认方法|断电重启后依然存在。|
|Verification Method|The alarm persists after a power cycle.|
|建议处理措施<br>Recommended<br>Actions|返厂维修。<br>Return to factory for repair.|

##### **0x7515** （ **E209** ）：第一编码器 **CRC** 异常（ **Primary Encoder CRC Error** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理|驱动器能收到编码器数据，但循环冗余校验<br>（CRC）错误，表明数据传输过程中受到干扰，<br>数据包内容不正确。|
||Mechanism|The drive receives encoder data, but a Cyclic<br>Redundancy Check (CRC) error occurs, indicating<br>data corruption during transmission.|
|0x7515|可能原因<br>Possible Causes|① 强电磁干扰；<br>Strong electromagnetic interference.<br>② 编码器或驱动器接口电路不稳定。<br>Unstable encoder or drive interface circuit.|
||确认方法<br>Verification Method|确保环境无强电磁干扰，重启。<br>Ensure the environment is free of strong EMI, then<br>restart.|
||建议处理措施<br>Recommended<br>Actions|若异常，返厂维修。<br>If the alarm persists, return to factory for repair.|

##### **0x7513** （ **E210** ）：第二编码器 **CRC** 异常（ **Secondary Encoder CRC Error** ）

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|

---

**PDF page 122**

||产生机理<br>Mechanism|驱动器能收到编码器数据，但循环冗余校验<br>（CRC）错误，表明数据传输过程中受到干扰，<br>数据包内容不正确。<br>The drive receives encoder data, but a Cyclic<br>Redundancy Check (CRC) error occurs, indicating<br>data corruption during transmission.|
|---|---|---|
|0x7513|可能原因<br>Possible Causes|① 强电磁干扰；<br>Strong electromagnetic interference.<br>② 编码器或驱动器接口电路不稳定。<br>Unstable encoder or drive interface circuit.|
||确认方法<br>Verification Method|确保环境无强电磁干扰，重启。<br>Ensure the environment is free of strong EMI, then<br>restart.|
||建议处理措施<br>Recommended<br>Actions|若异常，返厂维修。<br>If the alarm persists, return to factory for repair.|

##### **0x7514** （ **E212** ）：双编码器位置偏差过大（ **Dual Encoder Position Deviation Excessive** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
|||在双编码器系统（如电机端编码器+负载端光栅|
|||尺）中，驱动器检测到两个编码器反馈的位置差|
|0x7514|产生机理<br>Mechanism|值超过了允许的公差范围。<br>In a dual-encoder system (e.g., motor encoder + load-<br>side linear encoder), the drive detects that the|
|||difference between the two encoder feedback|
|||positions exceeds the allowable tolerance.|
||可能原因|① 机械传动存在背隙或弹性变形；|
||Possible Causes|Mechanical transmission has backlash or elastic|

---

**PDF page 123**

||deformation.|
|---|---|
||② 其中一个编码器零点偏移或损坏;<br>One encoder's zero offset is incorrect or the<br>encoder is damaged.<br>③ 位置偏差过大报警阈值设置过小。<br>Position deviation alarm threshold is set too small.|
|确认方法<br>Verification Method|分别观察两个编码器的位置反馈值。<br>Observe the position feedback values of both<br>encoders separately.|
|建议处理措施|① 重新校准编码器零点；<br>Recalibrate the encoder zeros.<br>② 根据实际机械精度，适当调整“双编码器位置|
|Recommended|偏差限制”参数。|
|Actions|Adjust the "Dual Encoder Position Deviation<br>Limit" parameter based on the actual mechanical<br>accuracy.|

##### **0x7512** （ **E213** ） **:** 扭矩传感器通信异常（ **Torque Sensor Communication Abnormal** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理|检测到扭矩传感器通讯出现异常。|
||Mechanism|Torque Sensor Communication Anomaly Detected|
|||① 扭矩传感器连线断线、短接或松动；|
|0x7512|可能原因<br>Possible Causes|Disconnection, short circuit, or loose connection in the<br>torque sensor wiring;<br>② 扭矩传感器内部故障。|
|||Internal fault within the torque sensor.|
||确认方法|① 确认扭矩传感器接线是否松动；|
||Verification Method|Verify that the torque sensor connections are secure;|

---

**PDF page 124**

||② 测量扭矩传感器是否正常工作。<br>Measure the torque sensor to confirm proper<br>operation.|
|---|---|
||① 检查扭矩传感器线缆是否正常，连接是否正|
|建议处理措施<br>Recommended<br>Actions|常；<br>Inspect the torque sensor cable for damage and ensure<br>all connections are secure;<br>② 维修或更换新的扭矩传感器。|
||Repair or replace the faulty torque sensor.|

##### **0xFF11** （ **E230** ）：加载电机参数出错

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|驱动器尝试从内部存储器或外部配置中加载电机<br>参数（如电阻、电感、惯量等）时失败，参数无<br>效或不存在。<br>The drive failed to load motor parameters (e.g.,<br>resistance, inductance, inertia) from internal memory<br>or external configuration; the parameters are invalid<br>or do not exist.|
|0xFF11|可能原因<br>Possible Causes|电机参数文件损坏或丢失。<br>Motor parameter file is corrupted or missing.|
||确认方法<br>Verification Method|重启查看电机型号等参数。<br>Check the motor model and other parameters after<br>restarting.|
||建议处理措施<br>Recommended<br>Actions|返厂维修。<br>Return to factory for repair.|

**0x5454** （ **E301** ）：驱动禁止输入保护（ **STO** ） **Drive Safe Torque Off (STO)**

---

**PDF page 125**

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|当监控电路检测到两路输入信号状态不一致（一<br>路为有效高电平，另一路为无效低电平），或两路<br>均为无效电平时，即判定为“STO激活”条件满<br>足。<br>When the monitoring circuit detects that the two input<br>signals are inconsistent (one at a valid high level and<br>the other at an invalid low level) or that both are at an<br>invalid low level, the "STO activated" condition is<br>determined to be met.|
|0x5454|可能原因<br>Possible Causes|① 安全设备动作：急停按钮按下；<br>Safety Device Actuation: The emergency stop<br>button is pressed;<br>② 电源或线路问题：供给STO回路的外部24V<br>安全电源丢失或电压过低，信号线缆接触不<br>良；<br>Power Supply or Wiring Issues: Loss or<br>undervoltage of the external 24V safety power<br>supply for the STO circuit; poor contact in the<br>signal cable.<br>③ 配置与接线错误：单路接线错误。<br>Configuration or Wiring Error: Incorrect single-<br>channel wiring.|
||确认方法<br>Verification Method|① 查看状态：测试STO1/2引脚电平；<br>Check Status: Test the voltage levels at the<br>STO1/STO2 pins.<br>② 排查外部回路：检查所有急停按钮是否复位。|

---

**PDF page 126**

||Inspect External Circuit: Check if all emergency<br>stop buttons are reset.|
|---|---|
||① 复位安全设备：无安全隐患的情况下，复位；|
||Reset Safety Devices: Reset them after confirming|
|建议处理措施<br>Recommended<br>Actions|no safety hazards exist.<br>② 驱动器复位；<br>Reset the drive.<br>③ 检查与修复：更换线缆与按钮。|
||Inspect and Repair: Check and replace cables or|
||buttons if necessary.|

##### **0x8611** （ **E302** ）：位置偏差过大（ **Position Error Excessive** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|驱动器的位置控制环检测到“指令位置”与编码器<br>反馈的“实际位置”之间的差值（即位置误差）超<br>过了预设的“位置偏差超差”限制值。<br>The drive's position control loop detects that the<br>difference between the commanded position and the<br>actual position feedback (position error) exceeds the<br>preset "position error excessive" limit.|
|0x8611|可能原因|① 负载过大或阻力突变：电机扭矩不足，无法跟<br>上指令位置；<br>Excessive load or sudden change in resistance:<br>Motor torque is insufficient to follow the|
||Possible Causes|command.<br>② 伺服增益过低：位置环或速度环PID增益设置<br>太低，系统响应慢;|
|||Servo gains too low: Position or speed loop PID|

---

**PDF page 127**

||gains are set too low, causing slow system<br>response.<br>③ 机械卡死：导致电机完全无法转动；<br>Mechanical jam: Motor is completely unable to<br>rotate.<br>④ 指令位置变化过快：过高的位置指令斜率或速<br>度；<br>Commanded position changes too fast: Excessive<br>position command slope or speed.<br>⑤ 编码器反馈异常：反馈信号错误导致驱动器误<br>判。<br>Encoder feedback anomaly: Incorrect feedback<br>signal causing drive misjudgment.|
|---|---|
|确认方法<br>Verification Method|① 检查机械负载是否顺畅，有无卡滞；<br>Check if the mechanical load moves smoothly,<br>and for any jamming.<br>② 监控实时位置误差值，观察其变化趋势；<br>Monitor the real-time position error value and<br>observe its trend.<br>③ 检查位置偏差限制参数设置是否合理。<br>Check if the position error limit parameter is set<br>appropriately.|
||① 排除机械故障：解决卡死、润滑不良等问题；|
|建议处理措施|Eliminate mechanical faults: Resolve jams, poor|
|Recommended|lubrication, etc.|
|Actions|② 优化伺服增益：适当提高位置环增益和速度环<br>增益；|

---

**PDF page 128**

|Optimize servo gains: Appropriately increase the|
|---|
|position and speed loop gains.|
|③ 调整运行参数：降低指令速度或加速度，使运|
|动曲线更平滑；|
|Adjust motion parameters: Reduce the command|
|speed or acceleration to smooth the motion<br>profile.|
|④ 核对参数：确保位置偏差限制值设置符合应用<br>需求。|
|Verify parameters: Ensure the position error limit|
|is set appropriately for the application.|

##### **0x8400** （ **E303** ）：速度偏差过大（ **Velocity Error Excessive** ）

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|
||产生机理<br>Mechanism|驱动器的速度控制环检测到“指令速度”与编码器<br>反馈的“实际速度”之间的差值超过了允许范围。<br>The drive's speed control loop detects that the<br>difference between the commanded speed and the|
|||actual speed feedback exceeds the allowed range.|
|0x8400|可能原因<br>Possible Causes|① 负载波动剧烈或过大：电机扭矩不足以维持设<br>定速度；<br>Severe or excessive load fluctuations: Motor torque<br>is insufficient to maintain the set speed.<br>② 速度环增益设置不当：增益过低导致响应慢，<br>或过高引起震荡;<br>Improper speed loop gain settings: Gains too low<br>cause slow response; too high cause oscillation.<br>③ 加速度设置过大：启动/制动时需要的扭矩瞬间|

---

**PDF page 129**

||超过驱动器输出能力。<br>Acceleration set too high: The required torque<br>during start/stop exceeds the drive's output<br>capability.<br>① 观察速度指令和速度反馈的实时曲线；<br>|
|---|---|
|确认方法|Observe the real-time curves of the speed<br>command and speed feedback.|
|Verification Method|② 检查负载是否在运行中发生突变。|
||Check if the load changes abruptly during<br>operation.|
||① 优化增益：重新进行速度环PID参数整定；|
||Optimize gains: Re-tune the speed loop PID|
|建议处理措施<br>Recommended<br>Actions|parameters.<br>② 减轻负载：检查并稳定负载；<br>Reduce load: Check and stabilize the load.<br>③ 调整加减速时间：延长加速度和减速度时间。<br>Adjust acceleration/deceleration time: Increase the|
||acceleration and deceleration times.|

##### **0x8401** （ **E304** ）：过速故障（ **Overspeed Fault** ）

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|
|||编码器反馈的实际转速超过了驱动器设定的“速度|
|0x8401|产生机理<br>Mechanism|超差”限制值。这是一个严重的安全保护功能。<br>The actual speed measured from the encoder exceeds<br>the drive's set "speed overshoot" limit. This is a|
|||critical safety protection function.|
||可能原因|① 位置环增益过高导致“飞车”：位置误差积累|

---

**PDF page 130**

|Possible Causes|后，速度指令变得极大；<br>Position loop gain too high causing "runaway":<br>Accumulated position error leads to a very high<br>speed command.<br>② 指令速度源异常：上位机发出了错误的速度指<br>令;<br>Commanded speed source is abnormal: The host<br>PC sends an erroneous speed command.<br>③ 速度限制参数设置错误：设置值远低于实际可<br>能达到的转；<br>Speed limit parameter incorrectly set: The set<br>value is much lower than the speed the motor can<br>actually achieve.<br>④ 编码器反馈错误：反馈信号异常导致驱动器误<br>读转速。<br>Encoder feedback error: Anomalous feedback<br>signal causes the drive to misread speed.|
|---|---|
|确认方法|① 检查速度限制相关参数；<br>Check the speed limit related parameters.<br>② 检查上位机指令是否正常；|
|Verification Method|Check if the host PC commands are normal.<br>③ 检查编码器线路。<br>Check the encoder wiring.|
|建议处理措施<br>Recommended<br>Actions|① 检查参数：确认速度限制值设置正确；<br>Check parameters: Confirm the speed limit is set<br>correctly.<br>② 稳定控制信号：确保上位机指令正确无误；|

---

**PDF page 131**

|Stabilize the control signal: Ensure host PC<br>commands are correct.|
|---|
|③ 调整增益：避免位置环过冲和震荡。|
|Adjust gains: Avoid position loop overshoot and|
|oscillation.|

##### **0xFF35** （ **E308** ）：电子齿轮比计算溢出（ **Electronic Gear Ratio Calculation Overflow** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|在设置电子齿轮比分子和分母时，计算得到的脉<br>冲当量超出了驱动器的内部数据处理范围（通常<br>是32位寄存器无法表示）。<br>When setting the electronic gear ratio numerator and<br>denominator, the calculated pulse equivalent exceeds<br>the drive's internal data processing range (typically a<br>32-bit register overflow).|
|0xFF35|可能原因<br>Possible Causes|① 电子齿轮比的分子或分母数值设置得过大；<br>The numerator or denominator of the electronic<br>gear ratio is set too large.<br>② 分子和分母的比值是一个极大或极小的无理<br>数，无法用设定值有效近似。<br>The ratio is an extremely large or small irrational<br>number that cannot be effectively approximated<br>with the set values.|
||确认方法<br>Verification Method|检查电子齿轮比参数的设置值<br>Check the settings of the electronic gear ratio<br>parameters.|
||建议处理措施<br>Recommended|① 简化比值：尽量将电子齿轮比（分子/分母）化<br>简为不可再约分的整数比；|

---

**PDF page 132**

|Actions|Simplify the ratio: Reduce the electronic gear ratio|
|---|---|
||(numerator/denominator) to an irreducible fraction|
||of integers.|
||② 调整数值：在满足精度要求的前提下，适当减|
||小分子和分母的数值，避免使用极大的数。|
||Adjust values: Appropriately reduce the numerator|
||and denominator values while meeting precision|
||requirements, avoid using extremely large<br>numbers.|

##### **0xFF36** （ **E309** ）：电子齿轮比超范围（ **Electronic Gear Ratio Out of Range** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|在设置后的电子齿轮比导致电机每转所需指令脉<br>冲数超过了驱动器允许的最小值或最大值。<br>The set electronic gear ratio results in a commanded<br>pulses per revolution (PPR) value that exceeds the<br>minimum or maximum limit allowed by the drive.|
|0xFF36|可能原因<br>Possible Causes|① 电子齿轮比设置不当，使得等效脉冲数过低<br>（导致转速分辨率不足）或过高（导致速度上<br>限过低）；<br>Improper electronic gear ratio setting, causing<br>equivalent PPR to be too low (insufficient speed<br>resolution) or too high (low speed limit).<br>② 参数设置错误。<br>Incorrect parameter setting.|
||确认方法<br>Verification Method|计算等效脉冲数（=编码器线数×电子齿轮比），<br>看是否在驱动器规格范围内；<br>Calculate the equivalent PPR (= encoder lines ×|

---

**PDF page 133**

||electronic gear ratio) and check if it's within the<br>drive's specification range.|
|---|---|
||重新计算：根据机械传动比和需要的精度，重新|
||计算并设置合理的电子齿轮比，确保结果在驱动|
|建议处理措施|器允许范围内。|
|Recommended|Recalculate: Based on the mechanical gear ratio and|
|Actions|required precision, recalculate and set a reasonable|
||electronic gear ratio, ensuring it's within the drive's|
||allowable range.|

##### **0xFF20** （ **E323** ）：紧急停机（ **Emergency Stop** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|驱动器的紧急停机（E-Stop）安全输入信号被触<br>发。这是一个最高优先级的安全功能。<br>The Emergency Stop (E-Stop) safety input signal of<br>the drive is triggered. This is the highest priority<br>safety function.|
|0xFF20|可能原因<br>Possible Causes|① 设备上的急停按钮被按下；<br>The emergency stop button on the equipment is<br>pressed.<br>② 安全回路被触发。<br>The safety circuit is triggered.|
||确认方法<br>Verification Method|检查急停回路；<br>Check the emergency stop circuit.|
||建议处理措施<br>Recommended<br>Actions|清除报警：在安全条件满足后，清除驱动器报<br>警。<br>Clear alarm: After safety conditions are met, clear the<br>drive alarm.|

---

**PDF page 134**

##### **0xFF31** （ **E401** ）： **EtherCAT** 丢包（ **EtherCAT Packet Loss** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
||产生机理<br>Mechanism|EtherCAT主站检测到在通讯过程中有数据帧丢<br>失，导致通讯可靠性下降。<br>The EtherCAT master detects lost data frames during<br>communication, reducing communication reliability.|
|0xFF31|可能原因<br>Possible Causes|① 网络物理连接不良：网线接头松动、网线损<br>坏；<br>Poor physical network connection: Loose network<br>cable connectors, damaged cable.<br>② 电磁干扰：网线未使用屏蔽线或屏蔽层未接<br>地，受干扰导致数据错误；<br>EMI: Unshielded network cable or improper<br>shield grounding, causing data errors.<br>③ 网络负载过重：周期设置过短，或网络中从站<br>数量过多。<br>Excessive network load: Communication cycle<br>time is too short, or too many slaves in the<br>network.|
||确认方法<br>Verification Method|① 使用EtherCAT主站软件查看通讯错误计数；<br>Use the EtherCAT master software to check<br>communication error counters.<br>② 检查网线连接和质量。<br>Check network cable connection and quality.|
||建议处理措施<br>Recommended<br>Actions|① 检查物理连接：重新插拔网线，确保插紧。使<br>用高质量的标准网线；<br>Check physical connections: Re-seat network|

---

**PDF page 135**

|cables, ensure they are tight. Use high-quality|
|---|
|standard cables.|
|② 抗干扰：使用屏蔽双绞线（STP）并确保屏蔽<br>层良好接地；|
|Reduce interference: Use shielded twisted pair|
|(STP) cables and ensure the shield is properly<br>grounded.|
|③ 优化网络：适当延长通讯周期，或优化网络拓<br>扑。|
|Optimize network: Increase the communication<br>cycle time appropriately, or optimize the network<br>topology.|

##### **0xFF32** （ **E402** ）： **EtherCAT** 通讯状态未进（ **OP EtherCAT Communication State Not**

##### **Operational** ）

|报警代码<br>**Alarm Code**|提示<br>**Hint**|内容<br>**Content**|
|---|---|---|
|||EtherCAT网络未能成功进入“操作”（OP）状态。<br>OP状态是进行过程数据交换（PDO）的正常工作|
||产生机理<br>Mechanism|状态。<br>The EtherCAT network failed to successfully enter the<br>"Operational" (OP) state. The OP state is the normal|
|0xFF32||working state for Process Data Object (PDO)<br>exchange.|
|||① 从站配置错误：从站ESI文件不匹配或配置参|
||可能原因<br>Possible Causes|数有误；<br>Slave configuration error: Slave ESI file mismatch<br>or incorrect configuration parameters.|
|||② 从站未准备就绪：某个从站存在故障或未初始|

---

**PDF page 136**

||化完成；<br>Slave not ready: A slave device has a fault or is<br>not initialized.<br>③ 网络接线错误：端口接反或环路。<br>Network wiring error: Ports reversed or loop<br>formed.|
|---|---|
|确认方法<br>Verification Method|在主站配置软件中查看所有从站的状态，找到停<br>留在“初始化”或“预操作”状态的从站。<br>In the master configuration software, check the state<br>of all slaves and identify any stuck in "Init" or "Pre-<br>Operational" state.|
|建议处理措施<br>Recommended<br>Actions|① 检查配置：核对从站型号、固件版本与配置文<br>件是否一致；<br>Check configuration: Verify slave model,<br>firmware version, and configuration file<br>compatibility.<br>② 检查从站：排查故障从站，确认其自身工作正<br>常；<br>Check slave device: Troubleshoot the faulty slave,<br>confirm it is functioning correctly.<br>③ 检查接线：确保网络是菊花链式拓扑，无环<br>路。|
||Check wiring: Ensure the network uses a daisy-<br>chain topology without loops.|

**0xFF30** （ **E403** ）： **EtherCAT** 通讯状态未进（ **OP EtherCAT Communication State Not OP** ）

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|

---

**PDF page 137**

||产生机理<br>Mechanism|EtherCAT主站检测到与第一个从站之间的物理连<br>接断开。<br>The EtherCAT master detects a physical<br>disconnection from the first slave device.|
|---|---|---|
|0xFF30|可能原因<br>Possible Causes|① 主站端口到第一个从站端口的网线未连接；<br>The network cable from the master's port to the<br>first slave's IN port is not connected.<br>② 网线断路；<br>Open circuit in the network cable.<br>③ 主站或第一个从站的网络端口物理损坏。<br>Physical damage to the network port on the master<br>or the first slave.|
||确认方法<br>Verification Method|检查主站“OUT”端口到第一个从站“IN”端口的网<br>线是否接好。<br>Check if the cable from the master's "OUT" port to<br>the first slave's "IN" port is properly connected.|
||建议处理措施<br>Recommended<br>Actions|① 连接网线：确保网线牢固插入主站和第一个从<br>站的端口中；<br>Connect cable: Ensure the cable is firmly plugged<br>into the master and the first slave's ports.<br>② 更换网线：使用已知良好的网线替换测试。<br>Replace cable: Test with a known-good network<br>cable.|

##### **0xFF34** （ **E404** ）：指令插补周期不支持

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|
|0xFF34|产生机理|上位机发送的指令周期与驱动器内部设定的循环|

---

**PDF page 138**

|Mechanism|周期不匹配或不被支持。<br>The command cycle sent by the host PC does not<br>match or is not supported by the drive's internal cycle<br>time setting.|
|---|---|
|可能原因<br>Possible Causes|① 上位机设置的指令周期过短，超过了驱动器的<br>处理能力；<br>The command cycle set by the host is too short,<br>exceeding the drive's processing capability.<br>② 驱动器与主站的周期同步模式设置错误。<br>Incorrect cycle synchronization mode setting<br>between the drive and the master.|
|确认方法|对比主站设置指令周期和驱动器支持的周期范<br>围。|
|Verification Method|Compare the host's command cycle with the drive's<br>supported cycle time range.|
||① 调整周期：将主站的指令周期设置为驱动器支<br>持的范围之内；<br>Adjust the cycle: Set the host's command cycle|
|建议处理措施|within the drive's supported range.|
|Recommended<br>Actions|② 核对同步模式：确保驱动器的同步模式（如<br>DC模式）设置与主站一致。<br>Check sync mode: Ensure the drive's<br>synchronization mode (e.g., DC mode) is<br>consistent with the master's setting.|

##### **0xFF33** （ **E405** ）： **PDO** 配置超出数量限制（ **PDO Configuration Exceeds Quantity Limit** ）

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|
|0xFF33|产生机理|在EtherCAT网络组态时，为驱动器分配的过程数|

---

**PDF page 139**

|Mechanism|据对象（PDO）数量或总数据量超过了驱动器内<br>部缓存的能力。<br>During EtherCAT network configuration, the number<br>or total data size of Process Data Objects (PDO)<br>assigned to the drive exceeds its internal buffer<br>capacity.|
|---|---|
||① 在主站软件中勾选了过多不必要的PDO映射<br>条目；|
|可能原因<br>Possible Causes|Too many unnecessary PDO mapping entries are<br>selected in the master software.<br>② 驱动器支持的PDO数量有限。<br>The drive supports a limited number of PDOs.|
|确认方法|在主站配置软件中查看为驱动器分配的PDO列表<br>和大小。|
|Verification Method|View the list and size of PDOs assigned to the drive in<br>the master configuration software.|
|建议处理措施|优化PDO映射：只勾选应用所必需的PDO条<br>目，移除不必要的条目以节省资源。|
|Recommended<br>Actions|Optimize PDO mapping: Select only the PDO entries<br>essential for the application, and remove unnecessary<br>ones to save resources.|

**0x8130** （ **E406** ）：心跳丢失（ **0x1016** 消费者心跳超时） **Heartbeat Lost (0x1016 Consumer**

##### **Heartbeat Timeout)**

|报警代码|提示|内容|
|---|---|---|
|**Alarm Code**|**Hint**|**Content**|
|0x8130|产生机理<br>Mechanism|在总线通讯系统中，驱动器作为心跳消费者<br>（Heartbeat Consumer），在设定的超时时间内，未<br>能检测到主站（心跳生产者Heartbeat Producer）|

---

**PDF page 140**

||发送的心跳报文，从而触发了心跳丢失保护。<br>In a bus communication system, the drive acts as a<br>Heartbeat Consumer. It triggers a heartbeat loss<br>protection because it fails to detect the heartbeat<br>messages sent by the master (Heartbeat Producer)<br>within the configured timeout period.|
|---|---|
|可能原因<br>Possible Causes|① 主站程序已停止运行、复位或发生异常故障；<br>The master (PLC or upper controller) program has<br>stopped running, reset, or encountered an error;<br>② 通讯电缆接头松动、断线或受到强电磁干扰；<br>The communication cable connector is loose,<br>broken, or subject to strong electromagnetic<br>interference;<br>③ 驱动器的“消费者心跳超时时间（0x1016）”<br>设置过短，小于主站实际心跳周期（0x1017）；<br>The "Consumer Heartbeat Timeout Time"<br>(0x1016) of the drive is set too short, which is less<br>than the actual heartbeat cycle (0x1017) of the<br>master;<br>④ 总线负载率过高，导致心跳报文严重丢失。<br>The bus load is too high, resulting in severe loss<br>of heartbeat messages.|
|确认方法<br>Verification Method|使用调试软件或总线抓包工具进行监控，观察是<br>否持续接收到对应节点ID的心跳报文（COB-ID =<br>0x700 + Node-ID），并核对主站与从站的心跳时间<br>参数配置。<br>Use debugging software or a bus packet capture tool|

---

**PDF page 141**

||to monitor whether the heartbeat messages<br>corresponding to the node ID (COB-ID = 0x700 +<br>Node-ID) are continuously received, and check the<br>heartbeat time parameter configuration of both the<br>master and the slave.|
|---|---|
||① 检查主站（PLC/控制器）的运行状态，确保其<br>处于正常运行或通讯开启状态；<br>Check the running status of the master<br>(PLC/controller) to ensure it is in normal running or<br>communication enabled state;<br>② 检查通讯线缆连接，确保接头紧固、屏蔽层可|
|建议处理措施|靠接地并远离强电干扰源；|
|Recommended<br>Actions|Inspect communication cable connections, ensuring<br>secure connectors, reliable grounding of the shield,<br>and distance from strong power interference sources;<br>③ 适当增大0x1016参数的超时时间设定值（建<br>议设定为实际心跳周期的1.5~2倍以上）。<br>Appropriately increase the timeout setting value of<br>parameter 0x1016 (it is recommended to set it to more<br>than 1.5 to 2 times the actual heartbeat cycle).|

---

**PDF page 142**

六、TwinCAT 主站控制

### TwinCAT Master Control

#### 6.1 软件安装

Software Installation

请从 Beckhoff 官网下载最新版 TwinCAT3 软件（如 TC31-FULL-Setup.3.1.4024.35）， 并按照安装向导完成安装。

Please download the latest version of TwinCAT3 software (such as TC31-FULLSetup.3.1.4024.35) from the Beckhoff official website and follow the installation wizard to complete the installation.

#### 6.2 ESI 文件放置

ESI File Placement

PHU&RHU 的 EtherCAT 从站配置文件为 XML 格式（即 ESI 文件），文件名如下： The PHU&RHU EtherCAT slave configuration file is in XML format (i.e., ESI file), and the

file name is as follows:

EYOU_ServoModule.xml

请将该文件放置于 Beckhoff TwinCAT3 指定的 ESI 文件路径下：

Please place this file in the ESI file path specified by Beckhoff TwinCAT3:

C:\TwinCAT\3.1\Config\Io\EtherCAT

---

**PDF page 143**

#### 6.3 新建工程

#### Creating a New Project

![figure, page 143](communication-manual-v1.12-figures/p143-1.png)

```text
步骤 操作 图例
Step Operation  Illustration
新建 TwinCAT 工程
Create a new TwinCAT
project
1
新建 TwinCAT 工程
Create a new TwinCAT
project
扫描从站设备
2
Scan for slave devices
```

---

**PDF page 144**

![figure, page 144](communication-manual-v1.12-figures/p144-1.png)

```text
步骤 操作 图例
Step Operation  Illustration
```

---

**PDF page 145**

![figure, page 145](communication-manual-v1.12-figures/p145-1.png)

```text
步骤 操作 图例
Step Operation  Illustration
从站配置
Slave device configuration
3
```

---

**PDF page 146**

![figure, page 146](communication-manual-v1.12-figures/p146-1.png)

```text
步骤 操作 图例
Step Operation  Illustration
DC 模式，周期默认 2ms
Distributed Clock (DC)
mode, cycle time (default:
2ms)
激活
Activate the configuration
4
```

#### 6.4 PDO 配置

#### PDO Configuration

---

**PDF page 147**

本章节基于 Beckhoff TwinCAT3 主站对 PDO 动态配置具体操作步骤如下：

This chapter outlines the specific operational steps for PDO dynamic configuration using the Beckhoff TwinCAT3 master station as follows:

双击 Drive 1（EYOU_ServoModule），在右侧找到 Process Data，默认配置使用的映 射参数在 PDO List 中。

Double-click Drive 1 (EYOU_ServoModule), locate Process Data on the right side, and the

default mapping parameters used in the PDO List。

![figure, page 147](communication-manual-v1.12-figures/p147-1.png)

```text
图 6-1 PDO List 的位置
```

Figure 6-1 Position of PDO List

选择 0x1A00(TxPDO)，以 0x1A00 为例，在 PDO Content 中添加或删除参数来改变映 射对象。新映射对象可以直接插入也可以附加到末尾，添加好的参数可以在 PDO content 中看到。

elect 0x1A00 (TxPDO). For example, with 0x1A00, add or remove parameters in PDO Content to modify the mapped object. The new mapped object can be inserted directly or appended to the end.

---

**PDF page 148**

![figure, page 148](communication-manual-v1.12-figures/p148-1.png)

图 6-2 插入新映射对象

Figure 6-2 Insert new mapping object

![figure, page 148](communication-manual-v1.12-figures/p148-2.png)

图 6-3 可插入对象列表

Figure 6-3 Insertable Object List

---

**PDF page 149**

![figure, page 149](communication-manual-v1.12-figures/p149-1.png)

图 6-4 确认修改

Figure 6-4 Confirm modification

选择 0x1600(TxPDO)，以 0x1600 为例，在 PDO Content 中添加或删除参数来改变映 射对象。新映射对象可以直接插入也可以附加到末尾，添加好的参数可以在 PDO content 中看到。

elect 0x1A00 (TxPDO). For example, with 0x1A00, add or remove parameters in PDO Content to modify the mapped object. The new mapped object can be inserted directly or appended to the end.

![figure, page 149](communication-manual-v1.12-figures/p149-2.png)

###### 图 6-5 成功插入新映射对象

Figure 6-5 Successful insertion of new mapping object

![figure, page 149](communication-manual-v1.12-figures/p149-3.png)

```text
图 6-6  插入新映射对象
```

Figure 6-6 Insert new mapping object

---

**PDF page 150**

![figure, page 150](communication-manual-v1.12-figures/p150-1.png)

![figure, page 150](communication-manual-v1.12-figures/p150-2.png)

```text
图 6-7  可插入对象列表
Figure 6-7 Insertable object list
图 6-8  确认修改
```

Figure 6-8 Confirm modification

当 PDO 映射被更改时，TwinCAT 会自动更新启动脚本，以便在 PREOP=>OP 时发 送到从站驱动器。按照 DSP402 标准协议，映射对象自动链接到使用标准对象的轴。 其他映射对象需要手动连接 PDO。

When the PDO mapping is modified, TwinCAT automatically updates the startup script to send commands to slave drives during the PREOP=>OP phase. In accordance with the DSP402 standard protocol, the mapped objects are automatically linked to the axes using standard objects. Other mapping objects require manual PDO connection.

```text
第 143  页
```

---

**PDF page 151**

![figure, page 151](communication-manual-v1.12-figures/p151-1.png)

图 6-9 脚本更新

Figure 6-9 Script Update

---

**PDF page 152**

#### 6.5 运动控制

#### Motion Control

![figure, page 152](communication-manual-v1.12-figures/p152-1.png)

```text
步骤 操作 图例
Step Operation  Illustration
电机上使能
1
Enable the motor servo
电机点动
Jog the motor
```

---

**PDF page 153**

### 七、附录

### Appendix

#### 7.1 对象字典详解

Object Dictionary Detailed Explanation

##### 7.1.1 对象数据存储与类型

Object Data Storage and Types

表 7-1 对象字典索引区域划分概览

Table 7-1 Overview of Object Dictionary Index Areas

|**Index Range**|**Description**|
|---|---|
|0000h|Reserved|
|0001h~ 025Fh|数据类型<br>Data Types|
|0260h ~ 0FFFh|Reserved|
|1000h~1FFFh|通讯对象子协议区<br>Communication Profile Area|
|2000h ~5FFFh|制造商特定子协议区<br>Manufacturer-Specific Profile Area|
|6000h ~9FFFh|标准化设备子协议区<br>Standardized Device Profile Area|
|A000h~AFFFh|网络变量（符合IEC61131-3）<br>Network Variables (compliant with IEC 61131-3)|
|B000h ~ BFFFh|用于路由网关的系统变量<br>System Variables for Routing Gateways|
|C000h ~ FFFFh|Reserved|

---

**PDF page 154**

表 7-2 数据类型

Table 7-2 Data Types

|**Index**|**Name**|**Type**|**Description**|**Bits**|**Range**|
|---|---|---|---|---|---|
|0x0001|BOOLAN|BOOL|False/True|1|0,1|
|0x0002|INTEGER8|SINT|Short integer|8|- 2<sup>7</sup>~2<sup>7</sup> −1|
|0x0003|INTEGER16|INT|Integer|16|-2<sup>15</sup>~2<sup>15</sup> −1|
|0x0004|INTEGER32|DINT|Double integer|32|- 2<sup>31</sup>~2<sup>31</sup> −1|
|0x0015|INTEGER64|LINT|Long integer|64|-2<sup>63</sup>~2<sup>63</sup>−1|
|0x0005|UNSIGNED8|USINT|Unsigned Short<br>integer|8|0~2<sup>8</sup> −1|
|0x0006|UNSIGNED16|UINT|Unsigned Integer||0~2<sup>16</sup> −1|
|0x0007|UNSIGNED32|UDINT|Unsigned Double<br>integer|32|0~2<sup>32</sup> −1|
|0x001B|UNSIGNED64|ULINT|Unsigned Long<br>integer||0~2<sup>64</sup> −1|
|0x0009|VISIBLE_STRING|STRING<br>（n）|VisibleString<br>(loctetperchaRa<br>cter)|8*n|-|
|0x000A|OUTETSTRUNG|ARRAY<br>[0...n]<br>o<br>f<br>USINT|Squenceof oct<br>ets (data type<br>USINT)|8*(n+1)|-|
|0x0021|PDO MAPPING|-|PDO Mapping<br>Parameter<br>Record|-|-|
||||Identity|||
|0x0023|IDENTITY|-|Parameter<br>Record|-|-|

The same page, laid out as printed:

```text
                          表 7-2 数据类型
                        Table 7-2 Data Types
 Index  Name            Type        Description      Bits     Range
0x0001
0x0002  BOOLAN          BOOL        False/True       1        0,1
0x0003
0x0004  INTEGER8        SINT        Short integer    8        - 27~27 −1
0x0015
0x0005  INTEGER16       INT             Integer      16       -215~215 −1
0x0006
0x0007  INTEGER32       DINT Double integer          32       - 231~231 −1
0x001B
        INTEGER64       LINT        Long integer     64       -263~263 −1
0x0009
        UNSIGNED8       USINT       Unsigned Short   8        0~28 −1
0x000A                                   integer
0x0021  UNSIGNED16      UINT Unsigned Integer                 0~216 −1
0x0023  UNSIGNED32      UDINT       Unsigned Double  32       0~232 −1
                                          integer
        UNSIGNED64 ULINT            Unsigned Long             0~264 −1
                                         integer
        VISIBLE_STRING  STRING                       8*n      -
                         （n）         Visible String
                                    (loctetperchaRa
        OUTET STRUNG    ARRAY                        8*(n+1)  -
                                           cter)
                         [0...n]
                                 o  Squence of oct
                                    ets (data type
                            f
                                         USINT)
        PDO MAPPING     USINT       PDO Mapping      -        -
           IDENTITY        -          Parameter
                           -            Record       -        -
                                        Identity
                                      Parameter
                                        Record
```

---

**PDF page 155**

###### 表 7-3 对象字典目录

Table 7-3 Access Type and Object Code

|Access type|Description|
|---|---|
|RW|Read and write access|
|RO|Read only access|
|WO|Write only access|
|CONST|Read only access value is constant|
|Object code|Object name|
|0x0007|VAR|
|0x0008|ARRAY|
|0x0009|RECORD|

表 7-4 对象字典目录

Table 7-4 Object Dictionary

|NO.|Index|Name|Object code|CANopen|EtherCAT|
|---|---|---|---|---|---|
|1.|0x1000|Device type|VAR|√|√|
|2.|0x1001|Error register|VAR|√|√|
|3.|0x1008|Manufacturer device name|VAR|√|√|
|4.|0x1009|Manufacturer hardware version|VAR|√|√|
|5.|0x100A|Manufacturer software version|VAR|√|√|
|6.|0x1018|Identity object|RECORD|√|√|
|7.|0x10F1|Error Settings|RECORD|√|√|
|8.|0x10F8|Timestamp Object|VAR|√|√|
|9.|0x1600|Receive PDO 1 mapping|RECORD|√|√|
|10.|0x1601|Receive PDO 2 mapping|RECORD|√|√|
|11.|0x1602|Receive PDO 3 mapping|RECORD|√|√|
|12.|0x1603|Receive PDO 4 mapping|RECORD|√|√|
|13.|0x1A00|Transmit PDO 1 mapping|RECORD|√|√|
|14.|0x1A01|Transmit PDO 2 mapping|RECORD|√|√|

---

**PDF page 156**

|NO.<br>15.|Index<br>0x1A02|Name<br>Transmit PDO 3 mapping|Object code<br>RECORD|CANopen<br>√|EtherCAT<br>√|
|---|---|---|---|---|---|
|16.|0x1A03|Transmit PDO 4 mapping|RECORD|√|√|
|17.|0x1C00|SYNC manager communicationtype|ARRAY|×|√|
|18.|0x1C12|SYNC manager 2 PDOassignment|ARRAY|×|√|
|19.|0x1C13|SYNC manager 3 PDOassignment|ARRAY|×|√|
|20.|0x1C32|SYNC manager 2 parameter|RECORD|×|√|
|21.|0x1C33|SYNC manager 3 parameter|RECORD|×|√|
|22.|0x2000|Motor Type|VAR|√|√|
|23.|0x2002|Motor Name|VAR|√|√|
|24.|0x2005|Motor Power|VAR|√|√|
|25.|0x2006|Motor Rate Speed|VAR|√|√|
|26.|0x2007|Motor Rated Torque|VAR|√|√|
|27.|0x2008|Motor Rated Current|VAR|√|√|
|28.|0x2009|Motor Max Speed|VAR|√|√|
|29.|0x200A|Motor Max Torque|VAR|√|√|
|30.|0x200B|Motor Peak Current|VAR|√|√|
|31.|0x200C|Motor Inertia|VAR|√|√|
|32.|0x200F|Load To Motor Inertia Ratio|VAR|√|√|
|33.|0x2011|Motor Poles|VAR|√|√|
|34.|0x2012|Motor Inductance|VAR|√|√|
|35.|0x2013|Motor Resistance|VAR|√|√|
|36.|0x2014|Motor Back EMF Coefficient|VAR|√|√|
|37.|0x2015|Motor Torque Coefficient|VAR|√|√|
|38.|0x2018|Motor Rated Voltage|VAR|√|√|
|39.|0x2023|Motor Encoder Resolution|VAR|√|√|
|40.|0x2025|Encoder Single Turn Resolution|VAR|√|√|

---

**PDF page 157**

|NO.|Index|Name|Object code|CANopen|EtherCAT|
|---|---|---|---|---|---|
|41.|0x2026|Motor Initial Angle|VAR|√|√|
|42.|0x2028|Motor Acceleration|VAR|√|√|
|43.|0x2029|Motor Deceleration|VAR|√|√|
|44.|0x202A|Acceleration|VAR|√|√|
|45.|0x202B|Deceleration|VAR|√|√|
|46.|0x202C|Maximum Acceleration|VAR|√|√|
|47.|0x202D|Maximum Deceleration|VAR|√|√|
|48.|0x2040|Motor Foldback Disable|VAR|√|√|
|49.|0x2042|Motor Foldback Fault Threshold|VAR|√|√|
|50.|0x2043|Motor Foldback Warning Threshold|VAR|√|√|
|51.|0x2044|Motor Foldback Delay Time|VAR|√|√|
|52.|0x2045|Motor Foldback Time Constant|VAR|√|√|
|53.|0x2046|Motor Foldback Recovery Time|VAR|√|√|
|54.|0x2047|Motor Foldback Factor|VAR|√|√|
|55.|0x204A|Drive Type|VAR|√|√|
|56.|0x204B|Drive Name|VAR|√|√|
|57.|0x204C|Addr|VAR|√|√|
|58.|0x205A|Bus Control Lpf Frequency|VAR|√|√|
|59.|0x205B|Bus Feedback Lpf Frequency|VAR|√|√|
|60.|0x205C|Over Voltage Threshold|VAR|√|√|
|61.|0x205D|Under Voltage Threshold|VAR|√|√|
|62.|0x205E|Under Voltage Mode|VAR|√|√|
|63.|0x205F|Under Voltage Recovery Mode|VAR|√|√|
|64.|0x2060|Under Voltage Time|VAR|√|√|
|65. <br>66.|0x2061<br>0x2062|Over Current Threshold<br>Over Current Time|VAR<br>VAR|√<br>√|√<br>√|

---

**PDF page 158**

|NO.<br>67.|Index<br>0x2063|Name<br>Current Sensor Correction Coefficient|Object code<br>VAR|CANopen<br>√|EtherCAT<br>√|
|---|---|---|---|---|---|
|68.|0x2064|Current Sensor Zero Offset Threshold|VAR|√|√|
|69.|0x2065|Current Sensor Velocity Threshold|VAR|√|√|
|70.|0x2066|Temperature Correction Coefficient|VAR|√|√|
|71.|0x2067|Drive Over Temperature Threshold|VAR|√|√|
|72.|0x2068|Drive IPM Temperature Filter Length|VAR|√|√|
|73.|0x2069|Drive Temperature Filter Length|VAR|√|√|
|74.|0x206A|Drive Foldback Fault Threshold|VAR|√|√|
|75.|0x206B|Drive Foldback Warning Threshold|VAR|√|√|
|76.|0x206D|Drive Foldback Current Lpf|VAR|√|√|
|77.|0x206E|Drive Foldback Delay Time|VAR|√|√|
|78.|0x206F|Drive Foldback Stall Slope|VAR|√|√|
|79.|0x2070|Drive Foldback Delay Stall Start Temperature|VAR|√|√|
|80.|0x2071|Drive Foldback Delay Stall End Temperature|VAR|√|√|
|81.|0x2072|Drive Foldback Stall Current Threshold|VAR|√|√|
|82.|0x2073|Drive Foldback Stall Start Temperature|VAR|√|√|
|83.|0x2074|Drive Foldback Stall End Temperature|VAR|√|√|
|84.|0x2075|Drive Foldback Constant Time|VAR|√|√|
|85.|0x2076|Drive Foldback Coefficient|VAR|√|√|
|86.|0x2077|Drive Over Temperature Threshold|VAR|√|√|
|87.|0x2082|Serial Number|VAR|√|√|
|88.|0x2083|Hardware Version|VAR|√|√|
|89.|0x2084|MCU Version|VAR|√|√|
|90.|0x2085|Boot Loader Version|VAR|√|√|
|91. <br>92.|0x2087<br>0x2100|Module Rated Torque Nm<br>Drive Communication Mode|VAR<br>VAR|√<br>√|√<br>√|

---

**PDF page 159**

|NO.|Index|Name|Object code|CANopen|EtherCAT|
|---|---|---|---|---|---|
|93.|0x2101|rive Operation Mode|VAR|√|√|
|94.|0x2102|Rotary Direction|VAR|√|√|
|95.|0x2103|Disable Mode|VAR|√|√|
|96.|0x2104|Active Disable Speed Threshold|VAR|√|√|
|97.|0x2105|Active Disable Delay|VAR|√|√|
|98.|0x2106|Active Disable Time|VAR|√|√|
|99.|0x2107|Active Disable Deceleration|VAR|√|√|
|100.|0x2108|Active Disable Deceleration Time|VAR|√|√|
|101.|0x2110|Manual Brake By Output Mode|VAR|√|√|
|102.|0x2111|Manual Brake Output|VAR|√|√|
|103.|0x2112|Brake Test Mode|VAR|√|√|
|104.|0x2113|Out Brake Release Time|VAR|√|√|
|105.|0x2114|Out Brake Engage Time|VAR|√|√|
|106.|0x2115|Out Brake Safe Speed|VAR|√|√|
|107.|0x212D|Password|VAR|√|√|
|108.|0x212E|Restore Drive Parameter|VAR|√|√|
|109.|0x212F|Config Drive|VAR|√|√|
|110.|0x2130|Save Drive Parameter To EEPROM|VAR|√|√|
|111.|0x2150|mit_ctrl_cobcmd1|VAR|√|×|
|112.|0x2151|mit_ctrl_cobcmd2|VAR|√|×|
|113.|0x2152|Mit_reply_cobdat1|VAR|√|×|
|114.|0x2153|Mit_reply_cobdat2|VAR|√|×|
|115.|0x2160|MIT_P_MIN|VAR|√|×|
|116.|0x2161|MIT_P_MAX|VAR|√|×|
|117.|0x2162|MIT_V_MIN|VAR|√|×|
|118.|0x2163|MIT_V_MAX|VAR|√|×|

---

**PDF page 160**

|NO.|Index|Name|Object code|CANopen|EtherCAT|
|---|---|---|---|---|---|
|119.|0x2164|MIT_KP_MIN|VAR|√|×|
|120.|0x2165|MIT_KP_MAX|VAR|√|×|
|121.|0x2166|MIT_KD_MIN|VAR|√|×|
|122.|0x2167|MIT_KD_MAX|VAR|√|×|
|123.|0x2168|MIT_T_MIN|VAR|√|×|
|124.|0x2169|MIT_T_MAX|VAR|√|×|
|125.|0x2201|Position Command Moving Average Filter|VAR|√|√|
|126.|0x2215|Feed|VAR|√|√|
|127.|0x2216|Shaft Revolution|VAR|√|√|
|128.|0x2217|Electric Gear Denominator|VAR|√|√|
|129.|0x2218|Electric Gear Numerator|VAR|√|√|
|130.|0x2219|second feedback direction|VAR|√|√|
|131.|0x221A|second feedback mode|VAR|√|√|
|132.|0x221B|Position Interpolation Type|VAR|√|√|
|133.|0x221C|Position Interpolation Delay|VAR|√|√|
|134.|0x221E|Position Command Compensation Gain|VAR|√|√|
|135.|0x221F|Position Command Compensation Lpf|VAR|√|√|
|136.|0x2220|Position Loop Control Mode|VAR|√|√|
|137.|0x2221|Internal Velocity Feedforward Smooth Type|VAR|√|√|
|138.|0x2222|Velocity Feedforward Source|VAR|√|√|
|139.|0x2223|External Input Velocity Feedforward|VAR|√|√|
|140.|0x2226|Mit Loop Kp|VAR|√|√|
|141.|0x2227|Mit Loop Kd|VAR|√|√|
|142.|0x2228|Rigid|VAR|√|√|
|143.|0x2229|First Group Position Loop Bandwidth|VAR|√|√|
|144.|0x222A|First Group Position Loop Gain|VAR|√|√|

---

**PDF page 161**

|NO.<br>145.|Index<br>0x222B|Name<br>First Group Position Loop Velocity Feedforward Gain|Object code<br>VAR|CANopen<br>√|EtherCAT<br>√|
|---|---|---|---|---|---|
|146.|0x222C|First Group Position Loop Velocity Feedforward Filter<br>Frequency|VAR|√|√|
|147.|0x222D|First Group Torque Feedforward Gain|VAR|√|√|
|148.|0x222E|First Group Torque Feedforward Filter Frequency|VAR|√|√|
|149.|0x222F|Acceleration Feedforward Gain|VAR|√|√|
|150.|0x2230|Acceleration Feedforward Mode|VAR|√|√|
|151.|0x2231|Acceleration Feedforward Velocity Threshold|VAR|√|√|
|152.|0x2232|Acceleration Feedforward Filter Frequency|VAR|√|√|
|153.|0x2233|Position Error To Current Feedforward Gain|VAR|√|√|
|154.|0x2234|Position Error To Current Feedforward Lpf|VAR|√|√|
|155.|0x2248|Position Offset|VAR|√|√|
|156.|0x2249|Position Feedback Source|VAR|√|√|
|157.|0x224A|Position Error Threshold|VAR|√|√|
|158.|0x224B|Position Error Time|VAR|√|√|
|159.|0x224D|In Position Mode|VAR|√|√|
|160.|0x224E|In Position Hysteresis|VAR|√|√|
|161.|0x2250|In Position Threshold|VAR|√|√|
|162.|0x2251|In Position Time|VAR|√|√|
|163.|0x2260|Homing Error Check Mode|VAR|√|√|
|164.|0x2262|Homing Type|VAR|√|√|
|165.|0x2264|Homing Acceleration|VAR|√|√|
|166.|0x2265|Homing Velocity 1|VAR|√|√|
|167.|0x2266|Homing Velocity 2|VAR|√|√|
|168.|0x2267|Homing Offset|VAR|√|√|
|169.|0x2268|Home Offset Move|VAR|√|√|

---

**PDF page 162**

|NO.|Index|Name|Object code|CANopen|EtherCAT|
|---|---|---|---|---|---|
|170.|0x2269|Homing Max Run Time|VAR|√|√|
|171.|0x226A|Homing Penetrate Detect Enable|VAR|√|√|
|172.|0x226B|Homing Complete Wait Time|VAR|√|√|
|173.|0x2301|Maximum Velocity|VAR|√|√|
|174.|0x2303|First Group Velocity Loop Bandwidth|VAR|√|√|
|175.|0x2304|First Group Velocity Proportional Gain|VAR|√|√|
|176.|0x2305|First Velocity Loop Integral Time Constant|VAR|√|√|
|177.|0x2306|First Group Velocity Integral Gain|VAR|√|√|
|178.|0x2307|First Group Velocity Feedforward Gain|VAR|√|√|
|179.|0x2308|First Group Velocity To Current Feedforward Gain|VAR|√|√|
|180.|0x2309|First Group Velocity To Current Feedforward Lpf|VAR|√|√|
|181.|0x230A|Torque Feedforward Source|VAR|√|√|
|182.|0x230B|External Input Torque Feedforward|VAR|√|√|
|183.|0x230C|Velocity Loop Control Mode|VAR|√|√|
|184.|0x230D|Velocity Filter Mode|VAR|√|√|
|185.|0x230E|First Group Velocity Filter Frequency|VAR|√|√|
|186.|0x2310|Velocity Feedback Filter Mode|VAR|√|√|
|187.|0x2327|Jog Enable|VAR|√|√|
|188.|0x2328|Jog Velocity|VAR|√|√|
|189.|0x2329|Jog Direction|VAR|√|√|
|190.|0x232C|Velocity Reached Threshold|VAR|√|√|
|191.|0x232F|Zero Velocity Threshold|VAR|√|√|
|192.|0x2330|Zero Velocity Time|VAR|√|√|
|193.|0x2331|Velocity Reach Threshold|VAR|√|√|
|194.|0x2332|Velocity Reach Time|VAR|√|√|
|195.|0x2333|Velocity Error Threshold|VAR|√|√|

---

**PDF page 163**

|NO.|Index|Name|Object code|CANopen|EtherCAT|
|---|---|---|---|---|---|
|196.|0x2334|Velocity Error Time|VAR|√|√|
|197.|0x2335|Dither Frequency|VAR|√|√|
|198.|0x2404|Torque Slope|VAR|√|√|
|199.|0x2408|Maximum Current|VAR|√|√|
|200.|0x2409|Maximum Positive Current|VAR|√|√|
|201.|0x240A|Maximum Negative Current|VAR|√|√|
|202.|0x240D|Torque Mode Velocity Limit|VAR|√|√|
|203.|0x240E|Velocity Limit Unit Selection|VAR|√|√|
|204.|0x2410|Current Loop Bandwidth|VAR|√|√|
|205.|0x2412|Current Loop Proportional Gain|VAR|√|√|
|206.|0x2413|Current Loop Integral Gain|VAR|√|√|
|207.|0x2415|Current Loop Anti Saturation Gain|VAR|√|√|
|208.|0x241B|Current Loop Voltage Feedforward Coefficient|VAR|√|√|
|209.|0x241D|Torque Command First Filter|VAR|√|√|
|210.|0x2444|Vbus  Utilization Rate|VAR|√|√|
|211.|0x2450|Torque Loop Kp|VAR|√|√|
|212.|0x2451|Torque Loop Ki|VAR|√|√|
|213.|0x2452|Torque Offset|VAR|√|√|
|214.|0x2453|Torque Feedback Low-Pass Filter Frequency|VAR|√|√|
|215.|0x2454|Torque Error Mask|VAR|√|√|
|216.|0x250B|Over Velocity Threshold|VAR|√|√|
|217.|0x250C|Over Velocity Time|VAR|√|√|
|218.|0x2516|Stall Time|VAR|√|√|
|219.|0x2517|Stall Velocity|VAR|√|√|
|220.|0x2518|Stall Current|VAR|√|√|
|221.|0x251B|Encoder Communication Crc Fault Value|VAR|√|√|

---

**PDF page 164**

|NO.<br>222.|Index<br>0x251C|Name<br>Encoder Communication Timeout Fault Value|Object code<br>VAR|CANopen<br>√|EtherCAT<br>√|
|---|---|---|---|---|---|
|223.|0x251D|Encoder Communication Fault Threshold|VAR|√|√|
|224.|0x252A|Gravity Compensation Enable|VAR|√|√|
|225.|0x252B|Gravity Compensation Value|VAR|√|√|
|226.|0x252C|Gravity Compensation Coefficient|VAR|√|√|
|227.|0x252D|Gravity Compensation Off Time|VAR|√|√|
|228.|0x252E|Gravity Compensation Mode|VAR|√|√|
|229.|0x252F|Gravity Compensation Actual Value|VAR|√|√|
|230.|0x2532|Position Limiting Mode|VAR|√|√|
|231.|0x2533|Software Position Limit Hysteresis|VAR|√|√|
|232.|0x2534|Software Position Limit Maximum|VAR|√|√|
|233.|0x2535|Software Position Limit Minimum|VAR|√|√|
|234.|0x253B|STO Mode|VAR|√|√|
|235.|0x253C|STO Recover Mode|VAR|√|√|
|236.|0x2540|Drive Latched Warning|RECORD|√|√|
|237.|0x2541|Drive Latched Fault|RECORD|√|√|
|238.|0x2542|Fault History Code|VAR|√|√|
|239.|0x2543|Fault History Save Delay Time|VAR|√|√|
|240.|0x2546|Fault History Time|VAR|√|√|
|241.|0x2600|MCU Restart|VAR|√|√|
|242.|0x2601|MCU Realtime Overload Check Enable|VAR|√|√|
|243.|0x2602|Drive Realtime Load|VAR|√|√|
|244.|0x2603|Drive Maximum Realtime Load|VAR|√|√|
|245.|0x2604|Drive Motion Realtime Load|VAR|√|√|
|246.|0x2605|Drive Realtime Overload Type|VAR|√|√|
|247.|0x263A|Positive Friction Compensation|VAR|√|√|

---

**PDF page 165**

|NO.<br>248.|Index<br>0x263B|Name<br>Negative Friction Compensation|Object code<br>VAR|CANopen<br>√|EtherCAT<br>√|
|---|---|---|---|---|---|
|249.|0x263C|Positive Friction Compensation Hysteresis|VAR|√|√|
|250.|0x263D|Negative Friction Compensation Hysteresis|VAR|√|√|
|251.|0x2642|Uint Of Rotary Acceleration|VAR|√|√|
|252.|0x2643|Unit Of Rotary Position|VAR|√|√|
|253.|0x2644|Unit Of Rotary Velocity|VAR|√|√|
|254.|0x2649|Serial Buffered Position Command 1|VAR|√|√|
|255.|0x264A|Serial Buffered Position Command 2|VAR|√|√|
|256.|0x264B|Serial Buffered Velocity Command 1|VAR|√|√|
|257.|0x264C|Serial Buffered Velocity Command 2|VAR|√|√|
|258.|0x264D|Serial Buffered Position Move Times|VAR|√|√|
|259.|0x264E|Serial Buffered Position Move Delay Time|VAR|√|√|
|260.|0x264F|Serial Buffered Position Move Mode|VAR|√|√|
|261.|0x266C|Interpolation Time Index|VAR|√|√|
|262.|0x266D|Interpolation Time Period Value|VAR|√|√|
|263.|0x2670|Ecat Communication State|VAR|×|√|
|264.|0x2672|AL Code|VAR|√|√|
|265.|0x2675|EtherCAT Position Command Compensation Delay|VAR|×|√|
|266.|0x2676|EtherCAT Position Command Compensation Mode|VAR|×|√|
|267.|0x2678|EtherCAT Mainloop Run Mode|VAR|×|√|
|268.|0x2679|EtherCAT Eeprom Modify Mode|VAR|×|√|
|269.|0x267A|A Enable Object 0x6076|VAR|√|√|
|270.|0x26A0|Node-ID|VAR|√|√|
|271.|0x26A1|CAN Buadrate|VAR|√|√|
|272. <br>273.|0x26A2<br>0x26A3|Reduction Ratio Numerator<br>Reduction Ratio Denominator|VAR<br>VAR|√<br>√|√<br>√|

---

**PDF page 166**

|NO.|Index|Name|Object code|CANopen|EtherCAT|
|---|---|---|---|---|---|
|274.|0x26A4|Uid0|VAR|√|√|
|275.|0x26A5|Uid1|VAR|√|√|
|276.|0x26A6|Uid2|VAR|√|√|
|277.|0x26A7|Uid3|VAR|√|√|
|278.|0x26AA|OtpDate|VAR|√|√|
|279.|0x26AC|Modlue Sn|VAR|√|√|
|280.|0x26AD|Canfd Baudrate|VAR|√|×|
|281.|0x26AE|Canfd Sample Point|VAR|√|×|
|282.|0x26AF|Can Sample Point|VAR|√|×|
|283.|0x26B0|Otp Sn|VAR|√|√|
|284.|0x2706|Drive Enable Status|VAR|√|√|
|285.|0x2707|Position Motion Ended|VAR|√|√|
|286.|0x2708|Control Mode|VAR|√|√|
|287.|0x2709|System State Machine State|VAR|√|√|
|288.|0x270A|Motor Run Loop State|VAR|√|√|
|289.|0x270B|Application State Machine State|VAR|√|√|
|290.|0x270C|System Run Time|VAR|√|√|
|291.|0x270D|Initial Position Identification Status|VAR|√|√|
|292.|0x2710|Drive Sync0 Task Realtime Load|VAR|√|√|
|293.|0x2711|Drive 1ms Task Realtime Load|VAR|√|√|
|294.|0x2712|Drive 10ms Task Realtime Load|VAR|√|√|
|295.|0x2735|Positive Current Limit Actual Value|VAR|√|√|
|296.|#x2736|Negative Current Limit Actual Value|VAR|√|√|
|297.|0x276F|Encoder Single Turn Position|VAR|√|√|
|298.|0x2770|Encoder Multi Turn Position|VAR|√|√|
|299.|0x2771|Second Encoder Single-Turn Position Orgn|VAR|√|√|

---

**PDF page 167**

|NO.<br>300.|Index<br>0x2772|Name<br>Second Encoder Single Turn Position|Object code<br>VAR|CANopen<br>√|EtherCAT<br>√|
|---|---|---|---|---|---|
|301.|0x2773|Encoder Position Feedback|VAR|√|√|
|302.|0x2774|Second Encoder Position Feedback|VAR|√|√|
|303.|0x2775|First 2 Second Encoder Position Feedback|VAR|√|√|
|304.|0x2776|Two Encoder Position Err|VAR|√|√|
|305.|0x2777|Vbus|VAR|√|√|
|306.|0x2779|Drive Temperature|VAR|√|√|
|307.|0x277A|Power Module Temperature|VAR|√|√|
|308.|0x27BC|Torque Reference Cmd|VAR|√|√|
|309.|0x27BD|Torque Value|VAR|√|√|
|310.|0x5000|Parameter Read And Write|VAR|√|√|
|311.|0x5001|Parameter Dump Access|VAR|√|√|
|312.|0x603F|Error code|VAR|√|√|
|313.|0x6040|Control word|VAR|√|√|
|314.|0x6041|Status word|VAR|√|√|
|315.|0x605A|Quick stop option code|VAR|√|√|
|316.|0x605B|Shutdown option code|VAR|√|√|
|317.|0x605C|Disable operation option code|VAR|√|√|
|318.|0x605D|Halt option code|VAR|√|√|
|319.|0x605E|Fault reaction option code|VAR|√|√|
|320.|0x6060|Modes of operation|VAR|√|√|
|321.|0x6061|Modes of operation display|VAR|√|√|
|322.|0x6062|Position demand value|VAR|√|√|
|323.|0x6063|Position Actual Internal Value|VAR|√|√|
|324.|0x6064|Position actual value|VAR|√|√|
|325.|0x6065|Following error window|VAR|√|√|

---

**PDF page 168**

|NO.|Index|Name|Object code|CANopen|EtherCAT|
|---|---|---|---|---|---|
|326.|0x6066|Following error time out|VAR|√|√|
|327.|0x6067|Position window|VAR|√|√|
|328.|0x6068|Position window time|VAR|√|√|
|329.|0x606B|Velocity demand value|VAR|√|√|
|330.|0x606C|Velocity actual value|VAR|√|√|
|331.|0x606D|Velocity window|VAR|√|√|
|332.|0x606E|Velocity window time|VAR|√|√|
|333.|0x606F|Velocity threshold|VAR|√|√|
|334.|0x6070|Velocity threshold time|VAR|√|√|
|335.|0x6071|Target torque|VAR|√|√|
|336.|0x6072|Max torque|VAR|√|√|
|337.|0x6073|Max current|VAR|√|√|
|338.|0x6074|Torque demand value|VAR|√|√|
|339.|0x6075|Motor rated current|VAR|√|√|
|340.|0x6076|Motor rated torque|VAR|√|√|
|341.|0x6077|Torque actual value|VAR|√|√|
|342.|0x6078|Current Actual Value|VAR|√|√|
|343.|0x6079|DC link circuit voltage|VAR|√|√|
|344.|0x607A|Target position|VAR|√|√|
|345.|0x607C|Home offset|ARRAY|√|√|
|346.|0x607D|Software position limit|ARRAY|√|√|
|347.|0x607E|Polarity|ARRAY|√|√|
|348.|0x607F|Max profile velocity|VAR|√|√|
|349.|0x6080|Max motor speed|VAR|√|√|
|350. <br>351.|0x6081<br>0x6083|Profile velocity<br>Profile acceleration|VAR<br>VAR|√<br>√|√<br>√|

---

**PDF page 169**

|NO.|Index|Name|Object code|CANopen|EtherCAT|
|---|---|---|---|---|---|
|352.|0x6084|Profile deceleration|VAR|√|√|
|353.|0x6085|Quick stop deceleration|VAR|√|√|
|354.|0x6087|Torque slope|VAR|√|√|
|355.|0x608F|Position Encoder Resolution|VAR|√|√|
|356.|0x6091|Gear Ratio|VAR|√|√|
|357.|0x6092|Feed Constant|VAR|√|√|
|358.|0x6098|Homing method|VAR|√|√|
|359.|0x6099|Home velocity|VAR|√|√|
|360.|0x609A|Homing acceleration|VAR|√|√|
|361.|0x60B0|Position offset|VAR|√|√|
|362.|0x60B1|Velocity offset|VAR|√|√|
|363.|0x60B2|Torque offset|VAR|√|√|
|364.|0x60C0|Interpolation Type|VAR|√|√|
|365.|0x60C2|Interpolation Time Period|VAR|√|√|
|366.|0x60C5|Max acceleration|VAR|√|√|
|367.|0x60C6|Max deceleration|VAR|√|√|
|368.|0x60E0|Positive torque limit value|VAR|√|√|
|369.|0x60E1|Negative torque limit value|VAR|√|√|
|370.|0x60F4|Following error actual value|VAR|√|√|
|371.|0x60FC|Position demand value|VAR|√|√|
|372.|0x60FD|Digital inputs|VAR|√|√|
|373.|0x60FE|Digital outputs|VAR|√|√|
|374.|0x60FF|Target velocity|VAR|√|√|
|375.|0x6502|Supported drive modes|VAR|√|√|

---

**PDF page 170**

##### 7.1.2 通信基础参数

##### Communication Basic Parameters

注：默认参数为“-”代表不同型号模组参数不同，以实际读数为准。

##### **0x1000:00h-** 设备参数（ **Device type** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(32)|-|0xFFFFFFFF|0x00000000|-|RO|NO|-|NO|
||Byte4|Byt|e3||Byte2|||Byte1|
||Additional i|nformation||||Device pro|file number||

说明： 包含有关设备类型和功能信息。它由一个 16 字段设备描述的配置文件编号和另一个 16 位字段的附加说明组 成，该对象提供有关设备可选功能的其他信息。

**Description :** Contains information about the device type and functions. It consists of a 16-bit device profile number and

another 16-bit field for additional information, providing extra details about the device's optional features.

##### **0x1001:00h-** 错误寄存器（ **Error register** ）

|Data Type|Default data|Max data|Min data|Unit|Access<br>B|ackup<br>|Update<br>|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|USINT(8)|0x00|0xFF|0x00|-|RO|NO|-|NO|
|Bit7|Bit6|Bit5|Bit|4|Bit3|Bit2|Bit1|Bit0|
|Manufacturer<br>specific|Reserved|Device profile<br>specific|Commun<br>error(overrun\|ication<br>error state)|Temperature|<br>Voltage|<br>Current|<br>Generic<br>error|

说明： 定义了一个 8 位的错误寄存器，寄存器的每个位都定义一种特定的错误类型，如果某一位置 1，则表示发生 了相应错误。

**Description :** Defines an 8-bit error register. Each bit of the register defines a specific error type. If a bit is set to 1, it indicates the corresponding error has occurred.

##### **0x1008:00h-** 制造商设备名称（ **Manufacturer device name** ）

|Data Type<br>STRING(64)|Default data<br>EYou|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>NO|
|---|---|---|---|---|---|---|---|---|

说明： 此对象包含由制造商分配的设备名称，例如“EYou” 。

**Description :** This object contains the device name assigned by the manufacturer, for example, "EYou".

---

**PDF page 171**

#### **0x1009:00h-** 制造商硬件版本 （ **Manufacturer hardware version** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|STRING(16)|-|-|-|-|RO|NO|-|NO|

说明： 此对象包含由制造商指定的硬件版本号。

**Description :** This object contains the hardware version number specified by the manufacturer.

#### **0x100A:00h-** 制造商软件版本 （ **Manufacturer software version** ）

|Data Type|Default<br>data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|STRING(160)|-|-|-|-|RO|NO|-|NO|

说明： 此对象包含由制造商指定的软件版本号。

**Description :** This object contains the software version number specified by the manufacturer.

##### **0x1018:01h-** 厂商 **ID** （ **Vendor ID** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(36)|0x00000000|0xFFFFFFFF|0x00000000|-|RO|NO|-|NO|

说明： 包含分配给每个制造商的唯一值。

**Description :** Contains the unique identifier assigned to the device manufacturer.

##### **0x1018:02h-** 产品代码（ **Product code** ）

|Data Type<br>UDINT(36)|Default data<br>0x00000000|Max data<br>0xFFFFFFFF|Min data<br>0x00000000|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>NO|
|---|---|---|---|---|---|---|---|---|

说明： 标识制造商特定的产品代码（设备版本）。

**Description :** Identifies the manufacturer-specific product code (device version).

---

**PDF page 172**

##### **0x1018:03h-** 修订号（ **Revision** ）

|Data Type<br>UDINT(36)|Default data<br>0x00000000|Max data<br>0xFFFFFFFF|Min data<br>0x00000000|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>NO|
|---|---|---|---|---|---|---|---|---|

说明： 包含产品的硬件/固件修订号。

**Description :** Contains the hardware/firmware revision number of the product.

##### **0x1018:04h-** 序列号（ **Serial number** ）

|Data Type<br>UDINT(36)|Default data<br>0x00000000|Max data<br>0xFFFFFFFF|Min data<br>0x00000000|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>NO|
|---|---|---|---|---|---|---|---|---|

说明： 制造商特定的序列号。

**Description :** Unique serial number assigned to the device by the manufacturer.

##### **0x10F1:00h-** 本地错误响应（ **Local Error Reaction** ）

|Data Type<br>UDINT(32)|Default data<br>0x01000000|Max data<br>0xFFFFFFFF|Min data<br>0x00000000|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>NO|
|---|---|---|---|---|---|---|---|---|

说明： 本地错误响应。

**Description :** Local Error Reaction.

##### **0x10F1:01h-** 同步错误计数器阈值（ **Sync Error Counter Limit** ）

|Data Type<br>UDINT(32)|Default data<br>0x0400|Max data<br>0xFFFF|Min data<br>0x0000|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>NO|
|---|---|---|---|---|---|---|---|---|

说明： 同步错误计数器阈值。

**Description :** Sync Error Counter Limit.

##### **0x10F8-** 时间戳对象（ **Timestamp Object** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(64)|-|-|-|-|RW|NO|-|Tx|
|说明：时间|戳对象。||||||||

**Description :** Timestamp Object.

---

**PDF page 173**

##### **0x1600~0x1603:00h - RxPDO** 映射数量（ **the number of PDO parameters** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(336)|0x02|0x06|0x00|-|RO|YES|-|NO|

说明： 定义映射字典中的有效映射的数量。这个映射的数量也是通过相应的 PDO 接收到的应用程序变量的数量。 **Description:** Defines the number of valid mapping entries in the mapping dictionary. This number also represents t he number of application variables received via the corresponding PDO.

##### **0x1600~0x1603:01h -** 对象字典映射条目 **1** （ **Mapping entry1** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
||||||||ESM||
|UDINT(336)|0x60400010|0xFFFFFFFF|0x00000000|-|RO|YES|Changed|NO|

说明： 包含有关已映射的变量的信息。这些条目通过其索引(16 位）、子索引（8 位）和数据长度（8 位）来描述 P DO 内容。

**Description:** Contains information about the mapped variable. These entries describe the PDO content via its inde x (16 bits), sub-index (8 bits), and data length in bits (8 bits).

##### **0x1600~0x1603:02h -** 对象字典映射条目 **2** （ **Mapping entry2** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(336)|0x60600010|0xFFFFFFFF|0x00000000|-|RO|YES|ESM<br>Changed|NO|

说明： 包含有关已映射的变量的信息。这些条目通过其索引(16 位）、子索引（8 位）和数据长度（8 位）来描述 P DO 内容。

**Description:** Contains information about the mapped variable. These entries describe the PDO content via its inde x (16 bits), sub-index (8 bits), and data length in bits (8 bits).

##### **0x1600~0x1603:03~6h -** 对象字典映射条目 **3~6** （ **Mapping entry3~6** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
||||||||ESM||
|UDINT(336)|0x00000000|0xFFFFFFFF|0x00000000|-|RO|YES|Changed|NO|

说明： 包含有关已映射的变量的信息。这些条目通过其索引(16 位）、子索引（8 位）和数据长度（8 位）来描述 P DO 内容。

**Description:** Contains information about the mapped variable. These entries describe the PDO content via its inde x (16 bits), sub-index (8 bits), and data length in bits (8 bits).

---

**PDF page 174**

##### **0x1A00~0x1A03:00h -TxPDO** 映射数量（ **the number of PDO parameters** ）

|Data Type<br>USINT(336)|Default data<br>0x03|Max data<br>0x06|Min data<br>0x00|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>NO|
|---|---|---|---|---|---|---|---|---|

说明： 定义映射对象中有效条目的数量。这个条目的数量也是相应的 PDO 发送到应用程序变量的数量。 **Description:** Defines the number of valid entries in the mapping object. This number of entries also corresponds to the number of application variables sent via the corresponding PDO.

##### **0x1A00~0x1A03:01h -** 对象字典映射条目 **1** （ **Mapping entry1** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
||||||||ESM||
|UDINT(336)|0x60410010|0xFFFFFFFF|0x00000000|-|RO|YES|Changed|NO|

说明： 包含有关已映射的变量的信息。这些条目通过其索引(16 位）、子索引（8 位）和数据长度（8 位）来描述 P DO 内容。

**Description:** Contains information about the mapped variable. These entries describe the PDO content via its index (16 bits), sub-index (8 bits), and data length in bits (8 bits).

##### **0x1A00~0x1A03: 02~4h -** 对象字典映射条目 **2~4** （ **Mapping entry2~4** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(336)|0x60600010|0xFFFFFFFF|0x00000000|-|RO|YES|ESM<br>Changed|NO|

说明： 包含有关已映射的变量的信息。这些条目通过其索引(16 位）、子索引（8 位）和数据长度（8 位）来描述 P DO 内容。

**Description:** Contains information about the mapped variable. These entries describe the PDO content via its index (16 bits), sub-index (8 bits), and data length in bits (8 bits).

##### **0x1C00:00h - SYNC** 通信类型（ **SYNC manager communication type** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|USINT(48)|0x04|0x12|0x00|-|RO|NO|-|NO|
||**Value**||||**defau**|**lt configura**|**tion**||
||1||||邮箱接收|（Mailbox r|eceive）||
||2||||邮箱发送|（Mailbox|send）||
||3|||过|程数据输出|（Process d|ata output）||

---

**PDF page 175**

4 过程数据输入（Process data input）

说明： SYNC通信类型。

**Description:** SYNC communication type.

##### **0x1C12:00h - SM2 PDO** 分配（ **SYNC manager 2 PDO assignment** ）

|Data Type<br>REC(32)|Default data<br>0x04|Max data<br>0x04|Min data<br>0x00|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>ESM Changed|PDO mapping<br>NO|
|---|---|---|---|---|---|---|---|---|

说明： 当收到 PDO 报文时，通过 PDO 报文传递的数据（最多 8 个字节）用于更新映射到 PDO 的对象。

**Description:** When a PDO message is received, the data (up to 8 bytes) transmitted via the PDO message is used to update the objects mapped to the PDO.

##### **0x1C13:00h – SM3 PDO** 分配（ **SYNC manager 2 PDO assignment** ）

|Data Type<br>REC(32)|Default data<br>0x04|Max data<br>0x04|Min data<br>0x00|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>ESM Changed|PDO mapping<br>NO|
|---|---|---|---|---|---|---|---|---|

说明： 当收到 PDO 报文时，通过 PDO 报文传递的数据（最多 8 个字节）用于更新映射到 PDO 的对象。

**Description:** When a PDO message is received, the data (up to 8 bytes) transmitted via the PDO message is used to update the objects mapped to the PDO.

##### **0x1C32 – SM2** 参数（ **SYNC manager 2 parameter** ）

|Data Type<br>REC(488)|Default data<br>0x04|Max data<br>0x04|Min data<br>0x00|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>ESM Changed|PDO mapping<br>NO|
|---|---|---|---|---|---|---|---|---|

说明： DC同步模式设置对象。

**Description:** DC Synchronous Mode Setting Object.

##### **0x1C33– SM3** 参数（ **SYNC manager 3 parameter** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|REC(488)|0x04|0x04|0x00|-|RW|YES|ESM Changed|NO|

说明： DC同步模式设置对象。 **Description:** DC Synchronous Mode Setting Object.

---

**PDF page 176**

##### 7.1.3 P0 组伺服电机参数

##### P0 Group Servo Motor Parameters

##### **0x2000:00h-** 电机型号选择（ **Motor Type** ）

|Data Type<br>INT(16)|Default data<br>-|Max data<br>0x16|Min data<br>-0x1|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于在驱动器数据库中识别并匹配特定电机型号的参数组。

**Description:** A parameter group used to identify and match a specific motor model in the drive's database.

##### **0x2002:00h-** 电机名称（ **Motor Name** ）

|Data Type<br>STRING(64)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明： 为用户定义的电机设置一个易于识别的别名。

**Description:** Sets a user-friendly alias for the motor.

##### **0x2005:00h-** 电机额定功率（ **Motor Power** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0x7D0|Min data<br>0x0|Unit<br>W|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机在持续工作状态下能够安全输出的最大机械功率。

**Description:** Maximum mechanical power the motor can safely output under continuous operation.

##### **0x2006:00h-** 电机额定转速（ **Motor Rate Speed** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0x1770|Min data<br>0x0|Unit<br>rpm|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机在额定功率和额定扭矩下可以长期稳定运行的转速。

**Description:** Speed at which the motor can operate stably for extended periods at rated power and torque.

---

**PDF page 177**

##### **0x2007:00h-** 电机额定扭矩（ **Motor Rated Torque** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x 186A0|Min data<br>0x0|Unit<br>mNm|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机在额定转速下能够持续输出而不过热的扭矩值。

**Description:** Continuous torque the motor can output at rated speed without overheating.

##### **0x2008:00h-** 电机额定电流（ **Motor Rated Current** ）

|Data Type<br>DINT|Default data<br>-|Max data<br>0x 249F0|Min data<br>0x0|Unit<br>mApeak|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：对应电机额定扭矩，电机可连续运行的安全电流值。

**Description:** Continuous safe current corresponding to the motor's rated torque.

##### **0x2009:00h-** 电机最高转速（ **Motor Max Speed** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0x2328|Min data<br>0x0|Unit<br>rpm|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机在机械结构上允许达到的最大安全转速极限。

**Description:** Maximum safe speed limit allowed by the motor's mechanical structure.

##### **0x200A:00h-** 电机最大扭矩（ **Motor Max Torque** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x 186A0|Min data<br>0x0|Unit<br>mNm|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机在短时间内能够提供的最大输出扭矩（过载能力）。

**Description:** Maximum output torque the motor can provide for a short duration (overload capability).

##### **0x200B:00h-** 电机最大电流（ **Motor Peak Current** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x 493E0|Min data<br>0x0|Unit<br>mApeak|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：对应电机最大扭矩，驱动器允许输出的瞬时电流上限。

**Description:** Instantaneous current limit the drive is allowed to output, corresponding to the motor's maximum torque.

---

**PDF page 178**

##### **0x200C:00h-** 电机转动惯量（ **Motor Inertia** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x1E8480|Min data<br>0x0|Unit<br>0.01g*cm^2|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机转子自身惯性大小的量度，影响电机的加速能力。

**Description:** A measure of the motor rotor's inertia, affecting its acceleration capability.

##### **0x200F:00h-** 负载转动惯量比（ **Load To Motor Inertia Ratio** ）

|Data Type<br>DINT(32)|Default data<br>0x1|Max data<br>0x258|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：负载转动惯量与电机转子惯量的比值，用于评估系统动态响应。

**Description:** Ratio of load inertia to motor rotor inertia, used to evaluate system dynamic response.

##### **0x2011:00h-** 电机极对数（ **Motor Poles** ）

|Data Type<br>UINT(16)|Default data<br>0xA|Max data<br>0x1E|Min data<br>0x1|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：决定电机同步转速与供电频率关系的关键电磁设计参数。 **Description:** Key electromagnetic design parameter determining the relationship between synchronous speed and supply frequency.

##### **0x2012:00h-** 电机线电感（ **Motor Inductance** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x 5F5E100|Min data<br>0x0|Unit<br>0.00001mH|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机绕组对电流变化的阻碍特性，影响电流环响应和 PWM 谐波。

**Description:** Characteristic of motor windings opposing current change, affecting current loop response and PWM harmonics.

##### **0x2013:00h-** 电机线电阻（ **Motor Resistance** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x47868C0|Min data<br>0x0|Unit<br>0.00001Ω|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机绕组的直流电阻，是产生铜损和温升的主要原因。

**Description:** DC resistance of motor windings, primary cause of copper losses and temperature rise.

---

**PDF page 179**

##### **0x2014:00h-** 电机反电势系数（ **Motor Back EMF Coefficient** ）

|Data<br>Type|Default<br>data|Max data|Min<br>data|Unit|Acces<br>s|Backu<br>p|Update|PDO<br>mapping|
|---|---|---|---|---|---|---|---|---|
|DINT(32)|-|0x2FA<br>F080|0x0|0.00001Vrms/kr<br>线|RO|YES|immediatel<br>y|Tx|

说明 ：电机单位转速下产生的反电动势电压值。

**Description:** Generated back EMF voltage per unit of motor speed.

##### **0x2015:00h-** 电机扭矩系数（ **Motor Torque Coefficient** ）

|Data Type<br>DINT(32)|Default data<br>0.06734|Max data<br>0x2DC6C0|Min data<br>0x1|Unit<br>0.00001Nm/Apeak|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机单位电流所能产生的输出扭矩值。

**Description:** Output torque generated per unit of input current.

##### **0x2018:00h-** 电机额定电压（ **Motor Rated Voltage** ）

|Data Type<br>DINT(32)|Default data<br>0xBB80|Max data<br>0x61A80|Min data<br>0x0|Unit<br>0.001Vrms|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明：电机设计的最佳工作电压，通常与反电势和转速相关。

**Description:** Optimal operating voltage for motor design, typically related to back EMF and speed.

##### **0x2023:00h-** 编码器分辨率 **(LPR)** （ **Motor Encoder Resolution** ）

|Data Type<br>DINT(32)|Default data<br>0x8000|Max data<br>0x77359400|Min data<br>0x1|Unit<br>lpr|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：编码器每转所输出的绝对位置值数量。

**Description:** Number of absolute position values the encoder outputs per revolution.

##### **0x2025:00h-** 编码器单圈分辨率（ **Encoder Single Turn Resolution** ）

|Data Type<br>DINT(32)|Default data<br>0x20000|Max data<br>0x7FFFFFFF|Min data<br>0x0|Unit<br>Count|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：编码器在一圈内能够识别的最小位置变化量。

**Description:** Minimum resolvable position change within one revolution of the encoder.

---

**PDF page 180**

##### **0x2026:00h-** 编码器初始角（ **Motor Initial Angle** ）

|Data Type<br>UINT(16)|Default data<br>-|Max data<br>0x167|Min data<br>0x0|Unit<br>°|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机电角度零点与编码器机械零位之间的偏移角，用于矢量控制对齐。 **Description:** Offset angle between the motor's electrical zero and the encoder's mechanical zero, used for vector control alignment.

##### **0x2028:00h-** 电机加速时间设定（ **Motor Acceleration** ）

|Data Type<br>DINT(32)|Default data<br>0x3E8|Max data<br>0xF4240|Min data<br>0x0|Unit<br>rpm/s|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机从零速加速到额定转速所需的时间。

**Description:** Time required for the motor to accelerate from zero speed to rated speed.

##### **0x2029:00h-** 电机减速时间设定（ **Motor Deceleration** ）

|Data Type<br>DINT(32)|Default data<br>0x3E8|Max data<br>0xF4240|Min data<br>0x1|Unit<br>rpm/s|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机从额定转速减速到零速所需的时间。

**Description:** Time required for the motor to decelerate from rated speed to zero speed.

##### **0x202A:00h-** 加速时间设定（ **Acceleration** ）

|Data Type<br>DINT(32)|Default data<br>0x3E8|Max data<br>0xF4240|Min data<br>0x0|Unit<br>rpm/s|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于 S-曲线规划中，速度上升段的斜坡时间。 **Description:** Used for S-curve planning: ramp time for the acceleration segment.

##### **0x202B:00h-** 减速时间设定（ **Deceleration** ）

|Data Type<br>DINT(32)|Default data<br>0x3E8|Max data<br>0xF4240|Min data<br>0x0|Unit<br>rpm/s|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于 S-曲线规划中，速度下降段的斜坡时间。 **Description:** Used for S-curve planning: ramp time for the deceleration segment.

---

**PDF page 181**

##### **0x202C:00h-** 最大加速时间设定（ **Maximum Acceleration** ）

|Data Type<br>DINT(32)|Default data<br>0xF4240|Max data<br>0xF4240|Min data<br>0x0|Unit<br>rpm/s|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：系统允许的最长加速时间限制，作为安全保护。

**Description:** Maximum allowable acceleration time limit for the system, serving as a safety protection.

##### **0x202D:00h-** 最大减速时间设定（ **Maximum Deceleration** ）

|Data Type<br>DINT(32)|Default data<br>0xF4240|Max data<br>0xF4240|Min data<br>0x1|Unit<br>rpm/s|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：系统允许的最长减速时间限制，作为安全保护。

**Description:** Maximum allowable deceleration time limit for the system, serving as a safety protection.

##### **0x2040:00h-** 电机过载保护检测使能（ **Motor Foldback Disable** ）

|Data Type<br>UINT(16)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：开关量，用于启用或禁用电机的热过载保护功能。0-使能，1-禁止； **Description:** Switch to enable or disable the motor's thermal overload protection function.

##### **0x2042:00h-** 电机过载保护故障阈值（ **Motor Foldback Fault Threshold** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x493E0|Min data<br>0x0|Unit<br>mApeak|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机热模型温度达到此值后触发故障并停机。

**Description:** Triggers a fault and shutdown when the motor's thermal model temperature reaches this value.

##### **0x2043:00h-** 电机过载保护报警阈值（ **Motor Foldback Warning Threshold** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x493E0|Min data<br>0x0|Unit<br>mApeak|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机热模型温度达到此值后触发预警，但不停机。

**Description:** Triggers a warning (without shutdown) when the motor's thermal model temperature reaches this value.

---

**PDF page 182**

##### **0x2044:00h-** 电机过载保护恢复延迟时间（ **Motor Foldback Delay Time** ）

|Data Type<br>DINT(32)|Default data<br>0xBB8|Max data<br>0x249F00|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：故障发生后，系统等待多长时间才开始计算温度冷却。

**Description:** After a fault occurs, the time the system waits before beginning to calculate temperature cooldown.

##### **0x2045:00h-** 电机过载保护恢复时间常数（ **Motor Foldback Time Constant** ）

|Data Type<br>DINT(32)|Default data<br>0xBB8|Max data<br>0x249F00|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义电机在停止运行后的冷却速度快慢。

**Description:** Defines the motor's cooling rate after operation stops.

##### **0x2046:00h-** 电机过载保护恢复时间（ **Motor Foldback Recovery Time** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DINT(32)|-|0x124F80|0x0|ms|RO|YES|-|Tx|

说明 ：从故障状态恢复到可运行状态所需的总时间。 **Description:** Total time required to recover from a fault state to an operational state.

##### **0x2047:00h-** 电机过载保护因数（ **Motor Foldback Factor** ）

|Data Type<br>DINT(32)|Default data<br>0x3E8|Max data<br>0x7D0|Min data<br>0x3E8|Unit<br>0.001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：调整电机热过载保护模型灵敏度的系数。

**Description:** Coefficient for adjusting the sensitivity of the motor's thermal overload protection model.

##### **0x204A:00h-** 驱动器型号选择（ **Drive Type** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|USINT(8)|基于硬件|0x10|0x0|Arms|RO|YES|-|Tx|

说明 ：用于识别驱动器自身功率和功能版本的参数。

**Description:** Parameter used to identify the drive's own power rating and functional version.

---

**PDF page 183**

##### **0x204B:00h-** 驱动器名称（ **Drive Name** ）

|Data Type<br>STRING(64)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x1|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：驱动器名称。 **Description:** Drive Name.

##### **0x204C:00h-** 驱动器通信轴地址（ **Addr** ）

|Data Type<br>UINT(16)|Default data<br>0x0|Max data<br>0xFFFF|Min data<br>0x1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在多轴总线网络中，用于区分不同驱动器的唯一标识。

**Description:** Unique identifier for distinguishing different drives in a multi-axis bus network.

##### **0x205A:00h-** 直流母线电压滤波频率 **(** 控制 **)** （ **Bus Control Lpf Frequency** ）

|Data Type<br>UDINT(32)|Default data<br>0x7D0|Max data<br>0x2710|Min data<br>0x0|Unit<br>Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于控制算法的母线电压反馈值滤波强度。 **Description:** Filtering strength for the bus voltage feedback value used in the control algorithm.

##### **0x205B:00h-** 直流母线电压滤波频率 **(** 反馈 **)** （ **Bus Feedback Lpf Frequency** ）

|Data Type<br>UDINT(32)|Default data<br>0x1F4|Max data<br>0x2710|Min data<br>0x0|Unit<br>Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于显示和保护的母线电压反馈值滤波强度。 **Description:** Filtering strength for the bus voltage feedback value used for display and protection.

##### **0x205C:00h-** 直流母线过压保护值（ **Over Valtage Threshold** ）

|Data Type<br>UDINT(32)|Default data<br>0x3C|Max data<br>0x64|Min data<br>0xA|Unit<br>Vdc|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：当母线电压超过此设定值时触发过压故障。 **Description:** Triggers an overvoltage fault when the bus voltage exceeds this set value.

---

**PDF page 184**

##### **0x205D:00h-** 直流母线欠压保护值（ **Under Voltage Threshold** ）

|Data Type<br>UDINT(32)|Default data<br>0x14|Max data<br>0x64|Min data<br>0xA|Unit<br>Vdc|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：当母线电压低于此设定值时触发欠压故障。

**Description:** Triggers an undervoltage fault when the bus voltage falls below this set value.

##### **0x205E:00h-** 直流母线欠压保护模式（ **Under Voltage Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x3|Max data<br>0x3|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义欠压时是报警还是立即停机等行为，0：立即触发故障，1：驱动器使能时触发警告，2：驱动器使能时触发 警告，超过欠压报警时间触发故障，3：驱动器使能时触发故障，驱动器禁止时触发警告； **Description:** Defines the behavior during undervoltage, e.g., alarm or immediate shutdown.0 - Trigger fault immediately; 1 - Trigger warning when drive is enabled; 2 - Trigger warning when drive is enabled, trigger fault if undervoltage alarm duration is exceeded; 3 - Trigger fault when drive is enabled, trigger warning when drive is disabled.

##### **0x205F:00h-** 直流母线欠压恢复模式（ **Under Voltage Recovery Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义欠压故障消除后是自动恢复还是手动复位，0：重新使能驱动器后恢复， 1：自动恢复 **Description:** Defines whether the system recovers automatically or requires manual reset after an undervoltage fault is cleared. 0 - Restored after re-enabling the drive; 1 - Automatically restored.

##### **0x2060:00h-** 直流母线欠压保护检测延时（ **Under Voltage Time** ）

|Data Type<br>UINT(16)|Default data<br>0x28|Max data<br>0x2710|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电压低于阈值后，持续多久才判定为欠压故障。 **Description:** Duration the voltage must remain below the threshold to be considered an undervoltage fault.

##### **0x2061:00h-** 驱动器过流保护值（ **Over Current Threshold** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x30D40|Min data<br>0x64|Unit<br>mA|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：硬件检测到输出电流超过此值时立即封锁输出。

**Description:** Hardware-immediate output shutdown when the output current exceeds this value.

---

**PDF page 185**

##### **0x2062:00h-** 驱动器过流保护时间（ **Over Current Time** ）

|Data Type<br>UINT(16)|Default data<br>0x10|Max data<br>0x64|Min data<br>0x1|Unit<br>125us|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电流超过过流保护值后，到驱动器采取动作的最大延时。

**Description:** Maximum delay between the current exceeding the overcurrent threshold and the drive taking action.

##### **0x2063:00h-** 电流传感器校正系数（ **Current Sensor Correction Coefficient** ）

|Data Type<br>DINT(32)|Default data<br>0x3E8|Max data<br>0x7D0|Min data<br>0x0|Unit<br>0.001|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于校准电流采样通道的增益和零偏。

**Description:** Used to calibrate the gain and offset of the current sampling channels.

##### **0x2064:00h-** 电流传感器零偏阈值（ **Current Sensor Zero Offset Threshold** ）

|Data Type<br>DINT(32)|Default data<br>0x1F4|Max data<br>0x3E8|Min data<br>0x1|Unit<br>mA|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：判断电流传感器零偏误差是否过大的阈值。 **Description:** Threshold to determine if the current sensor's zero offset error is excessive.

##### **0x2065:00h-** 电流传感器零偏速度阈值（ **Current Sensor Velocity Threshold** ）

|Data Type<br>DINT(32)|Default data<br>0x1388|Max data<br>0x 2710|Min data<br>0.001|Unit<br>0.1Hz|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：进行电流传感器零偏自动校准时的电机转速条件。

**Description:** Motor speed condition for performing automatic zero offset calibration of the current sensor.

##### **0x2066:00h-** 温度传感器校正系数（ **Temperature Correction Coefficient** ）

|Data Type<br>DINT(32)|Default data<br>0x3FC|Max data<br>0x7D0|Min data<br>0x0|Unit<br>0.001|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于校准温度（电机或驱动器）采样值的系数。 **Description:** Coefficient for calibrating the temperature (motor or drive) sampling value.

---

**PDF page 186**

##### **0x2067:00h-** 电机过温保护值（ **Motor Over Temperature Threshold** ）

|Data Type<br>DINT(32)|Default data<br>0x56|Max data<br>0xC8|Min data<br>0x0|Unit<br>℃|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：当电机温度传感器读数超过此值时触发过热保护。

**Description:** Triggers overtemperature protection when the motor temperature sensor reading exceeds this value.

##### **0x2068:00h-** 驱动器功率模块温度滤波长度（ **Drive IPM Temperature Filter Length** ）

|Data Type<br>UINT(16)|Default data<br>0x10|Max data<br>0x40|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：对功率模块温度采样值进行平滑滤波的窗口大小。

**Description:** Smoothing filter window size for the IPM (Intelligent Power Module) temperature samples.

##### **0x2069:00h-** 电机温度滤波长度（ **Motor Temperature Filter Length** ）

|Data Type<br>UINT(16)|Default data<br>0x10|Max data<br>0x40|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：对电机温度采样值进行平滑滤波的窗口大小。 **Description:** Smoothing filter window size for the motor temperature samples.

##### **0x206A:00h-** 驱动器过载保护值（ **Drive Foldback Fault Threshold** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x 493E0|Min data<br>0x0|Unit<br>mApeak|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：基于驱动器自身热模型的过热保护故障阈值。 **Description:** Over-temperature protection fault threshold based on the drive's own thermal model.

##### **0x206B:00h-** 驱动器过载报警值（ **Drive Foldback Warning Threshold** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x493E0|Min data<br>0x0|Unit<br>mApeak|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：基于驱动器自身热模型的过热预警阈值。 **Description:** Over-temperature warning threshold based on the drive's own thermal model.

---

**PDF page 187**

##### **0x206D:00h-** 驱动器过载保护电流滤波频率（ **Drive Foldback Current Lpf** ）

|Data Type<br>UDINT(32)|Default data<br>0x32|Max data<br>0x1F40|Min data<br>0x0|Unit<br>Hz|Access<br>RO|Backup<br>YES|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明： 对驱动器过载检测电流进行滤波的截止频率。

**Description:** Cutoff frequency of the low-pass filter applied to the current used for drive overload detection.

##### **0x206E:00h-** 驱动器过载延时时间（ **Drive Foldback Delay Time** ）

|Data Type<br>DINT(32)|Default data<br>0x7D0|Max data<br>0x493E0|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：过载电流持续作用于此时间后，热模型温度开始显著上升。

**Description:** Time the overload current must persist before the thermal model's temperature begins to rise significantly.

##### **0x206F:00h-** 驱动器过载堵转斜率（ **Drive Foldback Stall Slope** ）

|Data Type<br>DINT(32)|Default data<br>-0x32|Max data<br>-0x1|Min data<br>-0x3E8|Unit<br>ms/℃|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义在电机堵转等极端情况下驱动器热模型的温升速率。 **Description:** Defines the temperature rise rate in the drive's thermal model under extreme conditions like motor stall.

##### **0x2070:00h-** 驱动器过载堵转延时起始温度（ **Drive Foldback Delay Stall Start Temperature** ）

|Data Type<br>DINT(32)|Default data<br>0x258|Max data<br>0x1D4C0|Min data<br>0x0|Unit<br>0.001℃|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：启动“堵转斜率”快速温升模型的起始温度点。 **Description:** Start temperature point for the "stall slope" rapid temperature rise model.

##### **0x2071:00h-** 驱动器过载堵转延时结束温度（ **Drive Foldback Delay Stall End Temperature** ）

|Data Type<br>DINT(32)|Default data<br>0x64|Max data<br>0x1D4C0|Min data<br>0x0|Unit<br>0.001℃|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：启动“堵转斜率”快速温升模型的结束温度点。

**Description:** End temperature point for the "stall slope" rapid temperature rise model.

---

**PDF page 188**

##### **0x2072:00h-** 驱动器过载堵转电流（ **Drive Foldback Stall Current Threshold** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x7530|Min data<br>0x0|Unit<br>mA|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于计算堵转情况下驱动器热模型的电流值。 **Description:** Current value used in the drive's thermal model calculation for stall conditions.

##### **0x2073:00h-** 驱动器过载堵转起始温度（ **Drive Foldback Stall Start Temperature** ）

|Data Type<br>DINT(32)|Default data<br>0xF618|Max data<br>0x30D40|Min data<br>0x0|Unit<br>0.001℃|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在堵转模式下，热模型计算的起始温度。

**Description:** Initial temperature for thermal model calculation in stall mode.

##### **0x2074:00h-** 驱动器过载堵转结束温度（ **Drive Foldback Stall End Temperature** ）

|Data Type<br>DINT(32)|Default data<br>0x11D28|Max data<br>0x30D40|Min data<br>0x0|Unit<br>0.001℃|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在堵转模式下，热模型计算的结束温度。 **Description:** The end temperature point for the thermal model calculation in stall mode.

##### **0x2075:00h-** 驱动器过载时间常数（ **Drive Foldback Constant Time** ）

|Data Type<br>DINT(32)|Default data<br>0x9C4|Max data<br>0x493E0|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义驱动器自身热模型的加热和冷却时间常数。 **Description:** Defines the heating and cooling time constants for the drive's thermal model.

##### **0x2076:00h-** 驱动器过载调节系数（ **Drive Foldback Coefficient** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DINT(32)|0x03E8|0x0FA0|0x03E8|0.001|RW|YES|immediately|Rx/Tx|

说明 ：手动调节驱动器过载保护模型灵敏度的系数。

**Description:** A coefficient for manually adjusting the sensitivity of the drive's overload protection model.

---

**PDF page 189**

##### **0x2077:00h-** 驱动器功率器件过温保护值（ **Drive Over Temperature Threshold** ）

|Data Type<br>DINT(32)|Default data<br>0x56|Max data<br>0xC8|Min data<br>0x0|Unit<br>℃|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：驱动器功率器件过温保护阈值。 **Description:** Drive Power Device Overtemp Threshold.

##### **0x2082:00h-** 序列号（ **Serial Number** ）

|Data Type<br>STRING(96)|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：产品的唯一身份识别码，用于追溯。

**Description:** The product's unique identification code, used for traceability.

##### **0x2083:00h-** 硬件版本（ **Hardware Version** ）

|Data Type<br>STRING(16)|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：驱动器电路板及硬件的版本号。 **Description:** Version number of the drive's circuit board and hardware.

##### **0x2084:00h-MCU** 固件版本（ **MCU Version** ）

|Data Type<br>STRING(160)|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：驱动器主控芯片中运行的软件程序版本号。

**Description:** Version number of the software program running on the drive's main controller chip (MCU).

##### **0x2085:00h-** 加载程序固件版本（ **Boot Loader Version** ）

|Data Type<br>STRING(2)|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：驱动器运行的加载程序固件版本程序版本号。

**Description:** Version number of the software program running on the drive's main controller chip (MCU).

---

**PDF page 190**

##### **0x2087:00h-** 模组额定扭矩（ **Module Rated Torque** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x493E0|Min data<br>0x0|Unit<br>mNm|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：带力控传感器参数，力控关节额定扭矩。 **Description:** With force control sensor parameters, rated torque of force-controlled joints.

---

**PDF page 191**

##### 7.1.4 P1 组基本控制参数

##### P1 Group Basic Control Parameters

##### **0x2100:00h-** 控制权（ **Drive Communication Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x2|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：决定当前控制权限的来源，0 是 UART，1 是 EtherCAT，2 是 CANopen。

**Description:** Determines the source of the current control authority, 0 is UART, 1 is EtherCAT, 2 is CANopen.

##### **0x2101:00h-** 控制模式设定（ **Drive Operation Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x8|Max data<br>0xB|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：设定伺服运行的控制模式，0-串口速度模式，2-串口电流模式，7-串口电压模式，8-串口位置模式，11-MIT 模式， 13-力控模式。

**Description:** Sets the servo's control mode, e.g., Position, Velocity, or Torque mode.

##### **0x2102:00h-** 旋转正方向选择（ **Rotary Direction** ）

|Data Type<br>UINT(16)|Default data<br>0x0|Max data<br>0x3|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：设定电机正方向为顺时针或逆时针，0：以 CCW 方向为正转方向，3：以 CW 方向为正转方向 **Description:** Sets the motor's positive direction as clockwise (CW) or counterclockwise (CCW).

##### **0x2103:00h-** 停机模式（ **Disable Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x0|Max data<br>0x5|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：设定停机时电机的制动方式，如减速停或自由停，

- 0：自由停机，保持自由运行状态

- 1：自由停机，故障时动态制动，保持自由运行状态

- 2：自由停机，禁止时保持动态制动状态

- 3：故障时减速停机，保持自由运行状态

- 4：故障时减速停机，故障时使用动态制动

- 5：故障时减速停机，禁止时始终使用动态制动

- **Description:** Sets the motor's stopping/braking mode, e.g., deceleration stop or coast stop.

---

**PDF page 192**

##### **0x2104:00h-** 预禁止速度阈值（ **Active Disable Speed Threshold** ）

|Data Type<br>UDINT(32)|Default data<br>0xA|Max data<br>0xC8|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：速度低于此值时允许进入禁止状态。

**Description:** Allows the drive to enter the disable state when speed is below this threshold.

##### **0x2105:00h-** 预禁止延迟时间（ **Active Disable Delay** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0x4E20|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：进入禁止状态前的等待时间。 **Description:** Wait time before entering the disable state

##### **0x2106:00h-** 伺服使能 **OFF** 至电机不通电总延时（ **Active Disable Time** ）

|Data Type<br>UINT(16)|Default data<br>0x64|Max data<br>0x1964|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：伺服下使能后到电机完全断电的延时。 **Description:** Total delay from servo disable command to motor power being completely cut off.

##### **0x2107:00h-** 控制减速减速度（ **Active Disable Deceleration** ）

|Data Type<br>UDINT(32)|Default data<br>0x186A0|Max data<br>MAXDEC|Min data<br>0x0|Unit<br>rpm/s|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：停机或切换模式时的控制减速度。

**Description:** Controlled deceleration used for stopping or mode switching.

##### **0x2108:00h-** 控制减速时间（ **Active Disable Deceleration Time** ）

|Data Type<br>UINT(16)|Default data<br>0xC8|Max data<br>0x1964|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：执行控制减速的时间设定。

**Description:** Time setting for executing the controlled deceleration.

---

**PDF page 193**

##### **0x2110:00h-** 抱闸输出控制模式（ **Manual Brake By Output Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：设定抱闸输出的动作模式。0 代表手动控制抱闸模式，1 代表抱闸动作跟随驱动器使能和禁止

**Description:** Set the action mode for the brake output. 0 represents manual control mode for the brake, 1 by default automatically follows the enable instruction.

##### **0x2111:00h-** 抱闸强制输出控制（ **Manual Brake Output** ）

|Data Type<br>SINT(8)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：手动控制方法：写入 1（手动控制电机抱闸闭合），写入 0（手动控制电机抱闸松开） **Description:** Manual control method: Write 1 (to manually close the motor brake), write 0 (to manually release the motor brake).

##### **0x2112:00h-** 抱闸测试模式（ **Brake Test Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：抱闸测试模式。 **Description:** Brake Test Mode.

##### **0x2113:00h-** 抱闸输出 **ON** 至指令接收延时（ **Out Brake Release Time** ）

|Data Type<br>UINT(16)|Default data<br>0x1F4|Max data<br>0x2710|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：抱闸打开到开始执行指令之间的延时。 **Description:** Delay between brake release and command execution.

##### **0x2114:00h-** 抱闸输出 **OFF** 至电机不通电延时（ **Out Brake Engage Time** ）

|Data Type<br>UINT(16)|Default data<br>0x12C|Max data<br>0x1964|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：抱闸关闭后到电机断电之间的延时。

**Description:** Delay between brake engagement and motor power-off.

---

**PDF page 194**

##### **0x2115:00h-** 抱闸输出 **OFF** 时电机转速阈值（ **Out Brake Safe Speed** ）

|Data Type<br>UDINT(32)|Default data<br>0xA|Max data<br>0xC8|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：抱闸关闭时允许的最大电机转速。

**Description:** Maximum allowable motor speed when the brake is closed.

##### **0x212D:00h-** 厂家密码（ **Password** ）

|Data Type<br>UINT(16)|Default data<br>0x4D2|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：厂家级参数修改的密码。

**Description:** Password for modifying manufacturer-level parameters.

##### **0x212E:00h-** 恢复出厂设置（ **Restore Drive Parameter** ）

|Data Type<br>INT(16)|Default data<br>0x0|Max data<br>0x2|Min data<br>0x-1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：恢复所有参数到出厂默认值。 **Description:** Restores all parameters to their factory default values.

##### **0x212F:00h-** 配置生效（ **Config Drive** ）

|Data Type<br>USINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>-|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：使已修改的配置立即生效。

**Description:** Applies/modifies the configuration immediately.

##### **0x2130:00h-** 参数保存至 **EEPROM** （ **Save Drive Parameter To Eeprom** ）

|Data Type<br>USINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：将当前参数永久写入 EEPROM。 **Description:** Permanently saves the current parameters to EEPROM.

---

**PDF page 195**

##### **0x2150:00h -MIT** 控制组合数据 **1** （ **mit_ctrl_cobcmd1** ）

|Data Type<br>UDINT|Default data<br>-0x0|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT 组合数据。

**Description:** MIT Combinatorial Data.

|Byte0(Bit0-bit7)|Byte1(Bit8-bit15)|Byte2(Bit16-bit23)|Byte3(Bit24-bit31)|
|---|---|---|---|
|Pos_cmd[15:8]|Pos_cmd[7:0]|Vel_cmd[11:4]|Vel_cmd[3:0]|Kp[11:8]|
|位置指令高8bit|位置指令低8bit|速度指令高8bit|速度指令低4bit|Kp高4bit|

##### **0x2151:00h -MIT** 控制组合数据 **2** （ **mit_ctrl_cobcmd2** ）

|Data Type<br>UDINT|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT 组合数据。

**Description:** MIT Combinatorial Data.

|Byte0(Bit0-bit7)|Byte1(Bit8-bit15)|Byte2(Bit16-bit23)|Byte3(Bit24-bit31)|
|---|---|---|---|
|Kp[7:0]|Kd[11:4]|Kd[3:0]|t_ff[11:8]|T_ff[7:0]|
|Kp低8bit|Kd高8bit|Kd低4bit|t_ff高4bit|扭矩前馈低8bit|

##### **0x2152:00h -MIT** 返回组合数据 **1** （ **mit_ Return combined data 1** ）

|Data Type<br>UDINT|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT 组合数据。

**Description:** MIT Combinatorial Data.

|Byte0(Bit0-bit7)|Byte1(Bit8-bit15)|Byte2(Bit16-bit23)|Byte3(Bit24-bit31)|
|---|---|---|---|
|Err|Pos[bit15:bit8]|Pos[7:0]|Vel[11:4]|
|错误码8bit|Pos高8bit|Pos低8bit|Vel高8bit|

##### **0x2153:00h -MIT** 返回组合数据 **2** （ **mit_ Return combined data 2** ）

|Data Type<br>UDINT|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT 组合数据。

**Description:** MIT Combinatorial Data.

|Byte0(Bit0-bit7)|Byte1(Bit8-bit15)|Byte2(Bit16-bit23)|Byte3(Bit24-bit31)|
|---|---|---|---|
|Vel[3:0]|T[11:8]|T[bit7:bit0]|Temp[7:0]|Reserve|
|速度低4bit|扭矩高4bit|扭矩低8bit|温度int8|保留|

---

**PDF page 196**

##### **0x2160:00h -MIT** 位置最小值（ **MIT_P_MIN** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DINT|-0x30d4|0x0|-0x7AA8|0.001rad|RW|NO|-|Rx/Tx|

说明 ：MIT 位置最小值。

**Description:** MIT position minimum.

##### **0x2161:00h -MIT** 位置最大值（ **MIT_P_MAX** ）

|Data Type<br>DINT|Default data<br>0x30d4|Max data<br>0x7AA8|Min data<br>0x0|Unit<br>0.001rad|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT 位置最大值。

**Description:** MIT position maximum.

##### **0x2162:00h -MIT** 速度最小值（ **MIT_V_MIN** ）

|Data Type<br>DINT|Default data<br>-0x7530|Max data<br>0x0|Min data<br>-0xF550|Unit<br>0.001rad/s|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT 速度最小值。 **Description:** MIT minimum speed.

##### **0x2163:00h -MIT** 速度最大值（ **MIT_V_MAX** ）

|Data Type<br>DINT|Default data<br>0x7530|Max data<br>0xF550|Min data<br>0x0|Unit<br>0.001rad/s|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT 速度最大值。

**Description:** MIT maximum speed.

##### **0x2164:00h -MIT-Kp** <u>最小值（</u> **MIT_KP_MIN** ）

|Data Type<br>DINT|Default data<br>0x0|Max data<br>0x0|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT-KP 最小值。 **Description:** MIT-KP minimum value..

---

**PDF page 197**

##### **0x2165:00h - MIT-Kp** 最大值（ **MIT_KP_MAX** ）

|Data Type<br>DINT|Default data<br>0x989680|Max data<br>0x989680|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT-Kp 最大值。

**Description:** MIT-KP maximum value.

##### **0x2166:00h - MIT-Kd** 最小值（ **MIT_KD_MIN** ）

|Data Type<br>DINT|Default data<br>0x0|Max data<br>0x0|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT-Kd 最小值。

**Description:** MIT-Kd minimum value.

##### **0x2167:00h - MIT-Kd** <u>最大值（</u> **MIT_KD_MAX** ）

|Data Type<br>DINT|Default data<br>0x186A0|Max data<br>0x7A120|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT Kd 最大值。

**Description:** Maximum value of MIT Kd.

##### **0x2168:00h - MIT-** 扭矩最小值（ **MIT_T_MIN** ）

|Data Type<br>DINT|Default data<br>0x0|Max data<br>0x0|Min data<br>0x0|Unit<br>0.001nm|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT 扭矩最小值。 **Description:** MIT minimum torque..

##### **0x2169:00h - MIT-** 扭矩最大值（ **MIT_T_MAX** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DINT|0x3D090|0x0|0xF4240|0.001nm|RW|NO|-|Rx/Tx|

说明 ：MIT 扭矩最大值。 **Description:** MIT maximum torque.

---

**PDF page 198**

##### 7.1.5 P2 组位置控制参数

##### P2 Group Position Control Parameters

##### **0x2201:00h-** 指令 **FIR** 滤波器（ **Position Command Moving Average Filter** ）

|Data Type<br>DINT(32)|Default data<br>0xFA0|Max data<br>0x1F400|Min data<br>0x0|Unit<br>us|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：对运动指令进行有限长单位冲激响应滤波，以平滑轨迹。

**Description:** Applies a Finite Impulse Response (FIR) filter to the motion command to smooth the trajectory.

##### **0x2215:00h-** 机械齿轮比分子（ **Feed** ）

|Data Type<br>UDINT(32)|Default data<br>0x80000|Max data<br>0xFFFFFFFF|Min data<br>0x1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：机械传动比分数表示中的分子部分。

**Description:** Numerator of the mechanical gear ratio expressed as a fraction.

##### **0x2216:00h-** 机械齿轮比分母（ **Shaft Revolution** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(32)|0x1|0xFFFFFFFF|0x1|-|RW|YES|immediately|Rx/Tx|

说明 ：机械传动比分数表示中的分母部分。

**Description:** Denominator of the mechanical gear ratio expressed as a fraction.

##### **0x2217:00h-EtherCAT** 通信电子齿轮分母（ **Electric Gear Denominator** ）

|Data Type<br>UDINT(32)|Default data<br>0x1|Max data<br>0xFFFFFFFF|Min data<br>0x1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：EtherCAT 位置指令电子齿轮比的分母。

**Description:** Denominator of the electronic gear ratio for EtherCAT position commands.

---

**PDF page 199**

##### **0x2218:00h-EtherCAT** 通信电子齿轮分子（ **Electric Gear Numerator** ）

|Data Type<br>UDINT(32)|Default data<br>0x1|Max data<br>0xFFFFFFFF|Min data<br>0x1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：EtherCAT 位置指令电子齿轮比的分子。

**Description:** Numerator of the electronic gear ratio for EtherCAT position commands.

##### **0x2219:00h-** 第二位置方向（ **second feedback direction** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：0-以 CCW 方向为正转方向；1-以 CW 方向为正转方向。 **Description:** 0 - Forward rotation in CCW direction; 1 - Forward rotation in CW direction.

##### **0x221A:00h-** 第二位置模式（ **second feedback mode** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0x2|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：0-第二位置模式不激活，仅用做初始位置；1-第二位置模式不激活，不检测；2-第二位置激活，加入闭环控制； **Description:** 0 - Second position mode inactive, used only as initial position; 1 - Second position mode inactive, not detected; 3 - Second position mode active, included in closed-loop control.

##### **0x221B:00h-** 位置插值类型（ **Position Interpolation Type** ）

|Data Type<br>INT(16)|Default data<br>0x0|Max data<br>0x3|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择位置指令的插值方式（线性/样条等）。

**Description:** Selects the interpolation method for position commands (e.g., linear, spline).

##### **0x221F:00h-** 位置指令补偿低通滤波截止频率（ **Position Command Compensation Lpf** ）

|Data Type<br>INT(16)|Default data<br>0x3E8|Max data<br>0x2710|Min data<br>-0x1|Unit<br>Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：位置指令补偿器的低通滤波截止频率。

**Description:** Low-pass filter cutoff frequency for the position command compensator.

---

**PDF page 200**

##### **0x2221:00h-** 位置指令速度内部平滑类型（ **Internal Velocity Feedforward Smooth Type** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择位置指令生成内部速度的平滑算法。 **Description:** Selects the smoothing algorithm for generating internal velocity from the position command.

##### **0x2222:00h-** 速度控制前馈选择（ **Velocity Feedforward Source** ）

|Data Type<br>USINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择速度前馈信号的来源。

**Description:** Selects the source of the velocity feedforward signal.

##### **0x2223:00h-** 外部输入速度前馈（ **External Input Velocity Feedforward** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x989680|Min data<br>-0x989680|Unit<br>0.001rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：从外部接口输入的速度前馈量。

**Description:** The velocity feedforward value input from an external interface.

##### **0x2226:00h-MIT** 模式比例增益（ **Mit Loop Kp** ）

|Data Type<br>DINT(32)|Default data<br>0x1F4|Max data<br>0x989680|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：MIT 模式比例增益。 **Description:** Mit Loop Kp.

##### **0x2227:00h-MIT** 模式微分增益（ **Mit Loop Kd** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DINT(32)|0x2710|0xF4240|0x0|0.001|RW|YES|immediately|Rx/Tx|

说明 ：MIT 模式微分增益。 **Description:** Mit Loop Kd.

---

**PDF page 201**

##### **0x2228:00h-** 刚性等级选择（ **Rigid** ）

|Data Type<br>UINT(16)|Default data<br>0xD|Max data<br>0x1F|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：通过选择预设等级来快速设置位置环增益。 **Description:** Quickly sets the position loop gain by selecting a preset level.

##### **0x2229:00h-** 位置环带宽（ **First Group Position Loop Bandwidth** ）

|Data Type<br>DINT(32)|Default data<br>0xBB80|Max data<br>0x2DC6C0|Min data<br>0x0|Unit<br>0.001/s|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：表征位置环动态响应速度的频率特性指标。

**Description:** A frequency domain characteristic that represents the dynamic response speed of the position loop.

##### **0x222A:00h-** 位置环位置增益（ **First Group Position Loop Gain** ）

|Data Type<br>DINT(32)|Default data<br>0xBB80|Max data<br>0x2DC6C0|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：位置环比例控制器的增益系数。 **Description:** Proportional gain coefficient for the position loop controller.

##### **0x222B:00h-** 位置环速度前馈增益（ **First Group Position Loop Velocity Feedforward Gain** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x2710|Min data<br>0x0|Unit<br>0.0001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：位置环中速度前馈的增益系数。 **Description:** Velocity feedforward gain coefficient within the position loop.

##### **0x222C:00h-** 位置环速度前馈滤波频率（ **First Group Position Loop Velocity Feedforward**

##### **Filter Frequency** ）

|Data Type<br>UDINT(32)|Default data<br>0x3E8|Max data<br>0x1F40|Min data<br>0x64|Unit<br>Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：位置环速度前馈信号的滤波频率。 **Description:** Filter frequency for the position loop velocity feedforward signal.

---

**PDF page 202**

##### **0x222D:00h-** 位置环扭矩前馈增益（ **First Group Torque Feedforward Gain** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x4E20|Min data<br>0x0|Unit<br>0.0001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：位置环中扭矩前馈的增益系数。

**Description:** Torque feedforward gain coefficient within the position loop.

##### **0x222E:00h-** 位置环扭矩前馈滤波频率（ **First Group Torque Feedforward Filter Frequency** ）

|Data Type<br>UDINT(32)|Default data<br>0x3E8|Max data<br>0x1F40|Min data<br>0x64|Unit<br>Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：位置环扭矩前馈信号的滤波频率。

**Description:** Filter frequency for the position loop torque feedforward signal.

##### **0x222F:00h-** 位置环加速度前馈增益（ **Acceleration Feedforward Gain** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x1E8480|Min data<br>-0x30D40|Unit<br>0.0001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：位置环中加速度前馈的增益系数。

**Description:** Acceleration feedforward gain coefficient within the position loop.

##### **0x2230:00h-** 位置环加速度前馈模式选择（ **Acceleration Feedforward Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x2|Max data<br>0x2|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择加速度前馈的工作模式。0-上升沿生效, 1-下降沿生效, 2-边沿生效。

**Description:** Selects the operating mode for the acceleration feedforward.

##### **0x2231:00h-** 位置环加速度前馈速度阈值（ **Acceleration Feedforward Velocity Threshold** ）

|Data Type<br>UINT(16)|Default data<br>0x0|Max data<br>0x2710|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：启用加速度前馈的速度门槛值。

**Description:** Velocity threshold for enabling acceleration feedforward.

---

**PDF page 203**

##### **0x2232:00h-** 位置环加速度前馈滤波频率（ **Acceleration Feedforward Filter Frequency** ）

|Data Type<br>UDINT(32)|Default data<br>0x3E8|Max data<br>0x1F40|Min data<br>0x64|Unit<br>Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：位置环加速度前馈信号的滤波频率。

**Description:** Filter frequency for the acceleration feedforward signal in the position loop.

##### **0x2233:00h-** 位置环位置误差电流前馈增益（ **Position Error To Current Feedforward Gain** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0xBEBC200|Min data<br>-0xBEBC200|Unit<br>0.0001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：根据位置误差直接前馈电流的增益。

**Description:** Gain for directly feeding forward current based on the position error.

##### **0x2234:00h-** 位置环位置误差电流前馈滤波频率（ **Position Error To Current Feedforward Lpf** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(32)|0x3E8|0x1F40|0x64|Hz|RW|YES|immediately|Rx/Tx|

说明 ：位置误差电流前馈的滤波频率。

**Description:** Low-pass filter cutoff frequency for the position error to current feedforward.

##### **0x2248:00h-** 机械原点偏移量（ **Position Offset** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0xFFFFFFFF|Min data<br>-0xFFFFFFFF|Unit<br>Count|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：机械原点与程序原点之间的位置偏移量。

**Description:** Position offset between the mechanical origin and the program origin.

##### **0x2249:00h-** 位置环位置反馈来源（ **Position Feedback Source** ）

|Data Type<br>UINT(16)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择位置环反馈信号来源（编码器/外部等）。 **Description:** Selects the source of the position feedback signal (e.g., encoder, external).

---

**PDF page 204**

##### **0x224A:00h-** 位置偏差过大阈值（ **Position Error Threshold** ）

|Data Type<br>UDINT(16)|Default data<br>0x400000|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>Count|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：触发位置偏差过大故障的误差门槛值。 **Description:** Error threshold for triggering a "Position Error Excessive" fault.

##### **0x224B:00h-** 位置偏差过大时间（ **Position Error Time** ）

|Data Type<br>UINT(16)|Default data<br>0x1|Max data<br>0x3E8|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：位置偏差超过阈值后触发故障的延迟时间。 **Description:** Delay time after the position error exceeds the threshold before a fault is triggered.

##### **0x224D:00h-** 定位完成判断模式（ **In Position Mode** ）

|Data Type<br>SINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择判断定位完成的逻辑条件。

- 0：超出阈值或速度升高，清除到位标志。

- 1：仅速度升高时，清除到位标志。

**Description:** Selects the logical conditions for determining when positioning is complete.

##### **0x224E:00h-** 定位完成阈值迟滞（ **In Position Hysteresis** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0x7D0|Min data<br>0x0|Unit<br>Count|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定位完成判断的迟滞区间防止信号抖动。 **Description:** Hysteresis window for the in-position judgment, preventing signal jitter.

##### **0x2250:00h-** 定位完成阈值（ **In Position Threshold** ）

|Data Type<br>UDINT(32)|Default data<br>0x64|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>Count|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：判定定位完成的最终位置误差阈值。

**Description:** Final position error threshold for determining that positioning is complete.

---

**PDF page 205**

##### **0x2251:00h-** 定位完成窗口（ **In Position Time** ）

|Data Type<br>UINT(16)|Default data<br>0x1|Max data<br>0x3E8|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：判定定位完成的位置容差窗口大小。 **Description:** Size of the position tolerance window for determining positioning completion.

##### **0x2260:00h-** 回零错误检测模式（ **Homing Error Check Mode** ）

|Data Type<br>INT(16)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择回零过程中错误检测的方式，0：检测所有限位开关及零位开关，1：忽略未使用的限位开关及零位开关 **Description:** Selects the error detection method during the homing process.

##### **0x2262:00h-** 回零模式（ **Homing Type** ）

|Data Type<br>INT(16)|Default data<br>0x23|Max data<br>0x23|Min data<br>0x23|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择机械原点的寻找方式。 **Description:** Selects the method for finding the mechanical home (origin) position.

##### **0x2264:00h-** 回零加速度（ **Homeing Acceleration** ）

|Data Type<br>DINT(32)|Default data<br>0xFA0|Max data<br>0xF4240|Min data<br>0x0|Unit<br>rpm/s|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：回零过程中使用的加速度值。 **Description:** Acceleration used during the homing process.

##### **0x2265:00h-** 回零速度 **1** （ **Homing Velocity 1** ）

|Data Type<br>DINT(32)|Default data<br>0x64|Max data<br>0x1770|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：回零第一阶段（高速搜索）的运行速度。 **Description:** Velocity for the first stage (high-speed search) of homing.

---

**PDF page 206**

##### **0x2266:00h-** 回零速度 **2** （ **Homing Velocity 2** ）

|Data Type<br>DINT(32)|Default data<br>0x14|Max data<br>0x1770|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：回零第二阶段（低速精确定位）的运行速度。

**Description:** Velocity for the second stage (low-speed precise positioning) of homing.

##### **0x2267:00h-** 机械偏移量（ **Homing Offset** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x7FFFFFFF|Min data<br>-0x80000000|Unit<br>Count|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：回零后需要偏移的机械距离。

**Description:** Mechanical offset to apply after homing is complete.

##### **0x2268:00h-** 机械偏移量移动模式（ **Home Offset Move** ）

|Data Type<br>USINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：执行机械偏移量的运动方式，0：机械原点偏移量是回零后的坐标，1：机械原点偏移量是回零后的相对偏移量 **Description:** Motion mode for executing the home offset move.

##### **0x2269:00h-** 回零运行最大时间限制（ **Homing Max Run Time** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0x2DC6C0|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：回零操作允许的最长运行时间。 **Description:** Maximum allowable runtime for the homing operation.

##### **0x226A:00h-** 回零穿越检测使能（ **Homing Penetrate Detect Enable** ）

|Data Type<br>USINT(8)|Default data<br>-|Max data<br>0xFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于启用或禁用在回零过程中对“原点信号”进行有效性验证的功能。该功能旨在检测电机是否意外越过了原点 传感器，从而提高回零操作的可靠性。

**Description:** Enables or disables validity verification of the "home signal" during homing. This function detects if the motor has accidentally passed the home sensor, improving the reliability of the homing operation.

---

**PDF page 207**

##### **0x226B:00h-** 回零完成等待时间（ **Homing Complete Wait Time** ）

|Data Type<br>INT(16)|Default data<br>0x3E8|Max data<br>0x2710|Min data<br>0x64|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：回零动作完成后系统确认的等待时间。 **Description:** Wait time for the system to confirm completion of the homing action.

---

**PDF page 208**

##### 7.1.6 P3 组速度控制参数

##### P3 Group Velocity Control Parameters

##### **0x2301:00h-** 用户速度限制（ **Maximum Velocity** ）

|Data Type<br>DINT(32)|Default data<br>0x2328|Max data<br>0x2328|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>-|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：由用户设定的、应用于位置/速度模式的速度运行上限值。

**Description:** User-set upper speed limit applicable in specific modes.

##### **0x2303:00h-** 速度环带宽（ **First Group Velocity Loop Bandwidth** ）

|Data Type<br>DINT(32)|Default data<br>0x6978|Max data<br>0x2DC6C0|Min data<br>0x0|Unit<br>0.001Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：表征速度环动态响应速度的频率特性指标。

**Description:** Frequency characteristic indicating the dynamic response speed of the velocity loop.

##### **0x2304:00h-** 速度环比例增益（ **First Group Velocity Proportional Gain** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DINT(32)|0x320|0x7FFFFFF|0x0|0.00001|RW|YES|immediately|Rx/Tx|

说明 ：速度环比例控制环节的放大倍数，影响系统刚度。

**Description:** Amplification factor of the velocity loop's proportional controller, affecting system stiffness.

##### **0x2305:00h-** 速度环积分时间常数（ **First Velocity Loop Integral Time Constant** ）

|Data Type<br>DINT(32)|Default data<br>0x200B20|Max data<br>0xBEBC200|Min data<br>0x0|Unit<br>10ns|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：速度环积分器的作用时间常数，影响消除静差的速度。

**Description:** Time constant of the velocity loop's integrator, affecting the speed of steady-state error elimination.

---

**PDF page 209**

##### **0x2306:00h-** 速度环积分增益（ **First Group Velocity Integral Gain** ）

|Data Type<br>DINT(32)|Default data<br>0x1F4|Max data<br>0x7FFFFFFF|Min data<br>0x0|Unit<br>0.00001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：速度环积分控制环节的放大系数。 **Description:** Amplification coefficient of the velocity loop's integral controller.

##### **0x2307:00h-** 速度环前馈增益（ **First Group Velocity Feedforward Gain** ）

|Data Type<br>DINT(32)|Default data<br>0x2710|Max data<br>0x2EE0|Min data<br>0x0|Unit<br>0.0001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：为提高跟踪性能而引入的速度前馈控制系数。 **Description:** Velocity feedforward coefficient introduced to improve tracking performance.

##### **0x2308:00h-** 速度环电流前馈增益（ **First Group Velocity To Current Feedforward Gain** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x4E20|Min data<br>0x0|Unit<br>0.0001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在速度环内引入的电流前馈补偿系数。 **Description:** Current feedforward compensation coefficient introduced in the velocity loop.

##### **0x2309:00h-** 速度环电流前馈滤波频率（ **First Group Velocity To Current Feedforward Lpf** ）

|Data Type<br>UDINT(32)|Default data<br>0x3E8|Max data<br>0x1F40|Min data<br>0x64|Unit<br>Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：对速度环电流前馈信号进行滤波的截止频率。 **Description:** Cutoff frequency of the filter applied to the velocity loop's current feedforward signal.

##### **0x230A:00h-** 扭矩前馈控制选择（ **Torque Feedforward Source** ）

|Data Type<br>USINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择扭矩前馈的来源和启用方式。0-内部转矩前馈，1-外部转矩前馈 **Description:** Selects the source and enabling method for torque feedforward.

---

**PDF page 210**

##### **0x230B:00h-** 外部输入扭矩前馈（ **External Input Torque Feedforward** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x186A0|Min data<br>-0x186A0|Unit<br>mA|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：从外部接口（如模拟量）输入的扭矩前馈量。

**Description:** Torque feedforward value input from an external interface (e.g., analog).

##### **0x230C:00h-** 速度环控制模式（ **Velocity Loop Control Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择速度环的控制策略，如纯 P 控制、PI 控制，0-PI 控制，1-PDFF 控制。 **Description:** Selects the control strategy for the velocity loop, e.g., P-only, PI control, etc.

##### **0x230D:00h-** 速度反馈来源选择（ **Velocity Filter Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x6|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择速度反馈信号的来源，如编码器微分、外部传感器等。 **Description:** Selects the source of the velocity feedback signal, e.g., encoder differentiation, external sensor, etc.

##### **0x230E:00h-** 速度反馈低通滤波频率（ **First Group Velocity Filter Frequency** ）

|Data Type<br>UDINT(32)|Default data<br>0x320|Max data<br>0xDAC|Min data<br>0x1|Unit<br>Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：对速度反馈信号进行低通滤波的截止频率。 **Description:** Cutoff frequency of the low-pass filter applied to the velocity feedback signal.

##### **0x2310:00h-** 速度反馈滤波模式（ **Velocity Feedback Filter Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x6|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择速度反馈滤波器的类型或模式。0-无滤波，1-一阶低通滤波；

**Description:** Selects the type or mode of the velocity feedback filter.

---

**PDF page 211**

##### **0x2327:00h-** 点动使能（ **Jog Enable** ）

|Data Type<br>SINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：启用或禁用手动点动运行功能的信号。

**Description:** Signal to enable or disable the manual jogging function.

##### **0x2328:00h-** 点动速度（ **Jog Velocity** ）

|Data Type<br>DINT(32)|Default data<br>0x186A0|Max data<br>0x5B8D80|Min data<br>0x0|Unit<br>0.001rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：点动操作时电机的运行速度。 **Description:** Motor speed during jogging operation.

##### **0x2329:00h-** 点动方向（ **Jog Direction** ）

|Data Type<br>SINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x-1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：点动操作时电机的运行方向。-1-负向运动，0-停止，1-正向运动。 **Description:** Direction of motor movement during jogging operation.

##### **0x232C:00h-** 速度到达信号阈值（ **Velocity Reached Threshold** ）

|Data Type<br>UINT(16)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>rpm|Access<br>Ro|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：判定实际速度已达到指令速度的允许误差范围。 **Description:** Allowed error range for determining that the actual velocity has reached the commanded velocity.

##### **0x232F:00h-** 零速到达阈值（ **Zero Velocity Threshold** ）

|Data Type<br>UDINT(32)|Default data<br>0xA|Max data<br>0xBB8|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：判定电机已处于停止状态的最高速度门槛。

**Description:** Maximum speed threshold for determining that the motor is at a standstill (zero speed).

---

**PDF page 212**

##### **0x2330:00h-** 零速到达时间（ **Zero Velocity Time** ）

|Data Type<br>UINT(16)|Default data<br>0x5|Max data<br>0x3E8|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：实际速度低于零速阈值后，持续多久才发出零速信号。 **Description:** Duration for which the actual velocity must remain below the zero-velocity threshold before the zero-speed signal is generated.

##### **0x2331:00h-** 速度到达阈值（ **Velocity Reach Threshold** ）

|Data Type<br>UDINT(32)|Default data<br>0x32|Max data<br>0xBB8|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于产生"速度到达"信号的容差窗口大小。 **Description:** Tolerance window size for generating the "Velocity Reached" signal.

##### **0x2332:00h-** 速度到达时间（ **Velocity Reach Time** ）

|Data Type<br>UINT(16)|Default data<br>0x5|Max data<br>0x3E8|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：速度进入到达阈值范围内后，需持续多久才发出到达信号。 **Description:** Time the velocity must remain within the reached threshold before the "Velocity Reached" signal is asserted.

##### **0x2333:00h-** 速度超差阈值（ **Velocity Error Threshold** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0x1770|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：触发速度超差报警或故障的速度误差极限值。

**Description:** Velocity error limit that triggers an overspeed alarm or fault.

##### **0x2334:00h-** 速度超差时间（ **Velocity Error Time** ）

|Data Type<br>UINT(16)|Default data<br>0x64|Max data<br>0xBB8|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：速度误差超过阈值后，持续多久才触发超差报警。

**Description:** Duration the velocity error must exceed the threshold before triggering an overspeed alarm.

---

**PDF page 213**

##### **0x2335:00h-** 速度噪声滤波频率（ **Dither Frequency** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0xDAC|Min data<br>0x0|Unit<br>Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于抑制速度反馈信号中高频噪声的滤波器截止频率。 **Description:** Filter cutoff frequency for suppressing high-frequency noise in the velocity feedback signal.

---

**PDF page 214**

##### 7.1.7 P4 组电流控制参数

##### P4 Group Current/Torque Control Parameters

##### **0x2404:00h-** 扭矩指令变化斜率（ **Torque Slope** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x3E8|Min data<br>0x0|Unit<br>mNm/s|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

###### 说明 ：限制扭矩指令单位时间内最大变化率的参数。

**Description:** Parameter that limits the maximum rate of change of the torque command per unit time.

##### **0x2408:00h-** 电流限制（ **Maximum Current** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x30D40|Min data<br>0x0|Unit<br>mApeak|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：系统允许输出的综合点电流上限绝对值。

**Description:** Absolute maximum torque/current the system is allowed to output.

##### **0x2409:00h-** 正向扭矩限制（ **Maximum Positive Current** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x186A0|Min data<br>0x0|Unit<br>mApeak|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机正转方向允许输出的最大扭矩值。

**Description:** Maximum torque/current allowed in the positive (forward) direction.

##### **0x240A:00h-** 负向扭矩限制（ **Maixmum Negative Current** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x186A0|Min data<br>0x0|Unit<br>mApeak|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机反转方向允许输出的最大扭矩值。

**Description:** Maximum torque/current allowed in the negative (reverse) direction.

---

**PDF page 215**

##### **0x240D:00h-** 扭矩 **/** 力矩模式下的速度限制（ **Torque Mode Velocity Limit** ）

|Data Type<br>DINT(32)|Default data<br>0x 2DC6C0|Max data<br>0x 895440|Min data<br>0x0|Unit<br>Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在扭矩/力矩控制模式中，为防止飞车而设定的速度保护上限，输入值为脉冲频率 f，换算公式为 n=f*60/P（P 参 考电机编码器分辨率）。

**Description:** Speed protection limit set in torque control mode to prevent runaway.

##### **0x240E:00h-** 速度限制单位选择（ **Velocity Limit Unit Selection** ）

|Data Type<br>USINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：设定速度限制值所使用的物理单位。0-用户单位，1-rpm。 **Description:** Selects the physical unit used for setting the speed limit value.

##### **0x2410:00h-** 电流环带宽（ **Current Loop Bandwidth** ）

|Data Type<br>DINT(32)|Default data<br>0x124F80|Max data<br>0x4C4B40|Min data<br>0x0|Unit<br>0.001Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：表征电流环动态响应速度的频率特性指标。 **Description:** Frequency characteristic indicating the dynamic response speed of the current loop.

##### **0x2412:00h-** 电流环比例增益（ **Current Loop Proportional Gain** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xF4240|Min data<br>0x0|Unit<br>0.001V/A|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电流环比例控制环节的放大倍数，决定系统的响应刚度。

**Description:** Amplification factor of the current loop's proportional controller, determining system response stiffness.

##### **0x2413:00h-** 电流环积分增益（ **Current Loop Integral Gain** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x11170|Min data<br>0x0|Unit<br>0.001V/A*ΔT|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电流环积分控制环节的放大系数，用于消除静态误差。

**Description:** Amplification coefficient of the current loop's integral controller, used to eliminate steady-state error.

---

**PDF page 216**

##### **0x2415:00h-** 电流环抗饱和增益（ **Current Loop Anti Saturation Gain** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x186A0|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：防止电流环积分器饱和并改善动态特性的补偿增益。

**Description:** Compensation gain to prevent integrator windup in the current loop and improve dynamic performance.

##### **0x241B:00h-** 电流环电压前馈系数（ **Current Loop Voltage Feedforward Coefficient** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x3E8|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：为补偿反电势而引入的电压前馈控制系数。

**Description:** Voltage feedforward control coefficient introduced to compensate for back-EMF.

##### **0x241D:00h-** 扭矩指令滤波频率（ **Torque Command First Filter** ）

|Data Type<br>UDINT(32)|Default data<br>0x320|Max data<br>0xFA0|Min data<br>0x0|Unit<br>Hz|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：对扭矩指令进行低通滤波的截止频率。 **Description:** Cutoff frequency of the low-pass filter applied to the torque command.

##### **0x2444:00h-** 直流母线电压利用率（ **Vbus  Utilization Rate** ）

|Data Type<br>DINT(32)|Default data<br>0x3A7|Max data<br>0x3E8|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：实际输出电压与最大可能输出电压（与母线电压相关）的比值。

**Description:** Ratio of actual output voltage to the maximum possible output voltage (related to bus voltage).

##### **0x2450:00h-** 力矩环比例增益（ **Torque Loop Kp** ）

|Data Type<br>DINT(32)|Default data<br>0x3C|Max data<br>0x98 9680|Min data<br>0x0|Unit<br>0.0001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：力控关节参数，力矩环控制参数。

**Description:** Force-controlled joint parameters, torque loop control parameters.

---

**PDF page 217**

##### **0x2451:00h-** 力矩环积分增益（ **Torque Loop Ki** ）

|Data Type<br>DINT(32)|Default data<br>0x01F4|Max data<br>0xF 4240|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：力控关节参数，力矩环控制参数。

**Description:** Force-controlled joint parameters, torque loop control parameters.

##### **0x2452:00h-** 力矩偏移量（ **Torque Offset** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x1 86A0|Min data<br>-0x1 86A0|Unit<br>mNm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：力控关节参数，关节不受力状态，输入当前力矩反馈值进行清零。

**Description:** Force-controlled joint parameters, torque loop control parameters.

##### **0x2453:00h-** 力矩反馈低通滤波器频率（ **Torque Feedback Low-Pass Filter Frequency** ）

|Data Type<br>UDINT(32)|Default data<br>0x320|Max data<br>0xFA0|Min data<br>0x0|Unit<br>HZ|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：力控关节参数，力矩环控制参数。

**Description:** Force-controlled joint parameters, torque loop control parameters.

##### **0x2454:00h-** 扭矩错误屏蔽（ **Torque Error Mask** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0xFF|Min data<br>0x0-|Unit|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：力控关节参数，设为 255 可屏蔽力矩传感器报警。

**Description:** Force-controlled joint parameters, torque loop control parameters.

---

**PDF page 218**

##### 7.1.8 P5 组故障与保护参数

##### P5 Group Fault and Protection Parameters

##### **0x250B:00h-** 过速故障阈值（ **Over Velocity Threshold** ）

|Data Type<br>UDINT(32)|Default data<br>0xC350|Max data<br>0xEA60|Min data<br>0x1|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

###### 说明 ：触发过速故障保护的实际速度上限值。

**Description:** Actual speed upper limit that triggers an overspeed fault protection.

##### **0x250C:00h-** 过速故障时间（ **Over Velocity Time** ）

|Data Type<br>UINT(16)|Default data<br>0x1|Max data<br>0x3E8|Min data<br>0x1|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

###### 说明 ：实际速度超过阈值后，持续多久才触发过速故障。

**Description:** Duration the speed must exceed the threshold before an overspeed fault is triggered.

##### **0x2516:00h-** 堵转保护时间阈值（ **Stall Time** ）

|Data Type<br>UINT(16)|Default data<br>0x3E8|Max data<br>0x3E8|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机处于堵转状态持续超过此时间将触发保护。

**Description:** If the motor remains in a stall condition beyond this time, protection is triggered.

##### **0x2517:00h-** 堵转判定速度阈值（ **Stall Velocity** ）

|Data Type<br>UDINT(32)|Default data<br>0x3C|Max data<br>0x1F4|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

###### 说明 ：低于此速度即判定为可能发生堵转的速度门槛。

**Description:** Speed threshold below which the motor is considered potentially stalled.

---

**PDF page 219**

##### **0x2518:00h-** 堵转保护电流阈值（ **Stall Current** ）

|Data Type<br>DINT(32)|Default data<br>-0x3E8|Max data<br>0x186A0|Min data<br>-0x3E8|Unit<br>mApeak|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于辅助判定堵转的电流门槛值。

**Description:** Current threshold used as an auxiliary criterion for stall detection.

##### **0x251B:00h-** 编码器通信 **CRC** 错误计数值（ **Encoder Communication Crc Fault Value** ）

|Data Type<br>UINT(16)|Default data<br>0x0|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：编码器通信数据 CRC 校验错误的累计次数。 **Description:** Cumulative count of CRC errors in encoder communication data.

##### **0x251C:00h-** 编码器通信超时错误计数值（ **Encoder Communication Timeout Fault Value** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UINT(16)|0x0|0xFFFF|0x0|-|RO|YES|-|Tx|

说明 ：编码器通信响应超时的累计次数。 **Description:** Cumulative count of encoder communication timeout errors.

##### **0x251D:00h-** 编码器错误阈值设置寄存器（ **Encoder Communication Fault Threshold** ）

|Data Type<br>UINT(16)|Default data<br>0x505|Max data<br>0xFFFF|Min data<br>0x101|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：设置编码器各类错误计数的报警或故障阈值。

**Description:** Sets alarm or fault thresholds for various encoder error counts.

##### **0x252A:00h-** 重力补偿自适应使能（ **Gravity Compensation Enable** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：启用或禁用电机能根据位置自动调整重力补偿值的功能。0-禁止，1-使能。 **Description:** Enables or disables the function that automatically adjusts gravity compensation based on motor position.

---

**PDF page 220**

##### **0x252B:00h-** 重力补偿值（ **Gravity Compensation Value** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x186A0|Min data<br>-0x186A0|Unit<br>mA|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：为平衡垂直轴重力而预设的恒定扭矩补偿量。 **Description:** Preset constant torque compensation value to counteract gravity on a vertical axis.

##### **0x252C:00h-** 重力补偿系数（ **Gravity Compensation Coeffcient** ）

|Data Type<br>DINT(32)|Default data<br>0x2710|Max data<br>0xF4240|Min data<br>0x0|Unit<br>0.001|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：将重力换算为所需补偿扭矩的比例系数。

**Description:** Scaling coefficient to convert gravity into the required compensation torque.

##### **0x252D:00h-** 重力补偿退出时间（ **Gravity Compensation Off Time** ）

|Data Type<br>UINT(16)|Default data<br>0x1F4|Max data<br>0x2710|Min data<br>0x1|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：使能信号无效后，重力补偿扭矩衰减到零所需的时间。 **Description:** Time required for gravity compensation torque to decay to zero after the enable signal becomes inactive.

##### **0x252E:00h-** 重力补偿模式选择（ **Gravity Compensation Mode** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|USINT(8)|0x1|0x1|0x0|-|RW|YES|immediately|Rx/Tx|

说明 ：选择重力补偿的工作模式，如恒定、正弦等。0-固定值补偿，1-自调节补偿，2-固定值加自调节补偿，3-固定值 加自调节补偿，开始接收命令后退出补偿。

**Description:** Selects the operating mode for gravity compensation, e.g., constant, sinusoidal, etc.

##### **0x252F:00h-** 重力补偿实际值（ **Gravity Compensation Actual Value** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x186A0|Min data<br>-0x186A0|Unit<br>mA|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：当前实际生效的重力补偿扭矩值。 **Description:** Currently active gravity compensation torque value.

---

**PDF page 221**

##### **0x2532:00h-** 软件限位设置选择（ **Position Limiting Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择使用哪一组软件限位参数。0-禁止，1-使能。 **Description:** Selects which set of software position limit parameters to use.

##### **0x2533:00h-** 软限位检测滞环阀值（ **Software Position Limit Hysteresis** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x7FFFFFFF|Min data<br>0x0|Unit<br>Count|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：为防止在限位边界抖动而设置的迟滞区间。

**Description:** Hysteresis window set to prevent chattering near the limit boundary.

##### **0x2534:00h-** 软件限位正向位置（ **Software Position Limit Maximum** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DINT(32)|0xFFFFFFFF|0xFFFFFFFF|0x0|Count|RW|YES|immediately|Rx/Tx|

说明 ：正方向的软件限位边界位置。

**Description:** Positive direction software position limit boundary.

##### **0x2535:00h-** 软件限位反向位置（ **Software Position Limit Minimum** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>Count|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：负方向的软件限位边界位置。

**Description:** Negative direction software position limit boundary.

---

**PDF page 222**

##### **0x253B:00h-STO** 故障模式（ **STO Mode** ）

|Data Type<br>UINT(16)|Default data<br>0x1|Max data<br>0x3|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义 STO 安全输入被触发（断开）时，驱动器的响应行为：

Defines the drive's response behavior when the STO safety input is triggered (open):

- 0：关闭 -STO 功能失效，不产生任何提示。（仅用于调试，禁止用于运行）

Disabled - The STO function is deactivated, and no prompt is generated. (For debugging only, prohibited during operation)

1：智能响应-STO 触发时，若驱动器未使能则产生报警；若已使能则报故障并紧急停机。

Smart Response - When STO is triggered, an alarm is generated if the drive is not enabled; if enabled, a fault is reported, and an emergency stop is initiated.

- 2：仅报警-STO 触发时，产生报警，恢复 STO 信号即正常。

Alarm Only - When STO is triggered, an alarm is generated; normal operation resumes once the STO signal is restored.

- 3：仅故障-STO 触发时，立即报故障并紧急停机。

Fault Only - When STO is triggered, a fault is reported immediately, and an emergency stop is initiated.

##### **0x253C:00h-STO** 故障恢复模式（ **STO Recover Mode** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UINT(16)|0x0|0x1|0x0|-|RW|YES|immediately|Rx/Tx|

说明 ：定义 STO 安全输入恢复（闭合）后，驱动器的恢复方式：

Defines the drive's recovery method after the STO safety input is restored (closed):

- 0：手动恢复- STO 故障/报警需手动清除（复位）后才能继续运行。

Manual Recovery - The STO fault/alarm must be cleared manually (reset) before operation can continue.

- 1：自动恢复- STO 信号恢复后，故障/报警自动清除，驱动器可根据使能信号继续或恢复运行。 Auto Recovery - After the STO signal is restored, the fault/alarm is cleared automatically, and the drive can continue or resume operation based on the enable signal.

##### **0x2540:00h-** 警告信息查询（ **Latched Warning** ）

|Data Type<br>DT2540|Default data<br>0x0|Max data<br>0x100000000|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于读取当前处于激活状态的警告代码列表。

**Description:** Used to read the list of currently active warning codes.

##### **0x2541:00h-** 故障信息查询（ **Drive Latched Fault** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DT2541|0x0|0xFFFF|0x0|-|RW|YES|immediately|Rx/Tx|

说明 ：用于读取当前处于激活状态的故障代码列表。 **Description:** Used to read the list of currently active fault codes.

---

**PDF page 223**

##### **0x2542:00h-** 故障历史码（ **Fault History Code** ）

|Data Type<br>DT2542|Default data<br>0x0|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>Ro|Backup<br>-|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于读取历史故障代码列表。

**Description:** Used to read the list of currently active fault codes.

##### **0x2543:00h-** 故障记录保存延时时间（ **Fault History Save Delay Time** ）

|Data Type<br>UINT(16)|Default data<br>0x1E|Max data<br>0x258|Min data<br>0x0|Unit<br>s|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：从故障发生到被存入历史记录前的延迟时间，用于防抖和过滤瞬时故障。 **Description:** Delay time from fault occurrence to being saved in the history, used for debouncing and filtering transient faults.

##### **0x2546:00h-** 故障历史时间戳（ **Fault History Time** ）

|Data Type<br>DT2546|Default data<br>0x0|Max data<br>0x FFFF FFFF|Min data<br>0x0|Unit<br>s|Access<br>Ro|Backup<br>-|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于读取历史故障代码报警时间点。 **Description:** Used to read the list of currently active fault codes.

---

**PDF page 224**

##### 7.1.9 P6 组辅助功能参数

##### P6 Group Auxiliary Function Parameters

##### **0x2600:00h-CPU** 重启（ **MCU Restart** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(32)|0x1|0x1|0x0|-|RW|YES|immediately|Rx/Tx|
|说明：CPU|重启。||||||||

**Description:** MCU Restart.

##### **0x2601:00h-CPU** 计算过载检测使能（ **MCU Realtime Overload Check Enable** ）

|Data Type<br>INT(16)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：启用或禁用对 CPU 运算负载过高的检测功能。 **Description:** Enables or disables the detection function for excessive CPU load.

##### **0x2602:00h-** 驱动器运算总负载（ **Drive Realtime Load** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0xF4240|Min data<br>0x0|Unit<br>0.01us|Access<br>RO|Backup<br>-|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：驱动器所有任务实时占用 CPU 资源的百分比。

**Description:** Percentage of CPU resources occupied in real-time by all drive tasks.

##### **0x2603:00h-** 驱动器运算总负载最大值（ **Drive Maximum Realtime Load** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0xF4240|Min data<br>0x0|Unit<br>0.01us|Access<br>RO|Backup<br>-|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：自驱动器运行以来，CPU 总负载达到过的峰值。 **Description:** The peak value of the total CPU load since the drive started running.

---

**PDF page 225**

##### **0x2604:00h-** 驱动器运算运动负载（ **Drive Motion Realtime Load** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0xF4240|Min data<br>0x0|Unit<br>0.01us|Access<br>RO|Backup<br>-|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：运动控制相关任务（如位置环、速度环）所占用的 CPU 负载。 **Description:** CPU load occupied by motion control tasks (e.g., position loop, speed loop).

##### **0x2605:00h-** 驱动器运算过载类型（ **Drive Realtime Overload Type** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0x6|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>-|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：指示导致 CPU 过载的具体任务或原因。

**Description:** Indicates the specific task or cause that led to the CPU overload.

##### **0x263A:00h-** 正向摩擦补偿（ **Positive Friction Compensation** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x186A0|Min data<br>-0x186A0|Unit<br>mA|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在正转方向为克服摩擦力而额外叠加的扭矩补偿量。 **Description:** Additional torque compensation in the positive (forward) direction to overcome friction.

##### **0x263B:00h-** 反向摩擦补偿（ **Negative Friction Compensation** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x186A0|Min data<br>-0x186A0|Unit<br>mA|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在反转方向为克服摩擦力而额外叠加的扭矩补偿量。

**Description:** Additional torque compensation in the negative (reverse) direction to overcome friction.

##### **0x263C:00h-** 正向摩擦补偿速度滞环（ **Positive Friction Compensation Hysteresis** ）

|Data Type<br>INT(16)|Default data<br>0x0|Max data<br>0xF4240|Min data<br>-0xF4240|Unit<br>0.001rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：正转摩擦补偿生效与取消的速度迟滞区间。

**Description:** Speed hysteresis window for enabling/disabling positive friction compensation.

---

**PDF page 226**

##### **0x263D:00h-** 反向摩擦补偿速度滞环（ **Negative Friction Compensation Hysteresis** ）

|Data Type<br>INT(16)|Default data<br>0x0|Max data<br>0xF4240|Min data<br>-0xF4240|Unit<br>0.001rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：反转摩擦补偿生效与取消的速度迟滞区间。

**Description:** Speed hysteresis window for enabling/disabling negative friction compensation.

##### **0x2642:00h-** 旋转加速度单位（ **Uint Of Rotary Acceleration** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义旋转运动加速度的参数单位（如 rad/s², rpm/s）。

**Description:** Defines the parameter unit for rotary acceleration (e.g., rad/s², rpm/s).

##### **0x2643:00h-** 旋转位置单位（ **Unit Of Rotary Position** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义旋转运动位置的参数单位（如 pulse, rev, rad, deg）。 **Description:** Defines the parameter unit for rotary position (e.g., pulse, rev, rad, deg).

##### **0x2644:00h-** 旋转速度单位（ **Unit Of Rotary Velocity** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义旋转运动速度的参数单位（如 rpm, rad/s）。 **Description** : Defines the parameter unit for rotary velocity (e.g., rpm, rad/s).

##### **0x2649:00h-** 位置缓冲式点动移动距离 **1** （ **Serial Buffered Position Command 1** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x7FFFFFFF|Min data<br>-0x80000000|Unit<br>Count|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：缓冲式点动中第一段移动的距离。 **Description:** Target position for the first segment in buffered jogging/positioning.

---

**PDF page 227**

##### **0x264A:00h-** 位置缓冲式点动移动距离 **2** （ **Serial Buffered Position Command 2** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x7FFFFFFF|Min data<br>-0x80000000|Unit<br>Count|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：缓冲式点动中第二段移动的距离。 **Description:** Target position for the second segment in buffered jogging/positioning.

##### **0x264B:00h-** 位置缓冲式点动移动速度 **1** （ **Serial Buffered Velocity Command 1** ）

|Data Type<br>UINT(16)|Default data<br>0xA|Max data<br>0x1F40|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：缓冲式点动中第一段移动的速度。 **Description:** Velocity for the first segment in buffered jogging/positioning.

##### **0x264C:00h-** 位置缓冲式点动移动速度 **2** （ **Serial Buffered Velocity Command 2** ）

|Data Type<br>UINT(16)|Default data<br>0xA|Max data<br>0x1F40|Min data<br>0x0|Unit<br>rpm|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：缓冲式点动中第二段移动的速度。 **Description:** Velocity for the second segment in buffered jogging/positioning.

##### **0x264D:00h-** 位置缓冲式点动移动次数（ **Serial Buffered Position Move Times** ）

|Data Type<br>UINT(16)|Default data<br>0x1|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：缓冲式点动循环执行的总次数。 **Description:** Total number of cycles to execute for buffered jogging.

##### **0x264E:00h-** 位置缓冲式点动移动间等待时间（ **Serial Buffered Position Move Delay Time** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0x186A0|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：缓冲式点动中各次移动之间的暂停时间。

**Description:** Pause time between consecutive moves in buffered jogging.

---

**PDF page 228**

##### **0x264F:00h-** 位置缓冲式点动模式（ **Serial Buffered Position Move Mode** ）

|Data Type<br>INT(16)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择缓冲式点动的运行模式（如单次、循环）。0-增量位置运动，1-绝对位置运动。 **Description:** Selects the operating mode for buffered jogging/positioning (e.g., single, cyclic).

##### **0x266C:00h-EtherCAT** 通信指令周期计算指数（ **Interpolation Time Index** ）

|Data Type<br>SINT(8)|Default data<br>0x-3|Max data<br>0x-2|Min data<br>0x-5|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于计算 EtherCAT 指令周期的指数值。-2-单位 10ms，-3-单位 ms，-4-单位 100us，-5-单位 10us。 **Description:** Exponent used to calculate the EtherCAT command cycle. Period = 1ms * 2^index.

##### **0x266D:00h-EtherCAT** 通信指令周期（ **Interpolation Time Period Value** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|USINT(8)|0x1|0xFA|0x1|参照0x266C00|RW|YES|immediately|Rx/Tx|

说明 ：EtherCAT 主站发送指令的同步周期时间。 **Description:** Synchronous cycle time of EtherCAT master command transmission (calculated value).

##### **0x2670:00h-EtherCAT** 状态机状态与端口连接状态（ **Ecat Communication State** ）

|Data Type<br>UINT(16)|Default data<br>-0x1|Max data<br>0x8|Min data<br>-0x1|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：显示 EtherCAT 从站状态机及各物理端口的连接状态。1-Init。 **Description:** Displays the EtherCAT slave state machine and the connection status of each physical port.

##### **0x2672:00h-AL** 故障码（ **AL Code** ）

|Data Type<br>UINT(16)|Default data<br>0x0|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：EtherCAT 从站应用层（Application Layer）报告的故障代码。

**Description:** Status/Error code reported by the EtherCAT slave Application Layer (AL).

---

**PDF page 229**

##### **0x2675:00h-EtherCAT** 位置补偿延时（ **EtherCAT Position Command Compensation Delay** ）

|Data Type<br>SINT(8)|Default data<br>0x2|Max data<br>0xC8|Min data<br>0x0|Unit<br>125us|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：补偿 EtherCAT 通信延迟所引入的位置指令延时量。

**Description:** Amount of position command delay introduced to compensate for EtherCAT communication latency.

##### **0x2676:00h-EtherCAT** 位置补偿模式（ **EtherCAT Position Command Compensation Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：选择 EtherCAT 位置延迟补偿的策略。0-禁止，1-使能。 **Description:** Selects the strategy for EtherCAT position delay compensation.

##### **0x2678:00h-EtherCAT ML** 运行模式（ **EtherCAT Mainloop Run Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x2|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：EtherCAT Mailbox Logic（邮箱逻辑）运行模式。0-模式 0，1-模式 1。 **Description:** Sets the operating mode of the EtherCAT mailbox logic processing loop.

##### **0x2679:00h-EtherCAT EEPROM** 修改模式（ **EtherCAT Eeprom Modify Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：设置 EtherCAT 从站 EEPROM 的读写权限模式。0-保存至外部 EEPROM，1-保存至模拟 EEPROM。 **Description:** Sets the read/write permission mode for the EtherCAT slave EEPROM.

##### **0x267A:00h-H6076** 启用（ **Enable Object 0x6076** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：启用或禁用对象字典索引 0x6076（位置偏移）的相关功能。 **Description:** Enables or disables the functionality associated with Object Dictionary index 0x6076 (Position Offset).

---

**PDF page 230**

##### **0x26A0:00h- Node ID** （ **Node-ID** ）

|Data Type<br>USINT(8)|Default data<br>0x1|Max data<br>0x7F|Min data<br>0x1|Unit<br>kbps|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义本设备在 CAN 总线上的唯一节点地址，修改此参数后，通常需要重启设备或重新上电才能使新的节点 ID 生效。必须确保同一 CAN 网络上所有节点的 ID 唯一，否则会导致通信冲突。

**Description:** Defines the unique node address of this device on the CAN bus. After modifying this parameter, it usually requires restarting the device or power cycling it for the new node ID to take effect. It is essential to ensure that all node IDs on the same CAN network are unique; otherwise, it may cause communication conflicts.

##### **0x26A1:00h- CAN** 通信波特率（ **CAN Buadrate** ）

|Data Type<br>UDINT(32)|Default data<br>0xF4240|Max data<br>0xF4240|Min data<br>0x0|Unit<br>bps|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：设置 CAN 总线的通信速率，默认 1000000bps。分别支持 500kbps、250 kbps、125 kbps、100 kbps、50 kbps、20 kbps，可通过设置更改。

**Description:** Set the communication baud rate for the CAN bus. The default is 1,000,000 bps. Supported rates include 500 kbps, 250 kbps, 125 kbps, 100 kbps, 50 kbps, and 20 kbps, and can be changed via configuration.

##### **0x26A2:00h-** 减速器减速比分子（ **Reduction Ratio Numerator** ）

|Data Type<br>UINT(16)|Default data<br>0x65|Max data<br>0xA1|Min data<br>0x1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：减速器减速比分子。 **Description:** The reducer's reduction ratio is fractional.

##### **0x26A3:00h-** 减速器减速比分母（ **Reduction Ratio Denominator** ）

|Data Type<br>UINT(16)|Default data<br>0x1|Max data<br>0xA1|Min data<br>0x1|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：减速器减速比分母。 **Description:** The reducer's reduction ratio denominator.

##### **0x26A4:00h- Uid 0**

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：产品 Uid。 **Description:** Product Uid.

---

**PDF page 231**

##### **0x26A5:00h- Uid 1**

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：产品 Uid。 **Description:** Product Uid.

##### **0x26A6:00h- Uid 2**

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明： 产品 Uid 。 **Description:** Product Uid **.**

##### **0x26A7:00h- Uid 3**

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明： 产品 Uid 。 **Description:** Product Uid **.**

##### **0x26AA:00h- OtpDate**

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(32)|-|-|-|-|RW|YES|-|Rx/Tx|
|说明：内部<br>**Description:**|使用。<br> For internal use|only.|||||||

##### **0x26AC:00h- SN** 码（ **Modlue Sn** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|STRING(112)|0x0|0xFFFFFFFF|0x0|-|RO|YES|-|Tx|
|说明：产品SN|码。||||||||
|**Description:** P|roduct SN.||||||||

---

**PDF page 232**

##### **0x26AD:00h** **<mark>- CANFD</mark>** <mark>波特率</mark> （ **Canfd Baudrate** ）

|Data Type<br>UDINT(32)|Default data<br>0x4C4B40|Max data<br>0x7A1200|Min data<br>0x0|Unit<br>bps|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：CANFD 波特率。

**Description:** Canfd Baudrate .

##### **0x26AE:00h-** **<mark>CANFD</mark>** <mark>采样点</mark> （ **Canfd Sample Point** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UINT(16)|0x2EE|0xFFFF|0x0|-|RW|YES|immediately|Rx/Tx|
|说明：CAN|FD采样点。||||||||
|**Description**|**:** Canfd Sampl|e Point .|||||||

##### **0x26AF:00h** **<mark>- CAN</mark>** <mark>采样点</mark> （ **Can Sample Point** ）

|Data Type<br>UINT(16)|Default data<br>0x320|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>YES|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：CAN 采样点。 **Description:** Can Sample Point.

---

**PDF page 233**

##### 7.1.10 P7 组监控参数

##### P7 Group Monitoring Parameters

##### **0x2706:00h-** 伺服使能状态（ **Drive Enable Status** ）

|Data Type<br>SINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：综合了软硬件使能信号后，驱动器最终的功率输出状态。

**Description:** The final power output status of the drive, considering all software and hardware enable signals.

##### **0x2707:00h-** 电机停止（ **Position Motion Ended** ）

|Data Type<br>SINT(8)|Default data<br>0x0|Max data<br>0x1|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：指示电机当前处于零速状态。 **Description:** Indicates that the motor is currently at zero speed / in position.

##### **0x2708:00h-** 控制模式（ **Control Mode** ）

|Data Type<br>USINT(8)|Default data<br>0x8|Max data<br>0x8|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：显示驱动器当前生效的工作模式，如位置、速度或扭矩模式。 **Description:** Shows the currently active operating mode of the drive, e.g., Position, Velocity, or Torque mode.

##### **0x2709:00h-** 系统状态（ **System State Machine State** ）

|Data Type<br>SINT(8)|Default data<br>0x0|Max data<br>0x9|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：驱动器整体的运行状态机，如初始化、就绪、运行、故障等。

**Description:** System state machine state, e.g., Initializing, Ready, Operational, Fault, etc.

##### **0x270A:00h-** 电机运行环路（ **Motor Run Loop State** ）

|Data Type<br>SINT(8)|Default data<br>0x1|Max data<br>0x8|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：指示电机当前正在执行的闭环控制类型，如电流环、速度环或位置环。

**Description:** Indicates which level of the motor control loop is currently active (e.g., Current Loop, Velocity Loop, Position Loop).

---

**PDF page 234**

##### **0x270B:00h-** 应用状态机（ **Application State Machine State** ）

|Data Type<br>SINT(8)|Default data<br>0x1|Max data<br>0x5|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：针对特定应用工艺（如回零、点动）的内部流程状态。

**Description:** The internal process state for specific application sequences (e.g., homing, jogging).

##### **0x270C:00h-** 运行时间（ **System Run Time** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>h:m:s|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：驱动器累计上电运行的时间。

**Description:** The cumulative powered-on runtime of the drive.

##### **0x270D:00h-LED** 显示内容（ **Initial Position Identification Status** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|SINT(8)|0x0|0xF|0x0|-|RO|YES|-|Tx|

说明 ：驱动器面板指示灯所代表的当前状态或故障代码。 **Description:** Content indicated by the LED display (status code or fault code).

##### **0x2710:00h-** 驱动器 **Sync0** 运算负载（ **Drive Sync0 Task Realtime Load** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>0.01us|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在 EtherCAT 同步周期内，驱动器核心任务所占用的 CPU 时间百分比。

**Description:** CPU time percentage occupied by the drive's core control tasks within the EtherCAT synchronous cycle (Sync0).

##### **0x2711:00h-** 驱动器 **1ms** 任务运算负载（ **Drive 1ms Task Realtime Load** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>0.01us|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：1 毫秒周期任务的 CPU 占用率。 **Description:** CPU utilization of the 1ms periodic task.

---

**PDF page 235**

##### **0x2712:00h-** 驱动器 **10ms** 任务运算负载（ **Drive 10ms Task Realtime Load** ）

|Data Type<br>UDINT(32)|Default data<br>0x0|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>0.01us|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：10 毫秒周期任务的 CPU 占用率。

**Description:** CPU utilization of the 10ms periodic task.

##### **0x2735:00h-** 正向实际扭矩限制（ **Positive Current Limit Actual Value** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x2DC6C0|Min data<br>-0xF4240|Unit<br>mApeak|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：当前生效的正方向输出扭矩上限值。

**Description:** Currently active upper limit for the positive direction output current.

##### **0x2736:00h-** 负向实际扭矩限制（ **Negative Current Limit Actual Value** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DINT(32)|-|0x2DC6C0|-0xF4240|mApeak|RO|YES|-|Tx|

说明 ：当前生效的负方向输出扭矩上限值。 **Description:** Currently active upper limit for the negative direction output current.

##### **0x276F:00h-** 第一编码器单圈值（ **Encoder Single Turn Position** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x7FFFFFFF|Min data<br>0x-80000000|Unit<br>Count|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：主编码器在一圈内的绝对位置值。 **Description:** Absolute position value of the encoder within one revolution.

##### **0x2770:00h-** 编码器多圈值（ **Encoder Multi Turn Position** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>2^63-1|Min data<br>-2^63|Unit<br>Rev|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：绝对值编码器记录的总圈数。 **Description:** Total number of revolutions recorded by the absolute encoder.

---

**PDF page 236**

##### **0x2771:00h-** 第二编码器原始多圈值（ **Second Encoder Single-Turn Position Orgn** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x7FFFFFFF|Min data<br>0x-80000000|Unit<br>Count|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：绝对值编码器记录的总圈数原始值。2

**Description:** Raw value of total revolutions recorded by the absolute encoder.

##### **0x2772:00h-** 第二编码器单圈值（ **Second Encoder Single Turn Position** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x7FFFFFFF|Min data<br>0x-80000000|Unit<br>Count|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：辅助编码器在一圈内的绝对位置值。

**Description:** Absolute position value of the auxiliary (second) encoder within one revolution.

##### **0x2773:00h-** 第一编码器位置反馈（ **Encoder Position Feedback** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DINT(32)|0x0|0x7FFFFFFF|0x-80000000|Count|RO|YES|-|Tx|

说明 ：编码器位置反馈。 **Description:** Encoder Position Feedback.

##### **0x2774:00h-** 第二编码器位置反馈（ **Second Encoder Position Feedback** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x7FFFFFFF|Min data<br>0x-80000000|Unit<br>Count|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：第二编码器位置反馈。

**Description:** Second Encoder Position Feedback.

##### **0x2775:00h-** 第一至第二编码器位置反馈（ **First 2 Second Encoder Position Feedback** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x7FFFFFFF|Min data<br>0x-80000000|Unit<br>Count|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：主编码器折算到外部编码器的绝对位置。

**Description:** Absolute position of the main encoder converted to the external encoder.

---

**PDF page 237**

##### **0x2776:00h-** 传动误差（ **Two Encoder Position Err** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x7FFFFFFF|Min data<br>0x-80000000|Unit<br>Count|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：双编码器位置误差。

**Description:** Two Encoder Position Err.

##### **0x2777:00h-** 直流母线电压（ **Vbus** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xCF850|Min data<br>0x0|Unit<br>mV|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：驱动器内部直流总线上的实时电压值。

**Description:** Real-time voltage value on the drive's internal DC bus.

##### **0x2779:00h-** 电机温度（ **Drive Temperature** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DINT(32)|0x0|0xC8|-0x64|℃|RO|YES|-|Tx|

说明 ：通过传感器检测或模型估算的电机温度。 **Description:** Drive internal temperature measured by sensors.

##### **0x277A:00h-** 驱动器功率模块温度（ **Power Module Temperature** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0xC8|Min data<br>-0x64|Unit<br>℃|Access<br>RO|Backup<br>YES|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：驱动器内部 IGBT 等功率器件的温度。

**Description:** Temperature of the power devices (e.g., IGBTs) inside the drive.

##### **0x27BC:00h-** 力矩参考指令（ **Torque Reference Cmd** ）

|Data Type<br>DINT(32)|Default data<br>0x0|Max data<br>0x493E0|Min data<br>0x0|Unit<br>mNm|Access<br>RW|Backup<br>NO|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：力控关节参数，力矩模式目前指令。

**Description:** Force-controlled joint parameters, torque loop control parameters.

---

**PDF page 238**

##### **0x27BD:00h-** 力矩值（ **Torque Value** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0x493E0|Min data<br>0x0|Unit<br>mNm|Access<br>RO|Backup<br>NO|Update<br>-|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：传感器力矩反馈值。

**Description:** Force-controlled joint parameters, torque loop control parameters.

##### **0x5000:00h-** 参数读写（ **Parameter Read And Write** ）

|Data Type<br>DT5000|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：参数的读取与写入。 **Description:** This object is used for reading and writing drive parameters.

##### **0x5001:00h-** 参数导出 **/** 访问（ **Parameter Dump Access** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|DT5001|-|-|-|-|RW|NO|immediately|Rx/Tx|

说明 ：用于配置、备份和恢复参数设置。 **Description:** Used to configure, back up, and restore parameter settings.

---

**PDF page 239**

##### 7.1.11 标准化参数

##### Standardized Parameters

##### **0x603F:00h-** 错误代码（ **Error Code** ）

|Data Type<br>UINT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：指示当前发生的故障代码，方便快速排查问题。 **Description:** Indicates the currently active fault code for quick troubleshooting.

##### **0x6040:00h-** 控制字（ **Control word** ）

|Data Type<br>UINT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于向驱动器发送控制命令（如：启动、停止、使能、复位、故障确认等）。（详细内容查看章节 4.5） **Description:** Used to send control commands to the drive (e.g., start, stop, enable, reset, fault acknowledge).

##### **0x6041:00h-** 状态字（ **Status word** ）

|Data Type<br>UINT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：实时反映驱动器的当前运行状态（如：准备就绪、故障、使能、已启动、报警等）。主站通过读取此寄存器来监 控驱动器状态。（详细内容查看章节 4.5）

**Description:** Reflects the drive's current operational status in real-time (e.g., ready, fault, enabled, started, warning, etc.). The master monitors the drive state by reading this register.

##### **0x605A:00h-** 快停选项代码（ **Quick Stop Option Code** ）

|Data Type<br>INT(16)|Default data<br>0x6|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义驱动器在接收到快速停止指令时应采取的减速停止行为（例如：立即停止、减速停止、自由停车等）。

- 0：电机先下使能，关 PWM，然后关闭抱闸；适合有机械抱闸/急停场景，但电机是自由停车；

- 2：电机先减速停机，关抱闸，然后下使能关 pwm；

6：减速停机，不下使能不关抱闸； **Description:** Defines the deceleration behavior the drive should take upon receiving a quick stop command (e.g., stop immediately, decelerate to stop, coast to stop, etc.).

0: The motor is disabled first, PWM is turned off, and then the brake is released; suitable for scenarios with mechanical brakes/emergency stops, but the motor coasts to a stop;

2: The motor decelerates to a stop, the brake is engaged, and then the drive is disabled and PWM is turned off;

6: Decelerate to a stop without disabling the drive or engaging the brake;

---

**PDF page 240**

##### **0x605B:00h-** 停机选项代码（ **Shutdown Option Code** ）

|Data Type<br>INT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义驱动器在接收到停机指令时应采取的行为（例如：立即停止、减速停止、自由停车等）。

- 0: 禁用伺服输出；

- 1: 使用正常减速值进行减速，然后禁用输出；

**Description:** Defines the action the drive should take upon receiving a shutdown command (e.g., stop immediately, decelerate to stop, coast to stop, etc.).

0：Disabled the servo control outputs.

1：Slow down using the normal move deceleration value, then disable outputs.

##### **0x605C:00h-** 禁用操作选项代码（ **Disable Operation Option Code** ）

|Data Type<br>INT(16)|Default data<br>0x0|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义驱动器在接收到禁用操作指令时应采取的行为（例如：立即停止、减速停止、自由停车等）。

- 0: 禁用伺服输出；

- 1: 使用正常减速值进行减速，然后禁用输出；

**Description:** Defines the action the drive should take upon receiving a disable operation command (e.g., stop immediately, decelerate to stop, coast to stop, etc.).

- 0：Disabled the servo control outputs.

1：Slow down using the normal move deceleration value, then disable outputs.

##### **0x605D:00h-** 暂停选项代码（ **Halt Option Code** ）

|Data Type<br>INT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义驱动器在接收到暂停指令时应采取的行为（例如：立即停止、减速停止、自由停车等）。

- 1：沿减速斜坡减速并保持运行使能；

- 2：沿快速停止斜坡减速并保持运行使能；

- 3：受电流限制减速并保持运行使能；

- 4：受电压限制减速并保持运行使能；

**Description:** Defines the action the drive should take upon receiving a halt command (e.g., stop immediately, decelerate to stop, coast to stop, etc.).

- 1：Slow down on slow down ramp and stay in Operation Enabled.

- 2：Slow down on quick stop ramp and stay in Operation Enabled.

- 3：Slow down on current limit and stay in Operation Enabled.

- 4：Slow down on voltage limit and stay in Operation Enabled.

---

**PDF page 241**

##### **0x605E:00h-** 故障响应选项（ **Fault Response Options** ）

|Data Type<br>INT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：设定当驱动器检测到故障时应执行的动作（如：快速停止、禁用输出、保持最后状态等）。

- 0：禁用驱动功能，电机自由旋转；

- 1: 按减速斜坡减速；

- 2：按快速停止斜坡减速；

- 3：按电流限制减速；

- 4：按电压限制减速;

- **Description:** Defines the action the drive should take upon detecting a fault (e.g., quick stop, disable output, keep last state, etc.).

0：Disable drive function, motor is free to rotate

- 1：Slow down on slow down ramp.

- 2：Slow down on quick stop ramp.

- 3：Slow down on current limit.

- 4：Slow down on voltage limit:

##### **0x6060:00h-** 运行模式（ **Modes Of Operation** ）

|Data Type<br>SINT(8)|Default data<br>-|Max data<br>0xFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：设定驱动器当前的工作模式，如位置模式(8)、速度模式(9)、扭矩模式(10)等。

**Description:** Sets the current operating mode of the drive, e.g., Profile Position Mode (8), Profile Velocity Mode (9), Profile Torque Mode (10), etc.

##### **0x6061:00h-** 运行模式显示（ **Modes Of Operation Display** ）

|Data Type<br>SINT(8)|Default data<br>-|Max data<br>0xFF|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：显示驱动器当前实际生效的工作模式。

**Description:** Displays the currently active operating mode of the drive.

##### **0x6062:00h-** 位置目标值（ **Position Demand Value** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在每个控制周期中，由驱动器内部轨迹生成器（profile generator）计算出的、期望电机立即达到的目标位置。它 是位置闭环的给定指令值。

**Description:** The target position, calculated by the drive's internal profile generator for each control cycle, that the motor is expected to reach immediately. It serves as the setpoint for the position closed-loop control.

---

**PDF page 242**

##### **0x6063:00h-** 实际内部位置值（ **Position Actual Internal Value** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：说明：位置测量装置的实际值，是闭环位置控制的两个输入值之一。数据单位被定义为增量。

**Description:** The actual value of the position measurement device is one of the two input values of the closed loop position control. The data unit is defined as increments.

##### **0x6064:00h-** 实际位置值（ **Position Actual Value** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：此对象表示输出端的位置实际值，对于半闭环系统是电机端编码器。 **Description:** This object represents the position actual value of the output encoder feedback. It returns the motor position feedback value.

##### **0x6065:00h-** 跟随误差窗口（ **Following Error Window** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(32)|-|0xFFFFFFFF|0x0|plus|RW|NO|immediately|Rx/Tx|

说明 ：位置跟随误差的报警阈值。当实际位置与目标位置的差值持续超过此窗口时，会触发“跟随误差超限”故障。 **Description:** Alarm threshold for the position following error. A "Following Error Exceeded" fault is triggered when the difference between the actual and target position persistently exceeds this window.

##### **0x6066:00h-** 跟随误差超时（ **Following Error Time Out** ）

|Data Type<br>UINT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在触发跟随误差故障前，允许跟随误差持续超过“跟随误差窗口”的最大时间。 **Description:** Maximum time the following error is allowed to persist outside the "Following Error Window" before triggering a following error fault.

##### **0x6067:00h-** 位置窗口（ **Position Window** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于判定目标位置到达的允许误差范围。当实际位置与目标位置的偏差持续在此窗口内时，位置到达信号有效。 **Description:** Allowable error range for determining "target reached". The "Target Reached" signal is valid when the deviation between the actual and target positions remains within this window.

---

**PDF page 243**

##### **0x6068:00h-** 位置窗口时间（ **Position Window Time** ）

|Data Type<br>UINT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在发出“目标到达”信号前，要求实际位置必须持续稳定在“位置窗口”范围内的最短时间。

**Description:** The minimum time the actual position must remain stable within the "Position Window" before the "Target Reached" signal is issued.

##### **0x606B:00h-** 速度目标值（ **Velocity Demand Value** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus/s|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：速度控制模式下，由内部规划器计算出的目标速度指令值。它是速度环的给定值。 **Description:** In velocity control mode, the target velocity command calculated by the internal profiler. It is the setpoint for the velocity loop.

##### **0x606C:00h-** 实际速度值（ **Velocity Actual Value** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus/s|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机侧当前的实际速度反馈值。

**Description:** Current actual velocity feedback value on the motor side.

##### **0x606D:00h-** 速度窗口（ **Velocity Window** ）

|Data Type<br>UINT|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>plus/s|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于判定目标速度到达的允许误差范围。当实际速度与目标速度的偏差持续在此窗口内时，速度到达信号有效。 Description: Allowable error range for determining "Velocity Target Reached". The "Velocity Target Reached" signal is valid when the deviation between the actual and target velocities remains within this window.

##### **0x606E:00h-** 速度窗口时间（ **Velocity Window Time** ）

|Data Type<br>UINT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在发出“速度到达”信号前，要求实际速度必须持续稳定在“速度窗口”范围内的最短时间。

**Description:** The minimum time the actual velocity must remain stable within the "Velocity Window" before the "Velocity Target Reached" signal is issued.

---

**PDF page 244**

##### **0x606F:00h-** 速度阈值（ **Velocity Threshold** ）

|Data Type<br>UINT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>plus/s|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：一个预设的速度临界值，当电机的实际速度值跨越此临界值时，会触发特定的逻辑动作或状态判断（如零速检 测）。

**Description:** A preset velocity threshold that, when crossed by the motor's actual velocity, triggers specific logic actions or status judgments (e.g., zero-speed detection).

##### **0x6070:00h-** 速度阈值时间（ **Velocity Threshold Time** ）

|Data Type<br>UINT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在切换由“速度阈值”触发的状态信号（如“零速”信号）前，要求实际速度值必须持续稳定在阈值之上或之下（例 如，低于阈值）的最短时间。

**Description:** The minimum time the actual velocity must persist above or below (e.g., below) the "Velocity Threshold" before switching the corresponding status signal (e.g., "Zero Velocity").

##### **0x6071:00h-** 目标扭矩（ **Target Torque** ）

|Data<br>Type|Default<br>data|Max<br>data|Min<br>data|Unit|Acces<br>s|Backu<br>p|Update|PDO<br>mapping|
|---|---|---|---|---|---|---|---|---|
|INT(16)|-|0xFFFF|0x0|per thousand of rated<br>current|RW|NO|immediatel<br>y|Rx/Tx|

说明 ：扭矩/力矩控制模式下，由上位控制器给定的目标扭矩值，目标值是额定扭矩千分比。

**Description:** In torque control mode, the target torque value given by the master controller.

##### **0x6072:00h-** 最大扭矩（ **Max Torque** ）

|Data Type|Default<br>data|Max data|Min data|Unit|Acces<br>s|Backu<br>p|Update|PDO<br>mapping|
|---|---|---|---|---|---|---|---|---|
|UINT(16)|-|0xFFFF|0x0|per thousand of rated<br>current|RW|NO|immediatel<br>y|Rx/Tx|

说明 ：电机在短时间内可以提供的最大扭矩(电流)限制值，是设定瞬时目标扭矩的绝对上限。

**Description:** The maximum torque limit the motor can provide for a short time, serving as the absolute upper limit for setting the instantaneous target torque.

##### **0x6073:00h-** 最大电流（ **Maximum Current** ）

|Data Type|Default<br>data|Max data|Min data|Unit|Acces<br>s|Backu<br>p|Update|PDO<br>mapping|
|---|---|---|---|---|---|---|---|---|
|UINT(16)|-|0xFFFF|0x0|per thousand of rated<br>current|RW|NO|immediatel<br>y|Rx/Tx|

说明 ：允许输出给电机的绝对最大峰值电流限值。 **Description:** The absolute maximum current limit allowed to be output to the motor.

---

**PDF page 245**

##### **0x6074:00h-** 扭矩目标值（ **Torque Demand Value** ）

|Data Type|Default<br>data|Max data|Min data|Unit|Acces<br>s|Backu<br>p|Update|PDO<br>mapping|
|---|---|---|---|---|---|---|---|---|
|INT(16)|-|0xFFFF|0x0|per thousand of rated<br>current|RO|NO|immediatel<br>y|Tx|

说明 ：驱动器内部为控制回路（如位置环、速度环）输出的、作为电流环给与的扭矩指令值。

**Description:** The torque command value output by the drive's internal control loops (e.g., position loop, velocity loop) to the current loop.

##### **0x6075:00h-** 电机额定电流（ **Motor Rated Current** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDNIT(32)|-|0xFFFFFFFF|0x0|mA|RO|NO|immediately|Tx|

说明 ：伺服电机在连续运行状态下，能够安全、稳定地输出其额定扭矩而不会因过热导致损坏的最大允许峰值电流值。 **Description:** The maximum allowable current for the servo motor to safely and stably output its rated torque under continuous operation without overheating damage.

##### **0x6076:00h-** 电机额定扭矩（ **Motor Rated Torque** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>mNm|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：伺服电机在额定电流下，能够连续、稳定输出而不会因过热损坏的最大扭矩。 **Description:** The maximum torque the servo motor can continuously and stably output at rated current without overheating damage.

##### **0x6077:00h-** 实际扭矩值（ **Torque Actual Value** ）

|Data Type<br>INT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>‰|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：扭矩实际值指驱动电机内部的瞬时扭矩，以额定扭矩的千分比（‰）为单位。具体公式如下： 实际扭矩（mNm）= (对象字典 0x6077 ÷ 1000) × 对象字典 0x6076。 其中，0x6075 表示额定电流，0x6078 表示实际电流的千分比值。 **Description:** The actual torque value refers to the instantaneous torque inside the drive motor, given in thousandths (‰) of the rated torque. The specific formula is as follows: Actual Torque (mNm) = (Object Dictionary 0x6077 ÷ 1000) × Object Dictionary 0x6076. Note: The description for the current parameters (0x6075 and 0x6078) seems to have been included here by mistake, as the context is about torque. For torque calculation, Object Dictionary 0x6076 represents the Rated Torque.

---

**PDF page 246**

##### **0x6078:00h-** 实际电流值（ **Current Actual Value** ）

|Data Type<br>INT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>‰|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明： 电流实际值指驱动电机内部的瞬时电流，以额定电流的千分比（‰）为单位。该值通过实时采样电机三相电流 的瞬时值，经合成计算得到，具体公式如下：实际电流（mA）= (对象字典 0x6078 ÷ 1000) × 对象字典 0x6075。 其中，0x6075 表示额定电流，0x6078 表示实际电流的千分比值。

**Description:** The actual current value refers to the instantaneous current inside the drive motor, expressed in thousandths (‰) of the rated current. This value is obtained by real-time sampling and synthesized calculation of the motor's three-phase instantaneous currents. The specific calculation formula is as follows:

Actual Current (mA) = (Object Dictionary 0x6078 ÷ 1000) × Object Dictionary 0x6075.

Note:0x6075 represents the rated current.0x6078 represents the actual current value expressed in thousandths of the rated current.

##### **0x6079:00h-** 直流母线电压（ **DC Link Circuit Voltage** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>mV|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：驱动器内部直流总线的电压值。

**Description:** The voltage value of the drive's internal DC bus.

##### **0x607A:00h-** 目标位置（ **Target Position** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：在轮廓位置模式（Profile Position Mode）下，由主站发送的最终目标位置。 **Description:** In Profile Position Mode, the final target position sent by the master.

##### **0x607C:00h-** 回零偏移（ **Home Offset** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用户定义的偏置值，用于将伺服电机的机械原点与系统坐标系零点分离开来，它定义了从“机械零点”到“程序零 点”的偏移距离。

**Description:** User-defined offset value used to separate the motor's mechanical home from the system coordinate zero. It defines the offset distance from the "mechanical zero" to the "program zero".

---

**PDF page 247**

##### **0x607D:00h-** 软件位置限位（ **Software Position Limit** ）

|Data Type<br>DT607D|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：内部设定的、禁止电机轴进入的虚拟电子区域。它是一种软保护，用于防止机械结构运动到其物理极限之外而 发生碰撞损坏。

**Description:** Internally set virtual electronic area that the motor shaft is prohibited from entering. It is a soft protection to prevent the mechanical structure from moving beyond its physical limits and causing collision damage.

##### **0x607E:00h-** 极性（ **Polarity** ）

|Data Type<br>USINT(8)|Default data<br>-|Max data<br>0xFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于定义伺服系统中信号或运动逻辑方向的参数。它决定了指令或反馈的“正”与“负”对应的物理意义。 **Description:** Parameter used to define the logical direction of signals or motion in the servo system. It determines the physical meaning of "positive" and "negative" for commands and feedback.

##### **0x607F:00h-** 最大轮廓速度（ **Maximum Profile Velocity** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(32)|-|0xFFFFFFFF|0x0|plus/s|RW|NO|immediately|Rx/Tx|

说明 ：在轮廓位置模式（Profile Position Mode）下，位置规划器所允许生成的运动轨迹的最大速度。 **Description:** In Profile Position Mode, the maximum velocity allowed for motion trajectories generated by the position profiler.

##### **0x6080:00h-** 电机最高速度（ **Motor Maximum Speed** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus/s|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：电机在机械和电气设计上允许的最高安全转速，是防止电机损坏的硬性保护限制。 **Description:** The maximum safe rotational speed allowed by the motor's mechanical and electrical design. It is a hard protection limit to prevent motor damage.

##### **0x6081:00h-** 轮廓速度（ **Profile Velocity** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(32)|-|0xFFFFFFFF|0x0|plus/s|RW|NO|immediately|Rx/Tx|

说明 ：在位置控制模式下，单次点位移动的目标运行速度，决定了电机移动的快慢。 **Description:** The target speed for a single point-to-point move in Position mode, determining how fast the motor moves.

---

**PDF page 248**

##### **0x6083:00h-** 轮廓加速度（ **Profile Acceleration** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus/s²|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：位置控制模式下，从零加速到轮廓速度所允许的最大速度变化率，决定了启动或加速的快慢。 **Description:** The maximum allowable rate of speed increase from zero to the profile speed in Position mode. It determines how quickly the motor starts or accelerates.

##### **0x6084:00h-** 轮廓减速度（ **Profile Deceleration** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus/s²|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：位置控制模式下，从轮廓速度减速到零所允许的最大速度变化率，决定了停止或减速的快慢。 **Description:** The maximum allowable rate of speed decrease from the profile speed to zero in Position mode. It determines how quickly the motor stops or decelerates.

##### **0x6085:00h-** 快停减速度（ **Quick Stop Deceleration** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(32)|-|0xFFFFFFFF|0x0|plus/²|RW|NO|immediately|Rx/Tx|

说明 ：紧急事件触发快速停止功能时，用于停止电机的紧急减速斜率，以实现最快安全制动。 **Description:** The emergency deceleration rate used to stop the motor when a Quick Stop is triggered, aiming for the fastest safe braking.

##### **0x6087:00h-** 扭矩斜率（ **Torque Slope** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：扭矩控制模式下，限制输出扭矩变化率的参数，定义了扭矩指令变化的允许快慢，相当于扭矩柔化处理。 **Description:** In Torque control mode, a parameter that limits the rate of change of the output torque. It defines how fast the torque command is allowed to change, acting as a torque smoothing filter.

##### **0x608F:00h-** 位置编码器分辨率（ **Position Encoder Resolution** ）

|Data Type<br>DT608F|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：伺服电机编码器能够检测到的最小位置变化量，决定了位置控制的理论精度上限。 **Description:** The smallest resolvable position change detectable by the servo motor's encoder. It determines the theoretical upper limit of the system's position control accuracy.

---

**PDF page 249**

##### **0x6091:00h-** 减速比（ **Gear Ratio** ）

|Data Type<br>DT6091|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：伺服电机（输入）与最终负载（输出）之间的转速转换比率。它定义了转速转换关系并按比例放大输出扭矩。 **Description:** The speed conversion ratio between the servo motor (input) and the final load (output). It defines the speed relationship and proportionally amplifies the output torque.

##### **0x6092:00h-** 反馈常数（ **Feed Constant** ）

|Data Type<br>DT6092|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：建立编码器脉冲数与负载侧物理位移之间换算关系的系数。定义了“多少个脉冲”等于“一个用户单位”。 **Description:** A scaling coefficient that establishes the mathematical relationship between encoder pulse counts and the actual physical displacement on the load side. It defines how many pulses equal one user-defined unit.

##### **0x6098:00h-** 回零方式（ **Homing Method** ）

|Data Type<br>SINT(8)|Default data<br>-|Max data<br>0xFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：预先设定的、指导伺服电机寻找并确立机械坐标系原点的标准化规则和流程。

**Description:** A pre-defined standardized procedure that guides the servo motor to find and establish a unique and stable mechanical coordinate system origin.

##### **0x6099:00h-** 回零速度（ **Homing Speeds** ）

|Data Type<br>DT6099|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：执行回零操作时，电机向原点位置移动的目标速度。通常分为高速搜索和低速精确定位两个阶段。 **Description:** The target speed at which the motor moves towards the home position during the homing operation. It is typically divided into two stages: high-speed search and low-speed precise positioning.

##### **0x609A:00h-** 回零加速度（ **Homing Acceleration** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus/²|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：回零操作过程中，速度增加或减少的快慢程度，控制启动、停止和高低速切换的平稳性与响应速度。 **Description:** The rate of speed change during the homing operation. It controls the smoothness and responsiveness of starting, stopping, and switching between high and low speeds.

---

**PDF page 250**

##### **0x60B0:00h-** 位置偏移（ **Position Offset** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：可动态加载的位置补偿值。在位置控制模式下，瞬时叠加到当前位置指令上，使电机实际位置立即产生微小的、 受控的偏移。

**Description:** A dynamically loadable position compensation value. In Position mode, it is instantaneously added to the current position command, causing the motor's actual position to shift immediately in a controlled, small amount.

##### **0x60B1:00h-** 速度偏移（ **Velocity Offset** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus/s|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：可动态加载的速度补偿值。在速度控制模式下，瞬时叠加到当前速度指令上，使电机实际转速立即产生微小的、 受控的变化。

**Description:** A dynamically loadable velocity compensation value. In Velocity mode, it is instantaneously added to the current velocity command, causing the motor's actual speed to change immediately in a controlled, small amount.

##### **0x60B2:00h-** 扭矩偏移（ **Torque Offset** ）

|Data<br>Type|Default<br>data|Max<br>data|Min data|Unit|Access|Backup|Update|PDO<br>mapping|
|---|---|---|---|---|---|---|---|---|
|INT(16)|-|0xFFFF|0x0|per thousand of<br>rated current|RW|NO|immediately|Rx/Tx|

说明 ：可动态加载的扭矩补偿值。在扭矩控制模式下，瞬时叠加到当前扭矩指令上，使电机输出扭矩立即产生微小的、 受控的变化。

**Description:** A dynamically loadable torque compensation value. In Torque mode, it is instantaneously added to the current torque command, causing the motor's output torque to change immediately in a controlled, small amount.

##### **0x60C0:00h-** 插值类型（ **Interpolation Type** ）

|Data Type<br>INT(16)|Default data<br>-|Max data<br>0xFFFF|Min data<br>0x0|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：定义了伺服驱动器在接收密集微小位置指令时，如何在离散指令点之间生成平滑、连续运动轨迹的方法。 **Description:** Defines the method by which the servo drive generates a smooth, continuous motion trajectory between discrete command points when receiving dense, tiny position commands.

##### **0x60C2:00h-** 插值周期（ **Interpolation Time Period** ）

|Data Type<br>DT60C2|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>ms|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：伺服驱动器两次执行插值计算并更新内部位置指令之间的固定时间间隔，决定了生成运动轨迹的细腻度和精度。 **Description:** The fixed time interval between two consecutive interpolation calculations and internal position command updates in the servo drive. It determines the smoothness and accuracy of the generated motion trajectory.

---

**PDF page 251**

##### **0x60C5:00h-** 最大加速度（ **Max Acceleration** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus/²|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：系统在所有运行模式下允许的最大速度增加速率。拥有最高优先级的系统级安全极限参数，用于保护电机和机 械结构。

**Description:** The maximum allowed rate of speed increase for the system in all operating modes. It is a system-level safety limit parameter with the highest priority, used to protect the motor and mechanical structure.

##### **0x60C6:00h-** 最大减速度（ **Max Deceleration** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UDINT(32)|-|0xFFFFFFFF|0x0|plus/s²|RW|NO|immediately|Rx/Tx|

说明 ：系统在所有运行模式下允许的最大速度减少速率。拥有最高优先级的系统级安全极限参数，用于在紧急停止或 快速减速时保护电机和机械结构。

**Description:** The maximum allowed rate of speed decrease for the system in all operating modes. It is a system-level safety limit parameter with the highest priority, used to protect the motor and mechanical structure during emergency stops or rapid decelerations.

##### **0x60E0:00h-** 正向扭矩限值（ **Positive Torque Limit Value** ）

|Data Type|Default<br>data|Max<br>data|Min<br>data|Unit|Access|Backup|Update|PDO<br>mapping|
|---|---|---|---|---|---|---|---|---|
|UINT(16)|-|0xFFFF|0x0|per thousand of<br>rated current|RW|NO|immediatel<br>y|Rx|

说明 ：允许电机输出正向扭矩的最大值。是正常操作中用于限制电机正方向输出力、防止机械过载的软件保护门槛。 **Description:** The maximum allowable positive torque output of the motor. It is a software protection threshold used during normal operation to limit the motor's output force and prevent mechanical overload.

##### **0x60E1:00h-** 负向扭矩限值（ **Negative Torque Limit Value** ）

|Data Type|Default<br>data|Max<br>data|Min<br>data|Unit|Access|Backup|Update|PDO<br>mapping|
|---|---|---|---|---|---|---|---|---|
|UINT(16)|-|0xFFFF|0x0|per thousand of<br>rated current|RW|NO|immediatel<br>y|Rx|

说明 ：允许电机输出负向扭矩的最大值。是正常操作中用于限制电机在反方向输出力、防止机械过载的软件保护门槛。 **Description:** The maximum allowable negative torque output of the motor. It is a software protection threshold used during

normal operation to limit the motor's output force in the reverse direction and prevent mechanical overload.

---

**PDF page 252**

##### **0x60F4:00h-** 实际跟随误差值（ **Following Error Actual Value** ）

|Data Type<br>UINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：实时计算的 「位置目标值」与「实际位置值」之间的瞬时差值。是评估伺服系统动态跟踪性能的最直接、最关 键指标。

**Description:** The instantaneous difference between the "Position Demand Value" and the "Position Actual Value", calculated in real-time. It is the most direct and critical indicator for evaluating the dynamic tracking performance of a servo system.

##### **0x60FC:00h-** 内部位置目标值（ **Position Demand Internal Value** ）

|Data Type|Default data|Max data|Min data|Unit|Access|Backup|Update|PDO mapping|
|---|---|---|---|---|---|---|---|---|
|UINT(32)|-|0xFFFFFFFF|0x0|plus|RO|NO|immediately|Tx|

说明 ：位置规划器在每个控制周期中生成的、电机在当前时刻应该到达的理想位置。它构成了位置控制环的瞬时给定 轨迹。

**Description:** The ideal position that the motor should reach at the current moment, generated by the position profiler in each control cycle. It constitutes the instantaneous reference trajectory for the position control loop.

##### **0x60FD:00h-** 数字量输入（ **Digital Inputs** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：接收外部开关信号的物理接口。它将外部的“是/否”状态转换为驱动器内部可识别的逻辑信号，用于实现各种控 制功能与安全联锁。

**Description:** Physical interface for receiving external switch signals. It converts external ON/OFF states into logical signals recognizable by the drive, used to implement various control functions and safety interlocks.

##### **0x60FE:00h-** 数字量输出（ **Digital Outputs** ）

|Data Type<br>DT60FE|Default data<br>-|Max data<br>-|Min data<br>-|Unit<br>-|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：用于向外部设备发送开关状态信号的物理接口。它将驱动器内部的状态和报警信息，转换为外部电路可识别的 “通/断”信号，用于指示、控制和联锁。

**Description:** Physical interface for sending switch status signals to external devices. It converts the drive's internal status and alarm information into ON/OFF signals recognizable by external circuits, used for indication, control, and interlocking.

---

**PDF page 253**

##### **0x60FF:00h-** 目标速度（ **Target Velocity** ）

|Data Type<br>DINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>plus/s|Access<br>RW|Backup<br>NO|Update<br>immediately|PDO mapping<br>Rx/Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：上位控制系统（如 PLC）直接发送给伺服驱动器的指令速度。它代表了在速度控制模式下，系统希望电机达到 并维持的预期转速。

**Description:** The velocity command sent directly from the master controller (e.g., PLC) to the servo drive. In Velocity mode, it represents the desired speed that the system wants the motor to achieve and maintain.

##### **0x6502:00h-** 支持的驱动模式（ **Supported Drive Modes** ）

|Data Type<br>UDINT(32)|Default data<br>-|Max data<br>0xFFFFFFFF|Min data<br>0x0|Unit<br>-|Access<br>RO|Backup<br>NO|Update<br>immediately|PDO mapping<br>Tx|
|---|---|---|---|---|---|---|---|---|

说明 ：指示伺服驱动器和电机组合能够支持的不同控制模式。它定义了驱动器可以如何被控制。

**Description:** Indicates the different control modes supported by the servo drive and motor combination. It defines how the drive can be controlled.

---

**PDF page 254**

#### 7.2 CANopen 通信报文示例（PDO 配置示例）

CANopen Communication Message Examples (PDO Configuration Examples)

以关节 Node ID = 1 为例。

Take joint Node ID = 1 as an example.

##### 7.2.1 循环同步位置模式（CSP）

Cyclic Synchronous Position Mode (CSP)

表 7-5 CSP 模式 PDO 配置

Table 7-5 CSP Mode PDO Configuration

|**CSP Mode**<br>**Configuration**||**Step**|**COB-**<br>**ID**|**Data**|
|---|---|---|---|---|
||关闭远程节点<br>Stop Remote No|de|00|02 01|
||复位节点||00|82 01|
|止点|Reset Node||701|00|
|停节，配<br>置相关参数|设置为周期同步|位置模式|601|2F 60 60 00 08 00 00 00|
|St Nd|Set to CSP Mod|e (0x08)|581|60 60 60 00 00 00 00 00|
|op oe,<br>Configure|核对运行模式|为CSP模式|601|40 61 60 00 00 00 00 00|
|<br>Parameters|Verify CSP Mod|e|581|4F 60 60 00 08 00 00 00|
||关闭同步发生器||601|23 05 10 00 80 00 00 00|
||Disable SYNC|Producer|581|60 05 10 00 00 00 00 00|
||通信周期设置为|1000us|601|23 06 10 00 E8 03 00 00|
||Set SYNC Perio|d (1000 µs)|581|60 06 10 00 00 00 00 00|
|PDO映射配|TPDO1配|关闭 TxPDO1|601|23 00 18 01 81 01 00 80|
|<br>置|x<br>置流程|Disable TxPDO1|581|60 00 18 01 00 00 00 00|
|PDO Mapping|TxPDO1|设置传输类型|601|2F 00 18 02 01 00 00 00|
|<br>Configuration|<br>Configuration|Set TxPDO1<br>Transmission Type (1)|581|60 00 18 02 00 00 00 00|

---

**PDF page 255**

||清除原有映射<br>Clear TxPDO1 Mappin<br>gs|601<br>581|2F 00 1A 00 00 00 00 00<br>60 00 1A 00 00 00 00 00|
|---|---|---|---|
||0x1A00：01h映射<br>0x60410010 (状态字)|601|23 00 1A 01 10 00 41 60|
||0x1A00: 01h Map|||
||0x60410010 (Status<br>Word)|581|60 00 1A 01 00 00 00 00|
||0x1A00：02h映射<br>0x60640020 (实际位置)|601|23 00 1A 02 20 00 64 60|
||0x1A00: 02h Map|||
||0x60640020  (Actual<br>Position)|581|60 00 1A 02 00 00 00 00|
||0x1A00：00h写入映射<br>对象个数：2|601|2F 00 1A 00 02 00 00 00|
||0x1A00: 00h Write|||
||Number of Mapped<br>Objects: 2|581|60 00 1A 00 00 00 00 00|
||打开 TxPDO1|601|23 00 18 01 81 01 00 00|
||Enable TxPDO1|581|60 00 18 01 00 00 00 00|
||关闭 RxPDO1|601|23 00 14 01 01 02 00 80|
||Disable RxPDO1|581|60 00 14 01 00 00 00 00|
|RxDO1配<br>置流程|设置传输类型<br>Set RxPDO1|601|2F 00 14 02 01 00 00 00|
|RxPDO1|Transmission Type (1)|581|60 00 14 02 00 00 00 00|
|Configuration|清除原有映射|601|2F 00 16 00 00 00 00 00|
||Clear RxPDO1<br>Mappings|581|60 00 16 00 00 00 00 00|

---

**PDF page 256**

|||0x1600：01h映射<br>0x60400010 (控制字)<br>0x1600：01h Map<br>0x60400010 (Control<br>word)|601<br>581|23 00 16 01 10 00 40 60<br>60 00 16 01 00 00 00 00|
|---|---|---|---|---|
|||0x1600：02h映射<br>0x607A0020 (目标位<br>置)|601|23 00 16 02 20 00 7A 60|
|||0x1600：02h Map<br>0x607A0020 (Target<br>Position)|581|60 00 16 02 00 00 00 00|
|||0x1600：00h写映射对<br>象个数：2<br>0x1600: 00h Write|601|2F 00 16 00 02 00 00 00|
|||Number of Mapped<br>Objects: 2|581|60 00 16 00 00 00 00 00|
|||打开 RxPDO1|601|23 00 14 01 01 02 00 00|
|||Enable RxPDO1|581|60 00 14 01 01 00 00 00|
||NM<br>NM|T 启动节点<br>T Start Node|0|01 01|
|启动节点|读 0x6064|获取当前实际位置|601|40 64 60 00 00 00 00 00|
|Start Node|Read Actu|al Position (0x6064)|581|43 64 60 00 00 00 00 00|
||写 0x607A|等于当前实际位置|601|23 7A 60 00 00 00 00 00|
||Write Target P|osition (0x607A) to Cu<br>rrent|581|60 7A 60 00 00 00 00 00|
|周 期 发 送<br>RxPDO1<br>Cyclic Send|电机清除报错<br>Fault Reset|控制字设置为128，目<br>标位置设置为0plus。<br>Control word set to 1|201|80 00 00 00 00 00|

---

**PDF page 257**

|RxPDO1||28, target position set|||
|---|---|---|---|---|
|||to 0 plus.|||
|||发送同步帧|080||
|||Send Sync Frame|181|40 12 00 00 00 00|
|||控制字设置为6，目标<br>位置设置0plus。|||
|||Control word set to 6<br>, target position set t<br>o 0 plus.|201|06 00 00 00 00 00|
|||发送同步帧|080||
|||Send Sync Frame|181|21 12 04 F8 4F 00|
|||控制字设置为 7<br>Control word set to 7|201|07 00 00 00 00 00|
||电机使能|发送同步帧|080||
||Motor Enable|Send Sync Frame|181|33 12 00 00 00 00|
|||控制字设置为 15，目<br>标位置为 0 plus。|||
|||Control word set to 1<br>5, target position to<br>0 plus.|201|0F 00 00 00 00 00|
|||发送同步帧|080||
|||Send Sync Frame|181|37 16 00 00 00 00|

##### 7.2.2 循环同步速度模式（CSV）

Cyclic Synchronous Velocity Mode (CSV)

---

**PDF page 258**

表 7-6 CSV 模式 PDO 配置

Table 7-6 CSV Mode PDO Configuration

|**CSV Mode**<br>**Configuration**|**Step**|**COB-**<br>**ID**|**Data**|
|---|---|---|---|
||关闭远程节点<br>Deactivate Remote Node|00|02 01|
||复位节点|00|82 01|
||Reset Node|701|00|
||设置为周期同步速度模式<br>Set to Cyclic Synchronous Velocity|601|2F 60 60 00 08 00 00 00|
|停止节点，配|Mode|581|60 60 60 00 00 00 00 00|
|置相关参数|核对运行模式为CSV模式|601|40 61 60 00 00 00 00 00|
|Stop Node,|Verify Operation Mode is CSV Mode|581|4F 60 60 00 09 00 00 00|
|Configure|轮廓加速度设置为20000 plus/s²|601|23 83 60 00 4E 20 00 00|
|Related|Profile Acceleration Set to 20000 plus/s²|581|60 83 60 00 00 00 00 00|
|Parameters|轮廓减速度设置为20000 plus/s²|601|23 84 60 00 4E 20 00 00|
||Profile Deceleration Set to 20000 plus/s²|581|60 84 60 00 00 00 00 00|
||关闭同步发生器|601|23 05 10 00 80 00 00 00|
||Disable SYNC Generator|581|60 05 10 00 00 00 00 00|
||通信周期设置为1000us|601|23 06 10 00 E8 03 00 00|
||Communication Cycle Set to 1000us|581|60 06 10 00 00 00 00 00|
||关闭TxPDO1|601|23 00 18 01 81 01 00 80|
||TxPDO1配 置<br><br>Disable TxPDO1|581|60 00 18 01 00 00 00 00|
|PDO映射配置<br>PDO Mapping|流程<br>TxPDO1<br>设置传输类型<br>Set Transmission|601|2F 00 18 02 01 00 00 00|
|Configuration|Configuration<br> <br>Type|581|60 00 18 02 00 00 00 00|
||Process<br>清除原有映射|601|2F 00 1A 00 00 00 00 00|

---

**PDF page 259**

||Clear Existing Map<br>ping|581|60 00 1A 00 00 00 00 00|
|---|---|---|---|
||0x1A00：01h映射<br>0x60410010 (状态<br>字)|601|23 00 1A 01 10 00 41 60|
||0x1A00: 01h Map<br>0x60410010 (Status<br>Word)|581|60 00 1A 01 00 00 00 00|
||0x1A00：02h映射<br>0x606C0020<br>(实际速度)|601|23 00 1A 02 20 00 6C<br>60|
||0x1A00: 02h Map|||
||0x606C0020 (Actual<br>Velocity)|581|60 00 1A 02 00 00 00 00|
||0x1A00：00h写入<br>映射对象个数：2|601|2F 00 1A 00 02 00 00 00|
||0x1A00: 00h Write|||
||Number of Mapped<br>Objects: 2|581|60 00 1A 00 00 00 00 00|
||打开TxPDO1|601|23 00 18 01 81 01 00 00|
||Enable TxPDO1|581|60 00 18 01 00 00 00 00|
|RDO1配置|关闭RxPDO1|601|23 00 14 01 01 02 00 80|
|x <br>流程|Disable RxPDO1|581|60 00 14 01 00 00 00 00|
|RxPDO1|设置传输类型<br>Set Transmission|601|2F 00 14 02 01 00 00 00|
|Configuration<br>|<br>Type|581|60 00 14 02 00 00 00 00|
|Process|清除原有映射|601|2F 00 16 00 00 00 00 00|

---

**PDF page 260**

||Clear Existing<br>Mapping|581|60 00 16 00 00 00 00 00|
|---|---|---|---|
||0x1600：01h映<br>0x60400010 (控制<br>字)|601|23 00 16 01 10 00 40 60|
||0x1600: 01h Map<br>0x60400010<br>(Control Word)|581|60 00 16 01 00 00 00 00|
||0x1600：02h映射<br>0x60FF0020 (目标<br>速度)|601|23 00 16 02 20 00 FF 60|
||0x1600: 02h Map<br>0x60FF0020 (Target<br>Velocity)|581|60 00 16 02 00 00 00 00|
||0x1600：00h写映<br>射对象个数：2<br>0x1600: 00h Write|601|2F 00 16 00 02 00 00 00|
||Number of Mapped<br>Objects: 2|581|60 00 16 00 00 00 00 00|
||打开RxPDO1|601|23 00 14 01 01 02 00 00|
||Enable RxPDO1|581|60 00 14 01 01 00 00 00|
|启动节点|NMT启动节点<br>NMT Start Node|0|01 01|
|Start Node|获取实际速度|601|40 6C 60 00 00 00 00 00|
||Get Actual Velocity|581|43 6C 60 00 00 00 00 00|
|周 期 发 送<br>RxPDO1|电机清除<br>报错<br>控制字设置为128，目<br>标位置设置为0 plus。、|201|80 00 00 00 00 00|

---

**PDF page 261**

|Cyclic Send<br>RxPDO1|Motor Faul<br>t Reset|Control word set to 128,<br>target position set to 0<br>plus|||
|---|---|---|---|---|
|||发送同步帧|080||
|||Send Sync Frame|181|40 12 00 00 00 00|
|||控制字设置为6，目标<br>速度设置0plus/s。|||
|||Control word set to 6,<br>target velocity set to 0<br>plus/s|201|06 00 00 00 00 00|
|||发送同步帧|080||
|||Send Sync Fram|181|21 02 00 00 00 00|
||电机使能<br>Motor Ena|控制字设置为7<br>Control word set to 7|201|07 00 00 00 00 00|
||ble|发送同步帧|080||
|||Send Sync Frame|181|33 02 00 00 00 00|
|||控制字设置为15，目标<br>速度为0 plus/s。<br>Control word set to 15,|201|0F 00 00 00 00 00|
|||target velocity to 0 plus/s|||
|||发送同步帧|080||
|||Send Sync Frame|181|37 06 00 00 00 00|
||目标速度<br>设置<br>Target V<br>elocity S|控制字设置为15，目标<br>速度设置为50000<br>plus/s。|201|0F 00 88 13 00 00|
||etting|发送同步帧|080||
|||Send Sync Frame|181|37 06 AE 14 00 00|

---

**PDF page 262**

##### 7.2.3 循环同步电流模式（CST）

Cyclic Synchronous Torque Mode (CST)

表 7-7 CST 模式 PDO 配置

Table 7-7 CST Mode PDO Configuration

|**CST Mode**<br>**Configuration**||**Step**|**COB-**<br>**ID**|**Data**|
|---|---|---|---|---|
||关闭远程节点<br>Deactivate Re|mote Node|00|02 01|
||复位节点||00|82 01|
||Reset Node||701|00|
|停止节点，配<br>置相关参数|设置为周期同<br>Set to Cyclic S|步电流模式<br>ynchronous Torque|601|2F 60 60 00 0A 00 00 00|
|Stop Node,<br>|Mode||581|60 60 60 00 00 00 00 00|
|Configure<br>Rltd|核对运行模式|为CST模式|601|40 61 60 00 00 00 00 00|
|eae<br>P|Verify Operati|on Mode is CST Mode|581|4F 60 60 00 0A 00 00 00|
|arameters|关闭同步发生|器|601|23 05 10 00 80 00 00 00|
||Disable SYNC|Generator|581|60 05 10 00 00 00 00 00|
||通信周期设置|为1000us|601|23 06 10 00 E8 03 00 00|
||Communicatio|n Cycle Set to 1000us|581|60 06 10 00 00 00 00 00|
|||关闭TxPDO1|601|23 00 18 01 81 01 00 80|
|||Disable TxPDO1|581|60 00 18 01 00 00 00 00|
|PDO映射配<br>置|TxPDO1配<br>置流程|设置传输类型<br>Set Transmission|601|2F 00 18 02 01 00 00 00|
|PDO Mapping|TxPDO1|Type|581|60 00 18 02 00 00 00 00|
|Configuration|Configuratio|清除原有映射|601|2F 00 1A 00 00 00 00 00|
||n Process|Clear Existing Map<br>ping|581|60 00 1A 00 00 00 00 00|
|||0x1A00：01h映射|601|23 00 1A 01 10 00 41 60|

The same page, laid out as printed:

```text
7.2.3 循环同步电流模式（CST）
Cyclic Synchronous Torque Mode (CST)
                                    表 7-7 CST 模式 PDO 配置
                             Table 7-7 CST Mode PDO Configuration
  CST Mode                        Step            COB-                    Data
Configuration  关闭远程节点                               ID
                                                    00             02 01
                                                                   82 01
               Deactivate Remote Node
               复位节点                               00
停止节点，配         Reset Node                         701 00
置相关参数          设置为周期同步电流模式                        601 2F 60 60 00 0A 00 00 00
Stop Node,     Set to Cyclic Synchronous Torque
Configure      Mode                               581 60 60 60 00 00 00 00 00
Related        核对运行模式为 CST 模式                     601 40 61 60 00 00 00 00 00
Parameters     Verify Operation Mode is CST Mode  581 4F 60 60 00 0A 00 00 00
               关闭同步发生器                            601 23 05 10 00 80 00 00 00
               Disable SYNC Generator             581 60 05 10 00 00 00 00 00
               通信周期设置为 1000us                     601 23 06 10 00 E8 03 00 00
               Communication Cycle Set to 1000us  581 60 06 10 00 00 00 00 00
                                  关闭 TxPDO1       601 23 00 18 01 81 01 00 80
PDO 映射配        TxPDO1 配      Disable TxPDO1       581 60 00 18 01 00 00 00 00
置              置流程           设置传输类型               601 2F 00 18 02 01 00 00 00
PDO Mapping    TxPDO1
Configuration  Configuratio  Set Transmission     581 60 00 18 02 00 00 00 00
               n Process     Type                 601 2F 00 1A 00 00 00 00 00
                             清除原有映射               581 60 00 1A 00 00 00 00 00
                             Clear Existing Map   601 23 00 1A 01 10 00 41 60
                             ping
                             0x1A00：01h 映射
```

---

**PDF page 263**

||0x60410010 (状态<br>字)<br>0x1A00: 01h Map<br>0x60410010 (Status<br>Word)|581|60 00 1A 01 00 00 00 00|
|---|---|---|---|
||0x1A00：02h映射<br>0x60770010 (实际<br>扭矩值)|601|23 00 1A 02 10 00 77 60|
||0x1A00: 02h Map<br>0x60770010 (Actual<br>Torque Value)|581|60 00 1A 02 00 00 00 00|
||0x1A00：00h写入<br>映射对象个数：2|601|2F 00 1A 00 02 00 00 00|
||0x1A00: 00h Write|||
||Number of Mapped<br>Objects: 2|581|60 00 1A 00 00 00 00 00|
||打开TxPDO1|601|23 00 18 01 81 01 00 00|
||Enable TxPDO1|581|60 00 18 01 00 00 00 00|
||关闭RxPDO1|601|23 00 14 01 01 02 00 80|
||Disable RxPDO1|581|60 00 14 01 00 00 00 00|
|RxDO1配|设置传输类型|601|2F 00 14 02 01 00 00 00|
|置流程<br>RxPDO1|Set Transmission<br>Type|581|60 00 14 02 00 00 00 00|
|Configuratio|清除原有映射|601|2F 00 16 00 00 00 00 00|
|n Process|Clear Existing<br>Mapping|581|60 00 16 00 00 00 00 00|
||0x1600：01h映|601|23 00 16 01 10 00 40 60|

---

**PDF page 264**

||0x60400010 (控制<br>字)<br>0x1600: 01h Map<br>0x60400010<br>(Control Word)|581|60 00 16 01 00 00 00 00|
|---|---|---|---|
||0x1600：02h映射|601|23 00 16 02 10 00 71 60|
||0x60710010 (目标<br>扭矩)<br>0x1600: 02h Map<br>0x60710010 (Target<br>Torque)|581|60 00 16 02 00 00 00 00|
||0x1600：00h写映|601|2F 00 16 00 02 00 00 00|
||射对象个数：2<br>0x1600: 00h Write<br>Number of Mapped<br>Objects: 2|581|60 00 16 00 00 00 00 00|
||打开RxPDO1|601|23 00 14 01 01 02 00 00|
||Enable RxPDO1|581|60 00 14 01 01 00 00 00|
|启动节点|NMT启动节点<br>NMT Start Node|0|01 01|
|Start Node|获取实际扭矩|601|40 77 60 00 00 00 00 00|
||Get Actual Torque|581|4B 77 60 00 00 00 00 00|
|周 期 发 送<br>RxPDO1<br>Cyclic Send<br>RxPDO1|电机清<br>除报错<br>Motor F<br>ault Res<br>et<br>控制字设置为128，目<br>标扭矩设置为0。<br>Control word set to 128,<br>target torque set to 0<br>发送同步帧|201<br>080|80 00 00 00|

---

**PDF page 265**

||Send Sync Frame|181|40 02 00 00 00 00|
|---|---|---|---|
||控制字设置为6，目标<br>扭矩设置0。<br>Control word set to 6,<br>target torque set to 0|201|06 00 00 00|
||发送同步帧|080||
||Send Sync Frame|181|21 02 00 00 00 00|
|电机使<br>能|控制字设置为7<br>Control word set to 7|201|07 00 00 00|
|Motor E|发送同步帧|080||
|nable|Send Sync Frame|181|33 02 00 00 00 00|
||控制字设置为15，目<br>标扭矩设置为0。<br>Control word set to 15,<br>target torque set to 0|201|0F 00 00 00|
||发送同步帧|080||
||Send Sync Frame|181|37 06 00 00 00 00|
||控制字设置为15，目标|||
|目标扭<br>矩设置<br>Target<br>Torque|扭矩设置为100。<br>Control word set to 15,<br>target torque set to 100|201|0F 00 64 00|
|Setting|发送同步帧|080||
||Send Sync Frame|181|37 06 63 00 00 00|

##### 7.2.4 轮廓位置模式（PP）

Profile Position Mode (PP)

表 7-8 PP 模式 PDO 配置

---

**PDF page 266**

Table 7-8 PP Mode PDO Configuration

|**PP Mode**<br>**Configuration**||**Step**|**COB-**<br>**ID**|**Data**|
|---|---|---|---|---|
||关闭远程节点<br>Deactivate Re|mote Node|00|02 01|
||复位节点||00|82 01|
||Reset Node||701|00|
||设置为轮廓位|置模式|601|2F 60 60 00 01 00 00 00|
||Set to Profile|Position Mode|581|60 60 60 00 00 00 00 00|
|停止节点，配|核对运行模式|为PP模式|601|40 61 60 00 00 00 00 00|
|置相关参数|Verify Operati|on Mode is PP Mode|581|4F 60 60 00 01 00 00 00|
|Stop Node,|轮廓速度设置|为20000 plus/s|601|23 81 60 00 4E 20 00 00|
|Configure|Profile Velocit|y Set to 20000 plus/s|581|60 81 60 00 00 00 00 00|
|Related|轮廓加速度设|置为20000 plus/s²|601|23 83 60 00 4E 20 00 00|
|Parameters|Profile Accele|ration Set to 20000 plus/s²|581|60 83 60 00 00 00 00 00|
||轮廓减速度设|置为20000 plus/s²|601|23 84 60 00 4E 20 00 00|
||Profile Decele|ration Set to 20000 plus/s²|581|60 84 60 00 00 00 00 00|
||关闭同步发生|器|601|23 05 10 00 80 00 00 00|
||Disable SYNC|Generator|581|60 05 10 00 00 00 00 00|
||通信周期设置|为 1000us|601|23 06 10 00 E8 03 00 00|
||Communicatio|n Cycle Set to 1000us|581|60 06 10 00 00 00 00 00|
|||关闭 TxPDO1|601|23 00 18 01 81 01 00 80|
||TxPDO1配|Disable TxPDO1|581|60 00 18 01 00 00 00 00|
|PDO映射配<br>置|置流程|设置传输类型|601|2F 00 18 02 01 00 00 00|
|PDO Mi|TxPDO1|Set Transmission Type|581|60 00 18 02 00 00 00 00|
|appng<br>|Configuratio|清除原有映射|601|2F 00 1A 00 00 00 00 00|
|Configuration|n Process|Clear Existing Mapping|581|60 00 1A 00 00 00 00 00|
|||0x1A00：01h映射|601|23 00 1A 01 10 00 41 60|

---

**PDF page 267**

||0x60410010 (状态字)<br>0x1A00: 01h Map<br>0x60410010 (Status<br>Word)|581|60 00 1A 01 00 00 00 00|
|---|---|---|---|
||0x1A00：02h映射<br>0x60640020 (实际位置)<br>0x1A00: 02h Map|601|23 00 1A 02 20 00 64 60|
||0x60640020 (Actual<br>Position)|581|60 00 1A 02 00 00 00 00|
||0x1A00：00h写入映射<br>对象个数：2|601|2F 00 1A 00 02 00 00 00|
||0x1A00: 00h Write|||
||Number of Mapped<br>Objects: 2|581|60 00 1A 00 00 00 00 00|
||打开 TxPDO1|601|23 00 18 01 81 01 00 00|
||Enable TxPDO1|581|60 00 18 01 00 00 00 00|
||关闭 RxPDO1|601|23 00 14 01 01 02 00 80|
||Disable RxPDO1|581|60 00 14 01 00 00 00 00|
||设置传输类型|601|2F 00 14 02 01 00 00 00|
|RxDO1配|Set Transmission Type|581|60 00 14 02 00 00 00 00|
|置流程|清除原有映射|601|2F 00 16 00 00 00 00 00|
|RxPDO1|Clear Existing Mapping|581|60 00 16 00 00 00 00 00|
|Configuratio|0x1600：01h映射|||
|n Process|0x60400010 (控制字)<br>0x1600: 01h Map|601|23 00 16 01 10 00 40 60|
||0x60400010 (Control<br>Word)|581|60 00 16 01 00 00 00 00|

---

**PDF page 268**

|||0x1600：02h映射<br>0x607A0020 (目标位置)<br>0x1600: 02h Map|601|23 00 16 02 20 00 7A 60|
|---|---|---|---|---|
|||0x607A0020 (Target<br>Position)|581|60 00 16 02 00 00 00 00|
|||0x1600：00h写映射对<br>象个数：2<br>0x1600: 00h Write Nu|601|2F 00 16 00 02 00 00 00|
|||mber of Mapped Objec<br>ts: 2|581|60 00 16 00 00 00 00 00|
|||打开 RxPDO1|601|23 00 14 01 01 02 00 00|
|||Enable RxPDO1|581|60 00 14 01 01 00 00 00|
|||NMT 启动节点<br>NMT Start Node|0|01 01|
|启动节点|读 0<br>Read 0|x6064 获取当前实际位置<br>x6064 to Get Current Actual|601|40 64 60 00 00 00 00 00|
|Start Node||Position|581|43 64 60 00 00 00 00 00|
||写 0x<br>|607A 等于当前实际位置<br>|601|23 7A 60 00 00 00 00 00|
||Write 0x6|07A Equal to Current Actual<br>Position|581|60 7A 60 00 00 00 00 00|
|周 期 发 送<br>RxPDO1|电机清<br>除报错<br>Motor F<br>ault Res|控制字设置为128，目标位置<br>设置为0plus。<br>Control word set to 128, ta<br>rget position set to 0 plus|201|80 00 00 00 00 00|
|<br>li d|et|发送同步帧|080||
|Cycc Sen<br>RxPDO1||Send Sync Frame|181|40 12 00 00 00 00|
||电机使<br>能<br>Motor E<br>nable|控制字设置为6，目标位置设<br>置0plus。<br>Control word set to 6, targ|201|06 00 00 00 00 00|

---

**PDF page 269**

||et position set to 0 plus|||
|---|---|---|---|
||发送同步帧|080||
||Send Sync Frame|181|21 12 69 BA 50 00|
||控制字设置为 7<br>Control word set to 7|201|07 00 00 00 00 00|
||发送同步帧|080||
||Send Sync Frame|181|33 12 67 BA 50 00|
||控制字设置为 15，目标位置<br>为 0 plus。<br>Control word set to 15, tar<br>get position to 0 plus|201|0F 00 00 00 00 00|
||发送同步帧|080||
||Send Sync Frame|181|37 16 69 BA 50 00|
|运动<br>Motion|控制字设置为 31；<br>目 标 位 置 设 置 为 1000<br>plus<br>Control word set to 31; targ<br>et position set to 1000 plus|201|1F 00 E8 03 00 00|
||发送同步帧|080||
||Send Sync Frame|181|37 12 76 9B 50 00|

##### 7.2.5 轮廓速度模式（PV）

Profile Velocity Mode (PV)

表 7-9 PV 模式 PDO 配置

Table 7-9 PV Mode PDO Configuration

|**PV Mode**<br>**Configuration**|**Step**|**COB-**<br>**ID**|**Data**|
|---|---|---|---|

---

**PDF page 270**

||关闭远程节点<br>Deactivate Re|mote Node|00|02 01|
|---|---|---|---|---|
||复位节点||00|82 01|
||Reset Node||701|00|
||设置为轮廓速|度模式|601|2F 60 60 00 03 00 00 00|
||Set to Profile V|elocity Mode|581|60 60 60 00 00 00 00 00|
|停止节点，配|核对运行模式|为PV模式|601|40 61 60 00 00 00 00 00|
|置相关参数|Verify Operati|on Mode is PV Mode|581|4F 61 60 00 03 00 00 00|
|Stop Node,|轮廓速度设置|为20000 plus/s|601|23 81 60 00 4E 20 00 00|
|Configure|Profile Velocit|y Set to 20000 plus/s|581|60 81 60 00 00 00 00 00|
|Related|轮廓加速度设|置为20000plus/s²|601|23 83 60 00 4E 20 00 00|
|Parameters|Profile Acceler|ation Set to 20000 plus/s²|581|60 83 60 00 00 00 00 00|
||轮廓减速度设|置为20000plus/s²|601|23 84 60 00 4E 20 00 00|
||Profile Deceler|ation Set to 20000 plus/s²|581|60 84 60 00 00 00 00 00|
||关闭同步发生|器|601|23 05 10 00 80 00 00 00|
||Disable SYNC|Generator|581|60 05 10 00 00 00 00 00|
||通信周期设置|为1000us|601|23 06 10 00 E8 03 00 00|
||Communicatio|n Cycle Set to 1000us|581|60 06 10 00 00 00 00 00|
|||关闭TxPDO1|601|23 00 18 01 81 01 00 80|
|||Disable TxPDO1|581|60 00 18 01 00 00 00 00|
||TxPDO1配<br>|设置传输类型|601|2F 00 18 02 01 00 00 00|
|PDO映射配置|置流程|Set Transmission Type|581|60 00 18 02 00 00 00 00|
|PDO Mapping|TxPDO1|清除原有映射|601|2F 00 1A 00 00 00 00 00|
|Configuration|Configuration<br>Process|Clear Existing Mappin<br>g|581|60 00 1A 00 00 00 00 00|
|||0x1A00：01h映射|601|23 00 1A 01 10 00 41 60|

---

**PDF page 271**

||0x60410010 (状态字)<br>0x1A00: 01h Map<br>0x60410010 (Status<br>Word)|581|60 00 1A 01 00 00 00 00|
|---|---|---|---|
||0x1A00：02h映射<br>0x606C0020 (实际速<br>度)|601|23 00 1A 02 20 00 6C 60|
||0x1A00: 02h Map<br>0x606C0020 (Actual<br>Velocity)|581|60 00 1A 02 00 00 00 00|
||0x1A00：00h写入映<br>射对象个数：2|601|2F 00 1A 00 02 00 00 00|
||0x1A00: 00h Write|||
||Number of Mapped<br>Objects: 2|581|60 00 1A 00 00 00 00 00|
||打开TxPDO1|601|23 00 18 01 81 01 00 00|
||Enable TxPDO1|581|60 00 18 01 00 00 00 00|
||关闭RxPDO1|601|23 00 14 01 01 02 00 80|
||Disable RxPDO1|581|60 00 14 01 00 00 00 00|
||设置传输类型|601|2F 00 14 02 01 00 00 00|
|RxDO1配<br>|Set Transmission Type|581|60 00 14 02 00 00 00 00|
|置流程<br>RxPDO1|清除原有映射|601|2F 00 16 00 00 00 00 00|
|Configuration|Clear Existing Mapping|581|60 00 16 00 00 00 00 00|
|Process|0x1600：01h映射<br>0x60400010 (控制字)|601|23 00 16 01 10 00 40 60|
||0x1600: 01h Map|||
||0x60400010 (Control|581|60 00 16 01 00 00 00 00|

---

**PDF page 272**

|||Word)|||
|---|---|---|---|---|
|||0x1600：02h映射<br>0x60FF0020 (目标速<br>度)|601|23 00 16 02 20 00 FF 60|
|||0x1600: 02h Map<br>0x60FF0020 (Target<br>Velocity)|581|60 00 16 02 00 00 00 00|
|||0x1600：00h写映射<br>对象个数：2<br>0x1600: 00h Write|601|2F 00 16 00 02 00 00 00|
|||Number of Mapped<br>Objects: 2|581|60 00 16 00 00 00 00 00|
|||打开RxPDO1|601|23 00 14 01 01 02 00 00|
|||Enable RxPDO1|581|60 00 14 01 01 00 00 00|
|启动节点|NMT启动节<br>NMT Start No|点<br>de|0|01 01|
|Start Node|读0x606C获<br>Read 0x606C|取当前实际速度<br>to Get Current Actual|601|40 64 60 00 00 00 00 00|
||Velocity||581|43 6C 60 00 00 00 00 00|
|||控制字设置为128，目<br>标速度设置为0plus/s。|||
|周 期 发 送<br>RxPDO1|电机清除报<br>错<br>Motor Fault|Control word set to 12<br>8, target velocity set t|201|80 00 00 00 00 00|
|Cyclic Send|Reset|o 0 plus/s|||
|RxPDO1||发送同步帧|080||
|||Send Sync Frame|181|40 12 00 00 00 00|
||电机使能|控制字设置为6，目标|201|06 00 00 00 00 00|

---

**PDF page 273**

|Motor Enabl<br>e|位置设置0plus。<br>Control word set to 6,<br>target position set to 0<br>plus|||
|---|---|---|---|
||发送同步帧|080||
||Send Sync Frame|181|21 12 00 00 00 00|
||控制字设置为7<br>Control word set to 7|201|07 00 00 00 00 00|
||发送同步帧|080||
||Send Sync Frame|181|33 12 00 00 00 00|
||控制字设置为15，目<br>标位置为0 plus。|||
||Control word set to 15<br>, target position to 0 p<br>lus|201|0F 00 00 00 00 00|
||发送同步帧|080||
||Send Sync Frame|181|37 16 00 00 00 00|
|运动|控制字设置为15；<br>目标速度设置为1000<br>plus/s<br>Control word set to 15|201|0F 00 E8 03 00 00|
|Motion|; target velocity set to<br>1000 plus/s|||
||发送同步帧|080||
||Send Sync Frame|181|37 16 58 02 00 00|

##### 7.2.6 轮廓扭矩模式（PT）

Profile Torque Mode (PT)

---

**PDF page 274**

###### 表 7-10 PT 模式 PDO 配置

Table 7-10 PT Mode PDO Configuration

|**PT Mode**<br>**Configuration**||**Step**|**COB-**<br>**ID**|**Data**|
|---|---|---|---|---|
||关闭远程节点<br>Deactivate Re|mote Node|00|02 01|
||复位节点||00|82 01|
|停止节点，配|Reset Node||701|00|
|置相关参数|设置为轮廓扭|矩模式|601|2F 60 60 00 04 00 00 00|
|Stop Node,|Set to Profile T|orque Mode|581|60 60 60 00 00 00 00 00|
|Configure|核对运行模式|为PT模式|601|40 61 60 00 00 00 00 00|
|Related|Verify Operati|on Mode is PT Mode|581|4F 60 60 00 04 00 00 00|
|Parameters|关闭同步发生|器|601|23 05 10 00 80 00 00 00|
||Disable SYNC|Generator|581|60 05 10 00 00 00 00 00|
||通信周期设置|为1000us|601|23 06 10 00 E8 03 00 00|
||Communicatio|n Cycle Set to 1000us|581|60 06 10 00 00 00 00 00|
|||关闭TxPDO1|601|23 00 18 01 81 01 00 80|
|||Disable TxPDO1|581|60 00 18 01 00 00 00 00|
|||设置传输类型<br>Set Transmission|601|2F 00 18 02 01 00 00 00|
||TxPDO1配|Type|581|60 00 18 02 00 00 00 00|
|PDO映射配置|置流程|清除原有映射|601|2F 00 1A 00 00 00 00 00|
|PDO Mapping<br>Configuration|TxPDO1<br>Configuration|Clear Existing Mapp<br>ing|581|60 00 1A 00 00 00 00 00|
||<br>Process|0x1A00：01h映射<br>0x60410010 (状态字)<br>0x1A00: 01h Map|601|23 00 1A 01 10 00 41 60|
|||0x60410010 (Status<br>Word)|581|60 00 1A 01 00 00 00 00|

---

**PDF page 275**

||0x1A00：02h映射<br>0x60770010 (实际扭<br>矩值)<br>0x1A00: 02h Map<br>0x60770010 (Actual<br>Torque Value)|601<br>581|23 00 1A 02 10 00 77 60<br>60 00 1A 02 00 00 00 00|
|---|---|---|---|
||0x1A00：00h写入<br>映射对象个数：2<br>0x1A00: 00h Write|601|2F 00 1A 00 02 00 00 00|
||Number of Mapped<br>Objects: 2|581|60 00 1A 00 00 00 00 00|
||打开TxPDO1|601|23 00 18 01 81 01 00 00|
||Enable TxPDO1|581|60 00 18 01 00 00 00 00|
||关闭RxPDO1|601|23 00 14 01 01 02 00 80|
||Disable RxPDO1|581|60 00 14 01 00 00 00 00|
||设置传输类型|601|2F 00 14 02 01 00 00 00|
|RxDO1配|Set Transmission<br>Type|581|60 00 14 02 00 00 00 00|
|置流程|清除原有映射|601|2F 00 16 00 00 00 00 00|
|RxPDO1<br>Configuration|Clear Existing<br>Mapping|581|60 00 16 00 00 00 00 00|
|Process|0x1600：01h映<br>0x60400010 (控制字)<br>0x1600: 01h Map|601|23 00 16 01 10 00 40 60|
||0x60400010 (Control<br>Word)|581|60 00 16 01 00 00 00 00|

---

**PDF page 276**

|||0x1600：02h映射<br>0x60710010 (目标扭<br>矩)<br>0x1600: 02h Map<br>0x60710010 (Target<br>Torque)|601<br>581|23 00 16 02 10 00 71 60<br>60 00 16 02 00 00 00 00|
|---|---|---|---|---|
|||0x1600：00h写映射<br>对象个数：2<br>0x1600: 00h Write|601|2F 00 16 00 02 00 00 00|
|||Number of Mapped<br>Objects: 2|581|60 00 16 00 00 00 00 00|
|||打开RxPDO1|601|23 00 14 01 01 02 00 00|
|||Enable RxPDO1|581|60 00 14 01 01 00 00 00|
|启动节点|N<br>N|MT启动节点<br>MT Start Node|0|01 01|
|Start Node|获|取实际扭矩|601|40 77 60 00 00 00 00 00|
||Ge|t Actual Torque|581|4B 77 60 00 00 00 00 00|
||电机清除报<br>错|控制字设置为128，目<br>标扭矩设置为0。<br>Control word set to 128,|201|80 00 00 00|
|周 期 发 送|Motor Faul<br>|target torque set to 0|||
|RxPDO1|t Reset|发送同步帧|080||
|Cyclic Send||Send Sync Frame|181|40 02 00 00 00 00|
|RxPDO1|电机使能<br>Motor Ena<br>ble|控制字设置为6，目标<br>扭矩设置0。<br>Control word set to 6,<br>target torque set to 0|201|06 00 00 00|

---

**PDF page 277**

||发送同步帧|080||
|---|---|---|---|
||Send Sync Frame|181|21 02 00 00 00 00|
||控制字设置为7<br>Control word set to 7|201|07 00 00 00|
||发送同步帧|080||
||Send Sync Frame|181|33 02 00 00 00 00|
||控制字设置为15，目<br>标扭矩设置为0。<br>Control word set to 15,<br>target torque set to 0|201|0F 00 00 00|
||发送同步帧|080||
||Send Sync Frame|181|37 06 00 00 00 00|
|目标扭矩<br>设置<br>Target Tor<br>que Settin<br>|控制字设置为15，目<br>标扭矩设置为100。<br>Control word set to 15,<br>target torque set to 100|201|0F 00 64 00|
|g|发送同步帧|080||
||Send Sync Frame|181|37 06 63 00|
