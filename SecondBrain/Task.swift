//
//  Task.swift
//  SecondBrain
//
//  Created by ChatGPT on 12/7/25.
//

import Foundation
import SwiftData

@Model
final class Task {
    enum Status: String, Codable, CaseIterable {
        case pending
        case done
        case deferred
    }

    var title: String
    var priority: Int
    var estimatedMinutes: Int
    var dueDate: Date?
    var status: Status
    var deferReason: String?
    var createdAt: Date
    var updatedAt: Date

    init(
        title: String,
        priority: Int = 3,
        estimatedMinutes: Int = 15,
        dueDate: Date? = nil,
        status: Status = .pending,
        deferReason: String? = nil,
        createdAt: Date = .now,
        updatedAt: Date = .now
    ) {
        self.title = title
        self.priority = priority
        self.estimatedMinutes = estimatedMinutes
        self.dueDate = dueDate
        self.status = status
        self.deferReason = deferReason
        self.createdAt = createdAt
        self.updatedAt = updatedAt
    }
}

extension Task {
    enum UrgencyLevel {
        case chill
        case warming
        case blizzardSoon
    }

    var urgency: UrgencyLevel {
        guard status == .pending, let dueDate else { return .chill }
        let timeRemaining = dueDate.timeIntervalSinceNow

        if timeRemaining < 4 * 60 * 60 {
            return .blizzardSoon
        }
        if timeRemaining < 24 * 60 * 60 {
            return .warming
        }
        return .chill
    }

    var priorityLabel: String {
        switch priority {
        case 5:
            return "Blizzard"
        case 4:
            return "Frost"
        case 3:
            return "Snowball"
        case 2:
            return "Flurry"
        default:
            return "Chill"
        }
    }
}
