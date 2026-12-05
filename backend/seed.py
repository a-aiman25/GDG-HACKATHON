from app.database import Base, SessionLocal, engine
from app.models import CreditCode, Professional, Sponsor, User
from app.security import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if db.query(User).first():
    print("Already seeded")
    raise SystemExit

# Admin and demo patient
db.add(User(role="admin", pseudonym="admin_demo", password_hash=hash_password("admin12345")))
db.add(User(role="patient", pseudonym="patient_demo", password_hash=hash_password("patient12345")))

# 5 fictional verified professionals
specialties = ["psychiatrist", "psychologist", "psychologist", "counsellor", "psychiatrist"]
for i, specialty in enumerate(specialties, start=1):
    prof_user = User(role="professional", pseudonym=f"prof_{i:02d}", password_hash=hash_password("prof12345"))
    db.add(prof_user)
    db.flush()
    db.add(Professional(
        user_id=prof_user.id,
        display_name=f"Dr. Sample {i}",
        specialty=specialty,
        languages="English, Urdu",
        gender="female" if i % 2 else "male",
        fee=2000 + i * 500,
        licence_no=f"FAKE-{i:04d}",
        status="verified",
    ))

# 2 sponsors with 10 codes each
for letter in ["A", "B"]:
    sponsor_user = User(role="sponsor", pseudonym=f"sponsor_{letter.lower()}", password_hash=hash_password("sponsor12345"))
    db.add(sponsor_user)
    db.flush()
    db.add(Sponsor(user_id=sponsor_user.id, name=f"Sample Brand {letter}"))
    for n in range(1, 11):
        db.add(CreditCode(code=f"CSR-{letter}-{n:03d}", sponsor_id=sponsor_user.id))

db.commit()
print("Seeded demo data")
