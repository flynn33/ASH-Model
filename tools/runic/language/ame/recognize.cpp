// ARG-30. Use the unmodified AME recognition component and its default threshold.
#include "AMEPattern/Recognition.hpp"
#include <iostream>
#include <string>
#include <vector>

int main() {
    using namespace ame::mark2;
    std::vector<Entry> entries;
    Recognition engine;
    std::string kind, id, tag;
    while (std::cin >> kind >> id >> tag) {
        if (kind == "record") {
            entries.push_back({tag, id});
        } else if (kind == "query") {
            std::cout << id;
            for (const auto& hit : engine.evaluate(tag, entries))
                std::cout << ' ' << hit.record_id << '=' << hit.score;
            std::cout << '\n';
        } else return 1;
    }
    return std::cin.eof() && std::cout ? 0 : 1;
}
