import sys

def line_ayirici(line):
    line = line.strip()
    line = line.split(";")
    section = line[0]
    course = section.split(".")[0]
    credit = int(line[1])
    quota = int(line[2])
    hours = line[3].split(",")
    prerequisites = line[4].split(",")
    return (section, course, credit, quota, hours, prerequisites)

catalog = {}
with open(sys.argv[1], "r") as f:
    for line in f:
        section, course, credit, quota, hours, prerequisites = line_ayirici(line)
        catalog[section] = {
            "course": course,
            "credit": credit,
            "quota": quota,
            "hours": hours,
            "prerequisites": prerequisites,
        }

def line_ayirici2(line):
    line = line.strip()
    line = line.split(";")
    ogrencino = line[0]
    dersler = line[1].split(",")
    kredilimiti = int(line[2])
    return ogrencino, dersler, kredilimiti

students = {}
with open(sys.argv[2], "r") as f:
    for line in f:
        ogrencino, dersler, kredilimiti = line_ayirici2(line)
        students[ogrencino] = {
            "dersler": dersler,
            "kredilimiti": kredilimiti,
        }
        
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

def parse_slot(slot):
    parts = slot.split(" ")
    day = parts[0]
    times = parts[1].split("-")
    start = times[0]
    end = times[1]
    return day, start, end

def check_conflict(section, enrolledsections, catalog):
    new_hours = catalog[section]["hours"]
    for sec in enrolledsections:
      for slot1 in new_hours:
        day1, start1, end1 = parse_slot(slot1)
        for slot2 in catalog[sec]["hours"]:
          day2, start2, end2 = parse_slot(slot2)
          if day1 == day2 and start1 < end2 and start2 < end1:
            return False
    return True

def check_credit_limit(section, student_id, enrolledsections, catalog, students):
    current_credits = 0
    for sec in enrolledsections:
      current_credits += catalog[sec]["credit"]
    new_credit = catalog[section]["credit"]
    max_credits = students[student_id]["kredilimiti"]
    if current_credits + new_credit > max_credits:
      return False
    return True

def check_partner_a_rules(section, student_id, enrolledsections, catalog, students):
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