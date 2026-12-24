#include "test_global.h"
#include <csignal>
#ifdef _WIN32
#include "Windows.h"
#endif

// 力位混合模式控制示例程序

float P_MIN = 0;
float P_MAX = 0;
float V_MIN = 0;
float V_MAX = 0;
float KP_MIN = 0;
float KP_MAX = 0;
float KD_MIN = 0;
float KD_MAX = 0;
float T_MIN = 0;
float T_MAX = 0;

int Float_to_uint(float x, float x_min, float x_max, int bits)
{
    return (int)((x - x_min) * ((1U << bits) - 1) / (x_max - x_min));
}

float Uint_to_float(int x_int, float x_min, float x_max, int bits)
{
    return x_min + x_int * (x_max - x_min) / (float)((1 << bits) - 1);
}

void setTargetMit(huint8 devIndex, unsigned id, float pos, float vel, float tor, float kp, float kd, bool isSync)
{
    huint8 data[8];
    unsigned int _pos = Float_to_uint(pos, P_MIN, P_MAX, 16);
    unsigned int _vel = Float_to_uint(vel, V_MIN, V_MAX, 12);
    unsigned int _tor = Float_to_uint(tor, T_MIN, T_MAX, 12);
    unsigned int _kp = Float_to_uint(kp, KP_MIN, KP_MAX, 12);
    unsigned int _kd = Float_to_uint(kd, KD_MIN, KD_MAX, 12);
    data[0] = (_pos & 0xff00) >> 8;
    data[1] = _pos & 0xff;
    data[2] = (_vel & 0xff0) >> 4;
    data[3] = ((_vel & 0xf) << 4) | ((_kp & 0xf00) >> 8);

    data[4] = _kp & 0xff;
    data[5] = (_kd & 0xff0) >> 4;
    data[6] = ((_kd & 0xf) << 4) | ((_tor & 0x00000f00) >> 8);
    data[7] = _tor & 0xff;

    canopen_writeCanData(devIndex, 0x200 + id, data, 8);
    if (isSync)
    {
        huint8 data[1] = {0};
        canopen_writeCanData(devIndex, 0x80, data, 1); // 多个电机控制时只发送一个同步帧
    }
}

