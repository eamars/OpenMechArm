#include "test_global.h"
#include <csignal>
#ifdef _WIN32
#include "Windows.h"
#endif

// 轮廓位置模式控制示例程序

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
        canopen_freeDLL(devIndex);
        return -1;
    }

    // canopen_setSendDataCallBack(sendCallback);
    // canopen_setReceiveDataCallBack(receiveCallback);

    huint8 id = 1;
    huint32 vel = 500000;
    huint32 acc = vel;
    huint32 dec = acc;
    hint32 targetPos = 3000000;
    bool isRelative = false;   // 是否是相对位置
    bool isImmediately = true; // 是否立即生效
    bool isUpdate = false;     // 是否采用更新位置模式

    if (CANOPEN_SUCCESS != canopen_setOperateMode(devIndex, id, canopen_OperateMode_ProfilePosition))
    {
        std::cout << "[error]failed to canopen_setOperateMode" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setSyncCounter(devIndex, id, 0))
    {
        std::cout << "[error]failed to canopen_setSyncCounter" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setProfileVelocity(devIndex, id, vel))
    {
        std::cout << "[error]failed to canopen_setProfileVelocity" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setProfileAcceleration(devIndex, id, acc))
    {
        std::cout << "[error]failed to canopen_setProfileAcceleration" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setProfileDeceleration(devIndex, id, dec))
    {
        std::cout << "[error]failed to canopen_setProfileDeceleration" << std::endl;
        canopen_freeDLL(devIndex);
        return -1;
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

    while (!isQuit)
    {
        if (!transitionAndWait(devIndex, id, 0x0F, StatusWord::OPERATION_ENABLED))
        {
            std::cout << "[test]transitionAndWait failed !" << std::endl;
            canopen_freeDLL(devIndex);
            return false;
        }
        if (CANOPEN_SUCCESS != canopen_setTargetPos(devIndex, id, targetPos))
        {
            std::cout << "[error]failed to canopen_setTargetPos" << std::endl;
            break;
        }
        if (CANOPEN_SUCCESS != canopen_setControlword(devIndex, id, ctlword | 0x10))
        {
            std::cout << "[error]failed to canopen_setControlword" << std::endl;
            break;
        }
        std::cout << std::dec << "[test]moving to " << targetPos << "  \tvel:" << vel << "\tacc:" << acc << "\tdec:" << dec << std::endl;
        for (int index = 0; index < 100; ++index)
        {
            if (isQuit)
                break;
            std::this_thread::sleep_for(std::chrono::milliseconds(50));
        }
        targetPos = -targetPos;
    }
    canopen_setControlword(devIndex, id, 0x07);
    canopen_freeDLL(devIndex);
    return 0;
}