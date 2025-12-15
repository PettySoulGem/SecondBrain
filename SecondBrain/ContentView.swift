//
//  ContentView.swift
//  SecondBrain
//
//  Created by James Burnette on 12/7/25.
//

import SwiftUI
import SwiftData

struct ContentView: View {
    @Environment(\.modelContext) private var modelContext
    @Query(sort: [
        SortDescriptor(\.priority, order: .reverse),
        SortDescriptor(\.dueDate, order: .forward)
    ], animation: .snappy)
    private var tasks: [Task]

    @State private var showingAddSheet = false
    @State private var selectedTimeBucket: Int?
    @State private var showingSnowdrift = false

    private let accent = Color(red: 0.64, green: 0.76, blue: 0.95)
    private let deepAccent = Color(red: 0.21, green: 0.35, blue: 0.58)

    private var filteredPending: [Task] {
        tasks
            .filter { $0.status == .pending }
            .filter { task in
                guard let selectedTimeBucket else { return true }
                return task.estimatedMinutes <= selectedTimeBucket
            }
            .sorted(by: taskSort)
    }

    private var todaySnowball: [Task] {
        Array(filteredPending.prefix(5))
    }

    private var snowdrift: [Task] {
        Array(filteredPending.dropFirst(5))
    }

    var body: some View {
        NavigationStack {
            ZStack {
                LinearGradient(
                    colors: [accent.opacity(0.35), Color.white],
                    startPoint: .top,
                    endPoint: .bottom
                )
                .ignoresSafeArea()

                ScrollView {
                    VStack(spacing: 12) {
                        header
                        timeBucketFilter
                        section(title: "Today Snowball", subtitle: "Your focused 5", tasks: todaySnowball)
                        snowdriftSection
                    }
                    .padding(.horizontal)
                    .padding(.bottom, 32)
                }
            }
            .navigationTitle("Snowball")
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button {
                        showingAddSheet = true
                    } label: {
                        Label("Add Task", systemImage: "plus")
                            .foregroundStyle(deepAccent)
                    }
                }
            }
            .sheet(isPresented: $showingAddSheet) {
                AddTaskSheet(accent: deepAccent) { title, priority, minutes, dueDate in
                    addTask(title: title, priority: priority, minutes: minutes, dueDate: dueDate)
                }
            }
        }
    }

    private var header: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("Keep the snowball cozy")
                .font(.title.bold())
                .foregroundStyle(deepAccent)
            Text("Light blue calm, focused flow. Clear a few, keep momentum.")
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.top)
    }

    private var timeBucketFilter: some View {
        HStack(spacing: 10) {
            Text("Got a minute?")
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(deepAccent)
            Spacer()
            ForEach([5, 15, 30, 60], id: \.self) { bucket in
                let isSelected = selectedTimeBucket == bucket
                Button(action: { toggleBucket(bucket) }) {
                    Text("\(bucket)m")
                        .font(.footnote.bold())
                        .padding(.horizontal, 10)
                        .padding(.vertical, 6)
                        .background(isSelected ? deepAccent.opacity(0.9) : accent)
                        .foregroundStyle(isSelected ? Color.white : deepAccent)
                        .clipShape(Capsule())
                }
            }
            Button(action: { selectedTimeBucket = nil }) {
                Text("All")
                    .font(.footnote.bold())
                    .padding(.horizontal, 10)
                    .padding(.vertical, 6)
                    .background(selectedTimeBucket == nil ? deepAccent.opacity(0.9) : accent.opacity(0.7))
                    .foregroundStyle(selectedTimeBucket == nil ? Color.white : deepAccent)
                    .clipShape(Capsule())
            }
        }
        .padding()
        .background(.ultraThinMaterial)
        .clipShape(RoundedRectangle(cornerRadius: 16))
    }

    private func section(title: String, subtitle: String, tasks: [Task]) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                VStack(alignment: .leading, spacing: 2) {
                    Text(title)
                        .font(.headline)
                        .foregroundStyle(deepAccent)
                    Text(subtitle)
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
                Spacer()
            }

            if tasks.isEmpty {
                emptyState
            } else {
                VStack(spacing: 10) {
                    ForEach(tasks) { task in
                        NavigationLink {
                            TaskDetailView(task: task, deepAccent: deepAccent)
                        } label: {
                            TaskRow(task: task, accent: accent, deepAccent: deepAccent) {
                                markDone(task)
                            } deferAction: {
                                deferTask(task)
                            }
                        }
                        .buttonStyle(.plain)
                    }
                }
            }
        }
        .padding()
        .background(.thinMaterial)
        .clipShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
    }

    private var snowdriftSection: some View {
        DisclosureGroup(isExpanded: $showingSnowdrift) {
            section(title: "Snowdrift", subtitle: "Backlog kept cozy", tasks: snowdrift)
        } label: {
            HStack {
                Text("Snowdrift")
                    .font(.headline.weight(.semibold))
                    .foregroundStyle(deepAccent)
                Spacer()
                Text("\(snowdrift.count) tasks")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
            .padding()
            .background(.thinMaterial)
            .clipShape(RoundedRectangle(cornerRadius: 12))
        }
        .padding(.top, 4)
    }

    private var emptyState: some View {
        HStack(spacing: 10) {
            Image(systemName: "snowflake")
                .foregroundStyle(deepAccent)
            Text("Nothing here right now. Add a cozy task to keep momentum.")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(10)
        .background(accent.opacity(0.25))
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }

    private func toggleBucket(_ bucket: Int) {
        withAnimation(.easeInOut) {
            if selectedTimeBucket == bucket {
                selectedTimeBucket = nil
            } else {
                selectedTimeBucket = bucket
            }
        }
    }

    private func addTask(title: String, priority: Int, minutes: Int, dueDate: Date?) {
        withAnimation {
            let task = Task(title: title, priority: priority, estimatedMinutes: minutes, dueDate: dueDate)
            modelContext.insert(task)
        }
    }

    private func markDone(_ task: Task) {
        withAnimation {
            task.status = .done
            task.updatedAt = .now
        }
    }

    private func deferTask(_ task: Task) {
        withAnimation {
            task.status = .deferred
            task.deferReason = "Need a better moment"
            task.updatedAt = .now
        }
    }

    private func taskSort(lhs: Task, rhs: Task) -> Bool {
        if lhs.priority != rhs.priority {
            return lhs.priority > rhs.priority
        }
        switch (lhs.dueDate, rhs.dueDate) {
        case let (.some(left), .some(right)):
            if left != right { return left < right }
        case (.some, .none):
            return true
        case (.none, .some):
            return false
        default:
            break
        }
        if lhs.estimatedMinutes != rhs.estimatedMinutes {
            return lhs.estimatedMinutes < rhs.estimatedMinutes
        }
        return lhs.createdAt < rhs.createdAt
    }
}

private struct TaskRow: View {
    let task: Task
    let accent: Color
    let deepAccent: Color
    var doneAction: () -> Void
    var deferAction: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                VStack(alignment: .leading, spacing: 4) {
                    Text(task.title)
                        .font(.headline)
                        .foregroundStyle(deepAccent)
                    HStack(spacing: 8) {
                        priorityBadge
                        timeBadge
                        if let due = task.dueDate {
                            dueBadge(date: due)
                        }
                    }
                }
                Spacer()
                VStack(alignment: .trailing, spacing: 6) {
                    Button(action: doneAction) {
                        Image(systemName: "checkmark.circle.fill")
                            .foregroundStyle(Color.white, deepAccent)
                            .font(.title3)
                    }
                    Button(action: deferAction) {
                        Image(systemName: "arrow.clockwise")
                            .foregroundStyle(deepAccent)
                            .font(.subheadline.weight(.bold))
                    }
                }
            }
        }
        .padding()
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(rowBackground)
        .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
    }

    private var rowBackground: some View {
        let color: Color
        switch task.urgency {
        case .chill:
            color = accent.opacity(0.55)
        case .warming:
            color = Color.orange.opacity(0.35)
        case .blizzardSoon:
            color = Color.red.opacity(0.25)
        }
        return color
    }

    private var priorityBadge: some View {
        Text(task.priorityLabel)
            .font(.caption.bold())
            .padding(.horizontal, 10)
            .padding(.vertical, 6)
            .background(deepAccent.opacity(0.85))
            .foregroundStyle(Color.white)
            .clipShape(Capsule())
    }

    private var timeBadge: some View {
        Label("\(task.estimatedMinutes)m", systemImage: "timer")
            .font(.caption)
            .padding(.horizontal, 10)
            .padding(.vertical, 6)
            .background(Color.white.opacity(0.7))
            .foregroundStyle(deepAccent)
            .clipShape(Capsule())
    }

    private func dueBadge(date: Date) -> some View {
        Label(date, style: .relative)
            .font(.caption)
            .padding(.horizontal, 10)
            .padding(.vertical, 6)
            .background(Color.white.opacity(0.5))
            .foregroundStyle(deepAccent)
            .clipShape(Capsule())
    }
}