int main()
{
#ifdef WIN32
    timeBeginPeriod(1);
#endif

    signal(SIGINT, signal_handler);
    huint8 devIndex = 0;
    if (CANOPEN_SUCCESS != canopen_initDLL(canopen_DeviceType_Canable, devIndex, canopen_Baudrate_1000))
    {
        std::cout << "[error]test open failed!" << std::endl;
        return -1;
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(100));

    huint8 id = 1;
    bool isSync = false; // 是否采用同步方式
    huint8 type = isSync ? 0x01 : 0xFF;
    float startPos = 0; // 存放规划起始位置值
    int itpv = 4;       // 插补周期，单位ms

    // canopen_setSendDataCallBack(sendCallback);
    // canopen_setReceiveDataCallBack(receiveCallback);
    hint32 pMin;
    if (CANOPEN_SUCCESS != canopen_readDirectory(devIndex, id, 0x2160, 0x00, canopen_DataType_int32, &pMin))
    {
        std::cout << "[error]failed to canopen_getMitPMin" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    hint32 pMax;
    if (CANOPEN_SUCCESS != canopen_readDirectory(devIndex, id, 0x2161, 0x00, canopen_DataType_int32, &pMax))
    {
        std::cout << "[error]failed to canopen_getMitPMax" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    hint32 vMin;
    if (CANOPEN_SUCCESS != canopen_readDirectory(devIndex, id, 0x2162, 0x00, canopen_DataType_int32, &vMin))
    {
        std::cout << "[error]failed to canopen_getMitVMin" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    hint32 vMax;
    if (CANOPEN_SUCCESS != canopen_readDirectory(devIndex, id, 0x2163, 0x00, canopen_DataType_int32, &vMax))
    {
        std::cout << "[error]failed to canopen_getMitVMax" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    hint32 kpMin;
    if (CANOPEN_SUCCESS != canopen_readDirectory(devIndex, id, 0x2164, 0x00, canopen_DataType_int32, &kpMin))
    {
        std::cout << "[error]failed to canopen_getMitKPMin" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    hint32 kpMax;
    if (CANOPEN_SUCCESS != canopen_readDirectory(devIndex, id, 0x2165, 0x00, canopen_DataType_int32, &kpMax))
    {
        std::cout << "[error]failed to canopen_getMitKPMax" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    hint32 kdMin;
    if (CANOPEN_SUCCESS != canopen_readDirectory(devIndex, id, 0x2166, 0x00, canopen_DataType_int32, &kdMin))
    {
        std::cout << "[error]failed to canopen_getMitKDMin" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    hint32 kdMax;
    if (CANOPEN_SUCCESS != canopen_readDirectory(devIndex, id, 0x2167, 0x00, canopen_DataType_int32, &kdMax))
    {
        std::cout << "[error]failed to canopen_getMitKDMax" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    hint32 tMin;
    if (CANOPEN_SUCCESS != canopen_readDirectory(devIndex, id, 0x2168, 0x00, canopen_DataType_int32, &tMin))
    {
        std::cout << "[error]failed to canopen_getMitTMin" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    hint32 tMax;
    if (CANOPEN_SUCCESS != canopen_readDirectory(devIndex, id, 0x2169, 0x00, canopen_DataType_int32, &tMax))
    {
        std::cout << "[error]failed to canopen_getMitTMax" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    P_MIN = pMin * 0.001;
    P_MAX = pMax * 0.001;
    V_MIN = vMin * 0.001;
    V_MAX = vMax * 0.001;
    KP_MIN = kpMin * 0.001;
    KP_MAX = kpMax * 0.001;
    KD_MIN = kdMin * 0.001;
    KD_MAX = kdMax * 0.001;
    T_MIN = tMin * 0.001;
    T_MAX = tMax * 0.001;

    if (CANOPEN_SUCCESS != canopen_setOperateMode(devIndex, id, canopen_OperateMode_TorquePositionFixed))
    {
        std::cout << "[error]failed to canopen_setOperateMode" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setInterpolationTimePeriodValue(devIndex, id, itpv))
    {
        std::cout << "[error]failed to canopen_setInterpolationTimePeriodValue" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setSyncCounter(devIndex, id, 0))
    {
        std::cout << "[error]failed to canopen_setSyncCounter" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOCobId(devIndex, id, 0, (0x80 << 24) + 0x200 + id))
    {
        std::cout << "[error]failed to canopen_setRPDOCobId" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOMaxMappedCount(devIndex, id, 0, 0))
    {
        std::cout << "[error]failed to canopen_setRPDOMaxMappedCount" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOTransmitType(devIndex, id, 0, type))
    {
        std::cout << "[error]failed to canopen_setRPDOTransmitType" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOMapped(devIndex, id, 0, 0, (0x2150 << 16) + 0x20))
    {
        std::cout << "[error]failed to canopen_setRPDOMapped" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOMapped(devIndex, id, 0, 1, (0x2151 << 16) + 0x20))
    {
        std::cout << "[error]failed to canopen_setRPDOMapped" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOMaxMappedCount(devIndex, id, 0, 2))
    {
        std::cout << "[error]failed to canopen_setRPDOMaxMappedCount" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setNodeState(devIndex, id, canopen_NMTState_Reset_Node))
    {
        std::cout << "[error]failed to canopen_setNodeState" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    if (CANOPEN_SUCCESS != canopen_setNodeState(devIndex, id, canopen_NMTState_Start_Node))
    {
        std::cout << "[error]failed to canopen_setNodeState" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    if (CANOPEN_SUCCESS != canopen_setRPDOCobId(devIndex, id, 0, 0x200 + id))
    {
        std::cout << "[error]failed to canopen_setRPDOCobId" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    hint32 cobdat = 0;
    if (CANOPEN_SUCCESS != canopen_readDirectory(devIndex, id, 0x2152, 0x00, canopen_DataType_uint32, &cobdat))
    {
        std::cout << "[error]failed to canopen_getCobdat" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    startPos = Uint_to_float((cobdat & 0xff00) | ((cobdat & 0xff0000) >> 16), P_MIN, P_MAX, 16);
    huint16 value;
    StatusWord status;
    if (CANOPEN_SUCCESS != canopen_getStatusWord(devIndex, id, &value))
        return false;
    if (StatusWord::DriveState::OPERATION_ENABLED != status.getDriveState(value))
    {
        if (!transitionAndWait(devIndex, id, 0x06, StatusWord::READY_TO_SWITCH_ON))
        {
            std::cout << "[test]transitionAndWait failed !" << std::endl;
            canopen_freeDLL(devIndex);
            return false;
        }
        if (!transitionAndWait(devIndex, id, 0x07, StatusWord::SWITCHED_ON))
        {
            std::cout << "[test]transitionAndWait failed !" << std::endl;
            canopen_freeDLL(devIndex);
            return false;
        }
    }
    if (!transitionAndWait(devIndex, id, 0x0F, StatusWord::OPERATION_ENABLED))
    {
        std::cout << "[test]transitionAndWait failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return false;
    }
    if (CANOPEN_SUCCESS != canopen_setControlword(devIndex, id, 0x1F))
    {
        std::cout << "[error]failed to canopen_setControlword" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(2));

    float pos = startPos;
    float step = 0.01; // 轨迹点步长
    bool flag = true;
    while (!isQuit)
    {
        setTargetMit(devIndex, id, pos, 3.14, 0, 5, 2, isSync);
        std::cout << std::dec << pos << std::endl;
        std::this_thread::sleep_for(std::chrono::milliseconds(itpv));
        pos += step;
        if (flag && pos > 10)
        {
            flag = !flag;
            step = -step;
        }
        else if (!flag && pos < -10)
        {
            flag = !flag;
            step = -step;
        }
    };
    canopen_setControlword(devIndex, id, 0x07);
    canopen_freeDLL(devIndex);
    return 0;
}