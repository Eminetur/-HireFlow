import json
import getpass
import urllib.request
import urllib.error
from datetime import datetime, timedelta, timezone

BASE = "http://localhost:8010/api/v1"

def request(method, path, data=None):
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(
        BASE + path,
        data=body,
        method=method,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {TOKEN}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            raw = response.read()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")
        raise RuntimeError(f"{method} {path} -> HTTP {exc.code}: {detail}")

email = input("HireFlow giriş e-postası: ").strip()
password = getpass.getpass("HireFlow şifresi: ")

login_req = urllib.request.Request(
    BASE + "/auth/login",
    data=json.dumps({"email": email, "password": password}).encode(),
    method="POST",
    headers={"Content-Type": "application/json"},
)
try:
    with urllib.request.urlopen(login_req, timeout=20) as response:
        login = json.loads(response.read())
except urllib.error.HTTPError as exc:
    raise SystemExit(f"Giriş başarısız: {exc.read().decode(errors='replace')}")

TOKEN = login["access_token"]
print("\nGiriş başarılı. Demo verileri hazırlanıyor...\n")

departments_data = [
    ("Yazılım Geliştirme", "Frontend, backend ve yazılım mimarisi ekipleri."),
    ("Ürün ve Tasarım", "Ürün yönetimi, UX ve UI tasarım ekipleri."),
    ("İnsan Kaynakları", "İşe alım ve çalışan deneyimi ekibi."),
    ("Pazarlama", "Dijital pazarlama ve marka iletişimi ekibi."),
]

departments = request("GET", "/departments/")
department_ids = {d["name"]: d["id"] for d in departments}

for name, description in departments_data:
    if name not in department_ids:
        item = request("POST", "/departments/", {
            "name": name,
            "description": description,
        })
        department_ids[name] = item["id"]
        print("Departman eklendi:", name)

jobs_data = [
    ("Senior Backend Developer", "Python ve FastAPI ile ölçeklenebilir servisler geliştirecek deneyimli ekip arkadaşı arıyoruz.", "Yazılım Geliştirme", "senior", 85000, 110000, "published"),
    ("Frontend Developer", "Vue 3 ve TypeScript kullanarak kullanıcı odaklı web arayüzleri geliştirecek ekip arkadaşı arıyoruz.", "Yazılım Geliştirme", "mid", 55000, 75000, "published"),
    ("Junior Python Developer", "Python temellerine hakim, öğrenmeye açık ve backend geliştirmeye ilgi duyan ekip arkadaşı arıyoruz.", "Yazılım Geliştirme", "junior", 35000, 48000, "published"),
    ("DevOps Engineer", "Docker, CI/CD ve bulut altyapıları konusunda deneyimli DevOps mühendisi arıyoruz.", "Yazılım Geliştirme", "senior", 80000, 105000, "published"),
    ("UI/UX Designer", "Web ve mobil ürünler için kullanıcı deneyimi ve arayüz tasarımları hazırlayacak tasarımcı arıyoruz.", "Ürün ve Tasarım", "mid", 50000, 70000, "published"),
    ("Product Manager", "Ürün stratejisi, yol haritası ve ekip koordinasyonunu yönetecek ürün yöneticisi arıyoruz.", "Ürün ve Tasarım", "senior", 75000, 95000, "published"),
    ("Recruitment Specialist", "Teknik işe alım süreçlerini yönetecek ve aday deneyimini geliştirecek uzman arıyoruz.", "İnsan Kaynakları", "mid", 45000, 60000, "draft"),
    ("Digital Marketing Specialist", "Dijital kampanyaları planlayıp performans analizlerini yürütecek pazarlama uzmanı arıyoruz.", "Pazarlama", "mid", 42000, 58000, "paused"),
]

jobs = request("GET", "/jobs/")
job_ids = {j["title"]: j["id"] for j in jobs}

for title, description, dept, level, salary_min, salary_max, status in jobs_data:
    if title not in job_ids:
        item = request("POST", "/jobs/", {
            "title": title,
            "description": description,
            "department_id": department_ids[dept],
            "location": "İstanbul / Hibrit",
            "employment_type": "full_time",
            "experience_level": level,
            "status": status,
            "salary_min": salary_min,
            "salary_max": salary_max,
        })
        job_ids[title] = item["id"]
        print("İlan eklendi:", title)

candidates_data = [
    ("Ayşe Yılmaz", "ayse.yilmaz.demo@example.com", "Frontend Developer"),
    ("Mehmet Demir", "mehmet.demir.demo@example.com", "Backend Developer"),
    ("Zeynep Kaya", "zeynep.kaya.demo@example.com", "Python Developer"),
    ("Can Arslan", "can.arslan.demo@example.com", "DevOps Engineer"),
    ("Elif Çelik", "elif.celik.demo@example.com", "UI/UX Designer"),
    ("Burak Şahin", "burak.sahin.demo@example.com", "Product Manager"),
    ("Deniz Aydın", "deniz.aydin.demo@example.com", "Full Stack Developer"),
    ("Ece Öztürk", "ece.ozturk.demo@example.com", "Frontend Developer"),
    ("Mert Koç", "mert.koc.demo@example.com", "Backend Developer"),
    ("Selin Kurt", "selin.kurt.demo@example.com", "UX Designer"),
    ("Emre Yıldız", "emre.yildiz.demo@example.com", "Python Developer"),
    ("Duru Şimşek", "duru.simsek.demo@example.com", "Product Designer"),
    ("Kerem Polat", "kerem.polat.demo@example.com", "DevOps Engineer"),
    ("İrem Doğan", "irem.dogan.demo@example.com", "Software Engineer"),
    ("Arda Kılıç", "arda.kilic.demo@example.com", "Digital Product Specialist"),
]

candidates = request("GET", "/candidates/")
candidate_ids = {c["email"].lower(): c["id"] for c in candidates}

for name, candidate_email, headline in candidates_data:
    key = candidate_email.lower()
    if key not in candidate_ids:
        item = request("POST", "/candidates/", {
            "full_name": name,
            "email": candidate_email,
            "phone": None,
            "location": "İstanbul",
            "headline": headline,
            "notes": "HireFlow demo adayı. Portföy test verisi.",
        })
        candidate_ids[key] = item["id"]
        print("Aday eklendi:", name)

# 20 farklı aday-ilan eşleşmesi
pairs = [
    (0, 1), (1, 0), (2, 2), (3, 3), (4, 4),
    (5, 5), (6, 0), (7, 1), (8, 0), (9, 4),
    (10, 2), (11, 4), (12, 3), (13, 1), (14, 5),
    (0, 2), (1, 3), (2, 0), (5, 1), (8, 2),
]

statuses = [
    "new", "screening", "interview", "assessment", "offer",
    "hired", "rejected", "screening", "interview", "new",
    "assessment", "interview", "screening", "new", "offer",
    "rejected", "new", "screening", "interview", "assessment",
]

existing_apps = request("GET", "/applications/")
application_ids = {
    (a["candidate_id"], a["job_id"]): a["id"]
    for a in existing_apps
}

candidate_email_list = [c[1].lower() for c in candidates_data]
published_job_titles = [j[0] for j in jobs_data[:6]]
published_job_ids = [job_ids[t] for t in published_job_titles]

for index, (candidate_index, job_index) in enumerate(pairs):
    candidate_id = candidate_ids[candidate_email_list[candidate_index]]
    job_id = published_job_ids[job_index]
    key = (candidate_id, job_id)

    if key not in application_ids:
        item = request("POST", "/applications/", {
            "candidate_id": candidate_id,
            "job_id": job_id,
            "source": ["LinkedIn", "Kariyer.net", "Website", "Referral"][index % 4],
            "cover_letter": "Pozisyonun gerekliliklerine uygun deneyimimi ekibinizle paylaşmak isterim.",
        })
        application_ids[key] = item["id"]
        print("Başvuru eklendi:", item["id"])

    app_id = application_ids[key]
    current = next((a for a in existing_apps if a["id"] == app_id), None)
    if current is None or current["status"] != statuses[index]:
        request("PATCH", f"/applications/{app_id}/status", {
            "status": statuses[index],
            "note": "Demo veri hazırlığı kapsamında durum güncellendi.",
        })

# Mülakatlar: gelecek tarihler
applications = request("GET", "/applications/")
interviews = request("GET", "/interviews/")
interviewed_app_ids = {i["application_id"] for i in interviews}

interview_app_indexes = [2, 4, 6, 8, 10, 12]
for offset, pair_index in enumerate(interview_app_indexes):
    candidate_index, job_index = pairs[pair_index]
    app_id = application_ids[
        (candidate_ids[candidate_email_list[candidate_index]], published_job_ids[job_index])
    ]
    if app_id not in interviewed_app_ids:
        scheduled = datetime.now(timezone.utc) + timedelta(days=offset + 2)
        scheduled = scheduled.replace(hour=10 + (offset % 5), minute=0, second=0, microsecond=0)
        request("POST", "/interviews/", {
            "application_id": app_id,
            "scheduled_at": scheduled.isoformat(),
            "duration_minutes": 60,
            "interview_type": ["technical", "hr", "managerial"][offset % 3],
            "location": "İstanbul / Online",
            "meeting_url": "https://meet.example.com/hireflow-demo",
        })
        print("Mülakat eklendi:", app_id)

# Değerlendirmeler
evaluations = request("GET", "/evaluations/")
evaluated_app_ids = {e["application_id"] for e in evaluations}

evaluation_indexes = [2, 4, 6, 8, 10]
for offset, pair_index in enumerate(evaluation_indexes):
    candidate_index, job_index = pairs[pair_index]
    app_id = application_ids[
        (candidate_ids[candidate_email_list[candidate_index]], published_job_ids[job_index])
    ]
    if app_id not in evaluated_app_ids:
        scores = [
            (92, 88, 90, 91),
            (85, 90, 82, 88),
            (78, 84, 80, 86),
            (95, 92, 94, 90),
            (88, 86, 89, 92),
        ][offset]
        request("POST", "/evaluations/", {
            "application_id": app_id,
            "technical_score": scores[0],
            "communication_score": scores[1],
            "experience_score": scores[2],
            "culture_score": scores[3],
            "comments": "Demo değerlendirmesi: teknik yeterlilik ve ekip uyumu olumlu değerlendirildi.",
        })
        print("Değerlendirme eklendi:", app_id)

print("\n========== SON DURUM ==========")
for endpoint, label in [
    ("/departments/", "Departman"),
    ("/jobs/", "İş ilanı"),
    ("/candidates/", "Aday"),
    ("/applications/", "Başvuru"),
    ("/interviews/", "Mülakat"),
    ("/evaluations/", "Değerlendirme"),
]:
    print(f"{label}: {len(request('GET', endpoint))}")

print("\nDemo verileri hazır.")
