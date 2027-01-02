/// ARG-30 research harness. Compile alongside the five pinned ASH-Net components.
import Foundation

private struct Input: Decodable {
    let id: String
    let vertex: UInt16
    let source: String

    var cue: String { "signal\(vertex)" }
    var record: MemoryRecord {
        MemoryRecord(id: id, topic: "Fixture \(id)", text: "Synthetic observation \(id)",
                     source: source, kind: "measurement", vertices: [vertex], context: 13)
    }
}

private struct LinkSnapshot: Decodable {
    let links: [String: [String: [String]]]
}

private struct Observation: Encodable {
    let stage: String
    let query: String
    let hits: [String]
    let sources: [String]
    let origins: [String]
    let supportedTargets: Int
}

private struct Address: Encodable {
    let id: String
    let source: String
    let vertex: UInt16
    let context: UInt16
    let packed: [UInt8]
    let occupants: [String]
}

private enum Failure: Error {
    case arguments, invalidCitation, unexpectedHit, rejectedRecord
}

private struct Probe: Encodable {
    var addresses: [Address] = []
    var observations: [Observation] = []

    mutating func checkRecall(_ brain: PrototypeBrain, _ inputs: [Input], stage: String,
                              expected: [String]) throws {
        let data = try brain.store.state(.associations)
        let links = try data.map { try JSONDecoder().decode(LinkSnapshot.self, from: $0).links } ?? [:]
        let groups = Dictionary(grouping: inputs, by: \.cue)
        for cue in (Array(groups.keys) + ["unseen999"]).sorted() {
            let targets = groups[cue] ?? []
            let stored = links[cue] ?? [:]
            guard stored.count == (expected.isEmpty ? 0 : targets.count),
                  targets.allSatisfy({ (stored[$0.id] ?? []) == expected }) else {
                throw Failure.rejectedRecord
            }
            let hits = try brain.recall(cue, scope: .current, mode: .associative, limit: 16)
            let intended = expected.count == 2 && targets.count == 1 ? targets : []
            guard hits.map(\.record) == intended.map(\.record),
                  hits.allSatisfy({ $0.matchedCue == cue && $0.supportSources == expected }) else {
                throw Failure.unexpectedHit
            }
            observations.append(Observation(stage: stage, query: cue, hits: hits.map(\.record.id),
                                            sources: hits.map(\.record.source),
                                            origins: targets.isEmpty ? [] : expected,
                                            supportedTargets: stored.values.filter { $0.count >= 2 }.count))
        }
    }

    mutating func checkAddresses(_ brain: PrototypeBrain, _ inputs: [Input]) throws {
        guard try brain.store.all() == inputs.map(\.record).sorted(by: { $0.id < $1.id }) else {
            throw Failure.rejectedRecord
        }
        for item in inputs {
            let address = try brain.address(for: item.id)
            let path = try CubePath(packed: address.packed)
            let group = inputs.filter { $0.vertex == item.vertex }.map(\.id).sorted()
            let members = try brain.resolve(packed: address.packed, context: 13, id: nil)
            let exact = try brain.resolve(packed: address.packed, context: 13, id: item.id)
            let wrong = try brain.resolve(packed: address.packed, context: 14, id: item.id)
            let unknown = try brain.resolve(packed: address.packed, context: 13, id: "unknown")
            guard address.context == 13, path.vertices == [item.vertex], path.branch.isEmpty,
                  members.map(\.id).sorted() == group, exact == [item.record],
                  wrong.isEmpty, unknown.isEmpty else { throw Failure.invalidCitation }
            addresses.append(Address(id: item.id, source: exact[0].source, vertex: item.vertex,
                                     context: address.context, packed: address.packed, occupants: group))
        }
    }
}

@main
private struct Runner {
    static func main() throws {
        let args = CommandLine.arguments
        guard args.count == 4 else { throw Failure.arguments }
        let inputs = try JSONDecoder().decode([Input].self,
            from: Data(contentsOf: URL(fileURLWithPath: args[1])))
        let url = URL(fileURLWithPath: args[2])
        let store = try args[3] == "seed" ? VaultStore.create(at: url) : VaultStore(root: url)
        let brain = PrototypeBrain(store: store)
        var result = Probe()
        func observe(_ source: String, retract: Bool = false) throws {
            for input in inputs {
                try brain.observe(cue: input.cue, targetIDs: [input.id], source: source, retract: retract)
            }
        }
        let first = ["trialA"], both = ["trialA", "trialB"]
        switch args[3] {
        case "seed":
            for input in inputs { try store.put(input.record) }
            try result.checkRecall(brain, inputs, stage: "empty", expected: [])
            try observe("trialA")
            try result.checkRecall(brain, inputs, stage: "single", expected: first)
            try observe("trialA")
            try result.checkRecall(brain, inputs, stage: "repeated", expected: first)
            try observe("trialB")
            try result.checkRecall(brain, inputs, stage: "distinct", expected: both)
        case "reopen":
            try result.checkAddresses(brain, inputs)
            try result.checkRecall(brain, inputs, stage: "reopened", expected: both)
            try observe("trialB", retract: true)
            try result.checkRecall(brain, inputs, stage: "withdrawn", expected: first)
        case "confirm":
            try result.checkRecall(brain, inputs, stage: "reopenedAfterWithdrawal", expected: first)
        default:
            throw Failure.arguments
        }
        FileHandle.standardOutput.write(try JSONEncoder().encode(result))
    }
}
