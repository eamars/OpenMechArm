#include "test_global.h"
#include <csignal>
#ifdef _WIN32
#include "Windows.h"
#endif

// 轮廓力矩模式控制示例程序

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
    huint16 targetTorque = 500;
    hint16 slope = 500;
    bool isUpdate = false; // 是否采用更新位置模式

    if (CANOPEN_SUCCESS != canopen_setOperateMode(devIndex, id, canopen_OperateMode_ProfileTorque))
    {
        std::cout << "[error]failed to canopen_setOperateMode" << std::endl;
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setSyncCounter(devIndex, id, 0))
    {
        std::cout << "[error]failed to canopen_setSyncCounter" << std::endl;
        return -1;
    }
    if (CANOPEN_SUCCESS != canopen_setTorqueSlope(devIndex, id, slope))
    {
        std::cout << "[error]failed to canopen_setTorqueSlope" << std::endl;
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
        if (CANOPEN_SUCCESS != canopen_setTargetTorque(devIndex, id, targetTorque))
        {
            std::cout << "[error]failed to canopen_setTargetTorque" << std::endl;
            return -1;
        }
        std::cout << std::dec << "[test]running at a torque of " << targetTorque << "..." << std::endl;
        for (int index = 0; index < 100; ++index)
        {
            if (isQuit)
                break;
            std::this_thread::sleep_for(std::chrono::milliseconds(50));
        }
        targetTorque = 500 == targetTorque ? 0 : 500;
    }
    canopen_setControlword(devIndex,id,0x07);
    canopen_freeDLL(devIndex);
}