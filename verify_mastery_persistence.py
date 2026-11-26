from database.repository import get_current_mastery

student_id = "e2e_test_student"
skill_id = "linear_equations"

saved_mastery = get_current_mastery(student_id, skill_id)

print("STUDENT:", student_id)
print("SKILL:", skill_id)
print("RESTORED MASTERY:", saved_mastery)

assert saved_mastery is not None, "Mastery was not restored!"

assert abs(saved_mastery - 0.6481656308514063) < 1e-9, (
    "Restored mastery does not match the database!"
)

print("\nMASTERY PERSISTENCE TEST: PASS")