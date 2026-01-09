def time_slots_overlap(start1, end1, start2, end2):
    if start1 >= end1 or start2 >= end2:
        raise ValueError("Un créneau invalide (début >= fin)")

    return start1 < end2 and start2 < end1