from rules import DAY_ORDER, load_catalog, load_students, check_academic_rules

def handle_add(student_id, section_id, students, catalog, student_schedules, section_students):

    if student_id not in students:
        return "REJECT UNKNOWN_STUDENT"

    if section_id not in catalog:
        return "REJECT UNKNOWN_SECTION"

    enrolled_sections = student_schedules[student_id]

    if section_id in enrolled_sections:
        return "REJECT ALREADY_ENROLLED"

    rule_error = check_academic_rules(students[student_id], catalog[section_id],enrolled_sections, catalog)
    # Rule_error: Eğer herhangi bir kural ihlali yoksa None döner. Aksi takdirde:
        # 1. Maksimum kredi sınırını aşıyorsa "CREDIT_LIMIT" döner (mesela)
        # 2. Zaman çakışması varsa "TIME_CONFLICT" döner 
        # 3. Ön şart eksik ise "Prereq bir şey" döner
        # 4. Diğerleri
        
    if rule_error is not None:
        return f"REJECT {rule_error}"

    if len(section_students[section_id]) >= catalog[section_id]["quota"]:
        return "REJECT FULL"

    section_students[section_id].append(student_id)
    enrolled_sections.append(section_id)
    return "OK"


def handle_drop(student_id, section_id, students, catalog, student_schedules, section_students):

    if student_id not in students:
        return "REJECT UNKNOWN_STUDENT"

    if section_id not in catalog:
        return "REJECT UNKNOWN_SECTION"

    if section_id not in student_schedules[student_id]:
        return "REJECT NOT_ENROLLED"

    student_schedules[student_id].remove(section_id)
    section_students[section_id].remove(student_id)
    return "OK"


def handle_schedule(student_id, students, catalog, student_schedules):

    if student_id not in students:
        return ["REJECT UNKNOWN_STUDENT"]

    enrolled_sections = student_schedules[student_id]
    num_sections = len(enrolled_sections)
    total_credits = 0
    for sec_id in enrolled_sections:
        total_credits += catalog[sec_id]["credits"]

    lines = [f"{num_sections} sections, {total_credits} credits"]

    all_slots = []
    for sec_id in enrolled_sections:
        for slot in catalog[sec_id]["slots"]:
            all_slots.append((DAY_ORDER[slot["day"]], slot["start"], slot["raw"], sec_id))
            # Catalog, her section_id'nin bilgilerini tutan iç içe geçmiş sözlüklerdir.

    all_slots.sort(key=lambda item: (item[0], item[1]))

    for _, _, raw_time, sec_id in all_slots:
        lines.append(f"  {raw_time} {sec_id}")

    return lines


def handle_roster(section_id, catalog, section_students):

    if section_id not in catalog:
        return ["REJECT UNKNOWN_SECTION"]

    roster = section_students[section_id]
    quota = catalog[section_id]["quota"]
    lines = [f"{len(roster)}/{quota} enrolled"]

    for student_id in roster:
        lines.append(f"  {student_id}")

    return lines



def main():

    catalog_path = "catalog.txt"
    students_path = "students.txt"
    commands_path = "commands.txt"

    catalog = load_catalog(catalog_path)
    students = load_students(students_path)

    student_schedules = {}
    section_students = {}

    for student_id in students:
        student_schedules[student_id] = []
    for section_id in catalog:
        section_students[section_id] = []


    with open(commands_path, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            parts = line.split(" ")
            action = parts[0]

            if action == "ADD":
                print(handle_add(parts[1], parts[2], students, catalog, student_schedules, section_students))
            elif action == "DROP":
                print(handle_drop(parts[1], parts[2], students, catalog, student_schedules, section_students))
            elif action == "SCHEDULE":
                for out_line in handle_schedule(parts[1], students, catalog, student_schedules):
                    print(out_line)
            elif action == "ROSTER":
                for out_line in handle_roster(parts[1], catalog, section_students):
                    print(out_line)


main()