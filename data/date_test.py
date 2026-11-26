from models.entitati import IntervalOrar, Profesor, Clasa, Sala, Curs


def incarca_date_test():
    zile = ["Luni", "Marti", "Miercuri", "Joi", "Vineri"]
    ore = [1, 2, 3, 4, 5, 6]
    intervale = [IntervalOrar(zi, ora) for zi in zile for ora in ore]

    prof_mate = Profesor(1, "Prof. Popescu", preferinte_ore=[("Luni", 1), ("Luni", 2), ("Marti", 1), ("Miercuri", 2)])
    prof_info = Profesor(2, "Prof. Ionescu", preferinte_ore=[("Marti", 2), ("Marti", 3), ("Joi", 1), ("Joi", 2)])
    prof_romana = Profesor(3, "Prof. Marinescu", preferinte_ore=[("Luni", 2), ("Miercuri", 1), ("Vineri", 1)])
    prof_fizica = Profesor(4, "Prof. Dumitrescu", preferinte_ore=[("Joi", 2), ("Joi", 3), ("Vineri", 2)])

    clasa_10a = Clasa(1, "X-A", 26)
    clasa_10b = Clasa(2, "X-B", 28)
    clasa_11a = Clasa(3, "XI-A", 24)

    sali = [
        Sala(1, "Sala 101", 30),
        Sala(2, "Lab Info 1", 28),
        Sala(3, "Sala 204", 32),
    ]

    cursuri = [
        Curs(1, "Matematica", prof_mate, clasa_10a, 4),
        Curs(2, "Informatica", prof_info, clasa_10a, 3),
        Curs(3, "Limba Romana", prof_romana, clasa_10a, 3),
        Curs(4, "Matematica", prof_mate, clasa_10b, 4),
        Curs(5, "Fizica", prof_fizica, clasa_10b, 3),
        Curs(6, "Informatica", prof_info, clasa_11a, 3),
        Curs(7, "Fizica", prof_fizica, clasa_11a, 3),
    ]

    return cursuri, intervale, sali