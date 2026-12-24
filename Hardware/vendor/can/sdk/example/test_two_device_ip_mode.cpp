#include "test_global.h"
#include <csignal>
#ifdef _WIN32
#include "Windows.h"
#endif

// 插补位置模式控制示例程序(两个usbcan工具分别控制一个电机)

huint8 devIndex_0 = 0;
huint8 devIndex_1 = 1;
std::thread th1;
std::thread th2;

void ipModeControl(huint8 devIndex, unsigned id)
{
    if (CANOPEN_SUCCESS != canopen_initDLL(canopen_DeviceType_Canable, devIndex, canopen_Baudrate_1000))
    {
        std::cout << "[error]test open failed!" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }

    bool isSync = false; // 是否采用同步方式
    huint8 type = isSync ? 0x01 : 0xFF;
    hint32 startPos = 0; // 存放规划起始位置值
    int itpv = 4;        // 插补周期，单位ms
    int step = 1000;     // 轨迹点步长

    if (CANOPEN_SUCCESS != canopen_setOperateMode(devIndex, id, canopen_OperateMode_InterpolatedPosition))
    {
        std::cout << "[test]setOperateMode failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    if (CANOPEN_SUCCESS != canopen_setInterpolationTimePeriodValue(devIndex, id, itpv))
    {
        std::cout << "[test]setInterpolationTimePeriodValue failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    if (CANOPEN_SUCCESS != canopen_setSyncCounter(devIndex, id, 0))
    {
        std::cout << "[test]setSyncCounter failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOCobId(devIndex, id, 0, (0x80 << 24) + 0x200 + id))
    {
        std::cout << "[test]setRPDOCobId failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOMaxMappedCount(devIndex, id, 0, 0))
    {
        std::cout << "[test]setRPDOMaxMappedCount failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOTransmitType(devIndex, id, 0, type))
    {
        std::cout << "[test]setRPDOTransmitType failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOMapped(devIndex, id, 0, 0, (0x60C1 << 16) + 0x0120))
    {
        std::cout << "[test]setRPDOMapped failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    if (CANOPEN_SUCCESS != canopen_setRPDOMaxMappedCount(devIndex, id, 0, 1))
    {
        std::cout << "[test]setRPDOMaxMappedCount failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    if (CANOPEN_SUCCESS != canopen_setNodeState(devIndex, id, canopen_NMTState_Reset_Node))
    {
        std::cout << "[test]setNodeState failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(10));
    if (CANOPEN_SUCCESS != canopen_setNodeState(devIndex, id, canopen_NMTState_Start_Node))
    {
        std::cout << "[test]setNodeState failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(10));
    if (CANOPEN_SUCCESS != canopen_setRPDOCobId(devIndex, id, 0, 0x200 + id))
    {
        std::cout << "[test]setRPDOCobId failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    if (CANOPEN_SUCCESS != canopen_getActualPos(devIndex, id, &startPos))
    {
        std::cout << "[test]getActualPos failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    //! IP使能前不允许写入目标值
    // if (CANOPEN_SUCCESS != canopen_setInterpolationDataRecord(devIndex, id, startPos))
    // {
    //     std::cout << "[test]setTargetPos failed !" << std::endl;
    //     canopen_freeDLL(devIndex);
    //     return -1;
    // }
    huint16 value;
    StatusWord status;
    if (CANOPEN_SUCCESS != canopen_getStatusWord(devIndex, id, &value))
        return;
    if (StatusWord::DriveState::OPERATION_ENABLED != status.getDriveState(value))
    {
        if (!transitionAndWait(devIndex, id, 0x06, StatusWord::READY_TO_SWITCH_ON))
        {
            std::cout << "[test]transitionAndWait failed !" << std::endl;
            canopen_freeDLL(devIndex);
            return;
        }
        if (!transitionAndWait(devIndex, id, 0x07, StatusWord::SWITCHED_ON))
        {
            std::cout << "[test]transitionAndWait failed !" << std::endl;
            canopen_freeDLL(devIndex);
            return;
        }
    }
    if (!transitionAndWait(devIndex, id, 0x0F, StatusWord::OPERATION_ENABLED))
    {
        std::cout << "[test]transitionAndWait failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    if (CANOPEN_SUCCESS != canopen_setControlword(devIndex, id, 0x1F))
    {
        std::cout << "[test]setControlword failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }

    hint32 pos = startPos;
    while (!isQuit)
    {
        setPos(devIndex, id, pos, isSync);
        std::cout << std::dec << pos << std::endl;
        std::this_thread::sleep_for(std::chrono::milliseconds(itpv));
        pos += step;
    };
}

int main()
{
#ifdef WIN32
    timeBeginPeriod(1);
#endif
    signal(SIGINT, signal_handler);

    th1 = std::thread(ipModeControl, devIndex_0, 1);
    th2 = std::thread(ipModeControl, devIndex_1, 2);
    if (th1.joinable())
        th1.join();
    if (th2.joinable())
        th2.join();
    canopen_freeDLL(devIndex_0);
    canopen_freeDLL(devIndex_1);
    return 0;
}