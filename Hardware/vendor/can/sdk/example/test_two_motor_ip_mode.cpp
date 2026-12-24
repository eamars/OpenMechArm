#include "test_global.h"
#include <csignal>
#include <vector>
#include <map>
#ifdef WIN32
#include "Windows.h"
#endif

// 多电机插补模式控制示例程序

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

    // canopen_setSendDataCallBack(sendCallback);
    // canopen_setReceiveDataCallBack(receiveCallback);

    std::vector<unsigned> idList = {1, 2};
    int reportMs = 100;
    int ctlMs = 4;
    bool isSync = false;
    for (auto it = idList.begin(); it != idList.end(); ++it)
    {
        unsigned id = *it;
        if (CANOPEN_SUCCESS != canopen_setTPDOCobId(devIndex, id, 0, (0x80 << 24) + 0x180 + id))
        {
            std::cout << "[error]" << "set cobid failed:  id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        huint8 type = isSync ? 10 : 0xff;
        if (CANOPEN_SUCCESS != canopen_setTPDOTransmitType(devIndex, id, 0, type))
        {
            std::cout << "[error]" << "setTPDOTransmitType failed:  id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setTPDOEventTimer(devIndex, id, 0, reportMs))
        {
            std::cout << "[error]" << "setTPDOEventTimer failed:  id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
    }
    for (auto it = idList.begin(); it != idList.end(); ++it)
    {
        unsigned id = *it;
        canopen_setLocalRPDOCobId(id - 1, (0x80 << 24) + 0x180 + id);
        canopen_setLocalRPDOMaxMappedCount(id - 1, 0);
        canopen_setLocalRPDOTransmitType(id - 1, 0xFF);
        canopen_setLocalRPDOInhibitTime(id - 1, 0);
        canopen_setLocalRPDOEventTimer(id - 1, reportMs);
        canopen_setLocalRPDOSYNCStartValue(id - 1, 0);

        canopen_setLocalRPDOMapped(id - 1, 0, (0x5000 << 16) + ((0x1 + id - 1) << 8) + 0x20);
        canopen_setLocalRPDOMapped(id - 1, 1, (0x5002 << 16) + ((0x1 + id - 1) << 8) + 0x10);
        canopen_setLocalRPDOMaxMappedCount(id - 1, 2);
        canopen_setLocalRPDOCobId(id - 1, 0x180 + id);
    }

    for (auto it = idList.begin(); it != idList.end(); ++it)
    {
        unsigned id = *it;
        if (CANOPEN_SUCCESS != canopen_setTPDOMapped(devIndex, id, 0, 0, (0x6064 << 16) + 0x20))
        {
            std::cout << "[error]" << "setTPDOMapped failed:  id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setTPDOMapped(devIndex, id, 0, 1, (0x6077 << 16) + 0x10))
        {
            std::cout << "[error]" << "setTPDOMapped failed:  id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setTPDOMaxMappedCount(devIndex, id, 0, 2))
        {
            std::cout << "[error]" << "setTPDOMaxMappedCount failed:  id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setTPDOCobId(devIndex, id, 0, 0x180 + id))
        {
            std::cout << "[error]" << "setTPDOCobId failed:  id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
    }

    huint8 type = isSync ? 1 : 0xff;
    for (auto it = idList.begin(); it != idList.end(); ++it)
    {
        unsigned id = *it;
        if (CANOPEN_SUCCESS != canopen_setOperateMode(devIndex, id, canopen_OperateMode_InterpolatedPosition))
        {
            std::cout << "[error]" << "failed to set operator mode! id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setInterpolationTimePeriodValue(devIndex, id, ctlMs))
        {
            std::cout << "[error]" << "failed to set operator interpolation time period! id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setSyncCounter(devIndex, id, 0))
        {
            std::cout << "[error]" << "failed to set sync counter! id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setRPDOCobId(devIndex, id, 0, (0x80 << 24) + 0x200 + id))
        {
            std::cout << "[error]" << "failed to set rpdo cobid! id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setRPDOMaxMappedCount(devIndex, id, 0, 0))
        {
            std::cout << "[error]" << "failed to set max mapped count! id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setRPDOTransmitType(devIndex, id, 0, type))
        {
            std::cout << "[error]" << "failed to set transmit type! id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setRPDOMapped(devIndex, id, 0, 0, (0x60C1 << 16) + 0x120))
        {
            std::cout << "[error]" << "failed to set rpdo mapped! id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setRPDOMaxMappedCount(devIndex, id, 0, 1))
        {
            std::cout << "[error]" << "failed to set rpdo max mapped! id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
        if (CANOPEN_SUCCESS != canopen_setRPDOCobId(devIndex, id, 0, 0x200 + id))
        {
            std::cout << "[error]" << "failed to set rpdo cobid! id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
    }

    canopen_setNodeState(devIndex, 0, canopen_NMTState_Reset_Node);
    std::this_thread::sleep_for(std::chrono::milliseconds(10));
    canopen_setNodeState(devIndex, 0, canopen_NMTState_Start_Node);
    std::this_thread::sleep_for(std::chrono::milliseconds(10));

    std::map<unsigned, hint32> posMap;
    for (auto it = idList.begin(); it != idList.end(); ++it)
    {
        unsigned id = *it;
        if (CANOPEN_SUCCESS != canopen_getActualPos(devIndex, id, &posMap[id]))
        {
            std::cout << "[error]" << "failed to get Pos! id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
    }
    //! IP使能前不允许写入目标值
    // for (auto it = idList.begin(); it != idList.end(); ++it)
    // {
    //     unsigned id = *it;
    //     if (CANOPEN_SUCCESS != canopen_setInterpolationDataRecord(devIndex, id, posMap[id]))
    //     {
    //         std::cout << "[error]" << "failed to set Pos! id:" << id << std::endl;
    //         canopen_freeDLL(devIndex);
    //         return -1;
    //     }
    // }
    StatusWord status;
    std::vector<unsigned> ids;
    for (auto it = idList.begin(); it != idList.end(); ++it)
    {
        unsigned id = *it;
        huint16 value;
        if (CANOPEN_SUCCESS != canopen_getStatusWord(devIndex, id, &value))
        {
            std::cout << "[test]canopen_getStatusWord failed !" << std::endl;
            canopen_freeDLL(devIndex);
            return false;
        }
        if (StatusWord::DriveState::OPERATION_ENABLED != status.getDriveState(value))
            ids.push_back(id);
    }
    if (!ids.empty())
    {
        if (!transitionAndWait(devIndex, idList, 0x06, StatusWord::READY_TO_SWITCH_ON))
        {
            std::cout << "[test]transitionAndWait failed !" << std::endl;
            canopen_freeDLL(devIndex);
            return false;
        }
        if (!transitionAndWait(devIndex, idList, 0x07, StatusWord::SWITCHED_ON))
        {
            std::cout << "[test]transitionAndWait failed !" << std::endl;
            canopen_freeDLL(devIndex);
            return false;
        }
    }
    if (!transitionAndWait(devIndex, idList, 0x0F, StatusWord::OPERATION_ENABLED))
    {
        std::cout << "[test]transitionAndWait failed !" << std::endl;
        canopen_freeDLL(devIndex);
        return false;
    }
    for (auto it = idList.begin(); it != idList.end(); ++it)
    {
        unsigned id = *it;
        if (CANOPEN_SUCCESS != canopen_setControlword(devIndex, id, 0x1F))
        {
            std::cout << "[error]" << "failed to set controlword! id:" << id << std::endl;
            canopen_freeDLL(devIndex);
            return -1;
        }
    }

    std::thread th = std::thread([&]()
                                 {
        while(!isQuit)
        {
            for (auto it = idList.begin(); it != idList.end(); ++it)
            {
                setPos(devIndex, *it, posMap[*it], false);
                posMap[*it] += 1000;
                // std::cout << posMap[*it] << std::endl;
            }
            if (isSync)
            {
                static const huint8 data[1] = {0};
                canopen_writeCanData(devIndex, 0x80, data, 1); // 多个电机控制时只发送一个同步帧
            }
            std::this_thread::sleep_for(std::chrono::milliseconds(ctlMs));
        } });
    std::thread th2 = std::thread([&]()
                                  {
        while (!isQuit)
        {
            for (auto it = idList.begin(); it != idList.end(); ++it)
            {
                hint32 curPos = 0;
                canopen_getLocalMutiMotorPos(*it - 1, &curPos);
                hint16 curTor = 0;
                canopen_getLocalMutiMotorTorque(*it - 1, &curTor);
                std::cout << "id:" << *it << " current pos:" << curPos << " current torque:" << curTor << std::endl;
            }
            std::this_thread::sleep_for(std::chrono::milliseconds(reportMs));
        } });
    th.join();
    th2.join();
    canopen_freeDLL(devIndex);
    return 0;
}
