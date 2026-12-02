#ifdef MODULE_TMD
#include "test/TMD"
#endif
#include <iostream>

int main()
{
    #ifdef MODULE_TMD
    somefunc();
    #else
    std::cout << "Whoops";
    #endif
    return 0;
}