#include "test_global.h"
#include <csignal>
#ifdef _WIN32
#include "Windows.h"
#endif

// SDO方式读取从站数据示例程序

int main()
{
#ifdef WIN32
    timeBeginPeriod(1);
#endif

    // unsigned indexs[] = {0};
    // char *canNames[] = {"motor_can0"};
    // canopen_configureCanNameMapping(indexs,canNames,1);

    huint8 devIndex = 0;
    if (CANOPEN_SUCCESS != canopen_initDLL(canopen_DeviceType_Canable, devIndex, canopen_Baudrate_1000))
    {
        std::cout << "[error]test open failed!" << std::endl;
        return -1;
    }

    // canopen_setSendDataCallBack(sendCallback);
    // canopen_setReceiveDataCallBack(receiveCallback);

    unsigned id = 1;

    canopen_NodeState state;
    if (CANOPEN_SUCCESS != canopen_getNodeState(devIndex, id, &state))
        std::cout << "[error]get node state failed!" << std::endl;
    else
        std::cout << "node state:" << state << std::endl;

    huint32 deviceType = -1;
    if (CANOPEN_SUCCESS != canopen_getDeviceType(devIndex, id, &deviceType))
        std::cout << "[error]get device type failed!" << std::endl;
    else
        std::cout << "device type:" << deviceType << std::endl;

    huint32 vId = 0;
    if (CANOPEN_SUCCESS != canopen_getVendorID(devIndex, id, &vId))
        std::cout << "[error]get vendor id failed!" << std::endl;
    else
        std::cout << "vendor ID:" << vId << std::endl;

    char devName[64];
    if (CANOPEN_SUCCESS != canopen_getDeviceName(devIndex, id, devName))
        std::cout << "[error]get device name failed!" << std::endl;
    else
        std::cout << "device name:" << devName << std::endl;

    huint32 pId = 0;
    if (CANOPEN_SUCCESS != canopen_getProductCode(devIndex, id, &pId))
        std::cout << "[error]get product code failed!" << std::endl;
    else
        std::cout << "product Code:" << pId << std::endl;

    huint32 serialNum = 0;
    if (CANOPEN_SUCCESS != canopen_getSerialNumber(devIndex, id, &serialNum))
        std::cout << "[error]get serial number failed!" << std::endl;
    else
        std::cout << "serial number: " << serialNum << std::endl;

    char hVersion[64];
    if (CANOPEN_SUCCESS != canopen_getHardwareVersion(devIndex, id, hVersion))
        std::cout << "[error]get hardware version failed!" << std::endl;
    else
        std::cout << "hardware Version:" << hVersion << std::endl;

    char sVersion[64];
    if (CANOPEN_SUCCESS != canopen_getSoftwareVersion(devIndex, id, sVersion))
        std::cout << "[error]get software version failed!" << std::endl;
    else
        std::cout << "software Version:" << sVersion << std::endl;

    canopen_freeDLL(devIndex);
    return 0;
}