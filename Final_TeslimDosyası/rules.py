from code import check_partner_a_rules, line_ayirici, line_ayirici2
DAY_ORDER = {
    "Mon": 0,
    "Tue": 1,
    "Wed": 2,
    "Thu": 3,
    "Fri": 4,
}
def slotayir(slot):
    parcalar = slot.split(" ")
    gun = parcalar[0]
    saatler = parcalar[1].split("-")
    return {"day": gun, "start": saatler[0], "end": saatler[1], "raw": slot}

def load_catalog(dosyayolu):
    katalog = {}
    with open(dosyayolu, "r") as f:
        for satir in f:
            if not satir.strip():
                continue
            section, course, credit, quota, hours, prerequisites = line_ayirici(satir)
            slotlar = [slotayir(h) for h in hours]
            katalog[section] = {
                "course": course,
                "credit": credit,
                "credits": credit,
                "quota": quota,
                "hours": hours,
                "slots": slotlar,
                "prerequisites": prerequisites,
            }
    return katalog




def load_students(dosyayolu):
    ogrenciler = {}
    with open(dosyayolu, "r") as f:
        for satir in f:
            if not satir.strip():
                continue
            ogrencino, dersler, kredilimiti = line_ayirici2(satir)
            ogrenciler[ogrencino] = {
                "dersler": dersler,
                "kredilimiti": kredilimiti,
            }
    return ogrenciler
def check_academic_rules(section, ogrencino, dersler, katalog, ogrenciler):
    return check_partner_a_rules(section, ogrencino, dersler, katalog, ogrenciler)