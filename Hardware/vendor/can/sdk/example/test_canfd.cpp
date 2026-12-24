#include "test_global.h"
#include <csignal>
#ifdef _WIN32
#include "Windows.h"
#endif

// 原始canfd数据收发例程

int main()
{
#ifdef WIN32
    timeBeginPeriod(1);
#endif

    signal(SIGINT, signal_handler);
    huint8 devIndex = 0;
    if (CANOPEN_SUCCESS != canopen_initDLL(canopen_DeviceType_Canable, devIndex, canopen_Baudrate_1000, true, canopen_DBaudrate_5000))
    {
        std::cout << "[error]test open failed!" << std::endl;
        return -1;
    }

    canopen_setSendDataCallBack(sendCallback);
    canopen_setReceiveDataCallBack(receiveCallback);

    unsigned char data[] = {0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88};
    while (!isQuit)
    {
        canopen_writeCanData(devIndex, 0x701, data, 8);
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
    canopen_freeDLL(devIndex);
    return 0;
}