// ARG-27 and ARG-28. Exact integer drawings, bounded geometric programs.
#include <algorithm>
#include <array>
#include <bit>
#include <bitset>
#include <charconv>
#include <cstdint>
#include <cstddef>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace ash {
using Integer = std::int64_t;
using Word = unsigned;

class Tokens {
    std::istringstream stream;
public:
    explicit Tokens(const std::string& text) : stream(text) {}
    std::string take() {
        std::string token;
        if (!(stream >> token)) throw std::invalid_argument("unexpected end of program");
        return token;
    }
    Integer number(Integer lo, Integer hi) {
        const auto text = take();
        Integer n{};
        const auto last = text.data() + text.size();
        const auto [p, ec] = std::from_chars(text.data(), last, n);
        if (ec != std::errc{} || p != last || n < lo || n > hi)
            throw std::invalid_argument("integer out of range");
        return n;
    }
    void finish() {
        std::string token;
        if (stream >> token) throw std::invalid_argument("trailing token");
    }
};

class Translations {
    // MSB first, in the generator order used by ash_model.code.encode.
    static constexpr std::array<Word, 4> rows{
        0b111100000, 0b110011000, 0b101010100, 0b100110001
    };
public:
    static Word encode(Word message) {
        if (message >= 16) throw std::invalid_argument("invalid message");
        Word mask = 0;
        for (unsigned i = 0; i < rows.size(); ++i)
            if (message & (8u >> i)) mask ^= rows[i];
        return mask;
    }
    static Word decode(Word mask) {
        for (Word m = 0; m < 16; ++m) if (encode(m) == mask) return m;
        throw std::invalid_argument("drawing is not an ASH instruction");
    }
    static Word validState(Word state) {
        if (state >= 512 || std::popcount(state) % 2)
            throw std::invalid_argument("invalid state parity");
        return state;
    }
};

struct Point {
    Integer x, y;
    Point operator-(Point p) const { return {x - p.x, y - p.y}; }
    Integer dot(Point p) const { return x*p.x + y*p.y; }
    Integer cross(Point p) const { return x*p.y - y*p.x; }
};
struct Segment {
    Point a, b;
    Integer lengthSquared() const { return (b-a).dot(b-a); }
};

class Staff {
    // Bounding the coordinates keeps 11 times any dot or cross product in int64.
    static Point point(Tokens& tokens) {
        return {tokens.number(-1000000, 1000000), tokens.number(-1000000, 1000000)};
    }
public:
    static Word read(Tokens& tokens) {
        std::array<Segment, 10> lines{};
        for (auto& line : lines) {
            line = {point(tokens), point(tokens)};
            if (!line.lengthSquared()) throw std::invalid_argument("empty segment");
        }
        std::sort(lines.begin(), lines.end(), [](const Segment& a, const Segment& b) {
            return a.lengthSquared() < b.lengthSquared();
        });
        const auto spine = lines.back();
        const auto axis = spine.b - spine.a;
        const Integer norm = spine.lengthSquared();
        std::array<int, 11> slots{};
        int side = 0;
        for (std::size_t k = 0; k < 9; ++k) {
            const auto a = lines[k].a - spine.a;
            const auto b = lines[k].b - spine.a;
            const Integer along = 11 * axis.dot(a);
            if (axis.dot(a-b) || along % norm || along < norm || along > 10*norm)
                throw std::invalid_argument("invalid station or skew tooth");
            const auto position = static_cast<std::size_t>(along / norm);
            if (slots[position]) throw std::invalid_argument("duplicate station");
            const Integer u = 11 * axis.cross(a), v = 11 * axis.cross(b);
            if ((u == norm || u == -norm) && v == -u) {
                slots[position] = 2;
            } else if ((u == 0 || v == 0) && (u+v == norm || u+v == -norm)) {
                const int sign = u+v > 0 ? 1 : -1;
                if (side && sign != side) throw std::invalid_argument("mixed sides");
                side = sign;
                slots[position] = 1;
            } else throw std::invalid_argument("invalid tooth length");
        }
        if (slots[1] && slots[10]) throw std::invalid_argument("invalid margins");
        Word word = 0;
        for (std::size_t i = 1; i <= 9; ++i) {
            const int role = slots[1] ? slots[i] : slots[11-i];
            if (!role) throw std::invalid_argument("missing station");
            word = (word << 1) | static_cast<unsigned>(role == 2);
        }
        return word;
    }

