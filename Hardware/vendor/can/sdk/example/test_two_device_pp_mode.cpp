#include "test_global.h"
#include <csignal>
#include <string>
#ifdef _WIN32
#include "Windows.h"
#endif

// 轮廓位置模式控制示例程序(两个usbcan工具分别控制一个电机)

huint8 devIndex_0 = 0;
huint8 devIndex_1 = 1;
std::thread th1;
std::thread th2;

int canopen_profilePositionControl(huint8 devIndex, huint8 id, hint32 targetPos, huint32 vel, huint32 acc, huint32 dec, bool isRelative = false, bool isImmediately = true, bool isUpdate = false)
{
    if (CANOPEN_SUCCESS != canopen_setOperateMode(devIndex, id, canopen_OperateMode_ProfilePosition))
    {
        std::cout << "[error]failed to canopen_setOperateMode";
        return CANOPEN_FAILED_UNKNOWN;
    }
    if (CANOPEN_SUCCESS != canopen_setSyncCounter(devIndex, id, 0))
    {
        std::cout << "[error]failed to canopen_setSyncCounter";
        return CANOPEN_FAILED_UNKNOWN;
    }
    if (CANOPEN_SUCCESS != canopen_setProfileVelocity(devIndex, id, vel))
    {
        std::cout << "[error]failed to canopen_setProfileVelocity";
        return CANOPEN_FAILED_UNKNOWN;
    }
    if (CANOPEN_SUCCESS != canopen_setProfileAcceleration(devIndex, id, acc))
    {
        std::cout << "[error]failed to canopen_setProfileAcceleration";
        return CANOPEN_FAILED_UNKNOWN;
    }
    if (CANOPEN_SUCCESS != canopen_setProfileDeceleration(devIndex, id, dec))
    {
        std::cout << "[error]failed to canopen_setProfileDeceleration";
        return CANOPEN_FAILED_UNKNOWN;
    }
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
    unsigned ctlword = 0x0F;
    if (isRelative)
        ctlword |= 0x40;
    if (isImmediately)
        ctlword |= 0x20;

    if (!transitionAndWait(devIndex, id, ctlword, StatusWord::OPERATION_ENABLED))
    {
        std::cout << "[test]transitionAndWait failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return false;
    }
    if (CANOPEN_SUCCESS != canopen_setTargetPos(devIndex, id, targetPos))
    {
        std::cout << "[error]failed to canopen_setTargetPos";
        return CANOPEN_FAILED_UNKNOWN;
    }
    if (CANOPEN_SUCCESS != canopen_setControlword(devIndex, id, ctlword | 0x10))
    {
        std::cout << "[error]failed to canopen_setControlword";
        return CANOPEN_FAILED_UNKNOWN;
    }
    return CANOPEN_SUCCESS;
}

void ppModeControl(unsigned devIndex, unsigned id)
{
    if (CANOPEN_SUCCESS != canopen_initDLL(canopen_DeviceType_Canable, devIndex, canopen_Baudrate_1000))
    {
        std::cout << "[error]test open failed!" << std::endl;
        canopen_freeDLL(devIndex);
        return;
    }
    hint32 pos = 1000000;
    while (!isQuit)
    {
        std::cout << "[" + std::to_string(id) + "]moving to " + std::to_string(pos) << std::endl;
        if (CANOPEN_SUCCESS != canopen_profilePositionControl(devIndex, id, pos, 1000000, 1000000, 1000000, true))
        {
            std::cout << "[error]Failed to control! id:" << std::to_string(id) << std::endl;
            break;
        }
        for (int index = 0; index < 100; ++index)
        {
            if (isQuit)
                break;
            std::this_thread::sleep_for(std::chrono::milliseconds(30));
        }
        pos = -pos;
    };
    canopen_freeDLL(devIndex);
}

int main()
{
#ifdef WIN32
    timeBeginPeriod(1);
#endif

    signal(SIGINT, signal_handler);

    // canopen_setSendDataCallBack(sendCallback);
    // canopen_setReceiveDataCallBack(receiveCallback);

    th1 = std::thread(ppModeControl, devIndex_0, 1);
    th2 = std::thread(ppModeControl, devIndex_1, 2);
    if (th1.joinable())
        th1.join();
    if (th2.joinable())
        th2.join();
    return 0;
}