private struct TaskDetailView: View {
    @Environment(\.dismiss) private var dismiss
    @Environment(\.modelContext) private var modelContext
    @State private var deferReason: String = ""

    let task: Task
    let deepAccent: Color

    var body: some View {
        Form {
            Section("Task") {
                Text(task.title)
                Picker("Priority", selection: Binding(
                    get: { task.priority },
                    set: { task.priority = $0 }
                )) {
                    ForEach(1...5, id: \.self) { level in
                        Text("\(level)").tag(level)
                    }
                }
                Stepper(value: Binding(
                    get: { task.estimatedMinutes },
                    set: { task.estimatedMinutes = $0 }
                ), in: 5...240, step: 5) {
                    Text("Estimated: \(task.estimatedMinutes) minutes")
                }
                DatePicker("Due", selection: Binding(
                    get: { task.dueDate ?? Date() },
                    set: { task.dueDate = $0 }
                ), displayedComponents: .date)
            }

            Section("Actions") {
                Button(role: .destructive) {
                    markDone()
                } label: {
                    Label("Mark done", systemImage: "checkmark.circle.fill")
                }
                Button {
                    applyDefer()
                } label: {
                    Label("Defer", systemImage: "arrow.clockwise")
                }
                TextField("Defer reason", text: $deferReason)
            }
        }
        .navigationTitle("Focus lane")
        .toolbarBackground(deepAccent.opacity(0.1), for: .navigationBar)
    }