    static void draw(std::ostream& out, Word word) {
        out << "0 0 11 0\n";
        for (unsigned i = 1; i <= 9; ++i)
            out << i << " 1 " << i << (word & (512u >> i) ? " -1\n" : " 0\n");
    }
};

class Program {
    static constexpr std::size_t limit = 65536;
    Word initial;
    std::vector<Word> actions;

    void group(Tokens& tokens, unsigned depth) {
        if (depth > 16) throw std::invalid_argument("nesting limit");
        const auto start = actions.size();
        for (;;) {
            const auto op = tokens.take();
            if (op == (depth ? "end" : "finish")) {
                if (depth && actions.size() == start) throw std::invalid_argument("empty group");
                return;
            }
            if (op == "apply") {
                if (actions.size() == limit) throw std::invalid_argument("step limit");
                actions.push_back(Translations::decode(Staff::read(tokens)));
            } else if (op == "repeat" || op == "inverse") {
                const auto count = op == "repeat" ?
                    static_cast<std::size_t>(tokens.number(1, limit)) : 1u;
                const auto begin = actions.size();
                group(tokens, depth+1);
                const auto size = actions.size() - begin;
                if (count > (limit-begin)/size) throw std::invalid_argument("step limit");
                if (op == "inverse") {
                    // Each generator is its own inverse. A block also reverses order.
                    std::reverse(actions.begin()+static_cast<std::ptrdiff_t>(begin), actions.end());
                } else {
                    actions.resize(begin+size*count);
                    for (auto i = begin+size; i < actions.size(); ++i) actions[i] = actions[i-size];
                }
            } else throw std::invalid_argument("unrecognized or unmatched instruction");
        }
    }
public:
    explicit Program(const std::string& source) {
        Tokens tokens(source);
        if (tokens.take() != "state") throw std::invalid_argument("state required");
        initial = Translations::validState(Staff::read(tokens));
        group(tokens, 0);
        tokens.finish();
    }
    void execute(std::ostream& out, bool trace) const {
        Word state = initial;
        if (trace) out << std::bitset<9>(state);
        for (const auto message : actions) {
            state ^= Translations::encode(message);
            if (trace) out << ' ' << std::bitset<4>(message) << '>' << std::bitset<9>(state);
        }
        if (trace) out << '\n';
        else {
            out << "state\n";
            Staff::draw(out, state);
            out << "finish\n";
        }
    }
};

Word binary(std::string_view s, std::size_t width) {
    if (s.size() != width || s.find_first_not_of("01") != std::string_view::npos)
        throw std::invalid_argument("invalid binary field");
    return static_cast<Word>(std::bitset<9>(std::string(s)).to_ulong());
}
} // namespace ash

int main(int argc, char** argv) {
    using namespace ash;
    try {
        const std::string_view mode = argc > 1 ? argv[1] : "";
        if (argc == 3 && (mode == "--state" || mode == "--apply")) {
            const bool state = mode == "--state";
            const Word word = state ? Translations::validState(binary(argv[2], 9))
                                    : Translations::encode(binary(argv[2], 4));
            std::cout << (state ? "state\n" : "apply\n");
            Staff::draw(std::cout, word);
        } else if (argc == 2 && mode == "--batch") {
            std::string line;
            while (std::getline(std::cin, line)) {
                try { Program(line).execute(std::cout, true); }
                catch (const std::invalid_argument& e) { std::cout << "ERROR " << e.what() << '\n'; }
            }
        } else if (argc == 1 || (argc == 2 && mode == "--trace")) {
            std::ostringstream input;
            input << std::cin.rdbuf();
            if (std::cin.bad()) throw std::runtime_error("read failed");
            Program(input.str()).execute(std::cout, mode == "--trace");
        } else throw std::invalid_argument("usage: staff [--trace | --batch | --state WORD | --apply MESSAGE]");
        if (std::cin.bad() || !std::cout) throw std::runtime_error("stream error");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
