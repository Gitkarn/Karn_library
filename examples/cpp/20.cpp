#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>

struct Alert {
    int id;
    const char* channel;
    bool delivered;
};

int main() {
    std::vector<Alert> alerts{
        {42, "sms", false},
        {17, "email", true},
        {23, "sms", true},
        {51, "email", false},
        {68, "sms", true},
    };

    std::map<std::string, int> counts;
    std::unordered_map<int, std::string> channels_by_id;
    for (const Alert& alert : alerts) {
        ++counts[alert.channel];
        channels_by_id.emplace(alert.id, alert.channel);
    }

    std::cout << "second arrival: " << alerts.at(1).id << '\n';
    for (const auto& [channel, count] : counts) {
        std::cout << channel << ": " << count << '\n';
    }

    const auto found = channels_by_id.find(23);
    if (found != channels_by_id.end()) {
        std::cout << found->first << " channel: " << found->second << '\n';
    } else {
        std::cout << "id missing\n";
    }
}
