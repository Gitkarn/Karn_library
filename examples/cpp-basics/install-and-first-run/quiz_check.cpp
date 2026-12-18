#include <cassert>
#include <iostream>
#include <sstream>

int main() {
    std::ostringstream out;
    out << 2 << " + " << 3 << " = " << (2 + 3);
    assert(out.str() == "2 + 3 = 5");
    assert(4 * 7 == 28);
    std::cout << "ok\n";
    return 0;
}