    private func markDone() {
        task.status = .done
        task.updatedAt = .now
        try? modelContext.save()
        dismiss()
    }

    private func applyDefer() {
        task.status = .deferred
        task.deferReason = deferReason.isEmpty ? "Need a better moment" : deferReason
        task.updatedAt = .now
        try? modelContext.save()
        dismiss()
    }
}

private struct AddTaskSheet: View {
    @Environment(\.dismiss) private var dismiss
    let accent: Color
    var onAdd: (String, Int, Int, Date?) -> Void

    @State private var title: String = ""
    @State private var priority: Int = 3
    @State private var minutes: Int = 15
    @State private var dueDate: Date = .now
    @State private var hasDueDate = false

    var body: some View {
        NavigationStack {
            Form {
                Section("New task") {
                    TextField("Title", text: $title)
                    Picker("Priority", selection: $priority) {
                        ForEach(1...5, id: \.self) { level in
                            Text("\(level)").tag(level)
                        }
                    }
                    Stepper(value: $minutes, in: 5...240, step: 5) {
                        Text("Estimated: \(minutes) minutes")
                    }
                    Toggle("Set due date", isOn: $hasDueDate.animation())
                    if hasDueDate {
                        DatePicker("Due", selection: $dueDate, displayedComponents: [.date, .hourAndMinute])
                    }
                }
            }
            .navigationTitle("Add task")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Close") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Save") { save() }
                        .disabled(title.trimmingCharacters(in: .whitespaces).isEmpty)
                }
            }
        }
        .tint(accent)
    }

    private func save() {
        let trimmedTitle = title.trimmingCharacters(in: .whitespaces)
        guard !trimmedTitle.isEmpty else { return }
        onAdd(trimmedTitle, priority, minutes, hasDueDate ? dueDate : nil)
        dismiss()
    }
}

#Preview {
    ContentView()
        .modelContainer(for: Task.self, inMemory: true)
}
