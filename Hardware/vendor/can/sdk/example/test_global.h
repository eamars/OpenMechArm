#include "../include/eu_canopen.h"
#include <iostream>
#include <thread>
#include <iomanip>
#include <mutex>
#include <vector>

class StatusWord
{
public:
    enum DriveState
    {
        NOT_READY = 0,
        SWITCH_ON_DISABLED = 1,
        READY_TO_SWITCH_ON = 2,
        SWITCHED_ON = 3,
        OPERATION_ENABLED = 4,
        QUICK_STOP_ACTIVE = 5,
        FAULT = 6
    };
    static bool isReadyToSwitchOn(uint16_t value) { return (value & 0x0001) != 0; }  // bit0
    static bool isSwitchedOn(uint16_t value) { return (value & 0x0002) != 0; }       // bit1
    static bool isOperationEnabled(uint16_t value) { return (value & 0x0004) != 0; } // bit2
    static bool hasFault(uint16_t value) { return (value & 0x0008) != 0; }           // bit3
    static bool isQuickStop(uint16_t value) { return (value & 0x0020) != 0; }        // bit5
    static bool isSwitchOnDisabled(uint16_t value) { return (value & 0x0040) != 0; } // bit6
    static bool isTargetReached(uint16_t value) { return (value & 0x0800) != 0; }    // bit11
    static DriveState getDriveState(uint16_t value)
    {
        uint16_t masked = value & 0x006F; // 只关心bit0-3,5,6
        switch (masked)
        {
        case 0x0000:
            return NOT_READY;
        case 0x0040:
            return SWITCH_ON_DISABLED;
        case 0x0021:
            return READY_TO_SWITCH_ON;
        case 0x0023:
            return SWITCHED_ON;
        case 0x0027:
            return OPERATION_ENABLED;
        case 0x0007:
            return QUICK_STOP_ACTIVE;
        case 0x0008:
            return FAULT;
        case 0x0048:
            return FAULT; // 故障 + 开关禁用
        default:
            return NOT_READY; // 其他状态
        }
    }
};

static bool transitionAndWait(int devIndex, const std::vector<unsigned> &ids, uint16_t controlWordToSend, StatusWord::DriveState expectedState, int timeoutMs = 1000, int checkIntervalMs = 10)
{
    for (auto id : ids)
    {
        if (CANOPEN_SUCCESS != canopen_setControlword(devIndex, id, controlWordToSend))
        {
            std::cout << "failed to set controlword,id:" << id;
            return false;
        }
    }

    auto pendingIds = ids;
    StatusWord status;
    huint16 value;
    auto start = std::chrono::steady_clock::now();
    while (std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - start).count() <= timeoutMs)
    {
        for (auto it = pendingIds.begin(); it != pendingIds.end();)
        {
            int id = *it;

            if (CANOPEN_SUCCESS != canopen_getStatusWord(devIndex, id, &value))
                return false;

            if (status.hasFault(value))
            {
                std::cout << "has fault,id:" << id;
                return false;
            }

            if (status.getDriveState(value) == expectedState)
                it = pendingIds.erase(it);
            else
                ++it;
        }

        if (pendingIds.empty())
            return true;

        std::this_thread::sleep_for(std::chrono::milliseconds(checkIntervalMs));
    }
    return false;
}

static bool transitionAndWait(int devIndex, unsigned id, uint16_t controlWordToSend, StatusWord::DriveState expectedState, int timeoutMs = 1000, int checkIntervalMs = 10)
{
    return transitionAndWait(devIndex, std::vector<unsigned>(1, id), controlWordToSend, expectedState, timeoutMs, checkIntervalMs);
}

static void printHexArray(bool isSend, const unsigned char *data, size_t length)
{
    if (isSend)
        std::cout << "send:";
    else
        std::cout << "receive:";
    for (size_t i = 0; i < length; ++i)
        std::cout << std::hex << std::setw(2) << std::setfill('0') << static_cast<int>(data[i]) << " ";
    std::cout << std::endl;
}
static std::mutex CoutMutex;
static void sendCallback(huint8 devIndex, const canopen_CanMsg *msg)
{
    std::unique_lock<std::mutex> locker(CoutMutex);
    std::cout << "[0x" << std::hex << msg->canId << std::dec << "]";
    printHexArray(true, msg->data, msg->len);
}
static void receiveCallback(huint8 devIndex, const canopen_CanMsg *msg)
{
    std::unique_lock<std::mutex> locker(CoutMutex);
    std::cout << "[0x" << std::hex << msg->canId << std::dec << "]";
    printHexArray(false, msg->data, msg->len);
}

static bool isQuit = false;
static void signal_handler(int signal)
{
    isQuit = true;
}

static void setPos(huint8 devIndex, unsigned id, int pos, bool isSync)
{
    huint8 data[4];
    data[0] = (unsigned)pos & 0x000000ff;
    data[1] = ((unsigned)pos & 0x0000ff00) >> 8;
    data[2] = ((unsigned)pos & 0x00ff0000) >> 16;
    data[3] = ((unsigned)pos & 0xff000000) >> 24;
    canopen_writeCanData(devIndex, 0x200 + id, data, 4);
    if (isSync)
    {
        huint8 data[1] = {0};
        canopen_writeCanData(devIndex, 0x80, data, 1); // 多个电机控制时只发送一个同步帧
    }
}
static void setVel(huint8 devIndex, unsigned id, int vel, bool isSync)
{
    huint8 data[4];
    data[0] = (unsigned)vel & 0x000000ff;
    data[1] = ((unsigned)vel & 0x0000ff00) >> 8;
    data[2] = ((unsigned)vel & 0x00ff0000) >> 16;
    data[3] = ((unsigned)vel & 0xff000000) >> 24;
    canopen_writeCanData(devIndex, 0x200 + id, data, 4);
    if (isSync)
    {
        huint8 data[1] = {0};
        canopen_writeCanData(devIndex, 0x80, data, 1); // 多个电机控制时只发送一个同步帧
    }
}
static void setTor(hint8 devIndex, unsigned id, int tor, bool isSync)
{
    huint8 data[4];
    data[0] = (unsigned)tor & 0x000000ff;
    data[1] = ((unsigned)tor & 0x0000ff00) >> 8;
    data[2] = ((unsigned)tor & 0x00ff0000) >> 16;
    data[3] = ((unsigned)tor & 0xff000000) >> 24;
    canopen_writeCanData(devIndex, 0x200 + id, data, 4);
    if (isSync)
    {
        huint8 data[1] = {0};
        canopen_writeCanData(devIndex, 0x80, data, 1); // 多个电机控制时只发送一个同步帧
    }
}