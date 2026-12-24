/**
 * @file eu_canopen.h
 * @author ygy (9330432@qq.com)
 * @brief
 * @version 0.1
 * @date 2025-03-19
 *
 * @copyright Copyright (c) 2025
 *
 */
#ifndef CANOPEN_EU_CANOPEN_H
#define CANOPEN_EU_CANOPEN_H

#ifdef __cplusplus
extern "C"
{
#endif

#ifndef EXTERNFUNC
#ifdef _WIN32
#define EXTERNFUNC __declspec(dllexport)
#else
#define EXTERNFUNC __attribute__((visibility("default")))
#endif
#endif

#ifdef _WIN32
    typedef char hint8;
    typedef short hint16;
    typedef long hint24;
    typedef long hint32;
    typedef long long hint40;
    typedef long long hint48;
    typedef long long hint56;
    typedef long long hint64;
    typedef unsigned char huint8;
    typedef unsigned short huint16;
    typedef unsigned long huint24;
    typedef unsigned long huint32;
    typedef unsigned long long huint40;
    typedef unsigned long long huint48;
    typedef unsigned long long huint56;
    typedef unsigned long long huint64;
    typedef float hreal32;
    // typedef double hreal64;
#else
typedef signed char hint8;
typedef signed short int hint16;
typedef signed int hint24;
typedef signed int hint32;
typedef signed long int hint40;
typedef signed long int hint48;
typedef signed long int hint56;
typedef signed long int hint64;
typedef unsigned int huint8 __attribute__((__mode__(__QI__)));
typedef unsigned int huint16 __attribute__((__mode__(__HI__)));
typedef unsigned int huint24 __attribute__((__mode__(__SI__)));
typedef unsigned int huint32 __attribute__((__mode__(__SI__)));
typedef unsigned int huint40 __attribute__((__mode__(__DI__)));
typedef unsigned int huint48 __attribute__((__mode__(__DI__)));
typedef unsigned int huint56 __attribute__((__mode__(__DI__)));
typedef unsigned int huint64 __attribute__((__mode__(__DI__)));
typedef float hreal32;
// typedef double hreal64;
#endif

#define CANOPEN_SUCCESS (0)               /**< 执行成功 */
#define CANOPEN_FAILED_DEVICEDISABLED (1) /**< 执行失败，设备不存在 */
#define CANOPEN_FAILED_OPENFAILED (2)     /**< 执行失败，设备打开失败 */
#define CANOPEN_FAILED_CANSEND (3)        /**< 执行失败，数据发送失败 */
#define CANOPEN_FAILED_CANRECEIVE (4)     /**< 执行失败，数据接收失败 */
#define CANOPEN_FAILED_ReadLocalDict (5)  /**< 执行失败，读本地字典失败 */
#define CANOPEN_FAILED_WriteLocalDict (6) /**< 执行失败，写本地字典失败 */
#define CANOPEN_FAILED_NoRespondR (7)     /**< 执行失败，sdo'读'请求在规定时间内没有接收到回应数据 */
#define CANOPEN_FAILED_NoRespondW (8)     /**< 执行失败，sdo'写'请求在规定时间内没有接收到回应数据 */
#define CANOPEN_FAILED_UNKNOWN (100)      /**< 执行失败，未知原因 */

    /**
     * @brief 设备类型
     *
     */
    typedef enum
    {
        canopen_DeviceType_PCAN = 3,               /**< pcan设备 */
        canopen_DeviceType_USB2CAN = 4,            /**< 创芯usb转can设备 */
        canopen_DeviceType_Canable = 11,           /**< 意优canable设备 */
        canopen_DeviceType_ZCAN_USBCANFD_100U = 42 /**< 周立功usb转can设备 */
    } canopen_DeviceType;

    /**
     * @brief 波特率
     *
     */
    typedef enum
    {
        canopen_Baudrate_10 = 10,    /**< 波特率10 */
        canopen_Baudrate_20 = 20,    /**< 波特率20 */
        canopen_Baudrate_50 = 50,    /**< 波特率50 */
        canopen_Baudrate_100 = 100,  /**< 波特率100 */
        canopen_Baudrate_250 = 250,  /**< 波特率250 */
        canopen_Baudrate_500 = 500,  /**< 500波特率 */
        canopen_Baudrate_800 = 800,  /**< 800波特率 */
        canopen_Baudrate_1000 = 1000 /**< 1000波特率 */
    } canopen_Baudrate;

    typedef enum
    {
        canopen_DBaudrate_1000 = 1000, /**< 波特率1000 */
        canopen_DBaudrate_2000 = 2000, /**< 波特率2000 */
        canopen_DBaudrate_4000 = 4000, /**< 波特率4000 */
        canopen_DBaudrate_5000 = 5000, /**< 波特率5000 */
        canopen_DBaudrate_8000 = 8000  /**< 波特率8000 */
    } canopen_DBaudrate;

    /**
     * @brief NMT状态
     *
     */
    typedef enum
    {
        canopen_NMTState_Start_Node = 0x01,
        canopen_NMTState_Stop_Node = 0x02,
        canopen_NMTState_Enter_PreOperational = 0x80,
        canopen_NMTState_Reset_Node = 0x81,
        canopen_NMTState_Reset_Comunication = 0x82
    } canopen_NMTState;

    /**
     * @brief 节点状态
     *
     */
    typedef enum
    {
        canopen_NodeState_Initialisation = 0x00,  /**< 初始化状态 */
        canopen_NodeState_Disconnected = 0x01,    /**< 掉线状态 */
        canopen_NodeState_Connecting = 0x02,      /**< 在线状态 */
        canopen_NodeState_Preparing = 0x02,       /**< 准备状态 */
        canopen_NodeState_Stopped = 0x04,         /**< 停止状态 */
        canopen_NodeState_Operational = 0x05,     /**< 操作状态 */
        canopen_NodeState_Pre_operational = 0x7F, /**< 预操作状态 */
        canopen_NodeState_Unknown_state = 0x0F    /**< 未知状态 */
    } canopen_NodeState;

    /**
     * @brief 数据类型
     *
     */
    typedef enum
    {
        //        canopen_DataType_boolean = 0x01, /**< 布尔类型 */
        canopen_DataType_int8 = 0x02,          /**< 1字节有符号整形 */
        canopen_DataType_int16 = 0x03,         /**< 2字节有符号整形 */
        canopen_DataType_int32 = 0x04,         /**< 4字节有符号整形 */
        canopen_DataType_uint8 = 0x05,         /**< 1字节无符号整形 */
        canopen_DataType_uint16 = 0x06,        /**< 2字节无符号整形 */
        canopen_DataType_uint32 = 0x07,        /**< 4字节无符号整形 */
        canopen_DataType_real32 = 0x08,        /**< 4字节浮点型 */
        canopen_DataType_visible_string = 0x09 /**< 字符串 */
    } canopen_DataType;

    /**
     * @brief 快速停止选项
     *
     */
    typedef enum
    {
        canopen_QuickStopOption_Disable_Drive = 0,                                         /**< 禁用驱动功能 */
        canopen_QuickStopOption_Slow_Down_On_Slow_Down_Ramp = 1,                           /**< 在减速斜坡道上减速 */
        canopen_QuickStopOption_Slow_Down_On_Quick_Stop_Ramp = 2,                          /**< 在急停坡道上减速 */
        canopen_QuickStopOption_Slow_Down_On_the_Current_Limit = 3,                        /**< 在电流限制上减速 */
        canopen_QuickStopOption_Slow_Down_On_the_Voltag_Limit = 4,                         /**< 在电压限制上减速 */
        canopen_QuickStopOption_Slow_Down_On_Quick_Stop_Ramp_And_Stay_In_Quick_Stop = 5,   /**< 在急停坡道上减速并停留在急停位置 */
        canopen_QuickStopOption_Slow_Down_On_Slow_Down_Ramp_And_Stay_In_Quick_Stop = 6,    /**< 在减速斜坡道上减速并停留在急停位置 */
        canopen_QuickStopOption_Slow_Down_On_the_Current_Limit_And_Stay_In_Quick_Stop = 7, /**< 在电流限制下减速并停留在急停位置 */
        canopen_QuickStopOption_Slow_Down_On_the_Voltag_Limit_And_Stay_In_Quick_Stop = 8   /**< 在电压限制下减速并停留在急停位置 */
    } canopen_QuickStopOption;

    /**
     * @brief 关机选项
     *
     */
    typedef enum
    {
        canopen_ShutdownOption_Disable_Drive_Function = 0,   /**< 禁用驱动功能 */
        canopen_ShutdownOption_Slown_With_Slow_Down_Ramp = 1 /**< 使用减速斜坡减速，然后禁用驱动功能 */
    } canopen_ShutdownOption;

    /**
     * @brief 下使能操作
     *
     */
    typedef enum
    {
        canopen_DisableOperationOption_Disable_Drive_Function = 0,       /**< 禁用驱动功能 */
        canopen_DisableOperationOption_Slow_Down_With_Slow_Down_Ramp = 1 /**< 使用减速斜坡减速，然后禁用驱动功能 */
    } canopen_DisableOperationOption;

    /**
     * @brief 暂停选项
     *
     */
    typedef enum
    {
        canopen_HaltOption_Disable_Drive = 0,                  /**< 禁用驱动器，电机可自动旋转 */
        canopen_HaltOption_Slow_Down_On_Slow_Down_Ramp = 1,    /**< 在减速斜坡上减速 */
        canopen_HaltOption_Slow_Down_On_Quick_Stop_Ramp = 2,   /**< 在急停坡道上减速 */
        canopen_HaltOption_Slow_Down_On_the_Current_Limit = 3, /**< 在电流限制下减速 */
        canopen_HaltOption_Slow_Down_On_the_Voltag_Limit = 4   /**< 在电压限制下减速 */
    } canopen_HaltOption;

    /**
     * @brief 故障处理选项
     *
     */
    typedef enum
    {
        canopen_FaultReactionOption_Disable_drive_function = 0,       /**< 禁用驱动器，电机可自由旋转 */
        canopen_FaultReactionOption_Slow_down_on_slow_down_ramp = 1,  /**< 在减速斜坡上减速 */
        canopen_FaultReactionOption_Slow_down_on_quick_stop_ramp = 2, /**< 在急停坡道上减速 */
        canopen_FaultReactionOption_Slow_down_on_current_limit = 3,   /**< 在电流限制下减速 */
        canopen_FaultReactionOption_Slow_down_on_voltage_limit = 4    /**< 在电压限制下减速 */
    } canopen_FaultReactionOption;

    /**
     * @brief 操作模式
     *
     */
    typedef enum
    {
        canopen_OperateMode_AutoTuning = -4,
        canopen_OperateMode_INLCalibration = -3,
        canopen_OperateMode_RotorAligning = -2,
        canopen_OperateMode_Reserve = 0,              /**< 保留的 */
        canopen_OperateMode_ProfilePosition = 1,      /**< 轮廓位置模式 */
        canopen_OperateMode_Velocity = 2,             /**< 速度模式 */
        canopen_OperateMode_ProfileVelocity = 3,      /**< 轮廓速度模式 */
        canopen_OperateMode_ProfileTorque = 4,        /**< 轮廓力矩模式 */
        canopen_OperateMode_Homing = 6,               /**< 归航模式 */
        canopen_OperateMode_InterpolatedPosition = 7, /**< 内插位置模式 */
        canopen_OperateMode_CyclicSyncPosition = 8,   /**< 同步位置模式 */
        canopen_OperateMode_CyclicSyncVelocity = 9,   /**< 同步速度模式 */
        canopen_OperateMode_CyclicSyncTorque = 10,    /**< 同步力矩模式 */
        canopen_OperateMode_TorquePositionFixed = 11  /**< 力矩位置混合模式 */
    } canopen_OperateMode;

    /**
     * @brief can数据结构
     *
     */
    typedef struct
    {
        huint32 canId;   /**< can id */
        huint8 rtr;      /**< 0是数据帧，1是远程帧 */
        huint8 extended; /**< 0是标准帧，1是扩展帧 */
        huint8 len;      /**< 数据长度，0~8 */
        huint8 fd;       /**< 是否为canfd，0是经典can,1是canfd(接收有效) */
        huint8 brs;      /**< brs(接收有效) */
        huint8 data[64]; /**< 数据 */
    } canopen_CanMsg;

    /**
     * @brief 发送数据回调函数
     *
     */
    typedef void (*canopen_SendDataCallBack)(huint8 devIndex, const canopen_CanMsg *msg);

    /**
     * @brief 接收数据回调函数
     *
     */
    typedef void (*canopen_ReceiveDataCallBack)(huint8 devIndex, const canopen_CanMsg *msg);

    /**
     * @brief 设置发送数据回调函数
     *
     * @param callFunc 回调函数地址
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setSendDataCallBack(canopen_SendDataCallBack callFunc);

    /**
     * @brief 设置接收数据回调函数
     *
     * @param callFunc 回调函数地址
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setReceiveDataCallBack(canopen_ReceiveDataCallBack callFunc);

    /**
     * @brief 配置can名称到索引的映射表
     *
     * @param devIndexs  设备索引列表
     * @param names 设备名称列表
     * @param size 映射表数量
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_configureCanNameMapping(unsigned *devIndexs, char **canNames, unsigned size);

    /**
     * @brief 初始化dll，在调用所有函数前，必须先调用该函数进行初始化，该函数会打开设备。
         【注意】控制多个设备时可多次调用，多设备控制时共享一个主站，所以即使不同的通讯设备上，电机id也不能重复
     *
     * @param devType 设备类型，参见canopen_DeviceType
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param baudrate 波特率
     * @param isCanFD 是否启用canfd
     * @param dbaudrate 波特率
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_initDLL(canopen_DeviceType devType, huint8 devIndex, canopen_Baudrate baudrate, bool isCanFD = false, canopen_DBaudrate dbaudrate = canopen_DBaudrate::canopen_DBaudrate_5000);

    /**
     * @brief 关闭设备，释放资源，设备打开成功后需要在适当时机释放资源
        如果存在多个设备，程序退出前，每个设备都需调用一次释放资源
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @return EXTERNFUNC
     */
    EXTERNFUNC int canopen_freeDLL(huint8 devIndex);

    /**
     * @brief 读从节点状态
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param state 保存读取的从节点的节点状态
     * @param timeout 最大等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getNodeState(huint8 devIndex, huint8 id, canopen_NodeState *state, huint32 timeout = 100);

    /**
     * @brief 设置本地节点状态
     *
     * @param state 节点状态
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalNodeState(canopen_NodeState state);

    /**
     * @brief 设置从节点状态
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param state 节点状态
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setNodeState(huint8 devIndex, huint8 id, canopen_NMTState state);

    /**
     * @brief 读主站字典
     *
     * @param index 主索引
     * @param subIndex 子索引
     * @param dataType 数据类型
     * @param readData 保存读取的数据
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_readLocalDirectory(huint16 index, huint8 subIndex, canopen_DataType dataType, void *readData);

    /**
     * @brief 读从站字典
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param index 主索引
     * @param subIndex 子索引
     * @param dataType 数据类型
     * @param readData 保存读取的数据
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_readDirectory(huint8 devIndex, huint8 id, huint16 index, huint8 subIndex, canopen_DataType dataType, void *readData, huint32 timeout = 100);

    /**
     * @brief 写主站字典
     *
     * @param index 主索引
     * @param subIndex 子索引
     * @param dataType 数据类型
     * @param writeData 写入的数据
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_writeLocalDirectory(huint16 index, huint8 subIndex, canopen_DataType dataType, void *writeData);

    /**
     * @brief 写从站字典
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param index 主索引
     * @param subIndex 子索引
     * @param dataType 数据类型
     * @param writeData 写入的数据
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_writeDirectory(huint8 devIndex, huint8 id, huint16 index, huint8 subIndex, canopen_DataType dataType, void *writeData, huint32 timeout = 100);

    /**
     * @brief 发送原始can数据
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param cobId can帧id
     * @param data 发送的can数据
     * @param len 数据长度
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_writeCanData(huint8 devIndex, huint16 cobId, const huint8 *const data, huint8 len);

    /**
     * @brief 发送原始can数据
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param canMsg can帧
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_writeCanMsg(huint8 devIndex, const canopen_CanMsg *canMsg);

    /**
     * @brief 读本地字典0x1005-0x0
     *
     * @param cobId 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalSyncCOBID(huint32 *cobId);

    /**
     * @brief 读本地字典0x1005-0x0
     *
     * @param cobId 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalSyncCOBID(huint32 cobId);

    /**
     * @brief 读本地字典0x1006-0x0
     *
     * @param cycle 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalSyncCycle(huint32 *cycle);

    /**
     * @brief 写本地字典0x1006-0x0
     *
     * @param cycle
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalSyncCycle(huint32 cycle);

    /**
     * @brief 读本地字典0x1007-0x0
     *
     * @param sWindow 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalSyncWindow(huint32 *sWindow);

    /**
     * @brief 写本地字典0x1007-0x0
     *
     * @param sWindow 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalSyncWindow(huint32 sWindow);

    /**
     * @brief 读本地字典[0x1200+sdoServerIndex]-0x0
     *
     * @param sdoServerIndex sdo索引，为0时主索引为0x1200，为1时主索引为0x1201，以此类推
     * @param num 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalServerSDONumberOfEntries(huint16 sdoServerIndex, huint8 *num);

    /**
     * @brief 写本地字典[0x1200+sdoServerIndex]-0x0
     *
     * @param sdoServerIndex sdo索引，为0时主索引为0x1200，为1时主索引为0x1201，以此类推
     * @param num 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalServerSDONumberOfEntries(huint16 sdoServerIndex, huint8 num);

    /**
     * @brief 读本地字典[0x1200+sdoServerIndex]-0x1
     *
     * @param sdoServerIndex sdo索引，为0时主索引为0x1200，为1时主索引为0x1201，以此类推
     * @param cobId 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalServerSDOCobIdClientToServer(huint16 sdoServerIndex, huint32 *cobId);

    /**
     * @brief 写本地字典[0x1200+sdoServerIndex]-0x1
     *
     * @param sdoServerIndex sdo索引，为0时主索引为0x1200，为1时主索引为0x1201，以此类推
     * @param cobId 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalServerSDOCobIdClientToServer(huint16 sdoServerIndex, huint32 cobId);

    /**
     * @brief 读本地字典[0x1200+sdoServerIndex]-0x2
     *
     * @param sdoServerIndex sdo索引，为0时主索引为0x1200，为1时主索引为0x1201，以此类推
     * @param cobId 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalServerSDOCobIdServerToClient(huint16 sdoServerIndex, huint32 *cobId);

    /**
     * @brief 写本地字典[0x1200+sdoServerIndex]-0x2
     *
     * @param sdoServerIndex sdo索引，为0时主索引为0x1200，为1时主索引为0x1201，以此类推
     * @param cobId 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalServerSDOCobIdServerToClient(huint16 sdoServerIndex, huint32 cobId);

    /**
     * @brief 读本地字典[0x1200+sdoServerIndex]-0x3
     *
     * @param sdoServerIndex sdo索引，为0时主索引为0x1200，为1时主索引为0x1201，以此类推
     * @param nodeId 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalServerSDONodeIdOfClient(huint16 sdoServerIndex, huint8 *nodeId);

    /**
     * @brief 写本地字典[0x1200+sdoServerIndex]-0x3
     *
     * @param sdoServerIndex sdo索引，为0时主索引为0x1200，为1时主索引为0x1201，以此类推
     * @param nodeId 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalServerSDONodeIdOfClient(huint16 sdoServerIndex, huint8 nodeId);

    /**
     * @brief 读本地字典[0x1280+sdoClientIndex]-0x0
     *
     * @param sdoClientIndex sdo索引，为0时主索引为0x1280，为1时主索引为0x1281，以此类推
     * @param number 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalClientSDONumberOfEntries(huint16 sdoClientIndex, huint8 *number);

    /**
     * @brief 写本地字典[0x1280+sdoClientIndex]-0x0
     *
     * @param sdoClientIndex sdo索引，为0时主索引为0x1280，为1时主索引为0x1281，以此类推
     * @param number 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalClientSDONumberOfEntries(huint16 sdoClientIndex, huint8 number);

    /**
     * @brief 读本地字典[0x1280+sdoClientIndex]-0x1
     *
     * @param sdoClientIndex sdo索引，为0时主索引为0x1280，为1时主索引为0x1281，以此类推
     * @param cobId 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalClientSDOCobIdClientToServer(huint16 sdoClientIndex, huint32 *cobId);

    /**
     * @brief 写本地字典[0x1280+sdoClientIndex]-0x1
     *
     * @param sdoClientIndex sdo索引，为0时主索引为0x1280，为1时主索引为0x1281，以此类推
     * @param cobId 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalClientSDOCobIdClientToServer(huint16 sdoClientIndex, huint32 cobId);

    /**
     * @brief 读本地字典[0x1280+sdoClientIndex]-0x2
     *
     * @param sdoClientIndex sdo索引，为0时主索引为0x1280，为1时主索引为0x1281，以此类推
     * @param cobId 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalClientSDOCobIdServerToClient(huint16 sdoClientIndex, huint32 *cobId);

    /**
     * @brief 写本地字典[0x1280+sdoClientIndex]-0x2
     *
     * @param sdoClientIndex sdo索引，为0时主索引为0x1280，为1时主索引为0x1281，以此类推
     * @param cobId 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalClientSDOCobIdServerToClient(huint16 sdoClientIndex, huint32 cobId);

    /**
     * @brief 读本地字典[0x1280+sdoClientIndex]-0x3
     *
     * @param sdoClientIndex sdo索引，为0时主索引为0x1280，为1时主索引为0x1281，以此类推
     * @param nodeId 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalClientSDONodeIdOfSDOServer(huint16 sdoClientIndex, huint8 *nodeId);

    /**
     * @brief 写本地字典[0x1280+sdoClientIndex]-0x3
     *
     * @param sdoClientIndex sdo索引，为0时主索引为0x1280，为1时主索引为0x1281，以此类推
     * @param nodeId 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalClientSDONodeIdOfSDOServer(huint16 sdoClientIndex, huint8 nodeId);

    /**
     * @brief 读本地字典[0x1400+pdoIndex]-0x0
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param count 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalRPDOMaxParasCount(huint16 pdoIndex, huint8 *count);

    /**
     * @brief 写本地字典[0x1400+pdoIndex]-0x0
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param count 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalRPDOMaxParasCount(huint16 pdoIndex, huint8 count);

    /**
     * @brief 读本地字典[0x1400+pdoIndex]-0x1
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param cobId 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalRPDOCobId(huint16 pdoIndex, huint32 *cobId);

    /**
     * @brief 写本地字典[0x1400+pdoIndex]-0x1
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param cobId 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalRPDOCobId(huint16 pdoIndex, huint32 cobId);

    /**
     * @brief 读本地字典[0x1400+pdoIndex]-0x2
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param type 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalRPDOTransmitType(huint16 pdoIndex, huint8 *type);

    /**
     * @brief 写本地字典[0x1400+pdoIndex]-0x2
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param type 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalRPDOTransmitType(huint16 pdoIndex, huint8 type);

    /**
     * @brief 读本地字典[0x1400+pdoIndex]-0x3
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param time 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalRPDOInhibitTime(huint16 pdoIndex, huint16 *time);

    /**
     * @brief 写本地字典[0x1400+pdoIndex]-0x3
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param time 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalRPDOInhibitTime(huint16 pdoIndex, huint16 time);

    /**
     * @brief 读本地字典[0x1400+pdoIndex]-0x5
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param timer 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalRPDOEventTimer(huint16 pdoIndex, huint16 *timer);

    /**
     * @brief 写本地字典[0x1400+pdoIndex]-0x5
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param timer 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalRPDOEventTimer(huint16 pdoIndex, huint16 timer);

    /**
     * @brief 读本地字典[0x1400+pdoIndex]-0x6
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param value 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalRPDOSYNCStartValue(huint16 pdoIndex, huint8 *value);

    /**
     * @brief 写本地字典[0x1400+pdoIndex]-0x6
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1400，为1时主索引为0x1401，以此类推
     * @param value 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalRPDOSYNCStartValue(huint16 pdoIndex, huint8 value);

    /**
     * @brief 读本地字典[0x1600+pdoIndex]-0x0
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1600，为1时主索引为0x1601，以此类推
     * @param count 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalRPDOMaxMappedCount(huint16 pdoIndex, huint8 *count);

    /**
     * @brief 写本地字典[0x1600+pdoIndex]-0x0
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1600，为1时主索引为0x1601，以此类推
     * @param count 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalRPDOMaxMappedCount(huint16 pdoIndex, huint8 count);

    /**
     * @brief 读本地字典[0x1600+pdoIndex]-[0x1+mapIndex]
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1600，为1时主索引为0x1601，以此类推
     * @param mapIndex pdo映射索引，为0时子索引为0x1，1时子索引为0x2，以此类推
     * @param value 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalRPDOMapped(huint16 pdoIndex, huint8 mapIndex, huint32 *value);

    /**
     * @brief 写本地字典[0x1600+pdoIndex]-[0x1+mapIndex]
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1600，为1时主索引为0x1601，以此类推
     * @param mapIndex pdo映射索引，为0时子索引为0x1，1时子索引为0x2，以此类推
     * @param value 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalRPDOMapped(huint16 pdoIndex, huint8 mapIndex, huint32 value);

    /**
     * @brief 读本地字典[0x1800+pdoIndex]-0x0
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param count 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalTPDOMaxParasCount(huint16 pdoIndex, huint8 *count);

    /**
     * @brief 写本地字典[0x1800+pdoIndex]-0x0
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param count 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalTPDOMaxParasCount(huint16 pdoIndex, huint8 count);

    /**
     * @brief 读本地字典[0x1800+pdoIndex]-0x1
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param cobId 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalTPDOCobId(huint16 pdoIndex, huint32 *cobId);

    /**
     * @brief 写本地字典[0x1800+pdoIndex]-0x1
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param cobId 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalTPDOCobId(huint16 pdoIndex, huint32 cobId);

    /**
     * @brief 读本地字典[0x1800+pdoIndex]-0x2
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param type 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalTPDOTransmitType(huint16 pdoIndex, huint8 *type);

    /**
     * @brief 写本地字典[0x1800+pdoIndex]-0x2
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param type 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalTPDOTransmitType(huint16 pdoIndex, huint8 type);

    /**
     * @brief 读本地字典[0x1800+pdoIndex]-0x3
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param time 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalTPDOInhibitTime(huint16 pdoIndex, huint16 *time);

    /**
     * @brief 写本地字典[0x1800+pdoIndex]-0x3
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param time 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalTPDOInhibitTime(huint16 pdoIndex, huint16 time);

    /**
     * @brief 读本地字典[0x1800+pdoIndex]-0x5
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param timer 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalTPDOEventTimer(huint16 pdoIndex, huint16 *timer);

    /**
     * @brief 写本地字典[0x1800+pdoIndex]-0x5
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param timer 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalTPDOEventTimer(huint16 pdoIndex, huint16 timer);

    /**
     * @brief 读本地字典[0x1800+pdoIndex]-0x6
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param value 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalTPDOSYNCStartValue(huint16 pdoIndex, huint8 *value);

    /**
     * @brief 写本地字典[0x1800+pdoIndex]-0x6
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1800，为1时主索引为0x1801，以此类推
     * @param value 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalTPDOSYNCStartValue(huint16 pdoIndex, huint8 value);

    /**
     * @brief 读本地字典[0x1A00+pdoIndex]-0x0
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1A00，为1时主索引为0x1A01，以此类推
     * @param count 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalTPDOMaxMappedCount(huint16 pdoIndex, huint8 *count);

    /**
     * @brief 写本地字典[0x1A00+pdoIndex]-0x0
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1A00，为1时主索引为0x1A01，以此类推
     * @param count 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalTPDOMaxMappedCount(huint16 pdoIndex, huint8 count);

    /**
     * @brief 读本地字典[0x1A00+pdoIndex]-[0x1+mapIndex]
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1A00，为1时主索引为0x1A01，以此类推
     * @param mapIndex pdo映射索引，为0时子索引为0x1，为1时子索引为0x2
     * @param value 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalTPDOMapped(huint16 pdoIndex, huint8 mapIndex, huint32 *value);

    /**
     * @brief 写本地字典[0x1A00+pdoIndex]-[0x1+mapIndex]
     *
     * @param pdoIndex pdo索引，为0时主索引为0x1A00，为1时主索引为0x1A01，以此类推
     * @param mapIndex pdo映射索引，为0时子索引为0x1，为1时子索引为0x2
     * @param value 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalTPDOMapped(huint16 pdoIndex, huint8 mapIndex, huint32 value);

    /**
     * @brief 读本地字典0x5000+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param pos 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalMutiMotorPos(huint16 motorIndex, hint32 *pos);

    /**
     * @brief 读本地字典0x5001+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param vel 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalMutiMotorVel(huint16 motorIndex, hint32 *vel);

    /**
     * @brief 读本地字典0x5002+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param tor 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalMutiMotorTorque(huint16 motorIndex, hint16 *tor);

    /**
     * @brief 写本地字典0x5003+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param pos 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalMutiMotorSetPos(huint16 motorIndex, hint32 pos);

    /**
     * @brief 写本地字典0x5004+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param vel 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalMutiMotorSetVel(huint16 motorIndex, hint32 vel);

    /**
     * @brief 写本地字典0x5005+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param torque 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalMutiMotorSetTorque(huint16 motorIndex, hint16 torque);

    /**
     * @brief 读本地字典0x5006+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param status 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalMutiMotorStatusWord(huint16 motorIndex, huint16 *status);

    /**
     * @brief 读本地字典0x5007+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param error 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalMutiMotorErrorCode(huint16 motorIndex, huint16 *error);

    /**
     * @brief 读本地字典0x5008+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param pos 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalMitMutiMotorGetPos(huint16 motorIndex, hreal32 *pos);

    /**
     * @brief 写本地字典0x5008+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param pos 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalMitMutiMotorGetPos(huint16 motorIndex, hreal32 pos);

    /**
     * @brief 读本地字典0x5009+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param vel 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalMitMutiMotorGetVel(huint16 motorIndex, hreal32 *vel);

    /**
     * @brief 写本地字典0x5009+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param vel 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalMitMutiMotorGetVel(huint16 motorIndex, hreal32 vel);

    /**
     * @brief 读本地字典0x500A+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param tor 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalMitMutiMotorGetTor(huint16 motorIndex, hreal32 *tor);

    /**
     * @brief 写本地字典0x500A+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param tor 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalMitMutiMotorGetTor(huint16 motorIndex, hreal32 tor);

    /**
     * @brief 读本地字典0x500B+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param pos 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalMitMutiMotorSetPos(huint16 motorIndex, hreal32 *pos);

    /**
     * @brief 写本地字典0x500B+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param pos 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalMitMutiMotorSetPos(huint16 motorIndex, hreal32 pos);

    /**
     * @brief 读本地字典0x500C+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param vel 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalMitMutiMotorSetVel(huint16 motorIndex, hreal32 *vel);

    /**
     * @brief 写本地字典0x500C+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param vel 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalMitMutiMotorSetVel(huint16 motorIndex, hreal32 vel);

    /**
     * @brief 读本地字典0x500D+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param tor 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalMitMutiMotorSetTor(huint16 motorIndex, hreal32 *tor);

    /**
     * @brief 写本地字典0x500D+[0x1+motorIndex]
     *
     * @param motorIndex 电机索引，为0时子索引为0x1,为1时子索引为0x2，以此类推
     * @param tor 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalMitMutiMotorSetTor(huint16 motorIndex, hreal32 tor);

    /**
     * @brief 读本地字典0x603F-0x0
     *
     * @param err 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalServoErrorCode(huint16 *err);

    /**
     * @brief 读本地字典0x6040-0x0
     *
     * @param word 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalControlword(huint16 *word);

    /**
     * @brief 写本地字典0x6040-0x0
     *
     * @param word 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalControlword(huint16 word);

    /**
     * @brief 写本地字典0x6041-0x0
     *
     * @param word 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalStatusWord(huint16 *word);

    /**
     * @brief 读本地字典0x6064-0x0
     *
     * @param pos 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalActualPos(hint32 *pos);

    /**
     * @brief 读本地字典0x606c-0x0
     *
     * @param velocity 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalActualVelocity(hint32 *velocity);

    /**
     * @brief 读本地字典0x6071-0x0
     *
     * @param torque 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalTargetTorque(hint16 *torque);

    /**
     * @brief 写本地字典0x6071-0x0
     *
     * @param torque 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalTargetTorque(hint16 torque);

    /**
     * @brief 读本地字典0x6077-0x0
     *
     * @param torque 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalActualTorque(hint16 *torque);

    /**
     * @brief 读本地字典0x6079-0x0
     *
     * @param voltage 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalDCLinkCircuitVoltage(huint32 *voltage);

    /**
     * @brief 读本地字典0x607A-0x0
     *
     * @param pos 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalTargetPos(hint32 *pos);

    /**
     * @brief 写本地字典0x607A-0x0
     *
     * @param pos 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalTargetPos(hint32 pos);

    /**
     * @brief 读本地字典0x60C1-0x1
     *
     * @param value 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalInterpolationDataRecord(hint32 *value);

    /**
     * @brief 写本地字典0x60C1-0x1
     *
     * @param value 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalInterpolationDataRecord(hint32 value);

    /**
     * @brief 读本地字典0x60c2-0x1
     *
     * @param value 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalInterpolationTimePeriodValue(huint8 *value);

    /**
     * @brief 写本地字典0x60c2-0x1
     *
     * @param value 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalInterpolationTimePeriodValue(huint8 value);

    /**
     * @brief 读本地字典0x60FF-0x0
     *
     * @param vel 存放读取的值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLocalTargetVelocity(hint32 *vel);

    /**
     * @brief 写本地字典0x60FF-0x0
     *
     * @param vel 写入值
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLocalTargetVelocity(hint32 vel);

    /**
     * @brief 读从站字典0x1000-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param deviceType 保存读取的设备类型
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getDeviceType(huint8 devIndex, huint8 id, huint32 *deviceType, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1001-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param errReg 保存读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getErrorRegister(huint8 devIndex, huint8 id, huint8 *errReg, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1003-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param number 保存读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getErrorFieldNumber(huint8 devIndex, huint8 id, huint8 *number, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x1003-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param number 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setErrorFieldNumber(huint8 devIndex, huint8 id, huint8 number, huint32 timeout = 100); // 0x1003-0

    /**
     * @brief 读从站字典0x1003-subIndex
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param subIndex 字典子索引(取值范围0x01~0x7f)
     * @param err 保存读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getErrorField(huint8 devIndex, huint8 id, huint8 subIndex, huint32 *err, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1005-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param cobid 保存读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getSyncCobid(huint8 devIndex, huint8 id, huint32 *cobid, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x1005-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param cobid 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setSyncCobid(huint8 devIndex, huint8 id, huint32 cobid, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1006-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param syncCycle 保存读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getSyncCycle(huint8 devIndex, huint8 id, huint32 *syncCycle, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x1006-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param syncCycle 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setSyncCycle(huint8 devIndex, huint8 id, huint32 syncCycle, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1007-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param syncWindow 保存读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getSyncWindow(huint8 devIndex, huint8 id, huint32 *syncWindow, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x1007-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param syncWindow 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setSyncWindow(huint8 devIndex, huint8 id, huint32 syncWindow, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1008-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param devName 保存读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getDeviceName(huint8 devIndex, huint8 id, char *devName, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1009-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param version 保存读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getHardwareVersion(huint8 devIndex, huint8 id, char *version, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x100A-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param version 保存读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getSoftwareVersion(huint8 devIndex, huint8 id, char *version, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x100C-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param time 保存读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getGuardTime(huint8 devIndex, huint8 id, huint16 *time, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x100C-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param time 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setGuardTime(huint8 devIndex, huint8 id, huint16 time, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x100D-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param factor 保存读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getLifeTimeFactor(huint8 devIndex, huint8 id, huint8 *factor, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x100D-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param factor 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setLifeTimeFactor(huint8 devIndex, huint8 id, huint8 factor, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1010-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param number 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getStoreParametersNumber(huint8 devIndex, huint8 id, huint8 *number, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1010-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param value 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getStoreParameters(huint8 devIndex, huint8 id, huint32 *value, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x1010-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param value 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setStoreParameters(huint8 devIndex, huint8 id, huint32 value, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1011-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param number 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getRestoreDefaultParametersNumber(huint8 devIndex, huint8 id, huint8 *number, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1011-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param value 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getRestoreDefaultParameters(huint8 devIndex, huint8 id, huint32 *value, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x1011-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param value 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setRestoreDefaultParameters(huint8 devIndex, huint8 id, huint32 value, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1014-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param cobid 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getEmergencyCobid(huint8 devIndex, huint8 id, huint32 *cobid, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x1014-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param cobid 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setEmergencyCobid(huint8 devIndex, huint8 id, huint32 cobid, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1015-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param time 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getEmergencyInhibitTime(huint8 devIndex, huint8 id, huint16 *time, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x1015-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param time 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setEmergencyInhibitTime(huint8 devIndex, huint8 id, huint16 time, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1016-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param number 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getHearbeatConsumerTimeParasNum(huint8 devIndex, huint8 id, huint8 *number, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1016-subIndex
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param subIndex 子索引
     * @param time 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getHearbeatConsumerTime(huint8 devIndex, huint8 id, huint8 subIndex, huint32 *time, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x1016-subIndex
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param subIndex 子索引
     * @param time 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setHearbeatConsumerTime(huint8 devIndex, huint8 id, huint8 subIndex, huint32 time, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1017-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param time 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getProducerHeartbeatTime(huint8 devIndex, huint8 id, huint16 *time, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x1017-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param time 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setProducerHeartbeatTime(huint8 devIndex, huint8 id, huint16 time, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1018-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param number 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getIdentityObjectNumber(huint8 devIndex, huint8 id, huint8 *number, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1018-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param vId 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getVendorID(huint8 devIndex, huint8 id, huint32 *vId, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1018-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pCode 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getProductCode(huint8 devIndex, huint8 id, huint32 *pCode, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1018-0x3
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param revisionNum 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getIdentityObjectRevisionNumber(huint8 devIndex, huint8 id, huint32 *revisionNum, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1018-0x4
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param serialNum 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getSerialNumber(huint8 devIndex, huint8 id, huint32 *serialNum, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x1019-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param counter 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getSyncCounter(huint8 devIndex, huint8 id, huint8 *counter, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x1019-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param counter 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setSyncCounter(huint8 devIndex, huint8 id, huint8 counter, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1200+sdoServerIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoServerIndex sdo索引，设为0代表从站字典主索引0x1200，设为1代表从站字典主索引0x1201,以此类推
     * @param num 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getServerSDONumberOfEntries(huint8 devIndex, huint8 id, huint16 sdoServerIndex, huint8 *num, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1200+sdoServerIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoServerIndex sdo索引，设为0代表从站字典主索引0x1200，设为1代表从站字典主索引0x1201,以此类推
     * @param num 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setServerSDONumberOfEntries(huint8 devIndex, huint8 id, huint16 sdoServerIndex, huint8 num, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1200+sdoServerIndex]-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoServerIndex sdo索引，设为0代表从站字典主索引0x1200，设为1代表从站字典主索引0x1201,以此类推
     * @param cobId 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getServerSDOCobIdClientToServer(huint8 devIndex, huint8 id, huint16 sdoServerIndex, huint32 *cobId, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1200+sdoServerIndex]-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoServerIndex sdo索引，设为0代表从站字典主索引0x1200，设为1代表从站字典主索引0x1201,以此类推
     * @param cobId 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setServerSDOCobIdClientToServer(huint8 devIndex, huint8 id, huint16 sdoServerIndex, huint32 cobId, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1200+sdoServerIndex]-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoServerIndex sdo索引，设为0代表从站字典主索引0x1200，设为1代表从站字典主索引0x1201,以此类推
     * @param cobId 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getServerSDOCobIdServerToClient(huint8 devIndex, huint8 id, huint16 sdoServerIndex, huint32 *cobId, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1200+sdoServerIndex]-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoServerIndex sdo索引，设为0代表从站字典主索引0x1200，设为1代表从站字典主索引0x1201,以此类推
     * @param cobId 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setServerSDOCobIdServerToClient(huint8 devIndex, huint8 id, huint16 sdoServerIndex, huint32 cobId, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1200+sdoServerIndex]-0x3
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoServerIndex sdo索引，设为0代表从站字典主索引0x1200，设为1代表从站字典主索引0x1201,以此类推
     * @param nodeId 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getServerSDONodeIdOfClient(huint8 devIndex, huint8 id, huint16 sdoServerIndex, huint8 *nodeId, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1200+sdoServerIndex]-0x3
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoServerIndex sdo索引，设为0代表从站字典主索引0x1200，设为1代表从站字典主索引0x1201,以此类推
     * @param nodeId 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setServerSDONodeIdOfClient(huint8 devIndex, huint8 id, huint16 sdoServerIndex, huint8 nodeId, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1280+sdoClientIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoClientIndex sdo索引，设为0代表从站字典主索引0x1280，设为1代表从站字典主索引0x1281,以此类推
     * @param number 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getClientSDONumberOfEntries(huint8 devIndex, huint8 id, huint16 sdoClientIndex, huint8 *number, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1280+sdoClientIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoClientIndex sdo索引，设为0代表从站字典主索引0x1280，设为1代表从站字典主索引0x1281,以此类推
     * @param number 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setClientSDONumberOfEntries(huint8 devIndex, huint8 id, huint16 sdoClientIndex, huint8 number, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1280+sdoClientIndex]-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoClientIndex sdo索引，设为0代表从站字典主索引0x1280，设为1代表从站字典主索引0x1281,以此类推
     * @param cobId 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getClientSDOCobIdClientToServer(huint8 devIndex, huint8 id, huint16 sdoClientIndex, huint32 *cobId, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1280+sdoClientIndex]-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoClientIndex sdo索引，设为0代表从站字典主索引0x1280，设为1代表从站字典主索引0x1281,以此类推
     * @param cobId 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setClientSDOCobIdClientToServer(huint8 devIndex, huint8 id, huint16 sdoClientIndex, huint32 cobId, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1280+sdoClientIndex]-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoClientIndex sdo索引，设为0代表从站字典主索引0x1280，设为1代表从站字典主索引0x1281,以此类推
     * @param cobId 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getClientSDOCobIdServerToClient(huint8 devIndex, huint8 id, huint16 sdoClientIndex, huint32 *cobId, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1280+sdoClientIndex]-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoClientIndex sdo索引，设为0代表从站字典主索引0x1280，设为1代表从站字典主索引0x1281,以此类推
     * @param cobId 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setClientSDOCobIdServerToClient(huint8 devIndex, huint8 id, huint16 sdoClientIndex, huint32 cobId, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1280+sdoClientIndex]-0x3
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoClientIndex sdo索引，设为0代表从站字典主索引0x1280，设为1代表从站字典主索引0x1281,以此类推
     * @param nodeId 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getClientSDONodeIdOfSDOServer(huint8 devIndex, huint8 id, huint16 sdoClientIndex, huint8 *nodeId, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1280+sdoClientIndex]-0x3
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param sdoClientIndex sdo索引，设为0代表从站字典主索引0x1280，设为1代表从站字典主索引0x1281,以此类推
     * @param nodeId 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setClientSDONodeIdOfSDOServer(huint8 devIndex, huint8 id, huint16 sdoClientIndex, huint8 nodeId, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1400+pdoIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param count 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getRPDOMaxParasCount(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 *count, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1400+pdoIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param count 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setRPDOMaxParasCount(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 count, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1400+pdoIndex]-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param cobId 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getRPDOCobId(huint8 devIndex, huint8 id, huint16 pdoIndex, huint32 *cobId, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1400+pdoIndex]-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param cobId 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setRPDOCobId(huint8 devIndex, huint8 id, huint16 pdoIndex, huint32 cobId, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1400+pdoIndex]-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param type 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getRPDOTransmitType(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 *type, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1400+pdoIndex]-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param type 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setRPDOTransmitType(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 type, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1400+pdoIndex]-0x3
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param time 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getRPDOInhibitTime(huint8 devIndex, huint8 id, huint16 pdoIndex, huint16 *time, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1400+pdoIndex]-0x3
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param time 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setRPDOInhibitTime(huint8 devIndex, huint8 id, huint16 pdoIndex, huint16 time, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1400+pdoIndex]-0x5
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param timer 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getRPDOEventTimer(huint8 devIndex, huint8 id, huint16 pdoIndex, huint16 *timer, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1400+pdoIndex]-0x5
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param timer 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setRPDOEventTimer(huint8 devIndex, huint8 id, huint16 pdoIndex, huint16 timer, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1400+pdoIndex]-0x6
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param value 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getRPDOSYNCStartValue(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 *value, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1400+pdoIndex]-0x6
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1400，设为1代表从站字典主索引0x1401,以此类推
     * @param value 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setRPDOSYNCStartValue(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 value, huint32 timeout = 100); // 1400-6

    /**
     * @brief 读从站字典[0x1600+pdoIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1600，设为1代表从站字典主索引0x1601,以此类推
     * @param count 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getRPDOMaxMappedCount(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 *count, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1600+pdoIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1600，设为1代表从站字典主索引0x1601,以此类推
     * @param count 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setRPDOMaxMappedCount(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 count, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1600+pdoIndex]-[0x1+mapIndex]
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1600，设为1代表从站字典主索引0x1601,以此类推
     * @param mapIndex 映射地址索引，设为0代表从站字典子索引0x1, 设为1代表子索引0x2,以此类推
     * @param value 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getRPDOMapped(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 mapIndex, huint32 *value, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1600+pdoIndex]-[0x1+mapIndex]
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1600，设为1代表从站字典主索引0x1601,以此类推
     * @param mapIndex 映射地址索引，设为0代表从站字典子索引0x1, 设为1代表子索引0x2,以此类推
     * @param value 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setRPDOMapped(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 mapIndex, huint32 value, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1800+pdoIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param count 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTPDOMaxParasCount(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 *count, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1800+pdoIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param count 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTPDOMaxParasCount(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 count, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1800+pdoIndex]-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param cobId 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTPDOCobId(huint8 devIndex, huint8 id, huint16 pdoIndex, huint32 *cobId, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1800+pdoIndex]-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param cobId 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTPDOCobId(huint8 devIndex, huint8 id, huint16 pdoIndex, huint32 cobId, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1800+pdoIndex]-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param type 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTPDOTransmitType(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 *type, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1800+pdoIndex]-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param type 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTPDOTransmitType(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 type, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1800+pdoIndex]-0x3
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param time 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTPDOInhibitTime(huint8 devIndex, huint8 id, huint16 pdoIndex, huint16 *time, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1800+pdoIndex]-0x3
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param time 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTPDOInhibitTime(huint8 devIndex, huint8 id, huint16 pdoIndex, huint16 time, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1800+pdoIndex]-0x5
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param timer 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTPDOEventTimer(huint8 devIndex, huint8 id, huint16 pdoIndex, huint16 *timer, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1800+pdoIndex]-0x5
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param timer 写入值
     * @param timeout 等待确认时间，单位
     */
    EXTERNFUNC int canopen_setTPDOEventTimer(huint8 devIndex, huint8 id, huint16 pdoIndex, huint16 timer, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1800+pdoIndex]-0x6
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param value 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTPDOSYNCStartValue(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 *value, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1800+pdoIndex]-0x6
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1800，设为1代表从站字典主索引0x1801,以此类推
     * @param value 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTPDOSYNCStartValue(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 value, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1A00+pdoIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1A00，设为1代表从站字典主索引0x1A01,以此类推
     * @param count 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTPDOMaxMappedCount(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 *count, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1A00+pdoIndex]-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1a00，设为1代表从站字典主索引0x1a01,以此类推
     * @param count 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTPDOMaxMappedCount(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 count, huint32 timeout = 100);

    /**
     * @brief 读从站字典[0x1A00+pdoIndex]-[0x1+mapIndex]
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1A00，设为1代表从站字典主索引0x1A01,以此类推
     * @param mapIndex 映射索引，设为0代表从站字典子索引0x1,设为1代表从站字典子索引0x2,以此类推
     * @param value 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTPDOMapped(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 mapIndex, huint32 *value, huint32 timeout = 100);

    /**
     * @brief 写从站字典[0x1A00+pdoIndex]-[0x1+mapIndex]
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pdoIndex pdo索引，设为0代表从站字典主索引0x1A00，设为1代表从站字典主索引0x1A01,以此类推
     * @param mapIndex 映射索引，设为0代表从站字典子索引0x1,设为1代表从站字典子索引0x2,以此类推
     * @param value 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTPDOMapped(huint8 devIndex, huint8 id, huint16 pdoIndex, huint8 mapIndex, huint32 value, huint32 timeout = 100); // 1A00-1

    /**
     * @brief 读从站字典0x603F-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param err 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getServoErrorCode(huint8 devIndex, huint8 id, huint16 *err, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6040-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param word 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getControlword(huint8 devIndex, huint8 id, huint16 *word, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6040-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param word 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setControlword(huint8 devIndex, huint8 id, huint16 word, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6041-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param word 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getStatusWord(huint8 devIndex, huint8 id, huint16 *word, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x605A-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param option 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getQuickStopOption(huint8 devIndex, huint8 id, canopen_QuickStopOption *option, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x605A-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param option 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setQuickStopOption(huint8 devIndex, huint8 id, canopen_QuickStopOption option, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x605B-0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param code 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getShutdownOptionCode(huint8 devIndex, huint8 id, canopen_ShutdownOption *code, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x605B-0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param code 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setShutdownOptionCode(huint8 devIndex, huint8 id, canopen_ShutdownOption code, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x605C-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param code 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getDisableOperationOptionCode(huint8 devIndex, huint8 id, canopen_DisableOperationOption *code, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x605C-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param code 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setDisableOperationOptionCode(huint8 devIndex, huint8 id, canopen_DisableOperationOption code, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x605D-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param option 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getHaltOption(huint8 devIndex, huint8 id, canopen_HaltOption *option, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x605D-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param option 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setHaltOption(huint8 devIndex, huint8 id, canopen_HaltOption option, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x605E-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param option 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getFaultReactionOption(huint8 devIndex, huint8 id, canopen_FaultReactionOption *option, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x605E-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param option 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setFaultReactionOption(huint8 devIndex, huint8 id, canopen_FaultReactionOption option, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6060-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param mode 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getOperateMode(huint8 devIndex, huint8 id, canopen_OperateMode *mode, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6060-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param mode 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setOperateMode(huint8 devIndex, huint8 id, canopen_OperateMode mode, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6061-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param mode 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getDisplayOperateMode(huint8 devIndex, huint8 id, canopen_OperateMode *mode, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6062-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pos 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getDemandPos(huint8 devIndex, huint8 id, hint32 *pos, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6062-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pos 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setDemandPos(huint8 devIndex, huint8 id, hint32 pos, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6064-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pos 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getActualPos(huint8 devIndex, huint8 id, hint32 *pos, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6065-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param eWindow 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getFollowingErrorWindow(huint8 devIndex, huint8 id, huint32 *eWindow, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6065-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param eWindow 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setFollowingErrorWindow(huint8 devIndex, huint8 id, huint32 eWindow, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6067-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pWindow 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getPositionWindow(huint8 devIndex, huint8 id, huint32 *pWindow, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6067-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pWindow 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setPositionWindow(huint8 devIndex, huint8 id, huint32 pWindow, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6068-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pWindowTime 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getPositionWindowTime(huint8 devIndex, huint8 id, huint16 *pWindowTime, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6068-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pWindowTime 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setPositionWindowTime(huint8 devIndex, huint8 id, huint16 pWindowTime, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x606B-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param dVel 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getDemandVelocity(huint8 devIndex, huint8 id, hint32 *dVel, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x606B-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param dvel 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setDemandVelocity(huint8 devIndex, huint8 id, hint32 dvel, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x606C-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param vel 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getActualVelocity(huint8 devIndex, huint8 id, hint32 *vel, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x606D-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param vWindow 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getVelocityWindow(huint8 devIndex, huint8 id, huint16 *vWindow, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x606D-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param vWindow 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setVelocityWindow(huint8 devIndex, huint8 id, huint16 vWindow, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x606E-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param wTime 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getVelocityWindowTime(huint8 devIndex, huint8 id, huint16 *wTime, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x606E-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param wTime 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setVelocityWindowTime(huint8 devIndex, huint8 id, huint16 wTime, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x606F-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param thres 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getVelocityThreshold(huint8 devIndex, huint8 id, huint16 *thres, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x606F-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param thres 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setVelocityThreshold(huint8 devIndex, huint8 id, huint16 thres, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6070-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param tTime 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getVelocityThresholdTime(huint8 devIndex, huint8 id, huint16 *tTime, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6070-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param tTime 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setVelocityThresholdTime(huint8 devIndex, huint8 id, huint16 tTime, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6071-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param torque 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTargetTorque(huint8 devIndex, huint8 id, hint16 *torque, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6071-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param torque 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTargetTorque(huint8 devIndex, huint8 id, hint16 torque, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6072-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param torque 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTorqueLimit(huint8 devIndex, huint8 id, hint16 *torque, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6072-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param torque 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTorqueLimit(huint8 devIndex, huint8 id, hint16 torque, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6074-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param torque 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getDemandTorque(huint8 devIndex, huint8 id, hint16 *torque, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6074-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param torque 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setDemandTorque(huint8 devIndex, huint8 id, hint16 torque, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6075-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param current 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getRatedCurrent(huint8 devIndex, huint8 id, huint32 *current, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6075-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param current 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setRatedCurrent(huint8 devIndex, huint8 id, huint32 current, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6076-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param torque 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getMotorRatedTorque(huint8 devIndex, huint8 id, huint32 *torque, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6076-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param torque 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setMotorRatedTorque(huint8 devIndex, huint8 id, huint32 torque, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6077-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param torque 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getActualTorque(huint8 devIndex, huint8 id, hint16 *torque, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6078-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param current 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getActualCurrent(huint8 devIndex, huint8 id, hint16 *current, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6079-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param voltage 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getDCLinkCircuitVoltage(huint8 devIndex, huint8 id, huint32 *voltage, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6079-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param voltage 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setDCLinkCircuitVoltage(huint8 devIndex, huint8 id, huint32 voltage, huint32 timeout = 100);

    /**
     * @brief 0x607A-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pos 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTargetPos(huint8 devIndex, huint8 id, hint32 *pos, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x607A-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pos 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTargetPos(huint8 devIndex, huint8 id, hint32 pos, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x607C-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param offSet 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getHomeOffset(huint8 devIndex, huint8 id, hint32 *offSet, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x607C-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param offSet 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setHomeOffset(huint8 devIndex, huint8 id, hint32 offSet, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x607D-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pos 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getSoftwareMinimumPosition(huint8 devIndex, huint8 id, hint32 *pos, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x607D-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pos 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setSoftwareMinimumPosition(huint8 devIndex, huint8 id, hint32 pos, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x607D-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pos 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getSoftwareMaxmumPosition(huint8 devIndex, huint8 id, hint32 *pos, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x607D-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param pos 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setSoftwareMaxmumPosition(huint8 devIndex, huint8 id, hint32 pos, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x607F-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param vel 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getMaxProfileVelocity(huint8 devIndex, huint8 id, huint32 *vel, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x607F-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param vel 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setMaxProfileVelocity(huint8 devIndex, huint8 id, huint32 vel, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6081-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param vel 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getProfileVelocity(huint8 devIndex, huint8 id, huint32 *vel, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6081-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param vel 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setProfileVelocity(huint8 devIndex, huint8 id, huint32 vel, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6083-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param acc 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getProfileAcceleration(huint8 devIndex, huint8 id, huint32 *acc, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6083-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param acc 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setProfileAcceleration(huint8 devIndex, huint8 id, huint32 acc, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6084-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param dec 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getProfileDeceleration(huint8 devIndex, huint8 id, huint32 *dec, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6084-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param dec 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setProfileDeceleration(huint8 devIndex, huint8 id, huint32 dec, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6085-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param dec 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getQuickStopDeceleration(huint8 devIndex, huint8 id, huint32 *dec, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6085-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param dec 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setQuickStopDeceleration(huint8 devIndex, huint8 id, huint32 dec, huint32 timeout = 100);

    /**
     * @brief 0x6087-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param slope 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTorqueSlope(huint8 devIndex, huint8 id, huint32 *slope, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6087-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param slope 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTorqueSlope(huint8 devIndex, huint8 id, huint32 slope, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6091-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param rev 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getGearRatioMotorRevolutions(huint8 devIndex, huint8 id, huint32 *rev, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6091-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param rev 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setGearRatioMotorRevolutions(huint8 devIndex, huint8 id, huint32 rev, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6091-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param rev 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getGearRatioShaftRevolutions(huint8 devIndex, huint8 id, huint32 *rev, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x6091-0x2
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param rev 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setGearRatioShaftRevolutions(huint8 devIndex, huint8 id, huint32 rev, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x60C1-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param value 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getInterpolationDataRecord(huint8 devIndex, huint8 id, hint32 *value, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x60C1-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param value 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setInterpolationDataRecord(huint8 devIndex, huint8 id, hint32 value, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x60C2-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param value 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getInterpolationTimePeriodValue(huint8 devIndex, huint8 id, huint8 *value, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x60C2-0x1
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param value 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setInterpolationTimePeriodValue(huint8 devIndex, huint8 id, huint8 value, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x60F4-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param error 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getActualFollowingError(huint8 devIndex, huint8 id, hint32 *error, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x60F4-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param error 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setActualFollowingError(huint8 devIndex, huint8 id, hint32 error, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x60FF-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param targetVel 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getTargetVelocity(huint8 devIndex, huint8 id, hint32 *targetVel, huint32 timeout = 100);

    /**
     * @brief 写从站字典0x60FF-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param targetVel 写入值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_setTargetVelocity(huint8 devIndex, huint8 id, hint32 targetVel, huint32 timeout = 100);

    /**
     * @brief 读从站字典0x6502-0x0
     *
     * @param devIndex usb转can设备索引，第1个插入的设备为0，第2个为1，以此类推
     * @param id 从节点id
     * @param modes 存放读取的值
     * @param timeout 超时等待时间，单位ms
     * @return 成功返回CANOPEN_SUCCESS，失败返回其他
     */
    EXTERNFUNC int canopen_getSupportedDriveModes(huint8 devIndex, huint8 id, huint32 *modes, huint32 timeout = 100);

#ifdef __cplusplus
}
#endif

#endif // EU_CANOPEN_H
