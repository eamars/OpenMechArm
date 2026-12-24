#include "test_global.h"
#include <csignal>
#ifdef _WIN32
#include "Windows.h"
#endif

// 轮廓速度模式控制示例程序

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
    huint32 acc = 100000;
    huint32 dec = 100000;
    hint32 targetVel = 100000;
    bool isUpdate = false; // 是否采用更新位置模式

    if (CANOPEN_SUCCESS != canopen_setOperateMode(devIndex, id, canopen_OperateMode_ProfileVelocity))
    {
        std::cout << "[error]failed to canopen_setOperateMode" << std::endl;
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setSyncCounter(devIndex, id, 0))
    {
        std::cout << "[error]failed to canopen_setSyncCounter" << std::endl;
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setProfileAcceleration(devIndex, id, acc))
    {
        std::cout << "[error]failed to canopen_setProfileAcceleration" << std::endl;
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setProfileDeceleration(devIndex, id, dec))
    {
        std::cout << "[error]failed to canopen_setProfileDeceleration" << std::endl;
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
    if (!transitionAndWait(devIndex, id, 0x0F, StatusWord::OPERATION_ENABLED))
    {
        std::cout << "[test]transitionAndWait failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return false;
    }

    while (!isQuit)
    {
        if (CANOPEN_SUCCESS != canopen_setTargetVelocity(devIndex, id, targetVel))
        {
            std::cout << "[error]failed to canopen_setTargetVelocity" << std::endl;
            break;
        }
        std::cout << std::dec << "[test]running at a speed of " << targetVel << "..." << std::endl;
        for (int index = 0; index < 100; ++index)
        {
            if (isQuit)
                break;
            std::this_thread::sleep_for(std::chrono::milliseconds(50));
        }
        targetVel = -targetVel;
    }
    canopen_setControlword(devIndex, id, 0x07);
    canopen_freeDLL(devIndex);
    return 0;
}