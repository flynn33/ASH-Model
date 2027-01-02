import Foundation

@main struct Probe {
    static func main() {
        let engine = RecognitionEngine()
        var records = [(id: String, tag: String)]()
        while let line = readLine() {
            let parts = line.split(separator: " ").map(String.init)
            precondition(parts.count == 3)
            if parts[0] == "record" {
                records.append((parts[1], parts[2]))
                continue
            }
            precondition(parts[0] == "query")
            var matches = [(id: String, score: Double)]()
            for record in records {
                let score = engine.score(parts[2], record.tag)
                if score >= engine.threshold { matches.append((record.id, score)) }
            }
            let sorted = matches.sorted { $0.score > $1.score }
            print(([parts[1]] + sorted.map { "\($0.id)=\($0.score)" }).joined(separator: " "))
        }
    }
}
