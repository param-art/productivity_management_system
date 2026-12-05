import csv
import os
from datetime import datetime

import pandas as pd
import matplotlib.pyplot as plt


FILE = "tasks.csv"

CATEGORIES = ["Academic", "Personal", "Project"]
PRIORITIES = ["High", "Medium", "Low"]
STATUSES = ["Pending", "In Progress", "Completed"]

FIELDS = [
    "id", "title", "description", "category", "priority",
    "due_date", "status", "completed_date"
]

SAMPLES = [
    ["1", "Complete Python assignment",
     "Finish loops, functions, and file handling tasks",
     "Academic", "High", "2026-12-05", "Completed", "2026-12-03"],

    ["2", "Prepare for Maths test",
     "Practice calculus and probability problems",
     "Academic", "High", "2026-12-06", "Pending", ""],

    ["3", "Complete ML project",
     "Train baseline model and evaluate accuracy",
     "Project", "Medium", "2026-12-08", "In Progress", ""],

    ["4", "Read a book",
     "Read two chapters before sleep",
     "Personal", "Low", "2026-12-10", "Pending", ""],

    ["5", "Revise SQL",
     "Review joins, group by, and subqueries",
     "Academic", "Medium", "2026-12-07", "Completed", "2026-12-04"]
]


def date(value):
    return datetime.strptime(value.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")


def choice(value, options, label):
    for option in options:
        if value.strip().lower() == option.lower():
            return option
    raise ValueError(f"Invalid {label}. Choose from: {', '.join(options)}")


def save(tasks):
    try:
        with open(FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(tasks)
        return True
    except OSError as error:
        print(f"[Error] Could not save to '{FILE}': {error}")
        return False


def load():
    if not os.path.exists(FILE):
        print(f"[Info] '{FILE}' not found. Creating file with sample student tasks...")
        tasks = [dict(zip(FIELDS, row)) for row in SAMPLES]
        save(tasks)
        return tasks

    tasks, skipped = [], 0

    try:
        with open(FILE, newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                try:
                    title = (row.get("title") or "").strip()
                    if not title:
                        raise ValueError("Missing title")

                    task = {
                        "id": str(row.get("id") or len(tasks) + 1).strip(),
                        "title": title,
                        "description": (row.get("description") or "").strip(),
                        "category": choice(row.get("category", ""), CATEGORIES, "category"),
                        "priority": choice(row.get("priority", ""), PRIORITIES, "priority"),
                        "due_date": date(row.get("due_date", "")),
                        "status": choice(row.get("status", ""), STATUSES, "status"),
                        "completed_date": (row.get("completed_date") or "").strip()
                    }

                    if task["completed_date"]:
                        task["completed_date"] = date(task["completed_date"])
                    elif task["status"] == "Completed":
                        task["completed_date"] = task["due_date"]

                    tasks.append(task)

                except (ValueError, TypeError, AttributeError):
                    skipped += 1

    except OSError as error:
        print(f"[Error] Could not read '{FILE}': {error}")
        return []

    if skipped:
        print(f"[Warning] Skipped {skipped} invalid/corrupted row(s) in '{FILE}'.")

    return tasks


def display(tasks):
    if not tasks:
        print("\nNo tasks found.\n")
        return

    print("\n" + "-" * 98)
    print(
        f"{'ID':<4} {'Task':<26} {'Category':<11} {'Priority':<8} "
        f"{'Due Date':<11} {'Status':<12} {'Completed'}"
    )
    print("-" * 98)

    for t in tasks:
        print(
            f"{t['id']:<4} {t['title'][:25]:<26} {t['category']:<11} "
            f"{t['priority']:<8} {t['due_date']:<11} "
            f"{t['status']:<12} {t['completed_date'] or '-'}"
        )

    print("-" * 98 + "\n")


def select_task(tasks, action):
    display(tasks)
    if not tasks:
        return None

    task_id = input(f"Enter Task ID to {action}: ").strip()
    task = next((t for t in tasks if t["id"] == task_id), None)

    if task is None:
        print(f"[Error] No task found with ID '{task_id}'.\n")

    return task


def add_task(tasks):
    print("\n--- Add New Task ---")

    try:
        title = input("Task name: ").strip()
        if not title:
            raise ValueError("Task name cannot be empty.")

        description = input("Description: ").strip()
        category = choice(
            input(f"Category ({'/'.join(CATEGORIES)}): "),
            CATEGORIES, "category"
        )
        priority = choice(
            input(f"Priority ({'/'.join(PRIORITIES)}): "),
            PRIORITIES, "priority"
        )
        due_date = date(input("Due date (YYYY-MM-DD): "))
        status = choice(
            input(f"Status ({'/'.join(STATUSES)}): "),
            STATUSES, "status"
        )

        task_id = str(max(
            [int(t["id"]) for t in tasks if t["id"].isdigit()] + [0]
        ) + 1)

        completed = datetime.now().strftime("%Y-%m-%d") if status == "Completed" else ""

        tasks.append(dict(zip(FIELDS, [
            task_id, title, description, category, priority,
            due_date, status, completed
        ])))

        if save(tasks):
            print(f"[Success] Task #{task_id} ('{title}') added and saved.\n")

    except ValueError as error:
        print(f"[Input Error] {error}\n")


def update_task(tasks):
    task = select_task(tasks, "update")
    if task is None:
        return

    print("Press Enter to keep the current value.")

    try:
        title = input(f"New name [{task['title']}]: ").strip()
        description = input(f"New description [{task['description']}]: ").strip()
        category = input(
            f"New category ({'/'.join(CATEGORIES)}) [{task['category']}]: "
        ).strip()
        priority = input(
            f"New priority ({'/'.join(PRIORITIES)}) [{task['priority']}]: "
        ).strip()
        due_date = input(f"New due date YYYY-MM-DD [{task['due_date']}]: ").strip()
        status = input(
            f"New status ({'/'.join(STATUSES)}) [{task['status']}]: "
        ).strip()

        # Validate first so invalid input does not partially update a task.
        updated = task.copy()
        updated["title"] = title or task["title"]
        updated["description"] = description or task["description"]

        if category:
            updated["category"] = choice(category, CATEGORIES, "category")
        if priority:
            updated["priority"] = choice(priority, PRIORITIES, "priority")
        if due_date:
            updated["due_date"] = date(due_date)
        if status:
            updated["status"] = choice(status, STATUSES, "status")
            if updated["status"] == "Completed":
                updated["completed_date"] = (
                    task["completed_date"] or datetime.now().strftime("%Y-%m-%d")
                )
            else:
                updated["completed_date"] = ""

        task.update(updated)
        if save(tasks):
            print(f"[Success] Task #{task['id']} updated and saved.\n")

    except ValueError as error:
        print(f"[Update Error] {error}\n")


def delete_task(tasks):
    task = select_task(tasks, "delete")
    if task is not None:
        tasks.remove(task)
        if save(tasks):
            print(f"[Success] Deleted task #{task['id']} ('{task['title']}').\n")


def search_tasks(tasks):
    keyword = input(
        "Enter keyword to search (title/category/status/description): "
    ).strip().lower()

    if not keyword:
        print("[Input Error] Search keyword cannot be empty.\n")
        return

    display([
        t for t in tasks
        if any(keyword in t[field].lower()
               for field in ["title", "description", "category", "status"])
    ])


def report(tasks):
    df = pd.DataFrame(tasks, columns=FIELDS)

    print("\n========= PRODUCTIVITY REPORT =========")
    if df.empty:
        print("No tasks available to analyze.")
        print("=======================================\n")
        return

    completed = (df["status"] == "Completed").sum()
    print(f"Total Tasks          : {len(df)}")
    print(f"Completed Tasks      : {completed}")
    print(f"Pending Tasks        : {(df['status'] == 'Pending').sum()}")
    print(f"In Progress          : {(df['status'] == 'In Progress').sum()}")
    print(f"Completion Percentage: {completed / len(df) * 100:.1f}%")

    print("\nCategory-wise Tasks:")
    for category, count in df["category"].value_counts().items():
        done = ((df["category"] == category) & (df["status"] == "Completed")).sum()
        print(f"  {category:<12}: {count} total ({done} completed)")

    print("\nPriority Distribution:")
    for priority, count in df["priority"].value_counts().reindex(
        PRIORITIES, fill_value=0
    ).items():
        print(f"  {priority:<12}: {count}")

    print("=======================================\n")


def charts(tasks):
    df = pd.DataFrame(tasks, columns=FIELDS)
    if df.empty:
        print("\n[Info] No tasks available to generate charts.\n")
        return

    saved = []

    def finish(filename):
        plt.tight_layout()
        plt.savefig(filename)
        plt.close()
        saved.append(filename)

    counts = df["status"].value_counts()
    plt.figure(figsize=(6, 6))
    plt.pie(counts.values, labels=counts.index, autopct="%1.1f%%", startangle=90,shadow=True)
    plt.title("Task Status Distribution")
    finish("chart_status_pie.png")

    for column, title, filename, color in [
        ("category", "Category", "chart_category_bar.png", "#2b6cb0"),
        ("priority", "Priority", "chart_priority_bar.png",
         ["#c53030", "#d69e2e", "#2f855a"])
    ]:
        counts = df[column].value_counts()
        if column == "priority":
            counts = counts.reindex(PRIORITIES, fill_value=0)

        plt.figure(figsize=(7, 4.5))
        plt.bar(counts.index, counts.values, color=color)
        plt.title(f"Tasks by {title}")
        plt.xlabel(title)
        plt.ylabel("Number of Tasks")
        plt.yticks(range(int(counts.max()) + 2))
        finish(filename)

    completed = df[df["status"] == "Completed"].copy()
    completed["completed_date"] = pd.to_datetime(
        completed["completed_date"], errors="coerce"
    )
    counts = completed.dropna(subset=["completed_date"]).groupby(
        "completed_date"
    ).size()

    if not counts.empty:
        plt.figure(figsize=(7.5, 4.5))
        plt.plot(
            counts.index.strftime("%Y-%m-%d"), counts.values,
            marker="o", color="#2b6cb0"
        )
        plt.title("Tasks Completed Over Time")
        plt.xlabel("Completion Date")
        plt.ylabel("Tasks Completed")
        plt.yticks(range(int(counts.max()) + 2))
        plt.xticks(rotation=30, ha="right")
        finish("chart_completion_trend.png")

    print("\n[Success] Generated chart files:")
    for filename in saved:
        print(f"  - {filename}")
    print()


def main():
    tasks = load()

    while True:
        print("====================================")
        print("   PRODUCTIVITY MANAGEMENT SYSTEM")
        print("====================================")
        print("1. Add New Task")
        print("2. View All Tasks")
        print("3. Update Task")
        print("4. Delete Task")
        print("5. Search Task")
        print("6. View Productivity Report")
        print("7. Generate Charts")
        print("8. Exit")

        option = input("Enter your choice: ").strip()

        actions = {
            "1": add_task,
            "2": display,
            "3": update_task,
            "4": delete_task,
            "5": search_tasks,
            "6": report,
            "7": charts
        }

        if option == "8":
            if save(tasks):
                print("All tasks saved to tasks.csv. Goodbye!")
            break
        elif option in actions:
            actions[option](tasks)
        else:
            print("[Invalid Choice] Please enter a number between 1 and 8.\n")


if __name__ == "__main__":
    main()