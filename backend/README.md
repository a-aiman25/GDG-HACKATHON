# Anonymous Mental Health Platform: Backend

## Setup

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
```

Generate an encryption key and paste it into `.env` as `ENCRYPTION_KEY`:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Keep `ENCRYPTION_KEY` fixed. If it changes, stored messages can't be decrypted.

## Run

```bash
python seed.py
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs to test every endpoint.

Demo logins (seed data):
- Patient: `patient_demo` / `patient12345`
- Admin: `admin_demo` / `admin12345`
- Sponsor: `sponsor_a` / `sponsor12345`
- Professional: `prof_01` / `prof12345`

Demo credit code: `CSR-A-001`

## Notes

- Screening questions and crisis wording are placeholders. They need clinician sign-off before any real use.
- Rate limiting and full audit coverage are not yet implemented.
- Seed data is fictional. Never add real people to it.
