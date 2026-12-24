#include "test_global.h"
#include <csignal>
#ifdef _WIN32
#include "Windows.h"
#endif

// 同步速度模式控制示例程序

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

    // canopen_setSendDataCallBack(sendCallback);
    // canopen_setReceiveDataCallBack(receiveCallback);

    huint8 id = 1;
    bool isSync = true; // 是否采用同步方式
    huint8 type = isSync ? 0x01 : 0xFF;
    hint32 startVel = 0; // 存放规划起始位置值
    int itpv = 4;        // 插补周期，单位ms
    int step = 1000;     // 轨迹点步长

    if (CANOPEN_SUCCESS != canopen_setOperateMode(devIndex, id, canopen_OperateMode_CyclicSyncVelocity))
    {
        std::cout << "[test]setOperateMode failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setInterpolationTimePeriodValue(devIndex, id, itpv))
    {
        std::cout << "[test]setInterpolationTimePeriodValue failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setSyncCounter(devIndex, id, 0))
    {
        std::cout << "[test]setSyncCounter failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOCobId(devIndex, id, 0, (0x80 << 24) + 0x200 + id))
    {
        std::cout << "[test]setRPDOCobId failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOMaxMappedCount(devIndex, id, 0, 0))
    {
        std::cout << "[test]setRPDOMaxMappedCount failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOTransmitType(devIndex, id, 0, type))
    {
        std::cout << "[test]setRPDOTransmitType failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOMapped(devIndex, id, 0, 0, (0x60FF << 16) + 0x020))
    {
        std::cout << "[test]setRPDOMapped failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOMaxMappedCount(devIndex, id, 0, 1))
    {
        std::cout << "[test]setRPDOMaxMappedCount failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setNodeState(devIndex, id, canopen_NMTState_Reset_Node))
    {
        std::cout << "[test]setNodeState failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(10));
    if (CANOPEN_SUCCESS != canopen_setNodeState(devIndex, id, canopen_NMTState_Start_Node))
    {
        std::cout << "[test]setNodeState failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(10));
    if (CANOPEN_SUCCESS != canopen_setRPDOCobId(devIndex, id, 0, 0x200 + id))
    {
        std::cout << "[test]setRPDOCobId failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_getActualVelocity(devIndex, id, &startVel))
    {
        std::cout << "[test]canopen_getActualVelocity failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setTargetVelocity(devIndex, id, startVel))
    {
        std::cout << "[test]setTargetVelocity failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    huint16 value;
    StatusWord status;
    if (CANOPEN_SUCCESS != canopen_getStatusWord(devIndex, id, &value))
    {
        std::cout << "[test]canopen_getStatusWord failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return false;
    }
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

    hint32 vel = startVel;
    while (!isQuit)
    {
        setVel(devIndex, id, vel, isSync);
        std::cout << std::dec << vel << std::endl;
        std::this_thread::sleep_for(std::chrono::milliseconds(itpv));
        vel += step;
    };
    canopen_setControlword(devIndex, id, 0x07);
    canopen_freeDLL(devIndex);
    return 0;
}