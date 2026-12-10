DAY_ORDER = {
    "Mon": 0,
    "Tue": 1,
    "Wed": 2,
    "Thu": 3,
    "Fri": 4,
}


def line_ayirici(line):
    line = line.strip()
    line = line.split(";")
    section = line[0]
    course = section.split(".")[0]
    credits = int(line[1])
    quota = int(line[2])
    hours = line[3].split(",")
    prerequisites = line[4].split(",")
    return (section, course, credits, quota, hours, prerequisites)


def parse_slot(slot):
    parts = slot.split(" ")
    day = parts[0]
    times = parts[1].split("-")
    start = times[0]
    end = times[1]
    return {
        "day": day,
        "start": start,
        "end": end,
        "raw": slot,
    }


def load_catalog(catalog_text):
    catalog = {}
    with open(catalog_text, "r") as f:
        for line in f:
            if not line.strip():
                continue
            section, course, credits, quota, hours, prerequisites = line_ayirici(line)
            slots = []
            for h in hours:
                if h and h != "-":
                    slots.append(parse_slot(h))
            catalog[section] = {
                "course": course,
                "credits": credits,
                "quota": quota,
                "hours": hours,
                "slots": slots,
                "prerequisites": prerequisites,
            }
    return catalog


def line_ayirici2(line):
    line = line.strip()
    line = line.split(";")
    ogrencino = line[0]
    dersler = line[1].split(",")
    kredilimiti = int(line[2])
    return ogrencino, dersler, kredilimiti


def load_students(students_path):
    students = {}
    with open(students_path, "r") as f:
        for line in f:
            if not line.strip():
                continue
            ogrencino, dersler, kredilimiti = line_ayirici2(line)
            students[ogrencino] = {
                "dersler": dersler,
                "kredilimiti": kredilimiti,
            }
    return students


def check_same_course(section, enrolledsections, catalog):
    target_course = catalog[section]["course"]
    for a in enrolledsections:
        if a != section and catalog[a]["course"] == target_course:
            return False
    return True


def check_completed(section, student_id, catalog, students):
    target_course = catalog[section]["course"]
    completed_courses = students[student_id]["dersler"]
    if target_course in completed_courses:
        return False
    return True


def check_prereq(section, student_id, catalog, students):
    prereqs = catalog[section]["prerequisites"]
    if prereqs == ["-"]:
        return True
    completed = students[student_id]["dersler"]
    for p in prereqs:
        if p not in completed:
            return False
    return True


def check_conflict(section, enrolledsections, catalog):
    new_hours = catalog[section]["hours"]
    for sec in enrolledsections:
        for slot1 in new_hours:
            s1 = parse_slot(slot1)
            for slot2 in catalog[sec]["hours"]:
                s2 = parse_slot(slot2)
                if (
                    s1["day"] == s2["day"]
                    and s1["start"] < s2["end"]
                    and s2["start"] < s1["end"]
                ):
                    return False
    return True


def check_credit_limit(section, student_id, enrolledsections, catalog, students):
    current_credits = 0
    for sec in enrolledsections:
        current_credits += catalog[sec]["credits"]
    new_credit = catalog[section]["credits"]
    max_credits = students[student_id]["kredilimiti"]
    if current_credits + new_credit > max_credits:
        return False
    return True


def check_academic_rules(section, student_id, enrolledsections, catalog, students):
    if not check_same_course(section, enrolledsections, catalog):
        return "SAME_COURSE"
    if not check_completed(section, student_id, catalog, students):
        return "COMPLETED"
    if not check_prereq(section, student_id, catalog, students):
        return "PREREQ"
    if not check_conflict(section, enrolledsections, catalog):
        return "CONFLICT"
    if not check_credit_limit(section, student_id, enrolledsections, catalog, students):
        return "CREDIT_LIMIT"
    return None