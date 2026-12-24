#include "test_global.h"
#include <csignal>
#ifdef _WIN32
#include "Windows.h"
#endif

// 轮廓位置模式连续控制示例程序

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
    huint32 vel = 2000000;
    huint32 acc = vel;
    huint32 dec = acc;
    bool isRelative = false;   // 是否是相对位置
    bool isImmediately = true; // 是否立即生效
    bool isUpdate = false;     // 是否采用更新位置模式
    hint32 startPos = 0;
    int step = 1000; // 轨迹点步长
    int itpv = 10;   // 插补周期，单位ms

    if (CANOPEN_SUCCESS != canopen_setOperateMode(devIndex, id, canopen_OperateMode_ProfilePosition))
    {
        std::cout << "[error]failed to canopen_setOperateMode";
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setSyncCounter(devIndex, id, 0))
    {
        std::cout << "[error]failed to canopen_setSyncCounter";
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setProfileVelocity(devIndex, id, vel))
    {
        std::cout << "[error]failed to canopen_setProfileVelocity";
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setProfileAcceleration(devIndex, id, acc))
    {
        std::cout << "[error]failed to canopen_setProfileAcceleration";
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setProfileDeceleration(devIndex, id, dec))
    {
        std::cout << "[error]failed to canopen_setProfileDeceleration";
        canopen_freeDLL(devIndex);
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_getActualPos(devIndex, id, &startPos))
    {
        std::cout << "[error][test]getActualPos failed !" << std::endl;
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

    isQuit = false;
    std::thread th([=]()
                   {
            hint32 targetPos = startPos;
            while (!isQuit)
            {
                std::cout << std::dec << "[test]moving to " << targetPos << "  \tvel:" << vel << "\tacc:" << acc << "\tdec:" << dec << std::endl;
                if (!transitionAndWait(devIndex, id, ctlword, StatusWord::OPERATION_ENABLED))
                {
                    std::cout << "[test]transitionAndWait failed !" << std::endl;
                    canopen_freeDLL(devIndex);
                    return false;
                }
                if (CANOPEN_SUCCESS != canopen_setTargetPos(devIndex, id, targetPos))
                {
                    std::cout << "[error]failed to canopen_setTargetPos";
                    break;
                }
                if (CANOPEN_SUCCESS != canopen_setControlword(devIndex, id, ctlword | 0x10))
                {
                    std::cout << "[error]failed to canopen_setControlword";
                    break;
                }
                std::cout << std::dec << "[test]moving to " << targetPos << "  \tvel:" << vel << "\tacc:" << acc << "\tdec:" << dec << std::endl;
                std::this_thread::sleep_for(std::chrono::milliseconds(itpv));
                targetPos += step;
            } });
    th.join();
    canopen_setControlword(devIndex, id, 0x07);
    canopen_freeDLL(devIndex);
    return 0;
}
